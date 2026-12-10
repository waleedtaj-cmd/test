import tempfile
import unittest
from pathlib import Path

from local_companion.profile_store import ProfileStore
from local_companion.settings_store import DEFAULT_SETTINGS


class ProfileStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = ProfileStore(Path(self.temp.name) / "profiles.json")

    def tearDown(self):
        self.temp.cleanup()

    def test_save_and_load_profile(self):
        expected = {**DEFAULT_SETTINGS, "theme": "dark", "compact_mode": True}
        self.store.save("Work setup", expected)
        self.assertEqual(self.store.load(), {"Work setup": expected})

    def test_delete_profile(self):
        self.store.save("Gaming", DEFAULT_SETTINGS)
        self.assertEqual(self.store.delete("Gaming"), {})

    def test_rejects_invalid_names(self):
        with self.assertRaises(ValueError):
            self.store.save("../outside", DEFAULT_SETTINGS)

    def test_rejects_invalid_settings(self):
        with self.assertRaises(ValueError):
            self.store.save("Broken", {**DEFAULT_SETTINGS, "theme": "unknown"})


if __name__ == "__main__":
    unittest.main()
