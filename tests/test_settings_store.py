import json
import tempfile
import unittest
from pathlib import Path

from local_companion.settings_store import DEFAULT_SETTINGS, SettingsStore


class SettingsStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = SettingsStore(Path(self.temp.name) / "settings.json")

    def tearDown(self):
        self.temp.cleanup()

    def test_missing_file_returns_defaults(self):
        self.assertEqual(self.store.load(), DEFAULT_SETTINGS)

    def test_save_and_load_round_trip(self):
        expected = {"theme": "dark", "language": "ar", "compact_mode": True, "notifications": False}
        self.assertEqual(self.store.save(expected), expected)
        self.assertEqual(self.store.load(), expected)

    def test_invalid_theme_is_rejected(self):
        with self.assertRaises(ValueError):
            self.store.save({**DEFAULT_SETTINGS, "theme": "neon"})

    def test_unhashable_theme_is_rejected(self):
        with self.assertRaises(ValueError):
            self.store.validate({**DEFAULT_SETTINGS, "theme": []})

    def test_invalid_boolean_is_rejected(self):
        with self.assertRaises(ValueError):
            self.store.validate({**DEFAULT_SETTINGS, "compact_mode": "yes"})

    def test_corrupt_file_falls_back_to_defaults(self):
        self.store.path.parent.mkdir(parents=True, exist_ok=True)
        self.store.path.write_text("{not-json", encoding="utf-8")
        self.assertEqual(self.store.load(), DEFAULT_SETTINGS)

    def test_reset_persists_defaults(self):
        self.store.save({"theme": "dark", "language": "ar", "compact_mode": True, "notifications": False})
        self.assertEqual(self.store.reset(), DEFAULT_SETTINGS)
        self.assertEqual(json.loads(self.store.path.read_text(encoding="utf-8")), DEFAULT_SETTINGS)


if __name__ == "__main__":
    unittest.main()
