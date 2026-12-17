"""The website's traffic sources (analytics_traffic.py): the classification rules, the rebuild (bots set aside, visits,
engaged visits, unique visitors, no visitor id in aggregates.db) and the route, with the website as its own game."""
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analytics_server as A  # noqa: E402
import analytics_store as S  # noqa: E402
import analytics_traffic as TR  # noqa: E402
import test_analytics_server as TS  # noqa: E402  (a module import, so its test classes are not run twice)

T0, iso = TS.T0, TS.iso

SITE_EVENTS = {"site_visit_started": {}, "page_viewed": {}, "page_engaged": {}, "link_clicked": {}}
SITE_SCHEMA = json.dumps({"events": SITE_EVENTS}).encode()
SITE_KEY = b"fa_in_public_website_test\n"


def site_repo(url):
    if url.endswith("_analytics/EVENT_SCHEMA.json"):
        return SITE_SCHEMA
    if url.endswith("_analytics/ingest_key.public"):
        return SITE_KEY
    raise OSError("404 " + url)


class Classify(unittest.TestCase):
    def c(self, **props):
        return TR.classify(props)[:2]

    def test_utm_tags_come_first(self):
        self.assertEqual(self.c(utm_source="LinkedIn", utm_medium="social"), ("Organic social", "linkedin"))
        self.assertEqual(self.c(utm_source="li", utm_medium="paid_social", referrer_host="www.google.com"),
                         ("Paid social", "linkedin"))
        self.assertEqual(self.c(utm_source="google", utm_medium="cpc"), ("Paid search", "google"))
        self.assertEqual(self.c(utm_source="newsletter", utm_medium="email"), ("Email", "newsletter"))
        self.assertEqual(self.c(utm_source="tiktok"), ("Organic social", "tiktok"))
        self.assertEqual(self.c(utm_source="partner_pilotcast", utm_medium="referral"), ("Referral", "partner_pilotcast"))
        self.assertEqual(self.c(utm_source="poster_at_gdc"), ("Campaign", "poster_at_gdc"))

    def test_ad_click_ids_say_the_network(self):
        self.assertEqual(self.c(click_id="gclid"), ("Paid search", "google"))
        self.assertEqual(self.c(click_id="ttclid"), ("Paid social", "tiktok"))
        self.assertEqual(self.c(click_id="li_fat_id"), ("Paid social", "linkedin"))
        self.assertEqual(self.c(click_id="fbclid", referrer_host="l.instagram.com"), ("Organic social", "instagram"))
        self.assertEqual(self.c(click_id="fbclid"), ("Organic social", "facebook"))

    def test_the_referrer(self):
        self.assertEqual(self.c(referrer_host="www.google.co.uk"), ("Organic search", "google"))
        self.assertEqual(self.c(referrer_host="duckduckgo.com"), ("Organic search", "duckduckgo"))
        self.assertEqual(self.c(referrer_host="www.linkedin.com"), ("Organic social", "linkedin"))
        self.assertEqual(self.c(referrer_host="lnkd.in"), ("Organic social", "linkedin"))
        self.assertEqual(self.c(referrer_host="m.facebook.com"), ("Organic social", "facebook"))
        self.assertEqual(self.c(referrer_host="t.co"), ("Organic social", "x"))
        self.assertEqual(self.c(referrer_host="android-app://com.linkedin.android"), ("Organic social", "linkedin"))
        self.assertEqual(self.c(referrer_host="mail.google.com"), ("Email", "gmail"))
        self.assertEqual(self.c(referrer_host="www.pcgamer.com"), ("Referral", "pcgamer.com"))

    def test_own_hosts_and_nothing_at_all_are_direct(self):
        self.assertEqual(self.c(referrer_host="tumult.froglet.games"), ("Direct", "(direct)"))
        self.assertEqual(self.c(referrer_host="froglet.games"), ("Direct", "(direct)"))
        self.assertEqual(self.c(), ("Direct", "(direct)"))

    def test_an_in_app_browser_with_no_referrer_is_that_app(self):
        self.assertEqual(self.c(in_app="tiktok"), ("Organic social", "tiktok"))
        self.assertEqual(self.c(in_app="linkedin"), ("Organic social", "linkedin"))
        self.assertEqual(self.c(in_app="linkedin", referrer_host="www.google.com"), ("Organic search", "google"))

    def test_messy_tags_count_as_one(self):
        self.assertEqual(TR.classify({"utm_source": " TikTok ", "utm_campaign": "2026_12 Launch!"})[1:],
                         ("tiktok", "(none)", "2026_12_launch"))


def visit(who, vid, ms, path="/", **source):
    return [{"event": "site_visit_started", "timestamp": iso(ms),
             "properties": dict({"distinct_id": who, "session_id": vid, "platform": "web", "build_kind": "release",
                                 "device": "web_desktop", "schema_version": 1, "landing_path": path, "path": path},
                                **source)},
            page(who, vid, ms, path)]


def page(who, vid, ms, path="/", event="page_viewed", **extra):
    return {"event": event, "timestamp": iso(ms),
            "properties": dict({"distinct_id": who, "session_id": vid, "platform": "web", "build_kind": "release",
                                "device": "web_desktop", "schema_version": 1, "path": path, "page_id": f"{vid}{ms}"},
                               **extra)}


class Rebuild(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.store = S.Store(self.dir, list(SITE_EVENTS), [])

    def tearDown(self):
        self.store.db.close()
        shutil.rmtree(self.dir)

    def page(self, days=7):
        self.store.rebuild_aggregates()
        return TR.traffic(self.store.agg_path, "release", days)

    def test_visits_engaged_visitors_and_sources(self):
        batch = []
        batch += visit("w_a", "v1", T0, "/", referrer_host="www.linkedin.com")
        batch.append(page("w_a", "v1", T0 + 20000, "/vessels"))                       # a second page: engaged
        batch += visit("w_a", "v2", T0 + 3600000, "/", utm_source="linkedin", utm_medium="social")  # same person again
        batch += visit("w_b", "v3", T0, "/tumult", in_app="tiktok")
        batch.append(page("w_b", "v3", T0 + 11000, "/tumult", event="page_engaged"))
        batch.append(page("w_b", "v3", T0 + 12000, "/tumult", event="link_clicked", kind="tumult_play"))
        batch += visit("w_c", "v4", T0, "/", referrer_host="www.google.com")
        self.store.ingest(batch)
        p = self.page()
        t = p["totals"]
        self.assertEqual((t["visits"], t["engaged"], t["visitors"], t["clicked"]), (4, 2, 3, 1))
        by = {(r["channel"], r["source"]): r for r in p["sources"]}
        self.assertEqual(by[("Organic social", "linkedin")]["visits"], 2)
        self.assertEqual(by[("Organic social", "linkedin")]["visitors"], 1)
        self.assertEqual(by[("Organic social", "tiktok")]["engaged"], 1)
        self.assertEqual(by[("Organic search", "google")]["engaged"], 0)
        self.assertEqual({r["kind"]: r["clicks"] for r in p["clicks"]}, {"tumult_play": 1})
        self.assertEqual({r["path"]: r["views"] for r in p["pages"]}["/"], 3)

    def test_scripted_visitors_are_set_aside_and_counted(self):
        batch = visit("w_bot", "vb", T0)
        batch += [page("w_bot", "vb", T0 + i, f"/p{i}") for i in range(1, TR.BOT_PAGES_PER_DAY + 2)]
        batch += visit("w_person", "vp", T0)
        self.store.ingest(batch)
        t = self.page()["totals"]
        self.assertEqual((t["visits"], t["scripted_visitor_days"]), (1, 1))

    def test_no_visitor_id_reaches_aggregates(self):
        self.store.ingest(visit("w_secret_visitor", "v1", T0, referrer_host="t.co"))
        self.store.rebuild_aggregates()
        db = sqlite3.connect(self.store.agg_path)
        for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'traffic_%'"):
            for row in db.execute(f"SELECT * FROM {table}"):
                self.assertNotIn("w_secret_visitor", json.dumps(row), table)
        db.close()

    def test_an_empty_store_answers_empty(self):
        self.assertTrue(self.page()["empty"])


class WebsiteGame(unittest.TestCase):
    """The website is its own game: its key writes only its store, and /v1/traffic?game=website reads it."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        config = dict(A.DEFAULTS, data_dir=self.dir, read_keys={"ian": "read-key"}, games=["website"])
        self.app = A.App(config)
        self.app.add_games(site_repo)
        self.site = self.app.games["website"]
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), A.make_handler(self.app))
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        for app in self.app.games.values():
            app.store.db.close()
        shutil.rmtree(self.dir)

    def call(self, *args, **kwargs):
        return TS.Http.call(self, *args, **kwargs)

    def test_the_site_sends_and_the_console_reads_traffic(self):
        self.assertEqual(A.GAMES["website"]["repo"], "froglet-studio/Cosmic-Shore-landing-page")
        status, out, headers = self.call("POST", "/batch/", {"api_key": "fa_in_public_website_test",
                                                             "batch": visit("w_1", "v1", T0, utm_source="tiktok")},
                                         origin="https://www.froglet.games")
        self.assertEqual((status, out["accepted"]), (200, 2))
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "https://www.froglet.games")
        self.assertEqual(self.app.store.db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 0)   # not Cosmic Shore's
        self.site.rebuild()
        status, page, _ = self.call("GET", "/v1/traffic?game=website&build=release&days=7", key="read-key")
        self.assertEqual(status, 200)
        self.assertEqual(page["channels"][0]["channel"], "Organic social")
        self.assertEqual(self.call("GET", "/v1/traffic?game=website&days=5", key="read-key")[0], 400)
        self.assertEqual(self.call("GET", "/v1/traffic?game=website")[0], 401)

    def test_the_console_page_file_is_served(self):
        import urllib.request
        with urllib.request.urlopen(self.base + "/traffic.js") as r:
            self.assertIn(b"FA_CONSOLE", r.read())


if __name__ == "__main__":
    unittest.main()
