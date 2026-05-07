import json
import os
from typing import List
from datetime import datetime
from backend.config import HISTORY_DIR


class HistoryService:
    def __init__(self):
        os.makedirs(HISTORY_DIR, exist_ok=True)

    def save(self, session_id: str, data: dict):
        data["saved_at"] = datetime.now().isoformat()
        filepath = os.path.join(HISTORY_DIR, f"{session_id}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, session_id: str) -> dict:
        filepath = os.path.join(HISTORY_DIR, f"{session_id}.json")
        if not os.path.exists(filepath):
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
                except Exception:
                    continue
        return records

    def delete(self, session_id: str):
        filepath = os.path.join(HISTORY_DIR, f"{session_id}.json")
        if os.path.exists(filepath):
            os.remove(filepath)


history_service = HistoryService()
