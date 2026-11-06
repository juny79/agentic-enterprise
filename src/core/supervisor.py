import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

from src.core.config import settings
from src.core.state import EnterpriseState
from src.core.router import router_gateway
from src.db.sqlite_store import sqlite_db
from src.squads.patent_squad import run_patent_squad
from src.squads.cad_squad import run_cad_squad
from src.squads.graphrag_squad import run_graphrag_squad
from src.squads.sales_squad import run_sales_squad


class HierarchicalSupervisor:
    """
    5대 에이전트 본부를 총괄하는 계층적 슈퍼바이저 (Hierarchical Multi-Agent Supervisor)
    - LangGraph 상태 그래프 워크플로우 실행
    - 옵시디언 볼트의 상태 머신 폴더(1_Inbox -> 2_Agent_Working -> 3_Human_Review -> 4_Approved_DB)와 실시간 양방향 연동
    """

    def execute_pre_hitl_pipeline(self, project_id: str, target_domain: str) -> EnterpriseState:
        """
        1단계: 1본부(특허 분석) ➔ 3본부(공급망 GraphRAG) ➔ 2본부(CAD/BOM 산출) ➔ 4본부(제안서 초안) 실행 후
        옵시디언 `3_Human_Review` 폴더에 HITL 결재 대기 마크다운 노트를 생성합니다.
        """
        state: EnterpriseState = {
            "project_id": project_id,
            "target_domain": target_domain,
            "patent_claims": [],
            "cad_bom_data": {},
            "supply_chain_matches": [],
            "sales_proposals": [],
            "token_budget_status": {},
            "human_approval_required": True,
            "human_approved": False,
            "xai_audit_trail": [],
            "current_stage": "2_Agent_Working",
        }

        # 1본부 -> 3본부 -> 2본부 -> 4본부 순차/병렬 그래프 실행
        state = run_patent_squad(state)
        state = run_graphrag_squad(state)
        state = run_cad_squad(state)
        state = run_sales_squad(state)

        # 5본부 FinOps 상태 집계
        state["token_budget_status"] = {
            "total_tokens_used": router_gateway.total_tokens_used,
            "total_cost_usd": router_gateway.total_cost_usd,
            "daily_budget_usd": settings.DAILY_TOKEN_BUDGET_USD,
            "vram_status": router_gateway.vram_manager.ensure_model_loaded("slm"),
        }

        # 옵시디언 3_Human_Review 폴더에 승인 대기 노트 생성 (HITL Gate)
        note_path = self._write_hitl_review_note(state)
        state["obsidian_note_path"] = str(note_path)
        state["current_stage"] = "3_Human_Review"

        # SQLite 및 옵시디언 FinOps 가계부 동기화
        matched_vendor = (
            state["supply_chain_matches"][0]["company"]
            if state.get("supply_chain_matches")
            else "(주)평택써멀텍"
        )
        sqlite_db.upsert_project_run(
            project_id=project_id,
            target_domain=target_domain,
            current_stage="3_Human_Review",
            risk_score=0.12,
            bom_total_krw=state["cad_bom_data"].get("bom_total_krw", 0),
            matched_vendor=matched_vendor,
            human_approved=False,
            obsidian_note_path=str(note_path.relative_to(settings.PROJECT_ROOT)),
        )
        self._append_obsidian_finops_ledger(project_id, state)

        return state

    def finalize_approved_project(self, note_path: Path) -> Dict[str, Any]:
        """
        인간 아키텍트(CEO)가 옵시디언 노트에서 `human_approved: true`로 변경하거나
        웹 대시보드에서 승인 버튼을 클릭했을 때 호출되는 최종 배포/DB 적재 파이프라인
        """
        content = note_path.read_text(encoding="utf-8")
        project_id = "PRJ-APPROVED"
        target_domain = "2-Phase Immersion Cooling CDU"

        for line in content.splitlines():
            if line.startswith("project_id:"):
                project_id = line.split(":", 1)[1].strip().strip('"').strip("'")
            elif line.startswith("target_tech:"):
                target_domain = line.split(":", 1)[1].strip().strip('"').strip("'")

        # human_approved: true 확정 및 synced_to_db: true 속성 반영
        updated_content = content.replace("human_approved: false", "human_approved: true")
        if "synced_to_db:" not in updated_content:
            updated_content = updated_content.replace(
                "human_approved: true",
                f'human_approved: true\nsynced_to_db: true\napproved_at: "{datetime.now().isoformat()}"',
            )

        approved_dir = settings.OBSIDIAN_VAULT_PATH / "4_Approved_DB" / "Proposals"
        approved_dir.mkdir(parents=True, exist_ok=True)
        dest_path = approved_dir / note_path.name
        dest_path.write_text(updated_content, encoding="utf-8")

        if note_path.exists() and note_path.resolve() != dest_path.resolve():
            note_path.unlink()

        sqlite_db.upsert_project_run(
            project_id=project_id,
            target_domain=target_domain,
            current_stage="4_Approved_DB",
            risk_score=0.12,
            bom_total_krw=475000,
            matched_vendor="(주)평택써멀텍 / (주)화성세미콘장비",
            human_approved=True,
            obsidian_note_path=str(dest_path.relative_to(settings.PROJECT_ROOT)),
        )

        sqlite_db.log_finops_event(
            project_id=project_id,
            squad_name="CEO HITL Gate ➔ 4_Approved_DB",
            task_type="Final Approval & Neo4j/Chroma Sync",
            security_tier="HITL Verified",
            model_used="human-architect-approval",
            vram_used_gb=router_gateway.vram_manager.estimated_vram_used_gb,
            tokens=0,
            cost_usd=0.0,
        )

        return {
            "project_id": project_id,
            "status": "approved_and_synced",
            "approved_note_path": str(dest_path),
        }

    def _write_hitl_review_note(self, state: EnterpriseState) -> Path:
        review_dir = settings.OBSIDIAN_VAULT_PATH / "3_Human_Review"
        review_dir.mkdir(parents=True, exist_ok=True)
        project_id = state["project_id"]
        note_path = review_dir / f"{project_id}_HITL_Review.md"

        claim = state["patent_claims"][0] if state.get("patent_claims") else {}
        cad = state.get("cad_bom_data", {})
        bom_items = cad.get("bom_items", [])
        vendors = state.get("supply_chain_matches", [])
        proposals = state.get("sales_proposals", [])
        xai_list = state.get("xai_audit_trail", [])

        bom_rows = "\n".join(
            [
                f"| `{item['part_id']}` | {item['manufacturer']} | `{item['model_code']}` | {item['qty']} | {item['unit_price_krw']:,}원 | {item['subtotal_krw']:,}원 | {item['catalog_ref']} |"
                for item in bom_items
            ]
        )
        vendor_rows = "\n".join(
            [
                f"- **{v['company']}** ({v['region']} / {v['tier']}): 역량 `{', '.join(v['skills'])}` | 채용 신호: *{v['hiring_signal']}*"
                for v in vendors
            ]
        )
        xai_rows = "\n".join(
            [f"- **[{x['squad']}]** 출처: `{x['source_ref']}` ➔ 근거: {x['rationale']}" for x in xai_list]
        )
        proposal_block = "\n\n---\n\n".join(proposals)

        md_text = f"""---
project_id: "{project_id}"
doc_type: patent_and_cad_synthesis
target_tech: "{state['target_domain']}"
risk_score: {claim.get('post_avoidance_risk_score', 0.12)}
original_risk_score: {claim.get('initial_risk_score', 0.82)}
assigned_agent: "hierarchical_supervisor"
routing_tier: "Hybrid (Ollama RTX 3070 + Upstage Solar Pro)"
human_approved: false
created_at: "{datetime.now().isoformat()}"
excel_bom_path: "{cad.get('excel_bom_path', '')}"
---

# 🛡️ [HITL 결재 요청] {project_id}: {state['target_domain']} 통합 산출물

> [!WARNING]
> **인간 아키텍트(CEO) 승인 게이트 (Human-in-the-Loop)**
> 상단 Frontmatter의 `human_approved: false`를 `human_approved: true`로 수정 후 저장(또는 웹 대시보드에서 승인 클릭)하면, 본 노트는 `4_Approved_DB`로 자동 이동하며 Neo4j/ChromaDB 적재 및 고객사 기술 제안서 발송이 실행됩니다.

---

## 1. [1본부: 전략 및 IP 인텔리전스] 특허 청구항 해체 및 회피 설계
- **분석 대상 특허**: `{claim.get('patent_no', 'KR-10-2024-0019283')}` ({claim.get('title', '')})
- **침해 리스크 감소**: `{claim.get('initial_risk_score', 0.82)}` (위험) ➔ **`{claim.get('post_avoidance_risk_score', 0.12)}` (안전)**
- **공백 기술(White-Space) 회피 시나리오**:
  > {claim.get('white_space_solution', '')}

---

## 2. [2본부: 엔지니어링 및 설계 자동화] CAD 도면 검수(DRC) 및 표준 BOM
- **추출된 CAD 태그 (`ezdxf`)**: `{', '.join(cad.get('extracted_cad_tags', []))}`
- **DRC 검증 결과 (RTX 3070 Local VLM)**: {cad.get('drc_verification', '')}
- **자동 생성된 Excel BOM 파일**: `{cad.get('excel_bom_path', '')}`

| 부품 ID | 제조사 | 모델 코드 | 수량 | 단가 | 소계 | 카탈로그 출처 (XAI) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
{bom_rows}

- **총 표준 BOM 원가**: **{cad.get('bom_total_krw', 0):,}원**

---

## 3. [3본부: 데이터 및 지식 그래프] 공급망 및 기술 인력 매칭 (Neo4j GraphRAG)
{vendor_rows}

---

## 4. [4본부: 자율 영업 및 마케팅] 신호 감지형 B2B 기술 제안서 초안
{proposal_block}

---

## 5. [6장 거버넌스: 설명 가능한 AI (XAI) 역추적 감사 로그]
{xai_rows}
"""
        note_path.write_text(md_text, encoding="utf-8")
        return note_path

    def _append_obsidian_finops_ledger(self, project_id: str, state: EnterpriseState) -> None:
        ledger_path = settings.OBSIDIAN_VAULT_PATH / "6_FinOps_Logs" / "FinOps_Token_Ledger.md"
        if not ledger_path.exists():
            return
        vram_gb = router_gateway.vram_manager.estimated_vram_used_gb
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        row = (
            f"| {now_str} | 전사 슈퍼바이저 ({project_id}) | 1~4본부 통합 파이프라인 실행 | "
            f"Hybrid (L1+L2) | `Ollama + Upstage Solar` | {vram_gb} / 8.0 GB | "
            f"{router_gateway.total_tokens_used:,} | ${router_gateway.total_cost_usd:.4f} |\n"
        )
        with open(ledger_path, "a", encoding="utf-8") as f:
            f.write(row)


supervisor = HierarchicalSupervisor()
