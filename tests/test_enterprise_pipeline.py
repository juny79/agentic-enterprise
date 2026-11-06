import asyncio
from pathlib import Path

from src.core.supervisor import supervisor
from src.core.router import router_gateway
from src.web.app import api_status, _scan_obsidian_vault


def test_security_entity_masking():
    raw_text = "고객사 (주)화성세미콘장비 사업자 123-45-67890 도면번호 DWG-CDU-9981 검토"
    masked = router_gateway.mask_sensitive_entities(raw_text)
    assert "(주)화성세미콘장비" not in masked
    assert "123-45-67890" not in masked
    assert "DWG-CDU-9981" not in masked
    assert "[COMPANY_MASKED]" in masked


def test_rtx3070_vram_multiplexer():
    vlm_state = router_gateway.vram_manager.ensure_model_loaded("vlm")
    assert vlm_state["vram_used_gb"] <= 8.0
    slm_state = router_gateway.vram_manager.ensure_model_loaded("slm")
    assert slm_state["vram_used_gb"] <= 8.0


def test_full_supervisor_and_obsidian_hitl_flow():
    state = supervisor.execute_pre_hitl_pipeline(
        project_id="TEST-CDU-99",
        target_domain="2-Phase 액침냉각 CDU 회피 설계",
    )
    assert state["current_stage"] == "3_Human_Review"
    assert len(state["patent_claims"]) > 0
    assert state["cad_bom_data"]["bom_total_krw"] > 0
    assert len(state["supply_chain_matches"]) > 0
    assert len(state["sales_proposals"]) > 0

    note_path = Path(state["obsidian_note_path"])
    assert note_path.exists()

    # Simulate CEO approval (human_approved: true)
    res = supervisor.finalize_approved_project(note_path)
    assert res["status"] == "approved_and_synced"
    assert Path(res["approved_note_path"]).exists()


def test_web_control_tower_endpoints():
    vault_state = _scan_obsidian_vault()
    assert "3_Human_Review" in vault_state
    assert "4_Approved_DB" in vault_state
    resp = asyncio.run(api_status())
    assert resp.status_code == 200

