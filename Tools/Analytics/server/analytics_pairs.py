"""The coop pair ladder (Garrett, 2026-12-03): the same two people climbing one game's AI levels together.

    A pair      exactly two humans, the same two, on one team against the AI (setup teams_vs_ai, 2 humans).
    A ladder    one game mode's AI levels in order: Easy, Medium, Hard, Legendary.
    A step      at each level: played together, finished together, beat it together (the team won).
    Climbing    a level counts only once the same pair has beaten the level below in the same game; matches at a
                level before that are kept in the totals but are not on the ladder.
    Builds      every build counts ('*'), and each build kind has its own ladder too.

Two halves, so player ids never reach aggregates.db:
    rebuild(store)      the nightly job: events.db's pair_ladder, one row per (build, pair, game, level) WITH both
                        player ids, rebuilt from the raw events. Erasure deletes a player's rows at once.
    summarise(raw, out) every aggregates rebuild: pair_ladder_steps and pair_ladder_unlevelled, counts and first days
                        only, which the console's Coop ladder page and the Ask box read.

Standard library only.
"""
import json

import analytics_store as S

LEVELS = ("Easy", "Medium", "Hard", "Legendary")
STEPS = ("played", "finished", "won")
NO_LEVEL = "none"            # a pair match no event of which named a single AI level (older guests, Mixed opponents)
ALL_BUILDS = "*"

def level_of(name):
    """'Easy' .. 'Legendary' (any case) to its canonical name, else None (Mixed, a number, nothing)."""
    low = str(name or "").strip().lower()
    return next((lv for lv in LEVELS if lv.lower() == low), None)


def _ids(value):
    """player_ids as Froglet Analytics stores it (a real array) or as UGS sends it (comma-joined)."""
    if isinstance(value, str):
        value = value.split(",")
    if not isinstance(value, list):
        return set()
    return {str(v).strip() for v in value if isinstance(v, (str, int)) and str(v).strip()}


def pair_matches(reader):
    """Every coop pair match in events.db: dicts of pair (a, b), game_mode, level (None: not named), start_ms,
    finished, won, build_kind. A match qualifies when every game_started of it says two humans on one team against
    the AI. The pair is the senders' ids, with player_ids filling in a partner whose events never arrived."""
    matches = {}
    for event, distinct_id, match_id, ts, build, props in reader.execute(
            "SELECT event, distinct_id, match_id, ts_ms, build_kind, props FROM events WHERE match_id IS NOT NULL "
            "AND match_id <> '' AND event IN ('game_started', 'game_completed', 'match_abandoned') ORDER BY ts_ms"):
        m = matches.setdefault(match_id, {"starts": {}, "dones": {}, "quits": {}})
        bucket = {"game_started": "starts", "game_completed": "dones", "match_abandoned": "quits"}[event]
        m[bucket].setdefault(distinct_id, (ts, build, json.loads(props)))
    out = []
    for match_id, m in matches.items():
        starts = m["starts"]
        if not starts:
            continue
        coop = all(S.setup_of(p)[0] == "teams_vs_ai" and S.as_int(p.get("player_count_human")) == 2
                   for _, _, p in starts.values())
        if not coop:
            continue
        senders = set(starts)
        listed = set()
        for _, _, p in starts.values():
            listed |= _ids(p.get("player_ids"))
        pair = next((ids for ids in (senders | listed, listed, senders) if len(ids) == 2), None)
        if pair is None:
            continue
        first = min(starts.values(), key=lambda s: s[0])
        named = S.difficulty_of(*[d[2] for d in m["dones"].values()], *[q[2] for q in m["quits"].values()],
                                *[s[2] for s in starts.values()])
        finished = bool(m["dones"]) and all(d in m["dones"] for d in senders)
        won = finished and any(d[2].get("player_won") in (True, "true", "True", 1) for d in m["dones"].values())
        out.append({"match_id": match_id, "pair": tuple(sorted(pair)), "build_kind": first[1],
                    "game_mode": S.canonical_mode(first[2]).get("game_mode") or "unknown",
                    "level": level_of(named), "start_ms": first[0], "finished": finished, "won": won})
    return out


def ladder_rows(found):
    """pair_ladder rows from pair_matches: for each build scope ('*' and every build kind), pair and game, one row per
    level the pair touched (plus one 'none' row for matches with no level)."""
    rows = []
    for scope in (ALL_BUILDS,) + tuple(sorted({f["build_kind"] for f in found})):
        groups = {}
        for f in found:
            if scope == ALL_BUILDS or f["build_kind"] == scope:
                groups.setdefault((f["pair"], f["game_mode"]), []).append(f)
        for (pair, mode), plays in sorted(groups.items()):
            plays.sort(key=lambda f: f["start_ms"])
            unlocked = 0                                   # Easy is open from the start
            for rank, level in enumerate(LEVELS, 1):
                at = [f for f in plays if f["level"] == level]
                on = [f for f in at if unlocked is not None and f["start_ms"] >= unlocked]
                fin = [f for f in on if f["finished"]]
                won = [f for f in on if f["won"]]
                if at:
                    rows.append((scope, mode, level, rank, pair[0], pair[1], len(at),
                                 sum(1 for f in at if f["finished"]), sum(1 for f in at if f["won"]),
                                 len(on), len(fin), len(won), unlocked,
                                 on[0]["start_ms"] if on else None, fin[0]["start_ms"] if fin else None,
                                 won[0]["start_ms"] if won else None,
                                 ",".join(sorted({f["build_kind"] for f in at})), at[0]["start_ms"]))
                unlocked = won[0]["start_ms"] + 1 if won else None   # the next level opens after the first win
            loose = [f for f in plays if f["level"] is None]
            if loose:
                rows.append((scope, mode, NO_LEVEL, 0, pair[0], pair[1], len(loose),
                             sum(1 for f in loose if f["finished"]), sum(1 for f in loose if f["won"]),
                             0, 0, 0, None, None, None, None, ",".join(sorted({f["build_kind"] for f in loose})),
                             loose[0]["start_ms"]))
    return rows


def rebuild(store):
    """The nightly job: replace events.db's pair_ladder from the raw events. Returns the number of pair matches."""
    reader = store._read()
    try:
        found = pair_matches(reader)
    finally:
        reader.close()
    rows = ladder_rows(found)
    with store.lock:
        store.db.execute("DELETE FROM pair_ladder")
        store.db.executemany(f"INSERT INTO pair_ladder VALUES({','.join('?' * 18)})", rows)
        store.db.commit()
    store.mark_job("pair_ladder", f"{len(found)} coop pair matches, {len({f['pair'] for f in found})} pairs")
    return len(found)


def summarise(reader, out):
    """aggregates.db's pair_ladder_steps and pair_ladder_unlevelled from events.db's pair_ladder (counts only)."""
    if not reader.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='pair_ladder'").fetchone():
        return
    steps = {}           # (scope, mode, rank, step_rank) -> [pairs, matches, first_ms]
    best = {}            # (scope, mode, pair) -> (rank, step_rank)
    loose = {}           # (scope, mode) -> [matches, pairs]
    totals = {}          # scope -> [pairs, matches]
    for (scope, mode, level, rank, a, b, played, lplayed, lfin, lwon, fp, ff, fw, first) in reader.execute(
            "SELECT build_kind, game_mode, ai_level, level_rank, player_a, player_b, played, ladder_played, "
            "ladder_finished, ladder_won, first_played_ms, first_finished_ms, first_won_ms, first_ms FROM pair_ladder"):
        entry = totals.setdefault(scope, [set(), 0, first])
        entry[0].add((a, b))
        entry[1] += played
        entry[2] = min(entry[2], first)
        if level == NO_LEVEL:
            entry = loose.setdefault((scope, mode), [0, 0])
            entry[0] += played
            entry[1] += 1
            continue
        for step_rank, (count, first) in enumerate(((lplayed, fp), (lfin, ff), (lwon, fw)), 1):
            if not count:
                continue
            entry = steps.setdefault((scope, mode, rank, step_rank), [0, 0, None])
            entry[0] += 1
            entry[1] += count
            entry[2] = first if entry[2] is None else min(entry[2], first)
            key = (scope, mode, (a, b))
            best[key] = max(best.get(key, (0, 0)), (rank, step_rank))
    standing = {}
    for (scope, mode, _), (rank, step_rank) in best.items():
        standing[(scope, mode, rank, step_rank)] = standing.get((scope, mode, rank, step_rank), 0) + 1
    out.executemany("INSERT INTO pair_ladder_steps VALUES(?,?,?,?,?,?,?,?,?,?)", [
        (scope, mode, LEVELS[rank - 1], rank, STEPS[step_rank - 1], step_rank, v[0],
         standing.get((scope, mode, rank, step_rank), 0), v[1], S.day_of(v[2]))
        for (scope, mode, rank, step_rank), v in sorted(steps.items())])
    out.executemany("INSERT INTO pair_ladder_totals VALUES(?,?,?,?)",
                    [(scope, len(v[0]), v[1], S.day_of(v[2])) for scope, v in sorted(totals.items())])
    out.executemany("INSERT INTO pair_ladder_unlevelled VALUES(?,?,?,?)",
                    [(scope, mode, v[0], v[1]) for (scope, mode), v in sorted(loose.items())])
