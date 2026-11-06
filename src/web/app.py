from pathlib import Path
from typing import Dict, Any, List
from urllib.parse import parse_qs
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from src.core.config import settings
from src.core.supervisor import supervisor
from src.core.router import router_gateway
from src.db.sqlite_store import sqlite_db
from src.db.graph_vector_store import hybrid_store

app = FastAPI(
    title="Agentic Enterprise Control Tower",
    description="Obsidian + LangGraph + Ollama (RTX 3070 8GB) + Upstage Solar Multi-Agent Platform",
    version="1.0.0",
)

templates_dir = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(templates_dir))


class PipelineRunRequest(BaseModel):
    project_id: str
    target_domain: str


async def _parse_form_or_json(request: Request) -> Dict[str, str]:
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        data = await request.json()
        return {k: str(v) for k, v in data.items()}
    raw_body = (await request.body()).decode("utf-8", errors="ignore")
    parsed = parse_qs(raw_body)
    return {k: v[0] for k, v in parsed.items() if v}


def _scan_obsidian_vault() -> Dict[str, List[Dict[str, Any]]]:
    folders = ["1_Inbox", "2_Agent_Working", "3_Human_Review", "4_Approved_DB"]
    vault_state: Dict[str, List[Dict[str, Any]]] = {f: [] for f in folders}
    for folder in folders:
        folder_path = settings.OBSIDIAN_VAULT_PATH / folder
        if not folder_path.exists():
            continue
        for md in folder_path.rglob("*.md"):
            text = md.read_text(encoding="utf-8")
            approved = "human_approved: true" in text.lower()
            vault_state[folder].append(
                {
                    "name": md.name,
                    "rel_path": str(md.relative_to(settings.OBSIDIAN_VAULT_PATH)),
                    "human_approved": approved,
                    "preview": text[:450] + ("..." if len(text) > 450 else ""),
                }
            )
    return vault_state


@app.get("/", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    db_summary = sqlite_db.get_dashboard_summary()
    vault_state = _scan_obsidian_vault()
    parts = sqlite_db.search_optimal_parts()
    vram_info = router_gateway.vram_manager.ensure_model_loaded("slm")

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "db_summary": db_summary,
            "vault_state": vault_state,
            "parts": parts,
            "ontology_nodes": hybrid_store.ontology_nodes,
            "patent_claims": hybrid_store.patent_claim_trees,
            "vram_info": vram_info,
            "daily_budget_usd": settings.DAILY_TOKEN_BUDGET_USD,
        },
    )


@app.post("/api/run-pipeline")
async def api_run_pipeline(request: Request):
    data = await _parse_form_or_json(request)
    project_id = data.get("project_id", "PRJ-2026-CDU02")
    target_domain = data.get("target_domain", "2-Phase 액침냉각 CDU 및 극저온 칠러 매니폴드")
    supervisor.execute_pre_hitl_pipeline(project_id=project_id, target_domain=target_domain)
    return RedirectResponse(url="/", status_code=303)


@app.post("/api/approve-note")
async def api_approve_note(request: Request):
    data = await _parse_form_or_json(request)
    filename = data.get("filename", "")
    if filename:
        note_path = settings.OBSIDIAN_VAULT_PATH / "3_Human_Review" / filename
        if note_path.exists():
            supervisor.finalize_approved_project(note_path)
    return RedirectResponse(url="/", status_code=303)


@app.post("/api/vram-swap")
async def api_vram_swap(request: Request):
    data = await _parse_form_or_json(request)
    mode = data.get("mode", "vlm")
    router_gateway.vram_manager.ensure_model_loaded(mode)
    return RedirectResponse(url="/", status_code=303)


@app.get("/api/status", response_class=JSONResponse)
async def api_status():
    return {
        "status": "online",
        "gpu": "NVIDIA RTX 3070 (8GB VRAM)",
        "local_engine": settings.OLLAMA_SLM_MODEL,
        "cloud_engine": f"Upstage {settings.UPSTAGE_MODEL}",
        "db_summary": sqlite_db.get_dashboard_summary(),
        "vault": _scan_obsidian_vault(),
    }
