"""Milestones (Shombith, 2027-01-01): "Garrett creates a milestone that we should have ... same players play 5 matches
together on any release build, and that should be auto detectable, and as soon as that ever happens, we reach a
milestone".

The Froglet Atlas keeps the milestones (who made one, its name, when it was reached); this answers one question about the
matches, so nothing is stored here and an erased player simply stops counting:

    GET /v1/milestone?what=together&shape=2v2&times=5&build=release&finished=1&since=<ms>
        -> {"value": 3, "target": 5, "reached_ms": null, "last_ms": ..., "groups": 2, "matches": 7, ...}

    what      together     the same people, every one of them, in `times` matches of `shape`
              matches      `times` matches
              players      `times` different players in a match
              day_players  `times` different players in a match on one UTC day
    shape     2v2, 1v1, 3v3, coop (2 or more people on one team against the AI), any (2 or more people); `together` only
    game      the store asked, as on every page (cosmic-shore, tumult); Windrift (tumult) does not say who plays with
              whom, so it has no `together`, and a mission is its match
    mode      one game mode under the name it carries now (SkimRace); nothing: every mode. `modes` lists them
    build     release (the default), another build kind, or all
    device    a group of devices (analytics_store.DEVICE_GROUPS: windows, mac, ios, android, web, phone...); all
              build and device: every person in the match is on such a one; for players and day_players, the person is.
              A person whose own events never came is on no known device, so that match fits only device=all
    finished  1 (the default): a match counts once someone finished it and nobody left it early; 0: once it started
    since     only what happened at or after this time (Unix ms; 0: everything there is)

`value` is how far the best group (or the total) has come, `reached_ms` when the last one needed happened. Counts and
times only: no player id ever leaves here. AI-only test runs (session_class ai-test) never count.

Standard library only.
"""
import json
import re
import threading

import analytics_store as S
from analytics_pairs import _ids

WHAT = ("together", "matches", "players", "day_players")
SIDES = {"1v1": 1, "2v2": 2, "3v3": 3}
SHAPES = tuple(SIDES) + ("coop", "any")
MAX_TIMES = 1_000_000
MODE = re.compile(r"^[A-Za-z0-9_]{1,60}$")
# what starts a match, finishes it and leaves it early
EVENTS = {"tumult": ("mission_started", "mission_ended", "mission_left")}
COSMIC_SHORE = ("game_started", "game_completed", "match_abandoned")


def read_matches(reader, game="cosmic-shore"):
    """Every match in events.db that someone started: {start_ms, end_ms, mode, on, players, sides, finished}."""
    found = {}
    begins, ends, _ = names = EVENTS.get(game, COSMIC_SHORE)
    for event, who, match_id, ts, build, device, props in reader.execute(
            "SELECT event, distinct_id, match_id, ts_ms, build_kind, device, props FROM events WHERE match_id IS NOT "
            "NULL AND match_id <> '' AND event IN (?, ?, ?) ORDER BY ts_ms", names):
        props = S.canonical_mode(json.loads(props))
        m = found.setdefault(match_id, {"starts": {}, "ends": [], "left": False, "ai_test": False})
        m["ai_test"] = m["ai_test"] or props.get("session_class") == "ai-test"
        if event == begins:
            m["starts"].setdefault(who, (ts, build, props, device or S.device_of(props)))
        elif event == ends:
            m["ends"].append(ts)
        else:
            m["left"] = True
    out = []
    for m in found.values():
        starts = m["starts"]
        if not starts or m["ai_test"]:
            continue
        players = set(starts)
        for _, _, p, _ in starts.values():
            players |= _ids(p.get("player_ids"))
        setups = [S.setup_of(p) for _, _, p, _ in starts.values()]
        out.append({"start_ms": min(s[0] for s in starts.values()), "end_ms": min(m["ends"]) if m["ends"] else None,
                    "mode": next(iter(starts.values()))[2].get("game_mode"), "players": players,
                    "on": {who: (s[1], s[3]) for who, s in starts.items()},          # who: (build kind, device)
                    "humans": max(S.as_int(p.get("player_count_human")) or 0 for _, _, p, _ in starts.values()),
                    # (people on my team, people on the others, which setup), as each person's own game told it
                    "sides": {(mine, other, setup) for setup, mine, other, _, _ in setups},
                    # a Windrift mission left for the title waits in the save, and may be finished later
                    "finished": bool(m["ends"]) and (game == "tumult" or not m["left"])})
    return out


def has_shape(m, shape):
    """Is this match `shape`, and do we know every person in it? Never guessed: a build that did not send the teams
    (before 2026-11-07) fits only `any`, and a match with a person missing from the list fits nothing."""
    people = len(m["players"])
    if people < 2 or people != m["humans"]:
        return False
    if shape == "any":
        return True
    if shape == "coop":
        return all(setup == "teams_vs_ai" for _, _, setup in m["sides"])
    n = SIDES[shape]
    return people == 2 * n and all(mine == n and other == n for mine, other, _ in m["sides"])


def measure(matches, what="together", shape="2v2", times=5, build="release", finished=True, since=0, mode=None,
            device="all"):
    """How far `matches` are toward `times` of `what`. Counts and times only."""
    devices = S.DEVICE_GROUPS.get(device)
    hits = []                                                       # (when, match), in the order they happened
    for m in matches:
        when = m["end_ms"] if finished else m["start_ms"]
        if (finished and not m["finished"]) or m["start_ms"] < since:
            continue
        if mode and m["mode"] != mode:
            continue
        fits = {who for who, (b, d) in m["on"].items() if build in ("all", b) and (not devices or d in devices)}
        if what in ("players", "day_players"):
            if not fits:
                continue
        elif len(fits) < len(m["on"]) or (devices and m["players"] - fits):
            continue
        if what == "together" and not has_shape(m, shape):
            continue
        hits.append((when, m, fits))
    hits.sort(key=lambda h: h[0])
    value, reached, groups = 0, None, {}
    seen = set()
    for when, m, fits in hits:
        if what == "together":
            key = frozenset(m["players"])
            groups[key] = count = groups.get(key, 0) + 1
        elif what == "matches":
            groups[""] = count = groups.get("", 0) + 1
        elif what == "players":
            seen |= fits
            count = len(seen)
        else:
            day = groups.setdefault(S.day_of(when), set())
            day |= fits
            count = len(day)
        value = max(value, count)
        if reached is None and count >= times:
            reached = when
    best = sum(1 for n in groups.values() if n == value) if what == "together" else None
    return {"what": what, "shape": shape if what == "together" else None, "mode": mode, "build": build,
            "device": device, "finished": finished, "since": since, "target": times, "value": value, "reached_ms": reached, "matches": len(hits),
            "groups": len(groups) if what == "together" else None, "groups_at_best": best,
            "last_ms": hits[-1][0] if hits else None}


def modes(matches):
    """Every mode a milestone can name: the ones with a card, and any that was ever played."""
    with open(S.MODE_ELEMENTS_PATH, encoding="utf-8") as f:
        cards = json.load(f).get("cards") or []
    return sorted(set(cards) | {m["mode"] for m in matches if isinstance(m["mode"], str) and MODE.match(m["mode"])})


def parameters(q, game="cosmic-shore"):
    """The checked question from the address. Raises Invalid with the reason."""
    what, shape = q.get("what") or "together", q.get("shape") or "2v2"
    build = q.get("build") or "release"
    mode, device = q.get("mode") or None, q.get("device") or "all"
    if game == "website":
        raise S.Invalid("the website has no matches")
    if game == "tumult" and (what == "together" or mode):
        raise S.Invalid("Windrift does not say who played with whom, and its modes cannot be chosen")
    if mode and not MODE.match(mode):
        raise S.Invalid("mode must be the name of a game mode")
    if device != "all" and device not in S.DEVICE_GROUPS:
        raise S.Invalid(f"device must be all or one of {list(S.DEVICE_GROUPS)}")
    if what not in WHAT:
        raise S.Invalid(f"what must be one of {list(WHAT)}")
    if shape not in SHAPES:
        raise S.Invalid(f"shape must be one of {list(SHAPES)}")
    if build != "all" and build not in S.BUILD_KINDS:
        raise S.Invalid(f"build must be all or one of {list(S.BUILD_KINDS)}")
    times, since = q.get("times") or "5", q.get("since") or "0"
    if not (times.isascii() and times.isdigit() and len(times) < 9 and 1 <= int(times) <= MAX_TIMES):
        raise S.Invalid(f"times must be a whole number from 1 to {MAX_TIMES}")
    if not (since.isascii() and since.isdigit() and len(since) < 15):
        raise S.Invalid("since must be a time in Unix milliseconds")
    return {"what": what, "shape": shape, "times": int(times), "build": build,
            "mode": S.mode_renames().get(mode, mode), "device": device,
            "finished": (q.get("finished") or "1") != "0", "since": int(since)}


class Matches:
    """The matches, read again only when an event was stored or a player erased: the Atlas asks every five minutes for
    each milestone that is not reached yet, and most of the time nothing has happened."""

    def __init__(self):
        self.lock = threading.Lock()
        self.kept = {}

    def of(self, name, reader, game):
        stamp = reader.execute("SELECT (SELECT MAX(id) FROM events), (SELECT MIN(id) FROM events), "
                               "(SELECT MAX(id) FROM erasures)").fetchone()
        stamp = tuple(stamp)
        with self.lock:
            hit = self.kept.get(name)
            if not hit or hit[0] != stamp:
                hit = self.kept[name] = (stamp, read_matches(reader, game))
            return hit[1]


MATCHES = Matches()


def milestone(name, reader, q, game="cosmic-shore"):
    """The page: `name` tells one store's matches from another's. `modes` comes only when asked for (modes=1)."""
    asked = parameters(q, game)
    matches = MATCHES.of(name, reader, game)
    more = {"modes": modes(matches)} if q.get("modes") == "1" and game == "cosmic-shore" else {}
    return {**measure(matches, **asked), **more, "checked_ms": S.now_ms()}
