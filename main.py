"""
Agentic Enterprise 통합 엔트리포인트 (CLI + Obsidian Watcher + Web Control Tower)
"""
import argparse
import uvicorn

from src.core.config import settings
from src.core.supervisor import supervisor
from src.watcher.obsidian_watcher import start_obsidian_watcher_background


def main():
    parser = argparse.ArgumentParser(description="Agentic Enterprise Control Tower")
    parser.add_argument(
        "--mode",
        choices=["server", "run-once"],
        default="server",
        help="server: 웹 관제 대시보드 + 옵시디언 Watchdog 데몬 실행 | run-once: 단일 프로젝트 파이프라인 즉시 실행",
    )
    parser.add_argument("--project-id", default="PRJ-2026-CDU01", help="실행할 프로젝트 ID")
    parser.add_argument(
        "--target-domain",
        default="2-Phase 액침냉각 CDU 및 극저온 반도체 칠러",
        help="타겟 기술 도메인",
    )
    parser.add_argument("--port", type=int, default=settings.WEB_PORT, help="웹 대시보드 포트")
    args = parser.parse_args()

    if args.mode == "run-once":
        state = supervisor.execute_pre_hitl_pipeline(
            project_id=args.project_id,
            target_domain=args.target_domain,
        )
        print(f"[SUCCESS] Pipeline completed for {state['project_id']}")
        print(f" -> Stage: {state['current_stage']}")
        print(f" -> Obsidian HITL Note: {state.get('obsidian_note_path')}")
        print(f" -> Excel BOM: {state.get('cad_bom_data', {}).get('excel_bom_path')}")
        return

    # 서버 모드 구동 전 초기 데모 파이프라인 1회 자동 시드 실행
    supervisor.execute_pre_hitl_pipeline(
        project_id=args.project_id,
        target_domain=args.target_domain,
    )
    observer = start_obsidian_watcher_background()
    try:
        uvicorn.run("src.web.app:app", host=settings.WEB_HOST, port=args.port, reload=False)
    finally:
        observer.stop()
        observer.join()


if __name__ == "__main__":
    main()
