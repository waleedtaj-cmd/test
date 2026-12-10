from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .settings_store import DEFAULT_SETTINGS, SettingsStore


class ProfileStore:
    """Persist named preference profiles locally, separate from active settings."""

    def __init__(self, path: Path) -> None:
        self.path = path

    @staticmethod
    def validate_name(name: Any) -> str:
        if not isinstance(name, str):
            raise ValueError("Profile name must be text")
        clean = name.strip()
        if not clean or len(clean) > 32 or not re.fullmatch(r"[\\w .-]+", clean, re.UNICODE):
            raise ValueError("Use 1–32 letters, numbers, spaces, dots, dashes, or underscores")
        return clean

    def load(self) -> dict[str, dict[str, Any]]:
        if not self.path.exists():
            return {}
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return {}
            profiles: dict[str, dict[str, Any]] = {}
            for name, settings in raw.items():
                try:
                    clean_name = self.validate_name(name)
                    profiles[clean_name] = SettingsStore.validate(settings)
                except ValueError:
                    continue
            return profiles
        except (OSError, json.JSONDecodeError):
            return {}

    def save(self, name: str, settings: Any) -> dict[str, dict[str, Any]]:
        clean_name = self.validate_name(name)
        clean_settings = SettingsStore.validate(settings)
        profiles = self.load()
        profiles[clean_name] = clean_settings
        self._write(profiles)
        return profiles

    def delete(self, name: str) -> dict[str, dict[str, Any]]:
        clean_name = self.validate_name(name)
        profiles = self.load()
        if clean_name not in profiles:
            raise KeyError(clean_name)
        del profiles[clean_name]
        self._write(profiles)
        return profiles

    def _write(self, profiles: dict[str, dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(profiles, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(self.path)
