"""The website store's sales (analytics_sales.py): only signed sales count, each meets its source through the visit,
refunds and downloads stay with their purchase, nothing that names a buyer reaches aggregates.db, and the route."""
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
import analytics_sales as SL  # noqa: E402
import analytics_server as A  # noqa: E402
import analytics_store as S  # noqa: E402
import test_analytics_server as TS  # noqa: E402
from test_analytics_traffic import SITE_KEY, page, visit  # noqa: E402

T0, iso = TS.T0, TS.iso
SECRET = "store-secret"
EVENTS = ["site_visit_started", "page_viewed", "page_engaged", "link_clicked", *SL.PAGE_EVENTS, *SL.SIGNED_EVENTS]


def site_repo(url):
    if url.endswith("EVENT_SCHEMA.json"):
        return json.dumps({"events": {e: {} for e in EVENTS}}).encode()
    if url.endswith("ingest_key.public"):
        return SITE_KEY
    raise OSError("404 " + url)


def sale(event, ref, ms, secret=SECRET, visit_id="", live=True, tier="one", **extra):
    props = dict({"distinct_id": "o" + ref[1:], "session_id": visit_id, "order_ref": ref, "tier": tier, "livemode": live,
                  "platform": "web", "build_kind": "release" if live else "development", "schema_version": 1,
                  "timestamp_utc_ms": ms}, **extra)
    props["sig"] = SL.signature(secret, event, props)
    return {"event": event, "timestamp": iso(ms), "properties": props}


def bought(ref, ms, cents=250, **kw):
    return sale("purchase_completed", ref, ms, cents=cents, currency="usd", buyer_country="US", **kw)


class Rebuild(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.store = S.Store(self.dir, EVENTS, [])
        self.store.sales_secret = SECRET

    def tearDown(self):
        self.store.db.close()
        shutil.rmtree(self.dir)

    def page(self, build="release"):
        self.store.rebuild_aggregates()
        return SL.sales(self.store.agg_path, build, 7)

    def test_the_signature_is_the_one_the_store_makes(self):
        # Worked out with the Worker's sale() (Cosmic-Shore-landing-page tools/store/worker.js) for the same fields.
        props = {"order_ref": "r_0", "tier": "one", "cents": 250, "currency": "usd", "livemode": True, "session_id": "s_1",
                 "timestamp_utc_ms": 1797900000000}
        self.assertEqual(SL.signature("sign", "purchase_completed", props), "f5f27198c1da3905d9d34edeb705e73b6a820023f4f3f9a73016907f344c3b0d")

    def test_steps_money_and_source(self):
        batch = visit("w_a", "v1", T0, "/", utm_source="tiktok", utm_campaign="launch")
        batch.append(page("w_a", "v1", T0 + 1000, "/store/"))
        batch.append(page("w_a", "v1", T0 + 2000, "/store/", event="tier_selected", tier="one", cents=250))
        batch.append(page("w_a", "v1", T0 + 3000, "/store/", event="checkout_started", tier="one", cents=250))
        batch += visit("w_b", "v2", T0, "/store/", referrer_host="www.google.com")
        batch += visit("w_c", "v3", T0, "/")
        batch += [bought("r_1", T0 + 4000, visit_id="v1"), bought("r_2", T0 + 5000, cents=4950, tier="lifetime")]
        self.store.ingest(batch)
        p = self.page()
        self.assertEqual([s["visits"] for s in p["steps"]], [3, 2, 1, 1, 1])
        self.assertEqual((p["totals"]["orders"], p["totals"]["cents"]), (2, 5200))
        by = {r["source"]: r for r in p["sources"]}
        self.assertEqual((by["tiktok"]["orders"], by["tiktok"]["store_visits"], by["tiktok"]["paid_pct"]), (1, 1, 100.0))
        self.assertEqual((by["google"]["orders"], by["google"]["store_visits"]), (0, 1))
        self.assertEqual(by["(not counted)"]["cents"], 4950)
        self.assertEqual([(r["campaign"], r["orders"]) for r in p["campaigns"]], [("launch", 1)])

    def test_unsigned_and_forged_sales_are_left_out(self):
        forged = bought("r_2", T0)
        forged["properties"]["cents"] = 999999
        self.store.ingest([bought("r_1", T0), forged, bought("r_3", T0, secret="guess")])
        p = self.page()
        self.assertEqual((p["totals"]["orders"], p["totals"]["cents"], p["unsigned"]), (1, 250, 2))

    def test_without_a_secret_nothing_counts_until_it_is_set(self):
        self.store.ingest([bought("r_1", T0)])
        self.store.sales_secret = ""
        p = self.page()
        self.assertEqual((p["signing"], p["totals"]["orders"], p["unsigned"], p["empty"]), (False, 0, 1, False))
        self.store.sales_secret = SECRET
        self.assertEqual(self.page()["totals"]["orders"], 1)

    def test_refunds_downloads_and_withdrawals_stay_with_their_purchase(self):
        self.store.ingest([
            bought("r_1", T0), bought("r_1", T0 + 60000), bought("r_2", T0), bought("r_3", T0),
            sale("game_downloaded", "r_1", T0 + 1000), sale("withdrawal_requested", "r_2", T0 + 1000),
            sale("withdrawal_requested", "r_3", T0 + 1000),
            sale("purchase_refunded", "r_3", T0 + 2000, cents=250, currency="usd", reason="refund"),
            sale("purchase_refunded", "r_unknown", T0 + 2000, cents=250, currency="usd", reason="refund")])
        t = self.page()["totals"]
        self.assertEqual((t["orders"], t["refunds"], t["net_cents"], t["not_downloaded"], t["withdrawn"], t["waiting"]),
                         (3, 1, 500, 2, 2, 1))

    def test_test_payments_are_apart_from_real_ones(self):
        self.store.ingest([bought("r_1", T0), bought("r_2", T0, live=False)])
        self.assertEqual(self.page()["totals"]["orders"], 1)
        self.assertEqual(self.page("development")["totals"]["orders"], 1)

    def test_no_id_reaches_aggregates(self):
        self.store.ingest(visit("w_secret_visitor", "v_secret", T0, "/store/") + [bought("r_secret", T0, visit_id="v_secret")])
        self.store.rebuild_aggregates()
        db = sqlite3.connect(self.store.agg_path)
        for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'sales_%'").fetchall():
            self.assertNotIn("secret", json.dumps(db.execute(f"SELECT * FROM {name}").fetchall()), name)
        db.close()

    def test_an_empty_store_answers_empty(self):
        self.assertTrue(self.page()["empty"])


class Route(unittest.TestCase):
    def test_the_console_reads_sales_for_the_website(self):
        folder = tempfile.mkdtemp()
        app = A.App(dict(A.DEFAULTS, data_dir=folder, read_keys={"ian": "read-key"}, games=["website"], sales_secret=SECRET))
        app.add_games(site_repo)
        server = ThreadingHTTPServer(("127.0.0.1", 0), A.make_handler(app))
        self.base = f"http://127.0.0.1:{server.server_address[1]}"
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            call = lambda *a, **k: TS.Http.call(self, *a, **k)  # noqa: E731
            status, out, _ = call("POST", "/batch/", {"api_key": SITE_KEY.decode().strip(), "batch": [bought("r_1", T0)]})
            self.assertEqual((status, out["accepted"]), (200, 1))
            app.games["website"].rebuild()
            status, page_, _ = call("GET", "/v1/sales?game=website&days=7", key="read-key")
            self.assertEqual((status, page_["totals"]["cents"]), (200, 250))
            self.assertEqual(call("GET", "/v1/sales?game=website&days=5", key="read-key")[0], 400)
            self.assertEqual(call("GET", "/v1/sales?game=website")[0], 401)
            self.assertNotIn(SECRET, json.dumps(page_))
        finally:
            server.shutdown()
            server.server_close()
            for a in app.games.values():
                a.store.db.close()
            shutil.rmtree(folder)


if __name__ == "__main__":
    unittest.main()
