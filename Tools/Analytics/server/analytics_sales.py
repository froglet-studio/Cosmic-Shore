"""Website sales: who reaches the froglet.games store, who pays, and what brought them (Shombith, 2026-12-22: "create the
analytics of how all of these things are going to be managed. Like when people are coming, we need to get the analytics").

The store (froglet-studio/Cosmic-Shore-landing-page, store/ and tools/store/) sends two kinds of events to the game
`website`:
- from the page: tier_selected (a Buy button) and checkout_started (Stripe's payment page opened);
- from the store's own Worker, after Stripe says so: purchase_completed, purchase_refunded, game_downloaded,
  withdrawal_requested. Each carries `order_ref` (a scrambled reference: never a name, an email or the order number).

Two rules make the money here real:
1. Only signed sales count. The website's ingest key is public, so anyone could post a purchase_completed. The Worker
   signs each one with a secret this server also holds (`sales_secret` in config.json); an unsigned or wrongly signed
   sale is left out and the page says how many were. With no sales_secret set, no sale counts and the page says so.
2. A sale is matched to its visit by the visit's id, which the store page gives the Worker at checkout. A buyer whose
   visit was not counted (rejected cookies, Do Not Track, Global Privacy Control) is still a sale, under "(not counted)".

A refund, download or withdrawal is counted on the day of its purchase, so a day's sales, its refunds and "paid but
never downloaded" are about the same orders. aggregates.db keeps counts only: no visitor id, no order reference.
"""
import collections
import hashlib
import hmac
import json

import analytics_traffic as TR

PAGE_EVENTS = ("tier_selected", "checkout_started")
SIGNED_EVENTS = ("purchase_completed", "purchase_refunded", "game_downloaded", "withdrawal_requested")
STORE_PATH = "/store"
STEPS = ("visits", "store", "tier", "checkout", "paid")
NOT_COUNTED = ("(not counted)", "(not counted)", "(none)")     # channel, source, campaign of a visit we may not count
TIERS = ("one", "twelve", "lifetime")

SALES_SCHEMA = """
CREATE TABLE IF NOT EXISTS sales_orders(  -- one row per purchase day and shape, counted; NO visitor id or order reference
    day TEXT, build_kind TEXT, tier TEXT, currency TEXT, country TEXT, channel TEXT, source TEXT, campaign TEXT,
    orders INTEGER, cents INTEGER, refunds INTEGER, refunded_cents INTEGER, downloaded INTEGER, withdrawn INTEGER,
    waiting INTEGER);                      -- withdrawn and not refunded yet
CREATE TABLE IF NOT EXISTS sales_funnel(  -- visits by the furthest store steps they reached (a visit counts in every step it passed)
    day TEXT, build_kind TEXT, channel TEXT, source TEXT, step TEXT, visits INTEGER);
CREATE TABLE IF NOT EXISTS sales_unsigned(day TEXT, events INTEGER);
"""


def signature(secret, event, props):
    """The Worker's signature line (sale() in tools/store/worker.js), over every field that is counted."""
    def text(value):
        return "" if value is None else str(value)
    line = "|".join([event, text(props.get("order_ref")), text(props.get("tier")), text(props.get("cents")),
                     text(props.get("currency")), "live" if props.get("livemode") is True else "test",
                     text(props.get("session_id")), text(props.get("timestamp_utc_ms"))])
    return hmac.new(secret.encode(), line.encode(), hashlib.sha256).hexdigest()


def signed(secret, event, props):
    given = props.get("sig")
    return bool(secret) and isinstance(given, str) and given.isascii() and \
        hmac.compare_digest(given, signature(secret, event, props))


def rebuild(reader, out, secret=""):
    """Write the sales tables from events.db (reader) into aggregates.db (out). Returns the number of orders."""
    out.executescript(SALES_SCHEMA)
    marks = ",".join("?" * len(SIGNED_EVENTS))
    orders, later, unsigned = {}, [], collections.Counter()
    for event, day, build, props_json in reader.execute(
            f"SELECT event, day, build_kind, props FROM events WHERE event IN ({marks}) AND near_dup = 0 ORDER BY ts_ms",
            SIGNED_EVENTS):
        props = json.loads(props_json)
        if not signed(secret, event, props) or not isinstance(props.get("order_ref"), str):
            unsigned[day] += 1
        elif event == "purchase_completed":
            orders.setdefault(props["order_ref"], {
                "day": day, "build": build, "tier": props.get("tier") if props.get("tier") in TIERS else "other",
                "currency": str(props.get("currency") or "").lower()[:8], "visit": props.get("session_id") or "",
                "country": str(props.get("buyer_country") or "unknown")[:8], "cents": int(props.get("cents") or 0),
                "refunded": 0, "downloaded": 0, "withdrawn": 0})
        else:
            later.append((event, props["order_ref"]))
    field = {"purchase_refunded": "refunded", "game_downloaded": "downloaded", "withdrawal_requested": "withdrawn"}
    for event, ref in later:
        if ref in orders:
            orders[ref][field[event]] = 1

    # Each visit's source and the store steps it passed. Scripted visitor-days are left out, as on the Traffic page.
    rows = reader.execute(
        "SELECT event, distinct_id, day, build_kind, props FROM events WHERE event IN (?,?,?,?) AND near_dup = 0 "
        "ORDER BY ts_ms", ("site_visit_started", "page_viewed") + PAGE_EVENTS).fetchall()
    views = collections.Counter((r[1], r[2]) for r in rows if r[0] == "page_viewed")
    visits, reached = {}, collections.defaultdict(set)
    for event, who, day, build, props_json in rows:
        if views[(who, day)] > TR.BOT_PAGES_PER_DAY:
            continue
        props = json.loads(props_json)
        vid = props.get("session_id") or f"{who}:{day}"
        if event == "site_visit_started":
            channel, source, _, campaign = TR.classify(props)
            visits.setdefault(vid, (day, build, channel, source, campaign))
        elif event == "page_viewed":
            if TR._path(props.get("path")) == STORE_PATH:
                reached[vid].add("store")
        else:
            reached[vid].add("tier" if event == "tier_selected" else "checkout")
    for order in orders.values():
        if order["visit"] in visits and order["build"] == visits[order["visit"]][1]:
            reached[order["visit"]].add("paid")

    sold = collections.defaultdict(lambda: [0] * 7)
    for o in orders.values():
        channel, source, campaign = visits[o["visit"]][2:] if o["visit"] in visits else NOT_COUNTED
        row = sold[(o["day"], o["build"], o["tier"], o["currency"], o["country"], channel, source, campaign)]
        for i, n in enumerate((1, o["cents"], o["refunded"], o["cents"] * o["refunded"], o["downloaded"], o["withdrawn"],
                               o["withdrawn"] * (1 - o["refunded"]))):
            row[i] += n
    funnel = collections.Counter()
    for vid, (day, build, channel, source, _) in visits.items():
        # A later step implies the earlier ones: a lost page view must not make a step bigger than the one before it.
        last = max([STEPS.index(s) for s in reached.get(vid, ())], default=0)
        for step in STEPS[:last + 1]:
            funnel[(day, build, channel, source, step)] += 1
    out.executemany("INSERT INTO sales_orders VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [k + tuple(v) for k, v in sorted(sold.items())])
    out.executemany("INSERT INTO sales_funnel VALUES(?,?,?,?,?,?)", [k + (n,) for k, n in sorted(funnel.items())])
    out.executemany("INSERT INTO sales_unsigned VALUES(?,?)", sorted(unsigned.items()))
    out.execute("INSERT OR REPLACE INTO meta VALUES('sales_signing', ?)", ("on" if secret else "off",))
    return len(orders)


# ------------------------------------------------------------------ the Sales page

NOTES = [
    "A sale is counted when Stripe confirms the payment to the store's own server, never from a buyer's browser. Money is "
    "the price before tax, and before Stripe's fee.",
    "Refunds, downloads and withdrawals are counted on the day of their purchase, so each line is about the same orders.",
    "The steps count visits, not people. A visit that reached a later step counts in every step before it.",
    "Not counted is a buyer whose visit we may not count (rejected cookies, Do Not Track or Global Privacy Control). "
    "Their payment is in every total; only what brought them is unknown.",
    "The Development builds filter shows Stripe test payments and preview pages. Release shows real money.",
]


def sales(agg_path, build="release", days=30, today=None):
    """The Sales page: totals, the steps to a sale, money per day, items, sources, campaigns and countries."""
    since = TR._since(days, today)
    page = {"build": build or "all", "days": days, "since": since, "notes": NOTES}
    db = TR._open(agg_path)
    if db is None or not db.execute("SELECT 1 FROM sqlite_master WHERE name='sales_orders'").fetchone():
        if db is not None:
            db.close()
        return {**page, "empty": True}
    try:
        w, args = "day >= ?", [since]
        if build:
            w, args = w + " AND build_kind = ?", args + [build]

        def q(sql):
            return [dict(r) for r in db.execute(sql, args)]

        sums = "SUM(orders) AS orders, SUM(cents) AS cents, SUM(refunds) AS refunds, SUM(refunded_cents) AS " \
               "refunded_cents, SUM(downloaded) AS downloaded, SUM(withdrawn) AS withdrawn, SUM(waiting) AS waiting"

        def by(columns, limit=60):
            rows = q(f"SELECT {columns}, {sums} FROM sales_orders WHERE {w} GROUP BY {columns} "
                     f"ORDER BY cents DESC, orders DESC LIMIT {limit}")
            for r in rows:
                r["net_cents"] = r["cents"] - r["refunded_cents"]
            return rows

        total = {k: v or 0 for k, v in q(f"SELECT {sums} FROM sales_orders WHERE {w}")[0].items()}
        total["net_cents"] = total["cents"] - total["refunded_cents"]
        total["refund_pct"] = TR._pct(total["refunds"], total["orders"])
        total["not_downloaded"] = total["orders"] - total["downloaded"]
        steps = {r["step"]: r["visits"] for r in q(f"SELECT step, SUM(visits) AS visits FROM sales_funnel WHERE {w} GROUP BY step")}
        visits = {(r["channel"], r["source"]): r["visits"] for r in q(
            f"SELECT channel, source, SUM(visits) AS visits FROM sales_funnel WHERE {w} AND step = 'store' GROUP BY channel, source")}
        paid = {(r["channel"], r["source"]): r["visits"] for r in q(
            f"SELECT channel, source, SUM(visits) AS visits FROM sales_funnel WHERE {w} AND step = 'paid' GROUP BY channel, source")}
        sources = by("channel, source")
        known = {(r["channel"], r["source"]) for r in sources}
        sources += [{"channel": c, "source": s, "orders": 0, "cents": 0, "refunds": 0, "refunded_cents": 0, "downloaded": 0,
                     "withdrawn": 0, "waiting": 0, "net_cents": 0} for (c, s), _ in sorted(visits.items(), key=lambda x: -x[1]) if (c, s) not in known]
        for r in sources:
            r["store_visits"] = visits.get((r["channel"], r["source"]))
            r["paid_pct"] = TR._pct(paid.get((r["channel"], r["source"]), 0), r["store_visits"])
        unsigned = db.execute("SELECT COALESCE(SUM(events), 0) FROM sales_unsigned WHERE day >= ?", [since]).fetchone()[0]
        meta = dict(db.execute("SELECT key, value FROM meta WHERE key IN ('built_ms', 'sales_signing')").fetchall())
        return {**page, "empty": not total["orders"] and not steps.get("store") and not unsigned,
                "built_ms": int(meta["built_ms"]) if meta.get("built_ms") else None,
                "signing": meta.get("sales_signing") == "on", "unsigned": unsigned, "totals": total,
                "steps": [{"step": s, "visits": steps.get(s, 0)} for s in STEPS],
                "per_day": q(f"SELECT day, tier, SUM(orders) AS orders, SUM(cents) AS cents FROM sales_orders WHERE {w} "
                             "GROUP BY day, tier ORDER BY day"),
                "tiers": by("tier"), "sources": sources[:60], "campaigns": [r for r in by("source, campaign") if r["campaign"] != "(none)"],
                "countries": by("country", 40)}
    finally:
        db.close()
