"""Tests for the milestones (analytics_milestones.py). Run: python3 analytics_server.py --self-test."""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import analytics_milestones as M  # noqa: E402
import analytics_server as A  # noqa: E402
import analytics_store as S  # noqa: E402
from test_analytics_server import T0, completed, ev, started  # noqa: E402

MIN = 60 * 1000
FOUR = ("ana", "ben", "cy", "dee")


class Milestones(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.store = S.Store(self.dir, A.schema_events(A.REPO_SCHEMA), ["client_exception"])
        self.t = T0
        self.n = 0

    def tearDown(self):
        self.store.db.close()
        shutil.rmtree(self.dir)

    def match(self, people=FOUR, mine=2, other=2, sent_by=None, left=(), finished=True, build="release", **extra):
        """One match of `people`; the ones in `sent_by` have a working line to the server. Returns when it finished."""
        self.n += 1
        m, t = f"m{self.n}", self.t
        self.t += 10 * MIN
        senders = people if sent_by is None else sent_by
        batch = []
        for i, p in enumerate(senders):
            batch.append(started(p, m, t + i, humans=len(people), ai=0, player_ids=list(people),
                                 humans_on_my_domain=mine, humans_on_other_domains=other, build_kind=build, **extra))
            if p in left:
                batch.append(ev("match_abandoned", p, t + MIN, match_id=m, reason="quit_to_menu", build_kind=build))
            elif finished:
                batch.append(completed(p, m, t + 2 * MIN + i, build_kind=build))
        self.store.ingest(batch)
        return t + 2 * MIN

    def ask(self, **q):
        reader = self.store._read()
        try:
            return M.milestone(self.dir, reader, {k: str(v) for k, v in q.items()})
        finally:
            reader.close()

    def test_reached_at_the_fifth_match_of_the_same_four_whatever_the_teams(self):
        for i in range(4):
            self.match(FOUR if i % 2 else ("dee", "ana", "cy", "ben"))
        before = self.ask(times=5)
        self.assertEqual((before["value"], before["reached_ms"], before["groups"]), (4, None, 1))
        fifth = self.match()
        self.match()
        after = self.ask(times=5)
        self.assertEqual((after["value"], after["reached_ms"]), (6, fifth))

    def test_four_others_or_one_swapped_player_is_another_group(self):
        for _ in range(4):
            self.match()
        self.match(("ana", "ben", "cy", "eve"))
        got = self.ask(times=5)
        self.assertEqual((got["value"], got["groups"], got["matches"], got["reached_ms"]), (4, 2, 5, None))

    def test_only_two_against_two_counts(self):
        self.match(mine=4, other=0)                                   # four together against the AI
        self.match(mine=1, other=3)                                   # every one for themselves
        self.match(("ana", "ben"), mine=1, other=1)                   # one against one
        self.match(mine=None, other=None)                             # a build that did not say the teams
        self.assertEqual(self.ask()["value"], 0)
        self.assertEqual(self.ask(shape="1v1")["value"], 1)
        self.assertEqual(self.ask(shape="coop")["value"], 1)
        self.assertEqual(self.ask(shape="any")["value"], 3)

    def test_a_player_whose_events_never_came_still_counts_by_the_list(self):
        self.match(sent_by=("ana",))
        self.match(sent_by=("cy", "dee"))
        self.assertEqual(self.ask()["value"], 2)

    def test_a_list_short_of_a_player_is_not_guessed(self):
        self.match(sent_by=("ana",))
        self.t += MIN
        self.store.ingest([started("ana", "short", self.t, humans=4, ai=0, player_ids=["ana", "ben", "cy"],
                                   humans_on_my_domain=2, humans_on_other_domains=2, build_kind="release"),
                           completed("ana", "short", self.t + MIN, build_kind="release")])
        self.assertEqual(self.ask()["value"], 1)

    def test_everyone_on_a_release_build_and_nobody_gone_early(self):
        self.match(build="editor")
        self.match(left=("ben",))
        self.match(finished=False)
        self.assertEqual(self.ask()["value"], 0)
        self.assertEqual(self.ask(build="all")["value"], 1)
        self.assertEqual(self.ask(finished=0)["value"], 2)
        self.match(build="release", session_class="ai-test")          # a run of AIs is not people playing
        self.assertEqual(self.ask(finished=0)["value"], 2)

    def test_since_leaves_out_what_came_before(self):
        self.match()
        cut = self.t
        self.match()
        self.assertEqual(self.ask(since=cut)["value"], 1)

    def test_matches_players_and_players_in_a_day(self):
        first = self.match(("ana", "ben"), mine=1, other=1)
        second = self.match(("cy", "dee"), mine=1, other=1)
        self.t += 24 * 60 * MIN
        third = self.match(("ana", "eve"), mine=1, other=1)
        self.assertEqual(self.ask(what="matches", times=1)["reached_ms"], first)
        self.assertEqual(self.ask(what="players", times=4)["reached_ms"], second)
        self.assertEqual(self.ask(what="players", times=5)["reached_ms"], third)
        day = self.ask(what="day_players", times=5)
        self.assertEqual((day["value"], day["reached_ms"]), (4, None))

    def test_an_erased_player_stops_counting_and_no_id_is_told(self):
        self.match(sent_by=("ana",))
        self.assertEqual(self.ask()["value"], 1)
        self.assertFalse([p for p in FOUR if f'"{p}"' in json.dumps(self.ask())])
        self.store.erase("ana", "test")
        self.assertEqual(self.ask()["value"], 0)

    def test_a_question_that_makes_no_sense_is_refused(self):
        for q in ({"what": "x"}, {"shape": "9v9"}, {"times": 0}, {"times": "²"}, {"build": "x"}, {"since": "-1"}):
            with self.assertRaises(S.Invalid):
                self.ask(**q)


if __name__ == "__main__":
    unittest.main()
