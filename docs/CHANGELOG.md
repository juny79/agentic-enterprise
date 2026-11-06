# 📚 문서 및 플랫폼 버전 기록 관리 (Documentation & Release Registry)

본 디렉토리(`docs/`)는 **에이전틱 엔터프라이즈(Agentic Enterprise)** 플랫폼의 아키텍처 설계, 구축 과정, 테스트 결과 및 마일스톤 보고서를 **시맨틱 버저닝(Semantic Versioning, `vMAJOR.MINOR.PATCH`)** 기준으로 관리합니다.

---

## 🗂️ 버전별 보고서 인덱스 (Version History Index)

| 버전 (Git Tag) | 발행 일자 | 문서 파일명 | 핵심 변경 및 기록 내용 | 작성/승인 |
| :--- | :--- | :--- | :--- | :--- |
| **`v1.0.0`** | 2026-11-06 | [`v1.0.0_2026-11-06_Architecture_and_Build_Report.md`](./v1.0.0_2026-11-06_Architecture_and_Build_Report.md) | **초기 플랫폼(MVP Core) 전사 구축 완료 보고서**<br>- 5대 에이전트 본부(`Patent`, `CAD`, `GraphRAG`, `Sales`, `FinOps`) 구현<br>- 옵시디언 볼트(`Folder as State`, `JSON Canvas`, `Watchdog`) 양방향 연동<br>- RTX 3070 (8GB VRAM) Ollama 멀티플렉서 & Upstage Solar 하이브리드 라우터 구축<br>- FastAPI 웹 관제 대시보드, SQLite/Chroma/Neo4j 하이브리드 DB, FastMCP 서버 구축 | Chief Architect & Antigravity |

---

## 📏 문서 버전화 규칙 (Versioning Governance)

1. **버전 네이밍 컨벤션**:
   - 모든 주요 작업 보고서는 `docs/v{MAJOR}.{MINOR}.{PATCH}_{YYYY-MM-DD}_{보고서_제목}.md` 형식으로 생성하며, 파일 상단 YAML Frontmatter에 `doc_id`, `version`, `created_at`, `git_tag`를 명시합니다.
2. **버전 승격 기준**:
   - **MAJOR (`v2.0.0` 등)**: 전사 아키텍처 개편, 신규 비즈니스 모델(BM) 본부 추가, 상용 온프레미스 어플라이언스 패키징 전환 시
   - **MINOR (`v1.1.0` 등)**: 실데이터(KIPRIS/DART/실제 도면) 파이프라인 확장, 로컬 VLM LoRA 파인튜닝 모듈 추가, 신규 MCP 툴 추가 시
   - **PATCH (`v1.0.1` 등)**: 프롬프트 튜닝, 버그 수정, UI/문서 보완 시
3. **Git 태그 동기화**:
   - `docs/` 내에 신규 버전 보고서가 생성될 때마다 Git 커밋과 함께 동일한 버전의 Git Tag(`git tag -a v1.0.0 -m "..."`)를 부여하여 코드와 문서의 시점을 1:1로 일치시킵니다.
