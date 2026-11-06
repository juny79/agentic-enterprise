"""Obsidian Vault File System Watcher (Folder as State & HITL Trigger)."""
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from src.core.config import settings
from src.core.supervisor import supervisor


class ObsidianHITLHandler(FileSystemEventHandler):
    """
    옵시디언의 `3_Human_Review` 폴더 내 마크다운 노트를 실시간 감시하여,
    인간 아키텍트(CEO)가 `human_approved: true`로 변경하는 순간
    다음 LangGraph 파이프라인(4_Approved_DB 적재 및 제안서 발송)을 자동 트리거합니다.
    또한 `1_Inbox`에 신규 요청 노트가 들어오면 자동으로 에이전트 파이프라인을 깨웁니다.
    """

    def on_modified(self, event):
        if event.is_directory or not event.src_path.endswith(".md"):
            return
        path = Path(event.src_path)
        if "3_Human_Review" in path.parts:
            self._check_and_trigger_approval(path)

    def on_created(self, event):
        if event.is_directory or not event.src_path.endswith(".md"):
            return
        path = Path(event.src_path)
        if "1_Inbox" in path.parts:
            self._process_inbox_note(path)

    def _check_and_trigger_approval(self, note_path: Path) -> None:
        try:
            text = note_path.read_text(encoding="utf-8")
            if "human_approved: true" in text.lower():
                supervisor.finalize_approved_project(note_path)
        except Exception:
            pass

    def _process_inbox_note(self, note_path: Path) -> None:
        try:
            text = note_path.read_text(encoding="utf-8")
            project_id = note_path.stem.split("_")[0]
            target_domain = "반도체 서브 장비 및 열관리 시스템"
            for line in text.splitlines():
                if line.startswith("project_id:"):
                    project_id = line.split(":", 1)[1].strip().strip('"').strip("'")
                elif line.startswith("target_tech:"):
                    target_domain = line.split(":", 1)[1].strip().strip('"').strip("'")
            supervisor.execute_pre_hitl_pipeline(project_id=project_id, target_domain=target_domain)
        except Exception:
            pass


def start_obsidian_watcher_background() -> Observer:
    vault_path = settings.OBSIDIAN_VAULT_PATH
    vault_path.mkdir(parents=True, exist_ok=True)
    handler = ObsidianHITLHandler()
    observer = Observer()
    observer.schedule(handler, str(vault_path), recursive=True)
    observer.daemon = True
    observer.start()
    return observer
