"""Offline regression tests for IL-CYBER's public profile synchronization."""
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_profile as profile

README = """Original header
<!-- IL-CYBER:START:BADGES -->
Existing badge cards
<!-- IL-CYBER:END:BADGES -->
Original learning content
<!-- IL-CYBER:START:PROJECTS -->
Existing project cards
<!-- IL-CYBER:END:PROJECTS -->
Original footer
"""

def badge(id_, title, public=True, state="accepted"):
    return {"id": id_, "public": public, "state": state,
            "badge_template": {"name": title},
            "issuer": {"entities": [{"entity": {"name": "Example test issuer"}}]},
            "issued_at_date": "2026-01-01"}

def repo(name, id_, topics, private=False, owner="Israel-Limma"):
    return {"id": id_, "name": name, "topics": topics, "private": private,
            "owner": {"login": owner}, "description": "Example & <test>",
            "visibility": "private" if private else "public"}

class SyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.readme = self.root / "README.md"
        self.readme.write_text(README, encoding="utf-8")

    def test_badges_deduplicate_and_exclude_nonpublic(self):
        known = next(iter(profile.KNOWN))
        data = [
            badge(known, "Example existing badge"),
            badge("00000000-0000-4000-8000-000000000001", "Example existing badge"),
            badge("00000000-0000-4000-8000-000000000002", "New example & <badge>"),
            badge("00000000-0000-4000-8000-000000000003", "Private example", False),
            badge("00000000-0000-4000-8000-000000000004", "Pending example", state="pending"),
        ]
        profile.sync(self.root, "badges", data, "Israel-Limma")
        result = self.readme.read_text(encoding="utf-8")
        self.assertEqual(result.count("https://www.credly.com/badges/"), 2)
        self.assertIn(profile.KNOWN[known], result)
        self.assertNotIn("Private example", result)
        self.assertNotIn("Pending example", result)
        self.assertIn("Original learning content", result)
        self.assertIn("Existing project cards", result)
        generated = list((self.root / "assets/synced-badges").glob("*.svg"))
        self.assertEqual(len(generated), 1)
        self.assertEqual(ET.parse(generated[0]).getroot().tag, "{http://www.w3.org/2000/svg}svg")

    def test_projects_are_opt_in_and_public(self):
        data = [
            repo("Israel-Limma", 1, []),
            repo("untagged", 2, []),
            repo("selected", 3, [profile.TOPIC]),
            repo("private-example", 4, [profile.TOPIC], private=True),
            repo("other-owner", 5, [profile.TOPIC], owner="OtherUser"),
        ]
        profile.sync(self.root, "projects", data, "Israel-Limma")
        result = self.readme.read_text(encoding="utf-8")
        self.assertIn("https://github.com/Israel-Limma/selected", result)
        for name in ("untagged", "private-example", "other-owner"):
            self.assertNotIn(name, result)
        card = self.root / "assets/synced-projects/3.svg"
        ET.parse(card)
        self.assertIn("Existing badge cards", result)
        self.assertIn("Original footer", result)
        profile.sync(self.root, "projects", data[:2], "Israel-Limma")
        self.assertFalse(card.exists())
        self.assertNotIn("selected", self.readme.read_text(encoding="utf-8"))

    def test_bad_feed_preserves_existing_readme(self):
        for data in ([], [{"id": "invalid"}]):
            with self.assertRaises(ValueError):
                profile.sync(self.root, "badges", data, "Israel-Limma")
            self.assertEqual(self.readme.read_text(encoding="utf-8"), README)

    def test_missing_markers_preserve_readme(self):
        self.readme.write_text("no markers", encoding="utf-8")
        with self.assertRaises(ValueError):
            profile.sync(self.root, "projects", [], "Israel-Limma")
        self.assertEqual(self.readme.read_text(encoding="utf-8"), "no markers")

if __name__ == "__main__":
    unittest.main()
