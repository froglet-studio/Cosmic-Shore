"""Tests for the coop pair ladder (analytics_pairs.py). Run: python3 analytics_server.py --self-test."""
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import analytics_pairs as P  # noqa: E402
import analytics_server as A  # noqa: E402
import analytics_store as S  # noqa: E402
import analytics_views as V  # noqa: E402
from test_analytics_server import T0, completed, ev, started  # noqa: E402

MIN = 60 * 1000
COOP = dict(humans=2, ai=3, humans_on_my_domain=2, humans_on_other_domains=0, ai_on_my_domain=0,
            ai_on_other_domains=3)


class PairLadder(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.store = S.Store(self.dir, A.schema_events(A.REPO_SCHEMA), ["client_exception"])
        self.t = T0
        self.n = 0

    def tearDown(self):
        self.store.db.close()
        shutil.rmtree(self.dir)

    def match(self, a, b, level, won=True, finished=True, mode="SkimRace", host_only_level=True, build=None,
              guest_events=True, **start_extra):
        """One coop match of a and b (a hosts). The guest sends no ai_difficulty when host_only_level, as today."""
        self.n += 1
        m, t = f"m{self.n}", self.t
        self.t += 10 * MIN
        extra = {**COOP, "game_mode": mode, "player_ids": [a, b], **start_extra}
        if build:
            extra["build_kind"] = build
        batch = [started(a, m, t, **extra)]
        if guest_events:
            batch.append(started(b, m, t + 5, **extra))
        players = [a, b] if guest_events else [a]
        for p in players:
            level_props = {"ai_difficulty": level} if level and (p == a or not host_only_level) else {}
            if finished:
                batch.append(completed(p, m, t + 2 * MIN, player_won=won, **level_props))
            else:
                batch.append(ev("match_abandoned", p, t + MIN, match_id=m, reason="quit_to_menu", **level_props))
        self.store.ingest(batch)
        return m

    def build(self):
        P.rebuild(self.store)
        self.store.rebuild_aggregates()
        return V.pair_ladder(self.store.agg_path, "all")

    def steps(self, page, mode="SkimRace"):
        ladder = next(g for g in page["ladders"] if g["game_mode"] == mode)
        return {(s["ai_level"], s["step"]): (s["pairs_reached"], s["pairs_standing"]) for s in ladder["steps"]}

    def test_a_pair_climbs_in_order_and_a_level_before_its_unlock_is_off_the_ladder(self):
        self.match("ana", "ben", "Medium", won=True)     # Medium before Easy is beaten: not on the ladder
        self.match("ana", "ben", "Easy", won=False)
        self.match("ana", "ben", "Easy", won=True)
        self.match("ana", "ben", "Medium", finished=False)
        page = self.build()
        got = self.steps(page)
        self.assertEqual(got[("Easy", "played")], (1, 0))
        self.assertEqual(got[("Easy", "won")], (1, 0))
        self.assertEqual(got[("Medium", "played")], (1, 1))           # the abandoned Medium after the Easy win
        self.assertNotIn(("Medium", "won"), got)                      # the early Medium win does not count
        self.assertNotIn(("Medium", "finished"), got)
        self.assertEqual(page["tiles"]["pairs"], 1)
        self.assertEqual(page["tiles"]["matches"], 4)
        self.assertEqual(page["tiles"]["highest"]["ai_level"], "Medium")
        raw = self.store.db.execute("SELECT played, won, ladder_played, ladder_won FROM pair_ladder WHERE "
                                    "build_kind='*' AND ai_level='Medium'").fetchone()
        self.assertEqual(raw, (2, 1, 1, 0))                           # the totals still hold the early match

    def test_the_first_day_of_each_step_and_the_pairs_on_each(self):
        self.match("ana", "ben", "Easy")
        self.match("cal", "dee", "Easy", won=False)
        self.match("ana", "ben", "Medium")
        page = self.build()
        got = self.steps(page)
        self.assertEqual(got[("Easy", "played")], (2, 0))
        self.assertEqual(got[("Easy", "finished")], (2, 1))          # cal and dee stand on Easy, finished
        self.assertEqual(got[("Easy", "won")], (1, 0))
        self.assertEqual(got[("Medium", "won")], (1, 1))
        firsts = {(f["ai_level"], f["step"]): f["first_day"] for f in page["firsts"]}
        self.assertEqual(firsts[("Easy", "won")], S.day_of(T0))
        self.assertEqual(page["firsts"][0]["step"], "played")         # ladder order

    def test_the_guest_takes_the_hosts_level_and_matches_with_none_are_apart(self):
        self.match("ana", "ben", "Easy")                              # only the host named Easy
        self.match("ana", "ben", None)                                # nobody named one
        self.match("ana", "ben", "Mixed")
        page = self.build()
        self.assertEqual(self.steps(page)[("Easy", "won")], (1, 1))
        self.assertEqual(page["tiles"]["unlevelled_matches"], 2)
        guest = sqlite3.connect(self.store.agg_path).execute(
            "SELECT ai_difficulty FROM plays WHERE match_id='m1' ORDER BY start_ms").fetchall()
        self.assertEqual(guest, [("Easy",), ("Easy",)])               # the plays table too

    def test_only_two_humans_on_one_team_against_ai_count(self):
        self.match("ana", "ben", "Easy", humans_on_other_domains=1, humans_on_my_domain=1)  # 1v1 with AI: no
        self.n += 1
        self.store.ingest([started("x", "solo", self.t, ai_difficulty="Easy"), completed("x", "solo", self.t + MIN)])
        self.match("ana", "ben", "Easy", humans=3, player_ids=None)    # three humans: no
        page = self.build()
        self.assertEqual(page["ladders"], [])
        self.assertEqual(page["tiles"]["pairs"], 0)

    def test_a_partner_whose_events_never_arrived_is_named_by_player_ids(self):
        self.match("ana", "ben", "Easy", guest_events=False)
        P.rebuild(self.store)
        row = self.store.db.execute("SELECT player_a, player_b, won FROM pair_ladder WHERE build_kind='*'").fetchone()
        self.assertEqual(row, ("ana", "ben", 1))

    def test_finished_together_needs_every_sender_to_finish(self):
        m = self.match("ana", "ben", "Easy", finished=False)
        self.store.ingest([completed("ana", m, self.t + 3 * MIN, player_won=True, ai_difficulty="Easy")])
        got = self.steps(self.build())
        self.assertEqual(got, {("Easy", "played"): (1, 1)})            # ben left: not finished, not won together

    def test_each_build_has_its_ladder_and_all_holds_every_build(self):
        self.match("ana", "ben", "Easy", build="editor")
        self.match("ana", "ben", "Medium", build="development")
        P.rebuild(self.store)
        self.store.rebuild_aggregates()
        self.assertEqual(self.steps(V.pair_ladder(self.store.agg_path, "all"))[("Medium", "won")], (1, 1))
        dev = V.pair_ladder(self.store.agg_path, "development")
        self.assertEqual(dev["ladders"], [])                            # Easy was beaten in the editor: Medium is locked
        self.assertEqual(dev["tiles"]["matches"], 1)
        self.assertEqual(V.pair_ladder(self.store.agg_path, "release")["ladders"], [])

    def test_no_player_id_reaches_the_aggregates_and_erasure_takes_the_pairs(self):
        self.match("ana", "ben", "Easy")
        self.build()
        dump = "\n".join(sqlite3.connect(self.store.agg_path).iterdump())
        for table in ("pair_ladder_steps", "pair_ladder_totals"):
            self.assertIn(table, dump)
        self.assertNotIn("'ana'", dump)
        self.assertNotIn("'ben'", dump)
        self.store.erase("ben", "test")
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM pair_ladder").fetchone()[0], 0)

    def test_the_nightly_builds_it_and_another_game_never_does(self):
        self.match("ana", "ben", "Easy")
        app = A.App.__new__(A.App)
        app.game_dir, app.store = None, self.store
        self.assertEqual(app.pair_ladder(), 1)
        self.assertIn("1 coop pair matches", self.store.job("pair_ladder")["detail"])
        app.game_dir = "/elsewhere"
        self.assertIsNone(app.pair_ladder())

    def test_the_page_says_empty_before_the_first_rebuild(self):
        self.assertTrue(V.pair_ladder(self.store.agg_path, "all").get("empty"))


if __name__ == "__main__":
    unittest.main()
