"""Negative controls for the outside-data snapshots: `python3 Tools/Build/froglet_atlas/test_sources.py`."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_analytics as FA  # noqa: E402
import fetch_notion as FN  # noqa: E402


class Analytics(unittest.TestCase):
    def test_scrub_drops_player_rows(self):
        snap = FA.scrub({"pages": {"overview": {"tiles": {"players": 3}, "people": [{"player_id": "x"}]}}})
        self.assertEqual(snap, {"pages": {"overview": {"tiles": {"players": 3}}}})

    def test_refuses_a_player_id(self):
        self.assertTrue(FA.check_clean({"k": "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9"}))
        self.assertFalse(FA.check_clean({"k": "game_completed", "n": 12}))

    def test_write_refuses(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit):
            FA.write({"leak": "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9"}, Path(d) / "live.json")


class Notion(unittest.TestCase):
    def test_people_reduced_to_team(self):
        names = FN.team_names()
        db = FN.norm_db({"id": "a-b", "title": "T", "by_person": {"Garrett Milliron": 2, "unresolved:12": 3,
                                                                  "Someone Else": 1}}, names)
        self.assertEqual(db["by_person"], {"others": 4, "Garrett": 2})

    def test_email_scrubbed_and_private_summary_dropped(self):
        p = FN.norm_page({"id": "1-2", "title": "Bios", "path": "Team", "summary": "mail a@b.co"}, FN.Linker())
        self.assertNotIn("summary", p)
        p = FN.norm_page({"id": "1-3", "title": "Notes", "summary": "mail a@b.co"}, FN.Linker())
        self.assertEqual(p["summary"], "mail [email]")

    def test_links_by_name(self):
        found = FN.Linker().find("Squirrel class design / Arcade")
        self.assertIn("V:Squirrel", found)
        self.assertIn("L:arcade", found)
        self.assertEqual(FN.Linker().find("Quarterly budget"), [])


if __name__ == "__main__":
    unittest.main()
