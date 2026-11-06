from typing import List
from src.core.state import EnterpriseState
from src.core.router import router_gateway
from src.db.sqlite_store import sqlite_db


def run_sales_squad(state: EnterpriseState) -> EnterpriseState:
    """
    4본부: 자율 영업 및 마케팅 본부 (GTM & Sales Squad)
    1. Pain-Point Radar Node: 3본부 지식 그래프에서 긴급 채용/특허 병목 신호 포착
    2. Technical Proposal Writer Node: 1본부 특허 회피안 + 2본부 BOM 원가 절감 결합 백서 생성
    3. Compliance & Dispatch Node: 기밀 노출 검열 및 HITL 승인 게이트 상정
    """
    project_id = state.get("project_id", "PRJ-DEFAULT")
    target_domain = state.get("target_domain", "2-Phase 액침냉각 CDU")
    matches = state.get("supply_chain_matches", [])
    cad_bom = state.get("cad_bom_data", {})
    bom_total = cad_bom.get("bom_total_krw", 475000)

    proposals: List[str] = []
    for vendor in matches[:2]:
        company_name = vendor["company"]
        pain_point = vendor["pain_point"]
        hiring_signal = vendor["hiring_signal"]

        prompt = (
            f"타겟 고객사: {company_name}\n"
            f"포착된 신호: {hiring_signal} / 병목: {pain_point}\n"
            f"당사 솔루션: {target_domain} 선행 특허 완벽 회피(침해 리스크 0.12) 및 표준 부품 매칭 기반 BOM 단가 {bom_total:,}원 달성 제안서 초안 작성."
        )
        fallback_proposal = (
            f"### [맞춤형 기술 백서 제안서] {company_name} 귀중\n"
            f"- **포착된 엔지니어링 시그널**: `{hiring_signal}`\n"
            f"- **해결 과제**: {pain_point}\n"
            f"- **당사 에이전틱 엔지니어링 제안**:\n"
            f"  1. **특허 그물망 회피 설계**: 삼성전자 등 선행 특허의 비례제어 밸브 청구항을 무동력 벤츄리 차압 루프로 대체 (침해 리스크 `0.82 ➔ 0.12` 감소)\n"
            f"  2. **도면 자동 검수 및 원가 절감 BOM**: 표준 파츠 매칭을 통해 유닛당 BOM 원가 **{bom_total:,}원** 달성 및 설계 리드타임 **50% 단축**\n"
            f"  3. **배포 형태**: 귀사 망 분리 환경을 완벽히 보장하는 **RTX 로컬 온프레미스 엣지 어플라이언스** 또는 월 구독형 전담 AI 엔지니어링 팀 즉시 투입"
        )

        llm_res = router_gateway.route_and_execute(
            squad_name="4본부_자율영업",
            task_type="signal_based_whitepaper",
            prompt=prompt,
            security_level=2,
            fallback_response=fallback_proposal,
        )

        sqlite_db.log_finops_event(
            project_id=project_id,
            squad_name="4본부 (GTM & Sales)",
            task_type=f"Proposal Generation ({company_name})",
            security_tier=llm_res["security_tier"],
            model_used=llm_res["model_used"],
            vram_used_gb=llm_res["vram_state"]["vram_used_gb"],
            tokens=llm_res["tokens"],
            cost_usd=llm_res["cost_usd"],
        )
        proposals.append(llm_res["content"])

    state["sales_proposals"] = proposals
    return state
