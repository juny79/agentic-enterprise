---
doc_type: finops_ledger
gpu_device: "NVIDIA GeForce RTX 3070 (8GB VRAM)"
local_runtime: "Ollama"
cloud_provider: "Upstage Solar API"
daily_budget_usd: 15.0
---

# 💰 5본부: FinOps 토큰 가계부 & RTX 3070 VRAM 스케줄러 로그

## 1. 하드웨어 및 추론 라우팅 정책
- **Level 1 (보안 1급 / 로컬 무료 추론)**: 고객사 실명 도면 파싱, BOM 정규화, 기밀 마스킹 전처리 ➔ `Ollama (qwen2.5:7b-instruct-q4_K_M / llama3.2-vision:11b-q4)` (RTX 3070 8GB VRAM 내 동적 스왑)
- **Level 2 (고난도 추론 / 비식별화 완료)**: 특허 청구항 논리 대조(All Elements Rule), Text2Cypher 생성, 기술 백서 작성 ➔ `Upstage Solar Pro API`

## 2. 실시간 추론 및 VRAM 스왑 실행 이력

| 타임스탬프 | 본부 (Squad) | 작업 유형 | 보안 등급 | 라우팅 모델 | VRAM 점유 (GB) | 토큰 사용량 | 추정 비용 (USD) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-11-06 15:00 | 5본부 (FinOps) | 시스템 초기화 및 SLM 워밍업 | Level 1 | `ollama/qwen2.5:7b-q4` | 4.8 / 8.0 GB | 512 | $0.0000 |
| 2026-11-06 15:10 | 1본부 (Patent) | 청구항 해체 및 공백 기술 도출 | Level 2 (Masked) | `upstage/solar-pro` | 4.8 / 8.0 GB | 3,420 | $0.0376 |
| 2026-11-06 15:15 | 2본부 (CAD) | VRAM 스왑(SLM 언로드 ➔ VLM 로드) & 도면 파싱 | Level 1 | `ollama/llama3.2-vision:q4` | 7.1 / 8.0 GB | 1,890 | $0.0000 |
| 2026-11-06 15:20 | 3본부 (GraphRAG) | 평택 2차 벤더 Text2Cypher 매칭 | Level 2 (Masked) | `upstage/solar-pro` | 4.8 / 8.0 GB | 1,150 | $0.0126 |
| 2026-11-06 15:41 | 전사 슈퍼바이저 (PRJ-2026-CDU01) | 1~4본부 통합 파이프라인 실행 | Hybrid (L1+L2) | `Ollama + Upstage Solar` | 4.8 / 8.0 GB | 1,249 | $0.0124 |
| 2026-11-06 15:42 | 전사 슈퍼바이저 (TEST-CDU-99) | 1~4본부 통합 파이프라인 실행 | Hybrid (L1+L2) | `Ollama + Upstage Solar` | 4.8 / 8.0 GB | 1,246 | $0.0123 |
| 2026-11-06 18:33 | 전사 슈퍼바이저 (TEST-CDU-99) | 1~4본부 통합 파이프라인 실행 | Hybrid (L1+L2) | `Ollama + Upstage Solar` | 4.8 / 8.0 GB | 1,246 | $0.0123 |
| 2026-11-06 20:59 | 전사 슈퍼바이저 (PRJ-2026-CDU01) | 1~4본부 통합 파이프라인 실행 | Hybrid (L1+L2) | `Ollama + Upstage Solar` | 4.8 / 8.0 GB | 2,310 | $0.0241 |
