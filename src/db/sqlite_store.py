import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.core.config import settings


class EnterpriseSQLiteDB:
    """
    사내 표준 부품 카탈로그 DB (2본부 BOM 매칭용) 및 전사 FinOps/XAI 감사 로그 저장소
    """

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or settings.SQLITE_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema_and_seed()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema_and_seed(self) -> None:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS standard_parts (
                    part_id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    manufacturer TEXT NOT NULL,
                    model_code TEXT NOT NULL,
                    spec_summary TEXT NOT NULL,
                    max_pressure_mpa REAL,
                    flow_rate_lpm REAL,
                    unit_price_krw INTEGER NOT NULL,
                    lead_time_days INTEGER NOT NULL,
                    catalog_ref TEXT NOT NULL,
                    replaces_expensive_part TEXT
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS finops_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    project_id TEXT,
                    squad_name TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    security_tier TEXT NOT NULL,
                    model_used TEXT NOT NULL,
                    vram_used_gb REAL,
                    tokens INTEGER NOT NULL,
                    cost_usd REAL NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS project_runs (
                    project_id TEXT PRIMARY KEY,
                    target_domain TEXT NOT NULL,
                    current_stage TEXT NOT NULL,
                    risk_score REAL,
                    bom_total_krw INTEGER,
                    matched_vendor TEXT,
                    human_approved INTEGER DEFAULT 0,
                    obsidian_note_path TEXT,
                    updated_at TEXT NOT NULL
                )
                """
            )

            # Seed realistic industrial components if empty
            cur.execute("SELECT COUNT(*) as cnt FROM standard_parts")
            if cur.fetchone()["cnt"] == 0:
                seed_parts = [
                    (
                        "PRT-SMC-001",
                        "Fitting",
                        "SMC",
                        "KQ2H08-02AS",
                        "직선형 원터치 피팅, 외경 8mm, R1/4 나사산, 불소수지 실링",
                        1.0,
                        45.0,
                        1850,
                        2,
                        "SMC 유체/공압 피팅 표준 카탈로그 p.142",
                        "해외 특주 다이어프램 피팅 (단가 18,000원)",
                    ),
                    (
                        "PRT-VEN-002",
                        "Ejector",
                        "K-Flow Precision",
                        "SUS316L-VE-200",
                        "무동력 벤츄리 차압 회수 이젝터 (2-Phase 냉매 기액 평형용)",
                        2.5,
                        60.0,
                        42000,
                        4,
                        "K-Flow 반도체 열유체 모듈 카탈로그 p.29",
                        "수입 비례제어 솔레노이드 밸브 (단가 187,000원, 특허 침해 요소)",
                    ),
                    (
                        "PRT-SAM-003",
                        "Linear Motion",
                        "삼익THK",
                        "LMF20UU-S",
                        "플랜지형 표준 리니어 부싱, 내경 20mm, 클린룸 구리스 사양",
                        0.0,
                        0.0,
                        14200,
                        3,
                        "삼익THK 정밀 리니어 부싱 규격표 p.58",
                        "고가의 외산 특수 가이드 (단가 48,000원)",
                    ),
                    (
                        "PRT-SAF-004",
                        "Safety Valve",
                        "ProValTech",
                        "RV-SUS-045",
                        "비상배기 및 과압 방지 비례 릴리프 밸브 (설정압 0.45MPa)",
                        0.45,
                        80.0,
                        35000,
                        3,
                        "산업안전 고압가스 밸브 규격집 p.88",
                        "수입 릴리프 밸브 (단가 95,000원)",
                    ),
                    (
                        "PRT-HEX-005",
                        "Heat Exchanger",
                        "평택써멀텍",
                        "BHE-316L-多孔",
                        "다공성 소결 마이크로채널 브레이징 열교환 코어 (15kW급)",
                        3.0,
                        75.0,
                        290000,
                        5,
                        "평택써멀텍 CDU 코어 데이터시트 v3.2 p.11",
                        "삼성 선행특허 듀얼배플 매니폴드 (단가 460,000원)",
                    ),
                ]
                cur.executemany(
                    """
                    INSERT INTO standard_parts VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    seed_parts,
                )
            conn.commit()

    def search_optimal_parts(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        with self._get_conn() as conn:
            cur = conn.cursor()
            if category:
                cur.execute(
                    "SELECT * FROM standard_parts WHERE category LIKE ? ORDER BY unit_price_krw ASC",
                    (f"%{category}%",),
                )
            else:
                cur.execute("SELECT * FROM standard_parts ORDER BY unit_price_krw ASC")
            return [dict(row) for row in cur.fetchall()]

    def log_finops_event(
        self,
        project_id: str,
        squad_name: str,
        task_type: str,
        security_tier: str,
        model_used: str,
        vram_used_gb: float,
        tokens: int,
        cost_usd: float,
    ) -> None:
        with self._get_conn() as conn:
            conn.execute(
                """
                INSERT INTO finops_logs (timestamp, project_id, squad_name, task_type, security_tier, model_used, vram_used_gb, tokens, cost_usd)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    project_id,
                    squad_name,
                    task_type,
                    security_tier,
                    model_used,
                    vram_used_gb,
                    tokens,
                    cost_usd,
                ),
            )
            conn.commit()

    def upsert_project_run(
        self,
        project_id: str,
        target_domain: str,
        current_stage: str,
        risk_score: float,
        bom_total_krw: int,
        matched_vendor: str,
        human_approved: bool,
        obsidian_note_path: str,
    ) -> None:
        with self._get_conn() as conn:
            conn.execute(
                """
                INSERT INTO project_runs (project_id, target_domain, current_stage, risk_score, bom_total_krw, matched_vendor, human_approved, obsidian_note_path, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(project_id) DO UPDATE SET
                    target_domain=excluded.target_domain,
                    current_stage=excluded.current_stage,
                    risk_score=excluded.risk_score,
                    bom_total_krw=excluded.bom_total_krw,
                    matched_vendor=excluded.matched_vendor,
                    human_approved=excluded.human_approved,
                    obsidian_note_path=excluded.obsidian_note_path,
                    updated_at=excluded.updated_at
                """,
                (
                    project_id,
                    target_domain,
                    current_stage,
                    risk_score,
                    bom_total_krw,
                    matched_vendor,
                    1 if human_approved else 0,
                    obsidian_note_path,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
            conn.commit()

    def get_dashboard_summary(self) -> Dict[str, Any]:
        with self._get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM project_runs ORDER BY updated_at DESC")
            projects = [dict(r) for r in cur.fetchall()]
            cur.execute("SELECT * FROM finops_logs ORDER BY id DESC LIMIT 20")
            logs = [dict(r) for r in cur.fetchall()]
            cur.execute("SELECT COALESCE(SUM(tokens), 0) as total_tokens, COALESCE(SUM(cost_usd), 0.0) as total_cost FROM finops_logs")
            totals = dict(cur.fetchone())
            return {
                "projects": projects,
                "finops_logs": logs,
                "total_tokens": totals["total_tokens"],
                "total_cost_usd": round(totals["total_cost"], 4),
                "parts_count": len(self.search_optimal_parts()),
            }


sqlite_db = EnterpriseSQLiteDB()
