from typing import TypedDict, List, Dict, Any, Optional


class EnterpriseState(TypedDict, total=False):
    """
    전사 통합 코어 아키텍처 전역 상태 (Global State)
    5대 에이전트 본부 간에 주고받는 표준 데이터 스키마
    """
    project_id: str
    target_domain: str                  # 예: "2-Phase 액침냉각 CDU", "반도체 칠러"
    patent_claims: List[Dict[str, Any]] # 1본부 산출물: 핵심 청구항 및 공백 기술
    cad_bom_data: Dict[str, Any]        # 2본부 산출물: 파싱된 도면 JSON 및 BOM 리스트
    supply_chain_matches: List[Dict[str, Any]]  # 3본부 산출물: 매칭된 협력사 및 엔지니어 풀
    sales_proposals: List[str]          # 4본부 산출물: 타겟 기업 맞춤형 제안서 초안
    token_budget_status: Dict[str, Any] # 5본부 산출물: 현재 추론 비용, VRAM 상태 및 라우팅 로그
    human_approval_required: bool       # HITL(인간 승인) 트리거 플래그
    human_approved: bool                # 옵시디언/웹 결재판 최종 승인 여부
    xai_audit_trail: List[Dict[str, str]]  # 설명 가능한 AI(XAI) 근거 출처 로그 (특허번호, 카탈로그 페이지, 수식)
    obsidian_note_path: Optional[str]   # 연동된 옵시디언 마크다운 노트 경로
    current_stage: str                  # "1_Inbox" | "2_Agent_Working" | "3_Human_Review" | "4_Approved_DB"
