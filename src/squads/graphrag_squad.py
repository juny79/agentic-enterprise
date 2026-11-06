from src.core.state import EnterpriseState
from src.core.router import router_gateway
from src.db.graph_vector_store import hybrid_store
from src.db.sqlite_store import sqlite_db


def run_graphrag_squad(state: EnterpriseState) -> EnterpriseState:
    """
    3본부: 데이터 및 지식 그래프 본부 (GraphRAG & Data Squad)
    1. Ontology Schema & Entity Resolution
    2. Text2Cypher Agent (Self-Healing Cypher Loop 탑재)
    """
    project_id = state.get("project_id", "PRJ-DEFAULT")
    target_domain = state.get("target_domain", "2-Phase 액침냉각 CDU")

    natural_query = (
        f"경기 남부 반도체 벨트(평택/화성) 및 동남권 제조 단지에서 '{target_domain}' 관련 "
        "브레이징 가공 또는 전장 설계 역량을 보유하고 최근 엔지니어 채용 신호가 있는 1·2차 협력사를 매칭해줘."
    )

    graph_res = hybrid_store.generate_and_execute_cypher(natural_query)

    llm_res = router_gateway.route_and_execute(
        squad_name="3본부_GraphRAG",
        task_type="text2cypher_matching",
        prompt=f"질의: {natural_query}\n생성된 Cypher: {graph_res['generated_cypher']}",
        security_level=2,
        fallback_response=graph_res["generated_cypher"],
    )

    sqlite_db.log_finops_event(
        project_id=project_id,
        squad_name="3본부 (GraphRAG & Data)",
        task_type="Text2Cypher Supply Chain Match",
        security_tier=llm_res["security_tier"],
        model_used=llm_res["model_used"],
        vram_used_gb=llm_res["vram_state"]["vram_used_gb"],
        tokens=llm_res["tokens"],
        cost_usd=llm_res["cost_usd"],
    )

    xai_logs = list(state.get("xai_audit_trail", []))
    xai_logs.append(
        {
            "squad": "3본부 (GraphRAG & Data)",
            "source_ref": f"Neo4j Cypher: {graph_res['generated_cypher']}",
            "rationale": "DART 전자공시 및 고용24 채용 공고 엔티티 병합 기반 다중 홉(Multi-hop) 공급망 매칭",
        }
    )

    state["supply_chain_matches"] = graph_res["matched_records"]
    state["xai_audit_trail"] = xai_logs
    return state
