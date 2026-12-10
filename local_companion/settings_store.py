from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_SETTINGS: dict[str, Any] = {
    "theme": "system",
    "language": "en",
    "compact_mode": False,
    "notifications": True,
}


class SettingsStore:
    """Read and write a small validated JSON settings document locally."""

    def __init__(self, path: Path | None = None) -> None:
        base = Path(os.environ.get("APPDATA", Path.home() / ".config"))
        self.path = path or base / "RRLocalCompanion" / "settings.json"

    @staticmethod
    def validate(data: Any) -> dict[str, Any]:
        if not isinstance(data, dict):
            raise ValueError("Settings must be a JSON object")
        theme = data.get("theme", DEFAULT_SETTINGS["theme"])
        language = data.get("language", DEFAULT_SETTINGS["language"])
        compact = data.get("compact_mode", DEFAULT_SETTINGS["compact_mode"])
        notifications = data.get("notifications", DEFAULT_SETTINGS["notifications"])
        if not isinstance(theme, str) or theme not in {"system", "light", "dark"}:
            raise ValueError("theme must be system, light, or dark")
        if not isinstance(language, str) or language not in {"en", "ar"}:
            raise ValueError("language must be en or ar")
        if not isinstance(compact, bool) or not isinstance(notifications, bool):
            raise ValueError("compact_mode and notifications must be booleans")
        return {"theme": theme, "language": language, "compact_mode": compact, "notifications": notifications}

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return dict(DEFAULT_SETTINGS)
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                return self.validate(json.load(handle))
        except (OSError, json.JSONDecodeError, ValueError):
            return dict(DEFAULT_SETTINGS)

    def save(self, data: Any) -> dict[str, Any]:
        clean = self.validate(data)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(clean, handle, indent=2, ensure_ascii=False)
        temporary.replace(self.path)
        return clean

    def reset(self) -> dict[str, Any]:
        return self.save(DEFAULT_SETTINGS)
