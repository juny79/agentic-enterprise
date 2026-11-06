"""
Model Context Protocol (MCP) 표준 서버
VS Code (Continue, Roo Code 등), Claude Desktop, Antigravity 및 LangGraph 에이전트가
별도의 커스텀 연동 코드 없이 사내 DB(SQLite, Neo4j, ChromaDB)와 옵시디언 볼트를
즉시 조회/수정할 수 있도록 표준화된 MCP Tool을 제공합니다.
"""
from pathlib import Path
from typing import Dict, Any, List
from mcp.server.fastmcp import FastMCP

from src.core.config import settings
from src.core.supervisor import supervisor
from src.db.sqlite_store import sqlite_db
from src.db.graph_vector_store import hybrid_store

mcp = FastMCP("Agentic-Enterprise-Control-Tower")


@mcp.tool()
def list_obsidian_review_queue() -> List[Dict[str, Any]]:
    """옵시디언 3_Human_Review 폴더 내 인간 아키텍트 승인 대기 중인 노트 목록을 반환합니다."""
    review_dir = settings.OBSIDIAN_VAULT_PATH / "3_Human_Review"
    results = []
    if review_dir.exists():
        for md_file in review_dir.glob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            approved = "human_approved: true" in content.lower()
            results.append(
                {
                    "filename": md_file.name,
                    "path": str(md_file),
                    "human_approved": approved,
                }
            )
    return results


@mcp.tool()
def query_standard_parts_db(category: str = "") -> List[Dict[str, Any]]:
    """2본부 사내 표준 부품 DB(SMC 피팅, 벤츄리 이젝터, 삼익 리니어 부싱 등)의 단가와 납기를 조회합니다."""
    return sqlite_db.search_optimal_parts(category if category else None)


@mcp.tool()
def query_supply_chain_graphrag(natural_query: str) -> Dict[str, Any]:
    """3본부 Neo4j 지식 그래프에 자연어 질의를 던져 경기 남부/동남권 최적 협력사 및 채용 시그널을 매칭합니다."""
    return hybrid_store.generate_and_execute_cypher(natural_query)


@mcp.tool()
def trigger_agentic_pipeline(project_id: str, target_domain: str) -> Dict[str, Any]:
    """1~5본부 통합 멀티 에이전트 파이프라인을 즉시 실행하고 옵시디언 HITL 결재 노트를 생성합니다."""
    state = supervisor.execute_pre_hitl_pipeline(project_id=project_id, target_domain=target_domain)
    return {
        "project_id": state["project_id"],
        "current_stage": state["current_stage"],
        "obsidian_note_path": state.get("obsidian_note_path"),
        "bom_total_krw": state.get("cad_bom_data", {}).get("bom_total_krw"),
        "token_budget_status": state.get("token_budget_status"),
    }


@mcp.tool()
def approve_hitl_note(filename: str) -> Dict[str, Any]:
    """3_Human_Review 폴더의 특정 노트를 최종 승인(human_approved: true)하고 4_Approved_DB로 적재합니다."""
    note_path = settings.OBSIDIAN_VAULT_PATH / "3_Human_Review" / filename
    if not note_path.exists():
        return {"error": f"Note not found: {filename}"}
    return supervisor.finalize_approved_project(note_path)


if __name__ == "__main__":
    mcp.run()
