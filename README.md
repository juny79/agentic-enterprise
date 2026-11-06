# 🏛️ Agentic Enterprise Platform (Obsidian × LangGraph × RTX 3070 Ollama × Upstage Solar)

삼성전자와 같은 거대 기술 기업 생태계가 구조적으로 진입하기 힘든 **'반도체 서브 장비(칠러/스크러버)·차세대 열관리(2-Phase 액침냉각 CDU) 정밀 설계 자동화 및 기술 특허(IP) 공백 해킹'** 영역을 타겟팅하는 초경량 멀티 에이전트 엔터프라이즈 플랫폼입니다.

---

## 🏗️ 1. 전사 아키텍처 및 5대 에이전트 본부 구성

1. **전략 및 IP 인텔리전스 본부 (`src/squads/patent_squad.py`)**
   - 선행 특허 청구항을 `[전제부] - [연결부] - [특징부]` 트리로 해체하고, **구성요소 완비의 원칙(All Elements Rule)**에 의거해 침해 요소를 제거(예: 비례제어 솔레노이드 밸브 ➔ 무동력 벤츄리 차압 이젝터 대체)하는 공백 기술(White-Space)을 도출합니다.
   - 옵시디언 JSON Canvas(`obsidian_vault/Canvas/Patent_WhiteSpace_Map.canvas`)로 시각적 브리핑 다이어그램을 제공합니다.
2. **엔지니어링 및 설계 자동화 본부 (`src/squads/cad_squad.py`)**
   - `ezdxf` 기반 CAD 도면 텍스트/레이어 추출과 로컬 RTX 3070 VLM 비전 인식을 결합한 **하이브리드 파싱** 및 설계 규칙 검증(DRC)을 수행합니다.
   - 사내 표준 부품 DB(`SQLite`)와 연동하여 최적 단가/납기의 대체 부품을 매칭하고 `OpenPyXL`로 현업 즉시 투입 가능한 **표준 Excel BOM**을 생성합니다.
3. **데이터 및 지식 그래프 본부 (`src/squads/graphrag_squad.py`)**
   - 경기 남부 반도체 벨트(평택·화성·용인) 및 동남권(창원·부울경) 협력사 역량, 재무, 채용 시그널을 **Neo4j 온톨로지 스키마**로 구조화하고 `Text2Cypher`로 1초 만에 매칭합니다.
4. **자율 영업 및 마케팅 본부 (`src/squads/sales_squad.py`)**
   - 채용 공고 및 특허 지연을 포착하는 **Pain-Point Radar**를 통해 타겟 고객사 맞춤형 기술 백서(Whitepaper) 제안서를 자동 작성합니다.
5. **인프라 및 비용 최적화 본부 (`src/core/router.py`)**
   - **RTX 3070 (8GB VRAM) 로컬 멀티플렉서**: OOM 방지를 위해 평시에는 텍스트 SLM(`qwen2.5:7b-instruct-q4_K_M`, 4.8GB)을 상주시키고, 2본부 도면 작업 시에만 VLM(`llama3.2-vision:11b-q4`, 7.1GB)으로 동적 스왑합니다.
   - **시맨틱 보안 라우터**: 1급 기밀(고객사 실명 도면/BOM)은 무조건 로컬 Ollama(Level 1)에서 처리하고, 고난도 특허 청구항 논리 대조 및 Cypher 생성은 고객사 식별 정보를 마스킹(Masking)한 뒤 **Upstage Solar Pro API(Level 2)**로 라우팅합니다.

---

## 📂 2. 옵시디언 볼트 상태 머신 (`./obsidian_vault`)

옵시디언에서 `obsidian_vault` 폴더를 **Vault로 열기(Open folder as vault)** 하시면 즉시 중앙 관제소로 작동합니다.

- `0_Dashboard/CEO_Control_Tower.md`: Dataview 기반 전사 결재판 및 실시간 현황 대시보드
- `1_Inbox/`: 신규 과제 투입 폴더 (파일 생성 시 Watchdog이 감지해 에이전트 자동 가동)
- `2_Agent_Working/`: 에이전트 분석 진행 중 노트
- `3_Human_Review/`: **인간 아키텍트(CEO) 승인 게이트 (HITL)** — YAML Frontmatter의 `human_approved: false`를 `true`로 바꾸면 즉시 `4_Approved_DB`로 이관 및 DB 동기화
- `4_Approved_DB/`: 최종 승인된 특허 리포트, Excel BOM(`CAD_BOM/`), 기술 제안서(`Proposals/`) 영구 저장소
- `5_Prompts/`: 서버 재시작 없이 즉시 반영되는 1~4본부 에이전트 시스템 프롬프트
- `6_FinOps_Logs/FinOps_Token_Ledger.md`: 일별 토큰 비용 및 RTX 3070 VRAM 가동 가계부
- `Canvas/Patent_WhiteSpace_Map.canvas`: 선행 특허 청구항 해체 및 회피 설계 논리 다이어그램

---

## 🚀 3. 빠른 시작 (Quick Start)

### 1) 필수 패키지 설치 및 테스트 실행
```powershell
pip install -r requirements.txt
pytest tests/ -v
```

### 2) 웹 관제 대시보드 + 옵시디언 Watchdog 서버 실행
```powershell
python main.py --mode server --port 8080
```
- 브라우저에서 `http://127.0.0.1:8080` 접속 시 **웹 통합 관제 대시보드**를 통해 파이프라인 실행, 표준 부품 DB 조회, GraphRAG 협력사 매칭, 원클릭 HITL 결재를 수행할 수 있습니다.

### 3) Docker 기반 외부 인프라 (Neo4j / Redis / LiteLLM Proxy) 구동 (선택)
```powershell
docker-compose up -d
```

### 4) GitHub 리포지토리 원격 연동
```powershell
git branch -M main
git remote add origin https://github.com/<YOUR_GITHUB_ID>/agentic-enterprise.git
git push -u origin main
```
