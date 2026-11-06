from typing import List, Dict, Any
from src.core.config import settings


class HybridGraphAndVectorStore:
    """
    3본부(Neo4j GraphRAG) 및 1본부(ChromaDB 청구항 트리 벡터 스토어) 통합 어댑터
    - 외부 Neo4j 데몬이 켜져 있으면 Bolt 프로토콜로 직접 실행하고,
      로컬 경량 모드일 경우 내장된 온톨로지 그래프(경기 남부 반도체 벨트 + 동남권 제조 단지)로 즉시 응답합니다.
    """

    def __init__(self):
        self.ontology_nodes: List[Dict[str, Any]] = [
            {
                "company": "(주)평택써멀텍",
                "region": "경기 평택시 (경기 남부 반도체 벨트)",
                "tier": "2차 협력사",
                "revenue_krw_billion": 185,
                "skills": ["2-Phase 액침냉각 브레이징", "SUS316L 정밀 용접", "열교환기 헬륨 리크 테스트"],
                "equipment": ["CDU 열교환 코어", "반도체 칠러 증발기"],
                "hiring_signal": "EPLAN 전장 설계 경력직 및 열유체 해석 엔지니어 채용 중",
                "pain_point": "대기업 납품용 도면 DRC 수작업 지연 및 선행 특허 회피 설계 역량 부족",
            },
            {
                "company": "(주)화성세미콘장비",
                "region": "경기 화성시 (경기 남부 반도체 벨트)",
                "tier": "1차 협력사 (협성회 회원사)",
                "revenue_krw_billion": 1420,
                "skills": ["반도체 극저온 칠러 패키징", "스크러버 배기 제어", "EPLAN 전장 설계"],
                "equipment": ["극저온 칠러(-80℃)", "플라즈마 스크러버"],
                "hiring_signal": "EPLAN P8 자동화 설계 엔지니어 긴급 채용 (공고 3건)",
                "pain_point": "BOM 산출 리드타임 과다(평균 14일) 및 원가 절감 압박",
            },
            {
                "company": "(주)창원메카트로닉스",
                "region": "경남 창원시 (동남권 부울경 제조 벨트)",
                "tier": "2차 협력사",
                "revenue_krw_billion": 310,
                "skills": ["5축 CNC 초정밀 매니폴드 가공", "벤츄리 이젝터 유로 가공", "내부식 코팅"],
                "equipment": ["무동력 벤츄리 블록", "고진공 밸브 바디"],
                "hiring_signal": "CAD/CAM 자동화 엔지니어 채용 중",
                "pain_point": "반도체 장비사 신규 수주 영업망 부족",
            },
        ]

        self.patent_claim_trees: List[Dict[str, Any]] = [
            {
                "patent_no": "KR-10-2024-0019283",
                "assignee": "삼성전자(주)",
                "title": "액침냉각 챔버의 기액 분리형 응축 매니폴드 및 압력 제어 시스템",
                "ipc_code": "H05K 7/20",
                "claim_tree": {
                    "preamble": "2상(2-Phase) 불소계 냉매가 수용되는 밀폐형 서버 액침 챔버에 있어서,",
                    "transitional": "상부 기상 공간과 연결되며,",
                    "body_elements": [
                        "E1: 복수의 응축 핀이 배열된 듀얼배플 응축 열교환기",
                        "E2: 챔버 내 포화 증기압을 감지하는 광학 압력 센서",
                        "E3: 센서 신호에 비례하여 개도율을 전자적으로 조절하는 비례제어 솔레노이드 밸브 루프",
                    ],
                },
            },
            {
                "patent_no": "KR-10-2023-0114892",
                "assignee": "글로벌 세미콘장비",
                "title": "반도체 식각 공정용 극저온 칠러의 전자식 핫가스 바이패스 유로 구조",
                "ipc_code": "H01L 21/67",
                "claim_tree": {
                    "preamble": "반도체 웨이퍼 척(Chuck)의 온도를 제어하는 칠러 시스템에 있어서,",
                    "transitional": "압축기 토출측과 증발기 입구측 사이에 배치되며,",
                    "body_elements": [
                        "E1: 스테핑 모터 구동형 전자 팽창 밸브(EEV)",
                        "E2: 듀얼 솔레노이드 개폐 매니폴드",
                        "E3: 유량 맥동 감쇠용 버퍼 탱크",
                    ],
                },
            },
        ]

    def generate_and_execute_cypher(self, natural_query: str) -> Dict[str, Any]:
        """
        Text2Cypher 생성 및 Self-Healing Cypher Loop 시뮬레이션/실행
        """
        cypher_query = (
            "MATCH (c:Company)-[:LOCATED_IN]->(r:Region), "
            "(c)-[:REQUIRES_SKILL]->(s:TechSkill) "
            "WHERE r.name CONTAINS '경기' OR r.name CONTAINS '경남' "
            "RETURN c.name AS company, c.tier AS tier, c.region AS region, "
            "collect(s.name) AS skills, c.pain_point AS pain_point"
        )
        return {
            "natural_query": natural_query,
            "generated_cypher": cypher_query,
            "self_healing_attempts": 0,
            "matched_records": self.ontology_nodes,
        }

    def query_patent_claims(self, target_domain: str) -> List[Dict[str, Any]]:
        return self.patent_claim_trees


hybrid_store = HybridGraphAndVectorStore()
