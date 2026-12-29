"""Website traffic: where froglet.games visitors come from (Shombith, 2026-12-15: "from where the traffic came from is it
linkedin, tiktok, google ... We need to get all the data of the website in an authentic way").

The website (froglet-studio/Cosmic-Shore-landing-page, js/traffic.js) is its own game on this server, `website`
(GAMES in analytics_server.py): its own store, its own event list and public key, both read from that repository's
`_analytics/` folder. It sends four events (`_analytics/EVENT_SCHEMA.json` there): site_visit_started (the first page
of a visit, with what brought the visitor: UTM tags, the referring host, which ad click id was present, which app's
in-app browser it is), page_viewed, page_engaged (the visitor stayed 10 s with the page in view, scrolled or clicked)
and link_clicked (a store, the Toybox, Tumult, Discord, ...).

What this file does:
- classify(props): the channel and source of a visit, from those fields, by fixed rules a person can check by hand
  (UTM first, then ad click ids, then the referrer, then the in-app browser, else Direct). The raw fields are kept in
  events.db, so a change to the rules re-counts every visit at the next rebuild.
- rebuild(reader, out): the traffic tables in aggregates.db. NO visitor id is written there; unique visitors are
  counted per window here, as numbers.
- traffic(agg_path, build, days, device): the console's Traffic page (GET /v1/traffic?game=website).

Authentic means three things here, all decided in code a reader can check:
1. Bots are not visitors. The page sends nothing from a browser that says it is automated (navigator.webdriver,
   a crawler or preview user agent, a prerender that was never shown). Here, a visitor with more than
   BOT_PAGES_PER_DAY page views in one day is set aside as scripted, and the page shows how many were.
2. A visit is not a person: visits, engaged visits (a human signal) and unique visitors are three numbers, never one.
3. Nothing is guessed. A visit with no tag, no click id, no referrer and no in-app browser is Direct; LinkedIn and
   TikTok's apps often send no referrer, which is why the in-app browser and UTM tags are read before giving up.
"""
import collections
import json
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone

WINDOWS = (1, 7, 14, 30, 90, 365)
BOT_PAGES_PER_DAY = 200          # page views by one visitor in one day past which it is a script, not a person
VISIT_EVENTS = ("site_visit_started", "page_viewed", "page_engaged", "link_clicked")

CHANNELS = ("Organic search", "Paid search", "Organic social", "Paid social", "Email", "Referral", "Campaign",
            "Direct")

# A source's canonical name from what a UTM tag, a referrer host or an app may call it. Lower case, no "www.".
SOURCE_ALIASES = {
    "li": "linkedin", "lnkd": "linkedin", "lnkd.in": "linkedin", "linkedin.com": "linkedin",
    "tt": "tiktok", "tik_tok": "tiktok", "tiktok.com": "tiktok", "musical_ly": "tiktok",
    "ig": "instagram", "insta": "instagram", "fb": "facebook", "meta": "facebook", "twitter": "x", "t.co": "x",
    "yt": "youtube", "goog": "google", "adwords": "google", "google_ads": "google", "bsky": "bluesky",
    "dc": "discord",
}
# Referrer host -> (source, kind). Matched on the host and every parent domain (m.facebook.com -> facebook.com).
SEARCH_HOSTS = {"google": "google", "bing.com": "bing", "duckduckgo.com": "duckduckgo", "search.yahoo.com": "yahoo",
                "yahoo.com": "yahoo", "ecosia.org": "ecosia", "baidu.com": "baidu", "yandex.ru": "yandex",
                "yandex.com": "yandex", "search.brave.com": "brave", "startpage.com": "startpage", "qwant.com": "qwant",
                "naver.com": "naver", "kagi.com": "kagi", "perplexity.ai": "perplexity", "chatgpt.com": "chatgpt"}
SOCIAL_HOSTS = {"linkedin.com": "linkedin", "lnkd.in": "linkedin", "tiktok.com": "tiktok", "facebook.com": "facebook",
                "fb.com": "facebook", "l.facebook.com": "facebook", "lm.facebook.com": "facebook",
                "instagram.com": "instagram", "l.instagram.com": "instagram", "x.com": "x", "twitter.com": "x",
                "t.co": "x", "reddit.com": "reddit", "youtube.com": "youtube", "youtu.be": "youtube",
                "discord.com": "discord", "discord.gg": "discord", "discordapp.com": "discord", "bsky.app": "bluesky",
                "threads.net": "threads", "threads.com": "threads", "pinterest.com": "pinterest",
                "snapchat.com": "snapchat", "twitch.tv": "twitch", "mastodon.social": "mastodon",
                "news.ycombinator.com": "hackernews", "itch.io": "itchio", "steamcommunity.com": "steam",
                "store.steampowered.com": "steam", "whatsapp.com": "whatsapp", "telegram.org": "telegram",
                "t.me": "telegram"}
EMAIL_HOSTS = {"mail.google.com": "gmail", "outlook.live.com": "outlook", "outlook.office.com": "outlook",
               "mail.yahoo.com": "yahoo_mail"}
# Android apps send android-app://<package> as the referrer.
APP_PACKAGES = {"com.linkedin.android": "linkedin", "com.zhiliaoapp.musically": "tiktok", "com.ss.android.ugc.trill": "tiktok",
                "com.google.android.gm": "gmail", "com.google.android.googlequicksearchbox": "google",
                "com.facebook.katana": "facebook", "com.instagram.android": "instagram", "com.twitter.android": "x",
                "com.reddit.frontpage": "reddit", "com.google.android.youtube": "youtube", "com.discord": "discord",
                "org.telegram.messenger": "telegram", "com.whatsapp": "whatsapp", "xyz.blueskyweb.app": "bluesky"}
OWN_HOSTS = ("froglet.games", "froglet-studio.github.io", "tumult.pages.dev", "localhost", "127.0.0.1")
SEARCH_SOURCES = set(SEARCH_HOSTS.values()) | {"google", "bing"}
SOCIAL_SOURCES = set(SOCIAL_HOSTS.values()) | {"instagram"}
EMAIL_SOURCES = set(EMAIL_HOSTS.values()) | {"newsletter", "email", "mailchimp", "substack"}
# Which ad click id says which source, and whether the click was paid. fbclid is added to organic Facebook and
# Instagram links too, so it says the source but not that the visit was paid.
CLICK_IDS = {"gclid": ("google", True), "gbraid": ("google", True), "wbraid": ("google", True),
             "dclid": ("google", True), "msclkid": ("bing", True), "ttclid": ("tiktok", True),
             "li_fat_id": ("linkedin", True), "twclid": ("x", True), "fbclid": ("facebook", False),
             "rdt_cid": ("reddit", True), "sccid": ("snapchat", True), "epik": ("pinterest", True)}
PAID_MEDIUMS = {"cpc", "ppc", "paid", "paid_social", "paidsocial", "paid-social", "ads", "ad", "cpm", "display",
                "sponsored", "paid_search"}
SOCIAL_MEDIUMS = {"social", "social_media", "social-network", "organic_social", "post", "bio", "story", "video"}
EMAIL_MEDIUMS = {"email", "e-mail", "newsletter", "mail"}
REFERRAL_MEDIUMS = {"referral", "partner", "press", "banner", "affiliate"}

_TOKEN = re.compile(r"[^a-z0-9_.\-]+")


def _clean(value, limit=60):
    """A tag value as it is counted: lower case, trimmed, words joined by `_`, at most `limit` characters; '' if none."""
    if not isinstance(value, str):
        return ""
    text = _TOKEN.sub("_", value.strip().lower()).strip("_")
    return text[:limit]


def canonical_source(value):
    v = _clean(value)
    if v.startswith("www."):
        v = v[4:]
    return SOURCE_ALIASES.get(v, v)


def host_source(host):
    """(source, kind) for a referrer host: kind is search | social | email | own | other."""
    host = (host or "").strip().lower().rstrip(".")
    if host.startswith("android-app://"):
        pkg = host[len("android-app://"):].split("/")[0]
        app = APP_PACKAGES.get(pkg)
        if app:
            return app, ("search" if app in SEARCH_SOURCES else "email" if app in EMAIL_SOURCES else "social")
        return pkg, "other"
    if host.startswith("www."):
        host = host[4:]
    if not host:
        return "", "none"
    parts = host.split(".")
    for i in range(len(parts) - 1):
        candidate = ".".join(parts[i:])
        if candidate in OWN_HOSTS or any(candidate == h or candidate.endswith("." + h) for h in OWN_HOSTS):
            return "", "own"
        if candidate in EMAIL_HOSTS:
            return EMAIL_HOSTS[candidate], "email"
        if candidate in SOCIAL_HOSTS:
            return SOCIAL_HOSTS[candidate], "social"
        if candidate in SEARCH_HOSTS:
            return SEARCH_HOSTS[candidate], "search"
    # google.co.uk, google.de, images.google.com, ...: any host whose name has google / bing as a label
    for label in parts:
        if label in ("google", "bing", "yandex", "baidu", "yahoo"):
            return label, "search"
    return host, "other"


def classify(props):
    """A visit's (channel, source, medium, campaign) from its site_visit_started properties. First rule that applies:

    1. A UTM tag (utm_source): the source as tagged; the channel from utm_medium (paid, email, social, referral), or
       from what the source is (a search engine, a social network) when the medium says nothing.
    2. An ad click id (gclid, msclkid, ttclid, li_fat_id, ...): Paid search or Paid social for that network
       (fbclid is Organic social: Facebook adds it to every outbound link).
    3. The referring host: a search engine, a social network, a mail client, or any other site (Referral). Froglet's
       own hosts are not a source.
    4. An in-app browser with no referrer (LinkedIn, TikTok, Instagram, Facebook): Organic social for that app.
    5. Otherwise Direct.
    """
    campaign = _clean(props.get("utm_campaign"), 80)
    medium = _clean(props.get("utm_medium"))
    source = canonical_source(props.get("utm_source"))
    click = _clean(props.get("click_id"))
    in_app = canonical_source(props.get("in_app"))
    if source:
        if medium in PAID_MEDIUMS or (not medium and click in CLICK_IDS and CLICK_IDS[click][1]):
            channel = "Paid search" if source in SEARCH_SOURCES else "Paid social"
        elif medium in EMAIL_MEDIUMS or source in EMAIL_SOURCES:
            channel = "Email"
        elif medium in SOCIAL_MEDIUMS or source in SOCIAL_SOURCES:
            channel = "Organic social"
        elif medium in REFERRAL_MEDIUMS:
            channel = "Referral"
        elif medium in ("organic", "search", "seo") or source in SEARCH_SOURCES:
            channel = "Organic search"
        else:
            channel = "Campaign"
        return channel, source, medium or "(none)", campaign or "(none)"
    if click in CLICK_IDS:
        network, paid = CLICK_IDS[click]
        if not paid:
            ref, _ = host_source(props.get("referrer_host"))
            network = ref if ref in ("facebook", "instagram") else (in_app if in_app in ("facebook", "instagram") else network)
            return "Organic social", network, "social", campaign or "(none)"
        return ("Paid search" if network in SEARCH_SOURCES else "Paid social"), network, "cpc", campaign or "(none)"
    ref, kind = host_source(props.get("referrer_host"))
    if kind == "search":
        return "Organic search", ref, "organic", "(none)"
    if kind == "social":
        return "Organic social", ref, "social", "(none)"
    if kind == "email":
        return "Email", ref, "email", "(none)"
    if kind == "other":
        return "Referral", ref, "referral", "(none)"
    if in_app:
        return "Organic social", in_app, "in_app", "(none)"
    return "Direct", "(direct)", "(none)", "(none)"


# ------------------------------------------------------------------ aggregates.db

TRAFFIC_SCHEMA = """
CREATE TABLE IF NOT EXISTS traffic_visits(   -- one row per day and visit shape, counted; NO visitor id
    day TEXT, build_kind TEXT, device TEXT, country TEXT, channel TEXT, source TEXT, medium TEXT, campaign TEXT,
    landing TEXT, visits INTEGER, engaged INTEGER, pages INTEGER, repeat_visits INTEGER, clicked INTEGER);
CREATE TABLE IF NOT EXISTS traffic_visitors( -- distinct visitors in the last N days, per channel and source ('*': all)
    span INTEGER, build_kind TEXT, device TEXT, channel TEXT, source TEXT, visitors INTEGER);
CREATE TABLE IF NOT EXISTS traffic_pages(    -- page views by day and path
    day TEXT, build_kind TEXT, device TEXT, path TEXT, views INTEGER, engaged INTEGER);
CREATE TABLE IF NOT EXISTS traffic_links(    -- outbound and key clicks by day, the visit's channel and source, and kind
    day TEXT, build_kind TEXT, device TEXT, channel TEXT, source TEXT, kind TEXT, clicks INTEGER);
CREATE TABLE IF NOT EXISTS traffic_scripted( -- visitor-days set aside as scripted (more than BOT_PAGES_PER_DAY views)
    day TEXT, build_kind TEXT, visitors INTEGER, rows INTEGER);
"""


def _path(value):
    if not isinstance(value, str) or not value.startswith("/"):
        return "(unknown)"
    value = value.split("?")[0].split("#")[0][:120]
    return value if value == "/" else value.rstrip("/") or "/"


def rebuild(reader, out, today=None):
    """Write the traffic tables from events.db (reader) into aggregates.db (out). Returns the number of visits."""
    out.executescript(TRAFFIC_SCHEMA)
    rows = reader.execute(
        "SELECT event, distinct_id, day, ts_ms, build_kind, COALESCE(device, 'other'), COALESCE(country, 'unknown'), "
        "props FROM events WHERE event IN (?,?,?,?) AND near_dup = 0 ORDER BY ts_ms",
        VISIT_EVENTS).fetchall()
    if not rows:
        return 0
    # scripted visitor-days: too many page views in one day for a person
    per_day = collections.Counter((r[1], r[2]) for r in rows if r[0] == "page_viewed")
    scripted = {k for k, n in per_day.items() if n > BOT_PAGES_PER_DAY}
    set_aside = collections.Counter()
    visits = {}                       # visit id -> dict
    order = []
    orphans = collections.Counter()   # pages whose visit start never arrived (a blocked or lost first send)
    for event, who, day, ts, build, device, country, props_json in rows:
        if (who, day) in scripted:
            set_aside[(day, build, who)] += 1
            continue
        props = json.loads(props_json)
        vid = props.get("session_id") or f"{who}:{day}"
        visit = visits.get(vid)
        if event == "site_visit_started":
            if visit is None or visit.get("started") is None:
                channel, source, medium, campaign = classify(props)
                fresh = {"who": who, "day": day, "build": build, "device": device, "country": country,
                         "channel": channel, "source": source, "medium": medium, "campaign": campaign,
                         "landing": _path(props.get("landing_path") or props.get("path")),
                         "returning": 1 if props.get("returning") is True else 0, "started": ts,
                         "pages": set(), "engaged": False, "clicks": []}
                if visit:               # a page arrived before its start: keep what it said
                    fresh["pages"] |= visit["pages"]
                    fresh["engaged"] = visit["engaged"]
                    fresh["clicks"] = visit["clicks"]
                else:
                    order.append(vid)
                visits[vid] = visit = fresh
            continue
        if visit is None:
            visit = visits[vid] = {"who": who, "day": day, "build": build, "device": device, "country": country,
                                   "started": None, "pages": set(), "engaged": False, "clicks": []}
            order.append(vid)
        path = _path(props.get("path"))
        if event == "page_viewed":
            visit["pages"].add((props.get("page_id") or ts, path, day))
        elif event == "page_engaged":
            visit["engaged"] = True
            visit.setdefault("engaged_paths", set()).add(path)
        elif event == "link_clicked":
            visit["clicks"].append((day, _clean(props.get("kind")) or "other"))

    vrows, pages, links = collections.Counter(), collections.Counter(), collections.Counter()
    page_engaged = collections.Counter()
    seen = collections.defaultdict(set)       # (span, build, device, channel, source) -> visitors
    today = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    starts = {w: (datetime.strptime(today, "%Y-%m-%d") - timedelta(days=w - 1)).strftime("%Y-%m-%d") for w in WINDOWS}
    counted = 0
    for vid in order:
        v = visits[vid]
        if v["started"] is None:
            orphans[(v["day"], v["build"])] += 1
            continue
        counted += 1
        key = (v["day"], v["build"], v["device"], v["country"], v["channel"], v["source"], v["medium"], v["campaign"],
               v["landing"])
        n_pages = max(1, len(v["pages"]))
        vrows[key] += 0                          # the shape itself, so it is written even with all counts 0
        vrows[key + ("visits",)] += 1
        vrows[key + ("engaged",)] += 1 if (v["engaged"] or n_pages > 1) else 0
        vrows[key + ("pages",)] += n_pages
        vrows[key + ("returning",)] += v["returning"]
        vrows[key + ("clicked",)] += 1 if v["clicks"] else 0
        for _, path, day in v["pages"]:
            pages[(day, v["build"], v["device"], path)] += 1
        for path in v.get("engaged_paths", ()):
            page_engaged[(v["day"], v["build"], v["device"], path)] += 1
        for day, kind in v["clicks"]:
            links[(day, v["build"], v["device"], v["channel"], v["source"], kind)] += 1
        for w, since in starts.items():
            if since <= v["day"] <= today:
                seen[(w, v["build"], v["device"], v["channel"], v["source"])].add(v["who"])
                seen[(w, v["build"], v["device"], "*", "*")].add(v["who"])     # everyone, counted once
    base = {k for k in vrows if len(k) == 9}
    out.executemany("INSERT INTO traffic_visits VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [k + tuple(vrows[k + (m,)] for m in ("visits", "engaged", "pages", "returning", "clicked"))
                     for k in sorted(base)])
    out.executemany("INSERT INTO traffic_visitors VALUES(?,?,?,?,?,?)",
                    [k + (len(who),) for k, who in sorted(seen.items())])
    out.executemany("INSERT INTO traffic_pages VALUES(?,?,?,?,?,?)",
                    [k + (n, page_engaged.get(k, 0)) for k, n in sorted(pages.items())])
    out.executemany("INSERT INTO traffic_links VALUES(?,?,?,?,?,?,?)", [k + (n,) for k, n in sorted(links.items())])
    by_day = collections.defaultdict(lambda: [set(), 0])
    for (day, build, who), n in set_aside.items():
        by_day[(day, build)][0].add(who)
        by_day[(day, build)][1] += n
    out.executemany("INSERT INTO traffic_scripted VALUES(?,?,?,?)",
                    [(d, b, len(w), n) for (d, b), (w, n) in sorted(by_day.items())])
    out.execute("INSERT OR REPLACE INTO meta VALUES('traffic_orphans', ?)",
                (json.dumps({f"{d}|{b}": n for (d, b), n in orphans.items()}),))
    return counted


# ------------------------------------------------------------------ the Traffic page

NOTES = [
    "A visit is one browser tab's stay on froglet.games, ended by 30 minutes away. An engaged visit is one where the "
    "visitor kept a page in view for 10 seconds, scrolled, clicked, or opened a second page: the human signal.",
    "Visitors are counted once each in the window. Before a visitor accepts cookies the page keeps no id between "
    "visits, so a visitor who has not accepted counts once per visit; Returning is only known for those who accepted.",
    "Where a visit came from, first rule that applies: its UTM tags, an ad click id (gclid, ttclid, li_fat_id, ...), "
    "the referring site, the in-app browser it opened in (LinkedIn, TikTok, Instagram and Facebook's apps often send "
    "no referrer), else Direct. Tag every link we post (Docs/Analytics/utm-conventions.md) and Direct shrinks.",
    "Not counted: browsers that say they are automated or a crawler, prerenders never shown, browsers with Global "
    "Privacy Control or Do Not Track, visitors who rejected cookies, and visitor-days past "
    f"{BOT_PAGES_PER_DAY} page views (scripted; the number set aside is shown).",
]


def _open(agg_path):
    if not os.path.exists(agg_path):
        return None
    db = sqlite3.connect(f"file:{agg_path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name='traffic_visits'").fetchone():
        db.close()
        return None
    return db


def _since(days, today=None):
    today = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return (datetime.strptime(today, "%Y-%m-%d") - timedelta(days=days - 1)).strftime("%Y-%m-%d")


def _pct(part, whole):
    return round(100.0 * part / whole, 1) if whole else None


def traffic(agg_path, build="release", days=30, devices=None, today=None):
    """The Traffic page: totals, visits per day by channel, channels, sources, campaigns, landing pages, pages, countries,
    devices and clicks by kind and source. `build` None is every build; `devices` a tuple of stored devices or None."""
    since = _since(days, today)
    page = {"build": build or "all", "days": days, "since": since, "notes": NOTES, "channels_known": list(CHANNELS)}
    db = _open(agg_path)
    if db is None:
        return {**page, "empty": True}
    try:
        where, args = ["day >= ?"], [since]
        if build:
            where.append("build_kind = ?")
            args.append(build)
        if devices:
            where.append(f"device IN ({','.join('?' * len(devices))})")
            args += list(devices)
        w = " AND ".join(where)

        def q(sql, extra=()):
            return [dict(r) for r in db.execute(sql, (*args, *extra))]

        sums = "SUM(visits) AS visits, SUM(engaged) AS engaged, SUM(pages) AS pages, SUM(clicked) AS clicked, " \
               "SUM(repeat_visits) AS repeat_visits"
        total = q(f"SELECT {sums} FROM traffic_visits WHERE {w}")[0]
        visits = total.get("visits") or 0
        span = min((x for x in WINDOWS if x >= days), default=WINDOWS[-1])
        vw, va = ["span = ?"], [span]
        if build:
            vw.append("build_kind = ?")
            va.append(build)
        if devices:
            vw.append(f"device IN ({','.join('?' * len(devices))})")
            va += list(devices)
        visitors_by = collections.Counter()
        for r in db.execute(f"SELECT channel, source, SUM(visitors) FROM traffic_visitors WHERE {' AND '.join(vw)} "
                            "GROUP BY channel, source", va):
            visitors_by[(r[0], r[1])] = r[2]
        everyone = visitors_by.pop(("*", "*"), 0)

        def finish(r):
            v = r.get("visits") or 0
            r["engaged_pct"] = _pct(r.get("engaged") or 0, v)
            r["pages_per_visit"] = round((r.get("pages") or 0) / v, 2) if v else None
            r["clicked_pct"] = _pct(r.get("clicked") or 0, v)
            return r

        channels = [finish(r) for r in q(f"SELECT channel, {sums} FROM traffic_visits WHERE {w} GROUP BY channel "
                                         "ORDER BY visits DESC")]
        for r in channels:
            r["visitors"] = sum(n for (c, _), n in visitors_by.items() if c == r["channel"])
        sources = [finish(r) for r in q(f"SELECT source, channel, {sums} FROM traffic_visits WHERE {w} "
                                        "GROUP BY source, channel ORDER BY visits DESC LIMIT 60")]
        for r in sources:
            r["visitors"] = visitors_by.get((r["channel"], r["source"]), 0)
        campaigns = [finish(r) for r in q(
            f"SELECT source, medium, campaign, {sums} FROM traffic_visits WHERE {w} AND campaign <> '(none)' "
            "GROUP BY source, medium, campaign ORDER BY visits DESC LIMIT 60")]
        per_day = q(f"SELECT day, channel, SUM(visits) AS visits, SUM(engaged) AS engaged FROM traffic_visits "
                    f"WHERE {w} GROUP BY day, channel ORDER BY day")
        landing = [finish(r) for r in q(f"SELECT landing, {sums} FROM traffic_visits WHERE {w} GROUP BY landing "
                                        "ORDER BY visits DESC LIMIT 40")]
        countries = q(f"SELECT country, SUM(visits) AS visits, SUM(engaged) AS engaged FROM traffic_visits WHERE {w} "
                      "GROUP BY country ORDER BY visits DESC LIMIT 40")
        devices_rows = q(f"SELECT device, SUM(visits) AS visits, SUM(engaged) AS engaged FROM traffic_visits WHERE {w} "
                         "GROUP BY device ORDER BY visits DESC")
        pages = q(f"SELECT path, SUM(views) AS views, SUM(engaged) AS engaged FROM traffic_pages WHERE {w} "
                  "GROUP BY path ORDER BY views DESC LIMIT 60")
        clicks = q(f"SELECT kind, SUM(clicks) AS clicks FROM traffic_links WHERE {w} GROUP BY kind ORDER BY clicks DESC")
        clicks_by_source = q(f"SELECT source, channel, kind, SUM(clicks) AS clicks FROM traffic_links WHERE {w} "
                             "GROUP BY source, channel, kind ORDER BY clicks DESC LIMIT 80")
        sw, sa = ["day >= ?"], [since]
        if build:
            sw.append("build_kind = ?")
            sa.append(build)
        scripted = db.execute(f"SELECT COALESCE(SUM(visitors), 0), COALESCE(SUM(rows), 0) FROM traffic_scripted "
                              f"WHERE {' AND '.join(sw)}", sa).fetchone()
        orphan_row = db.execute("SELECT value FROM meta WHERE key='traffic_orphans'").fetchone()
        orphans = 0
        for k, n in json.loads(orphan_row[0] if orphan_row else "{}").items():
            d, b = k.split("|", 1)
            if d >= since and (not build or b == build):
                orphans += n
        built = db.execute("SELECT value FROM meta WHERE key='built_ms'").fetchone()
        return {**page, "empty": visits == 0, "built_ms": int(built[0]) if built else None,
                "totals": {"visits": visits, "engaged": total.get("engaged") or 0,
                           "engaged_pct": _pct(total.get("engaged") or 0, visits),
                           "visitors": everyone,
                           "pages_per_visit": round((total.get("pages") or 0) / visits, 2) if visits else None,
                           "clicked": total.get("clicked") or 0, "clicked_pct": _pct(total.get("clicked") or 0, visits),
                           "repeat_visits": total.get("repeat_visits") or 0,
                           "scripted_visitor_days": scripted[0], "scripted_rows": scripted[1],
                           "visits_without_start": orphans},
                "visitors_span": span, "per_day": per_day, "channels": channels, "sources": sources,
                "campaigns": campaigns, "landing": landing, "countries": countries, "devices": devices_rows,
                "pages": pages, "clicks": clicks, "clicks_by_source": clicks_by_source}
    finally:
        db.close()
