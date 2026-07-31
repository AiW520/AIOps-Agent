import json
import os
from typing import List
from datetime import datetime
from pathlib import Path
from uuid import UUID

from backend.config import HISTORY_DIR, MAX_HISTORY_RECORDS


class HistoryService:
    def __init__(self):
        os.makedirs(HISTORY_DIR, exist_ok=True)
        self._history_dir = Path(HISTORY_DIR).resolve()

    def _path_for(self, session_id: str) -> Path:
        """UUID-only identifiers prevent traversal outside the history directory."""
        normalized_id = str(UUID(str(session_id)))
        path = (self._history_dir / f"{normalized_id}.json").resolve()
        if path.parent != self._history_dir:
            raise ValueError("invalid session id")
        return path

    def save(self, session_id: str, data: dict):
        data["saved_at"] = datetime.now().isoformat()
        filepath = self._path_for(session_id)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, session_id: str) -> dict:
        filepath = self._path_for(session_id)
        if not filepath.exists():
            return {}
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_all(self) -> List[dict]:
        records = []
        if not os.path.exists(HISTORY_DIR):
            return records
        for filename in sorted(os.listdir(HISTORY_DIR), reverse=True):
            if filename.endswith(".json"):
                filepath = os.path.join(HISTORY_DIR, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        records.append({
                            "session_id": data.get("session_id", filename.replace(".json", "")),
                            "timestamp": data.get("saved_at", ""),
                            "log_preview": data.get("log_content", "")[:100],
                            "error_count": len(data.get("errors", [])),
                            "solution_count": len(data.get("solutions", [])),
                        })
                        if len(records) >= MAX_HISTORY_RECORDS:
                            break
                except Exception:
                    continue
        return records

    def delete(self, session_id: str):
        filepath = self._path_for(session_id)
        if filepath.exists():
            os.remove(filepath)


history_service = HistoryService()
