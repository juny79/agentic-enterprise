---
doc_type: control_tower_dashboard
system_version: "1.0.0"
gpu_profile: "NVIDIA RTX 3070 (8GB VRAM)"
local_engine: "Ollama (SLM/VLM Multiplexed)"
cloud_engine: "Upstage Solar Pro (Level-2 Masked)"
---

# 🏛️ 에이전틱 엔터프라이즈 중앙 관제소 (CEO Control Tower)

> **비대칭 경쟁 전략 (Why We Win):** 삼성전자·1차 협력사 생태계가 의존할 수밖에 없는 **반도체 서브 장비·차세대 열관리(액침냉각 CDU/칠러) 특허 공백 해킹 및 도면/BOM 자동화 플랫폼**

---

## 🚨 1. 인간 아키텍트 최종 승인 대기열 (HITL Gate: `3_Human_Review`)
> 아래 노트의 Frontmatter에서 `human_approved: true`로 변경하고 저장하면 **Watchdog 데몬**이 즉시 감지하여 다음 본부 파이프라인(도면 설계 / 제안서 발송 / DB 적재)을 자동 실행합니다.

```dataview
TABLE WITHOUT ID
  file.link AS "문서 (클릭하여 검토)",
  project_id AS "프로젝트 ID",
  doc_type AS "문서 유형",
  target_tech AS "타겟 기술",
  assigned_agent AS "담당 본부/에이전트",
  risk_score AS "침해/오류 리스크",
  human_approved AS "승인 상태"
FROM "3_Human_Review"
WHERE human_approved = false
SORT file.mtime DESC
```

---

## ⚙️ 2. 에이전트 실시간 작업 현황 (`2_Agent_Working`)

```dataview
TABLE WITHOUT ID
  file.link AS "작업 노트",
  project_id AS "프로젝트",
  assigned_agent AS "실행 에이전트",
  routing_tier AS "추론 등급 (Level 1/2)",
  status AS "상태"
FROM "2_Agent_Working"
SORT file.mtime DESC
```

---

## 🗄️ 3. 승인 완료 및 지식 그래프 적재 완료 (`4_Approved_DB`)

```dataview
TABLE WITHOUT ID
  file.link AS "산출물 노트",
  doc_type AS "분류",
  target_tech AS "타겟 도메인",
  synced_to_db AS "DB 동기화 (Neo4j/Chroma/SQLite)"
FROM "4_Approved_DB"
SORT file.mtime DESC
```

---

## 🧭 4. 5대 핵심 에이전트 본부 바로가기

1. **전략 및 IP 인텔리전스 본부 (R&D & Patent Squad)**: [[Patent_Squad_Prompt|프롬프트 설정]] | [[Patent_WhiteSpace_Map.canvas|특허 공백 캔버스 맵]]
2. **엔지니어링 및 설계 자동화 본부 (Product & CAD Squad)**: [[CAD_Squad_Prompt|프롬프트 설정]]
3. **데이터 및 지식 그래프 본부 (GraphRAG & Data Squad)**: [[GraphRAG_Squad_Prompt|프롬프트 설정]]
4. **자율 영업 및 마케팅 본부 (GTM & Sales Squad)**: [[Sales_Squad_Prompt|프롬프트 설정]]
5. **인프라 및 비용 최적화 본부 (FinOps & Security Squad)**: [[FinOps_Token_Ledger|실시간 토큰 가계부 & RTX 3070 VRAM 스케줄러 로그]]
