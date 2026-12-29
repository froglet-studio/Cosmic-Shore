#!/usr/bin/env python3
"""The footage quality loop: critique a video, find what fails, try one change, critique again, keep what helped.

    python3 Tools/Build/footage_loop/loop.py init ROOT --video V [--bpm 123]   # iteration 000 = the video as it is
    python3 Tools/Build/footage_loop/loop.py next ROOT                         # what to do now (start here)
    python3 Tools/Build/footage_loop/loop.py score ROOT [ITER]                 # criteria pass/fail + score
    python3 Tools/Build/footage_loop/loop.py detect ROOT                       # the open problems, ranked
    python3 Tools/Build/footage_loop/loop.py propose ROOT [--n 3] [--can cut,shoot,look]
    python3 Tools/Build/footage_loop/loop.py try ROOT LEVER [--variant N]      # run one experiment
    python3 Tools/Build/footage_loop/loop.py decide ROOT EXP                   # keep it or revert it, from evidence
    python3 Tools/Build/footage_loop/loop.py add-footage ROOT CLIP [--exp EXP] # a re-shoot joins the shot pool
    python3 Tools/Build/footage_loop/loop.py void ROOT EXP --why "..."         # a broken run is no evidence
    python3 Tools/Build/footage_loop/loop.py reject ROOT EXP --why "..."       # footage failed on inspection
    python3 Tools/Build/footage_loop/loop.py status ROOT                       # write ROOT/board.md
    python3 Tools/Build/footage_loop/loop.py --self-test

One turn of the loop (Docs/FootageLoop/README.md):
1. SCORE the best iteration: measure.py for the measured criteria, a critic for the judged ones (judge.py packet).
2. DETECT: every failing criterion, how far it is from passing, which shots fail it, how long it has been failing,
   and whether the cheap layers are used up for it (then it needs a re-shoot, then a change to the game).
3. PROPOSE: levers (levers.json) that target the worst failures, ranked by expected gain per cost, where the
   expected gain uses what the ledger has seen each lever do so far (a Beta posterior over its prior).
4. TRY one lever on top of the current best recipe. A cut lever renders a new iteration here; a shoot lever writes
   a shoot request for the Unity trailer director on Gbox; a look lever writes a task for the game.
5. CRITIQUE the result: measure it, judge it blind to the hypothesis, and compare it blind with the best (pairs).
6. DECIDE: keep only if no guard trips (sharpness, banding, clipping), no gate that passed now fails, the blind
   comparison does not call it cheaper, and the score or the targeted criteria went up. Kept changes join the
   recipe, so the next experiment starts from them: improvements compound, and a rejected variant is not retried.

Everything is written down: ROOT/ledger.json has every experiment's hypothesis, evidence and verdict, and
ROOT/board.md shows the score trend, the open problems and what was learned.
"""
import argparse
import copy
import datetime
import json
import math
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import measure  # noqa: E402
import judge  # noqa: E402
import cut as cutter  # noqa: E402


# ---------------------------------------------------------------- files


# Judged credit is steep: "close, with visible cheap tells" (2) is far from shipped (3). Linear credit let a reel full
# of 2s score 80+ while Garrett called it "far from the quality we need" (2026-12-13).
FINISH_KEYS = {"sfx", "sfx_gain", "climax_freeze", "hole_s", "hitstop", "card_logo", "loudnorm", "deband", "grain"}
STEEP = {0: 0.0, 1: 0.1, 2: 0.35, 3: 1.0}

def jload(p, default=None):
    return json.load(open(p)) if os.path.exists(p) else default


def jsave(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    json.dump(d, open(tmp, "w"), indent=1)
    os.replace(tmp, p)


def criteria(root=None):
    return judge.load_criteria(root)


def levers():
    return {lv["id"]: lv for lv in json.load(open(os.path.join(HERE, "levers.json")))["levers"]}


def it_dir(root, it):
    return os.path.join(root, "iterations", it)


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


# ---------------------------------------------------------------- scoring

def gap_of(c, v, slot):
    """0 when the criterion passes, else how far it is from passing, relative to its threshold."""
    op, thr = c["op"], c.get("threshold")
    if v is None:
        return None
    if op == ">=":
        return max(0.0, (thr - v) / max(abs(thr), c.get("scale", 1e-6)))
    if op == "<=":
        return max(0.0, (v - thr) / max(abs(thr), c.get("scale", 1.0)))
    if op == "between":
        lo, hi = thr
        return max(0.0, (lo - v) / (hi - lo), (v - hi) / (hi - lo))
    if op == "slot":
        lo, hi = slot["duration_s"]
        return max(0.0, (lo - v) / lo, (v - hi) / hi)
    return 0.0


def score(root, it):
    d = it_dir(root, it)
    m = jload(os.path.join(d, "measure.json"))
    j = jload(os.path.join(d, "judgments.json"))
    cr = criteria(root)
    rows, num, den = [], 0.0, 0.0
    for c in cr["criteria"]:
        row = {"id": c["id"], "kind": c["kind"], "gate": c.get("gate", False), "guard": c.get("guard", False),
               "weight": c["weight"]}
        if c["kind"] == "recipe":                       # a fact of the cut itself, e.g. does it carry game SFX
            rc = jload(os.path.join(d, "recipe.json")) or {}
            v = 1.0 if rc.get("cut", {}).get(c["key"]) else 0.0
            row.update(value=v, gap=1.0 - v, credit=v, **{"pass": v >= 1.0})
        elif c["kind"] == "measured":
            v = m["metrics"].get(c["metric"])
            row["value"] = v
            if c.get("guard"):
                rows.append(row)
                continue
            g = gap_of(c, v, cr["slot"])
            row["gap"] = None if g is None else round(g, 3)
            row["pass"] = None if g is None else g == 0
            row["credit"] = 0.0 if g is None else max(0.0, 1 - g)
        else:
            if not j:
                row.update(value=None, gap=None, **{"pass": None}, credit=None)
                rows.append(row)
                continue
            if c.get("per_shot"):
                vals = [v for v in j.get("per_shot", {}).get(c["id"], {}).values() if v is not None]
                v = sum(vals) / len(vals) if vals else None
                low = [k for k, x in j.get("per_shot", {}).get(c["id"], {}).items() if x is not None and x < 2]
                row["failing_shots"] = low
                ok = v is not None and v >= 2 and (min(vals) >= 1)
                cr_v = sum(STEEP[int(round(x))] for x in vals) / len(vals) if vals else None
            else:
                v = j.get("scores", {}).get(c["id"])
                ok = v is not None and v >= 2
                cr_v = None if v is None else STEEP[int(round(v))]
            row["value"] = None if v is None else round(v, 2)
            row["pass"] = ok
            row["gap"] = None if v is None else round(max(0.0, (2 - v) / 2), 3) if not ok else 0.0
            row["credit"] = 0.0 if v is None else cr_v
            row["at_bar"] = v is not None and v >= 3 and (not c.get("per_shot") or min(vals) >= 3)
            row["evidence"] = j.get("evidence", {}).get(c["id"], "")
        if row.get("credit") is not None and c["weight"]:
            num += c["weight"] * row["credit"]
            den += c["weight"]
        rows.append(row)
    measured_only = j is None
    gates = [r for r in rows if r["gate"] and r.get("pass") is not None]
    s = {"iteration": it, "score": round(100 * num / den, 1) if den else None, "measured_only": measured_only,
         "gates_passed": sum(1 for r in gates if r["pass"]), "gates_total": sum(1 for r in rows if r["gate"]),
         "ready": (not measured_only) and all(r["pass"] for r in gates) and len(gates) == sum(1 for r in rows if r["gate"]),
         "criteria": rows, "tells": (j or {}).get("tells", [])}
    s["ready"] = s["ready"] and (s["score"] or 0) >= cr["pass_score"]
    # A reel that does not tell the game's story is capped, however clean its frames (Garrett 2026-12-14: squirrels
    # flying past prisms, then rhinos doing the same, are "not even close"). Story 0 caps at 20, story 1 at 35.
    story = next((r.get("value") for r in rows if r["id"] == "j_game_story"), None)
    if story is not None and s["score"] is not None and story < 2:
        s["story_cap"] = 20.0 if story < 1 else 35.0
        s["score"] = min(s["score"], s["story_cap"])
    # The ship bar: every judged test at 3 and every gate passing. Reported first, before any score, so a reel is
    # read by how far it is from a shipped trailer, not by how much it beat our own last reel (Garrett 2026-12-13).
    gaps = [r for r in rows if not r.get("guard") and r.get("pass") is not None
            and ((r["kind"] == "judged" and not r.get("at_bar")) or (r["gate"] and not r["pass"]))]
    gaps.sort(key=lambda r: (-r["weight"], r.get("value") if r.get("value") is not None else 0))
    s["bar_gaps"] = [{"id": r["id"], "value": r.get("value"), "weight": r["weight"]} for r in gaps]
    s["at_bar"] = (not measured_only) and not gaps
    s["ready"] = s["ready"] and s["at_bar"]
    jsave(os.path.join(d, "score.json"), s)
    return s


# ---------------------------------------------------------------- state

def state(root):
    return jload(os.path.join(root, "state.json"))


def save_state(root, st):
    jsave(os.path.join(root, "state.json"), st)


def ledger(root):
    return jload(os.path.join(root, "ledger.json"), [])


def save_ledger(root, lg):
    jsave(os.path.join(root, "ledger.json"), lg)


def music_phase(video, bpm, cuts):
    """Bar phase of the original cut points (cuts were made on bars), so re-cuts keep landing on them."""
    bar = 240.0 / bpm
    if not cuts:
        return 0.0
    best, best_err = 0.0, 1e9
    for i in range(400):
        p = bar * i / 400
        err = sum(min((c - p) % bar, bar - (c - p) % bar) ** 2 for c in cuts)
        if err < best_err:
            best, best_err = p, err
    return round(best, 3)


def shots_to_pool(m, prefix, src):
    out = []
    for s in m["shots"]:
        f = [(s["focal_first"][0] + s["focal_last"][0]) / 2, (s["focal_first"][1] + s["focal_last"][1]) / 2]
        out.append({"id": f"{prefix}-s{s['index']:02d}", "src": src, "start": s["start"], "end": s["end"],
                    "kind": s.get("kind", "gameplay"), "order": s["index"], "motion": s["motion"],
                    "empty_share": s["empty_share"], "subject_area": s["subject_area"], "focal": f})
    return out


def cmd_init(root, video, bpm):
    if state(root):
        raise SystemExit(f"{root} already has a loop; use `next`")
    d = it_dir(root, "000")
    os.makedirs(d, exist_ok=True)
    src = os.path.join(root, "source", os.path.basename(video))
    os.makedirs(os.path.dirname(src), exist_ok=True)
    if not os.path.exists(src):
        shutil.copy2(video, src)
    m = measure.measure(src, stills_dir=os.path.join(d, "stills"))
    jsave(os.path.join(d, "measure.json"), m)
    pool = {"shots": shots_to_pool(m, "000", src)}
    jsave(os.path.join(root, "pool.json"), pool)
    recipe = {"music": {"source": src, "bpm": bpm, "phase_s": music_phase(src, bpm, m["cuts"]),
                        "duration_s": m["metrics"]["duration_s"]},
              "cut": {}, "shoot": {}, "look": {}, "active": []}
    jsave(os.path.join(root, "recipe.json"), recipe)
    jsave(os.path.join(d, "recipe.json"), recipe)
    save_state(root, {"created": now(), "best": "000", "next_iter": 1, "iterations": ["000"],
                      "history": [{"iteration": "000", "at": now(), "note": "baseline: the video as it is"}]})
    save_ledger(root, [])
    judge.packet(d)
    score(root, "000")
    print(f"iteration 000 measured. Judge it: read {d}/judge/prompt.md and its sheets, write {d}/judgments.json")


# ---------------------------------------------------------------- detect

def history_of(root, cid):
    st = state(root)
    out = []
    for it in st["iterations"]:
        s = jload(os.path.join(it_dir(root, it), "score.json"))
        if s:
            r = next((r for r in s["criteria"] if r["id"] == cid), None)
            if r and r.get("pass") is not None:
                out.append(r["pass"])
    return out


def lever_record(lg):
    """For each lever: kept and rejected counts, and which variants were rejected."""
    rec = {}
    for e in lg:
        if e.get("verdict") not in ("kept", "rejected"):
            continue
        r = rec.setdefault(e["lever"], {"kept": 0, "rejected": 0, "rejected_variants": set(), "kept_variants": set()})
        r[e["verdict"]] += 1
        (r["kept_variants"] if e["verdict"] == "kept" else r["rejected_variants"]).add(e["variant"])
    return rec


def available_variants(lv, rec):
    r = rec.get(lv["id"], {"rejected_variants": set(), "kept_variants": set()})
    out = [i for i in range(len(lv["variants"])) if i not in r["rejected_variants"] and i not in r["kept_variants"]]
    if lv.get("escalating") and r["rejected_variants"]:
        out = [i for i in out if i < min(r["rejected_variants"])]
    return out


def detect(root):
    st = state(root)
    s = jload(os.path.join(it_dir(root, st["best"]), "score.json")) or score(root, st["best"])
    m = jload(os.path.join(it_dir(root, st["best"]), "measure.json"))
    lv, rec = levers(), lever_record(ledger(root))
    probs = []
    for r in s["criteria"]:
        if r.get("guard") or r.get("pass") in (None, True):
            continue
        hist = history_of(root, r["id"])
        streak = 0
        for p in reversed(hist):
            if p:
                break
            streak += 1
        by_layer = {"cut": [], "shoot": [], "look": []}
        for l in lv.values():
            if r["id"] in l["targets"] and available_variants(l, rec) and l["id"] not in [a["id"] for a in
                                                                                         jload(os.path.join(root, "recipe.json"))["active"]]:
                by_layer[l["layer"]].append(l["id"])
        need = "cut" if by_layer["cut"] else "shoot" if by_layer["shoot"] else "look" if by_layer["look"] else "new lever"
        shots = r.get("failing_shots", [])
        if r["id"] == "no_empty_space":
            shots = [str(x["index"]) for x in m["shots"] if x.get("kind") != "card" and x["empty_frames"] > 0.3]
        if r["id"] == "subject_size":
            shots = [str(x["index"]) for x in m["shots"] if x.get("kind") != "card" and x["subject_area"] < 0.02]
        probs.append({"criterion": r["id"], "gate": r["gate"], "weight": r["weight"], "value": r["value"],
                      "gap": r["gap"], "priority": round(r["weight"] * min(1.0, r["gap"] or 0) * (1.5 if r["gate"] else 1), 3),
                      "failing_for": streak, "ongoing": streak >= 3, "shots": shots, "next_layer": need,
                      "levers": by_layer, "evidence": r.get("evidence", "")})
    probs.sort(key=lambda p: -p["priority"])
    tells = {}
    for t in s.get("tells", []):
        tells.setdefault(t.get("tell", "?"), []).append(t.get("shot"))
    return {"iteration": st["best"], "score": s["score"], "problems": probs, "tells": tells}


# ---------------------------------------------------------------- propose

def propose(root, n=3, can=("cut", "shoot", "look")):
    det = detect(root)
    lv, rec = levers(), lever_record(ledger(root))
    active = {a["id"] for a in jload(os.path.join(root, "recipe.json"))["active"]}
    pending = {e["lever"] for e in ledger(root) if e.get("verdict") in ("running", "awaiting-footage", "awaiting-look")}
    gain = {p["criterion"]: p["priority"] for p in det["problems"]}
    out = []
    for l in lv.values():
        if l["layer"] not in can or l["id"] in active or l["id"] in pending:
            continue
        vs = available_variants(l, rec)
        if not vs:
            continue
        g = sum(gain.get(t, 0) for t in l["targets"])
        if g <= 0:
            continue
        r = rec.get(l["id"], {"kept": 0, "rejected": 0})
        a, b = 1 + 2 * l["prior"] + r["kept"], 1 + 2 * (1 - l["prior"]) + r["rejected"]
        p = a / (a + b)
        out.append({"lever": l["id"], "variant": vs[0], "layer": l["layer"], "expected": round(g * p / l["cost"], 3),
                    "p_help": round(p, 2), "targets": [t for t in l["targets"] if t in gain],
                    "risks": l.get("risks", []), "hypothesis": l["hypothesis"]})
    out.sort(key=lambda x: -x["expected"])
    return out[:n]


# ---------------------------------------------------------------- try

def new_iter(root, st):
    it = f"{st['next_iter']:03d}"
    st["next_iter"] += 1
    st["iterations"].append(it)
    save_state(root, st)
    return it


def learn_shot_scores(root, pool):
    """Every judged iteration, kept or rejected, scored the shots it cut; the latest one-second score per pool shot
    wins, and so do the elements it saw. Before 2026-12-12 only the best iteration fed the pool, so a shot the critic marked weak in two rejected cuts
    (three specks on a void) kept its old 2 and was cast again, and sank the next experiment."""
    st = state(root)
    by = {s["id"]: s for s in pool["shots"]}
    for it in st.get("iterations", []):
        d = it_dir(root, it)
        j, sj = jload(os.path.join(d, "judgments.json")), jload(os.path.join(d, "shots.json"))
        if not j or not sj:
            continue
        ids = [s.get("pool_id") for s in sj["shots"]]
        for k, els in j.get("elements", {}).items():          # what the critic saw, not what the shot was meant to be
            if int(k) < len(ids) and ids[int(k)] in by:
                by[ids[int(k)]]["elements"] = els
        for k, v in j.get("per_shot", {}).get("j_one_second", {}).items():
            if v is not None and int(k) < len(ids) and ids[int(k)] in by:
                by[ids[int(k)]].setdefault("judged", {})["j_one_second"] = v


def sync_judged(root):
    """Copy the critic's per-shot scores from the best iteration onto the pool shots they came from, so cut levers
    can pick shots by what the critic saw, not only by what the measurement saw."""
    st = state(root)
    d = it_dir(root, st["best"])
    j = jload(os.path.join(d, "judgments.json"))
    if not j:
        return
    sj = jload(os.path.join(d, "shots.json"))
    ids = [s["pool_id"] for s in sj["shots"]] if sj else [f"000-s{s['index']:02d}" for s in
                                                          jload(os.path.join(d, "measure.json"))["shots"]]
    pool = jload(os.path.join(root, "pool.json"))
    rejected = {e["id"] for e in ledger(root) if e.get("verdict") in ("rejected", "void")}
    for s in pool["shots"]:
        s["use"] = s.get("use", True) and s.get("from_exp") not in rejected   # rejected re-shoots stay out, also
        # those a base loop rejected: experiment ids are per loop, so a copied pool keeps its own verdicts
    by = {s["id"]: s for s in pool["shots"]}
    for key in ("elements", "tags"):
        for k, els in j.get(key, {}).items():
            if int(k) < len(ids) and ids[int(k)] in by:
                by[ids[int(k)]][key] = els
    for cid, per in j.get("per_shot", {}).items():
        for k, v in per.items():
            if v is not None and int(k) < len(ids) and ids[int(k)] in by:
                by[ids[int(k)]].setdefault("judged", {})[cid] = v
    learn_shot_scores(root, pool)
    jsave(os.path.join(root, "pool.json"), pool)


def cmd_try(root, lever_id, variant=None):
    st, lv = state(root), levers()
    l = lv[lever_id]
    rec = lever_record(ledger(root))
    vs = available_variants(l, rec)
    variant = vs[0] if variant is None else variant
    best_recipe = jload(os.path.join(root, "recipe.json"))
    rcp = copy.deepcopy(best_recipe)
    rcp.pop("pinned", None)              # a pinned cast belongs to the finishing experiment that set it, never to the next
    rcp[l["layer"]].update(copy.deepcopy(l["variants"][variant]))
    rcp["active"] = [a for a in rcp["active"] if a["id"] != lever_id] + [{"id": lever_id, "variant": variant}]
    lg = ledger(root)
    exp = f"E{len(lg) + 1:03d}"
    e = {"id": exp, "lever": lever_id, "variant": variant, "layer": l["layer"], "base": st["best"],
         "hypothesis": l["hypothesis"], "targets": l["targets"], "risks": l.get("risks", []),
         "change": l["variants"][variant], "started": now()}
    if l["layer"] == "cut":
        sync_judged(root)
        it = new_iter(root, st)
        d = it_dir(root, it)
        if set(l["variants"][variant]) <= FINISH_KEYS:
            # a finishing lever (sound, freeze, hit-stop, card look) keeps the best cut's shots exactly, so the
            # comparison tests the lever and not a recast (2026-12-13: a logo card was rejected for a recast middle)
            sj = jload(os.path.join(it_dir(root, st["best"]), "shots.json"))
            if sj:
                rcp["pinned"] = [x for x in sj["shots"] if x["kind"] != "card"]
        jsave(os.path.join(d, "recipe.json"), rcp)
        video = cutter.render(jload(os.path.join(root, "pool.json")), rcp, d)
        m = measure.measure(video, os.path.join(d, "shots.json"), os.path.join(d, "stills"))
        jsave(os.path.join(d, "measure.json"), m)
        score(root, it)
        judge.packet(d)
        pair_dir = os.path.join(root, "experiments", exp, "pair")
        judge.pair(it_dir(root, st["best"]), d, pair_dir)
        e.update(iteration=it, verdict="running", pair=pair_dir)
        msg = (f"{exp} rendered as iteration {it}. Critique it: (1) {d}/judge/prompt.md -> {d}/judgments.json, "
               f"(2) {pair_dir}/prompt.md -> {pair_dir}/answers.json (blind), then `decide {exp}`.")
    else:
        req = os.path.join(root, "experiments", exp, f"{l['layer']}-request.md")
        det = detect(root)
        lines = [f"# {exp}: {lever_id} ({l['layer']})", "", l["hypothesis"], "",
                 f"Change: {json.dumps(l['variants'][variant])}", "",
                 "Problems it should move (from the best iteration):", ""]
        for p in det["problems"]:
            if p["criterion"] in l["targets"]:
                lines.append(f"- {p['criterion']}: value {p['value']}, failing for {p['failing_for']} iteration(s); "
                             f"shots {', '.join(p['shots']) or '-'}; {p['evidence']}")
        lines += ["", "Current shoot recipe (everything kept so far):", "", "```json",
                  json.dumps(rcp["shoot"], indent=1), "```", "",
                  "When the footage exists: `loop.py add-footage ROOT CLIP --exp " + exp + "` for each clip, then "
                  "`loop.py try ROOT <cut lever>` or `loop.py recut ROOT --exp " + exp + "` re-cuts with it."]
        os.makedirs(os.path.dirname(req), exist_ok=True)
        script = l["variants"][variant].get("script")
        if script:
            inbox = os.path.join(root, "experiments", exp, f"{exp.lower()}-{lever_id}.txt")
            open(inbox, "w").write("\n".join(x.replace("{name}", f"{exp.lower()}-{lever_id}") for x in script) + "\n")
            lines += ["", f"Director script (draft): `{inbox}`, dropped in the TrailerShoot inbox on Gbox. Encode each "
                      "take, then run measure.py on it and drop takes whose empty share is over 0.4 before adding them."]
        open(req, "w").write("\n".join(lines) + "\n")
        jsave(os.path.join(root, "experiments", exp, "recipe.json"), rcp)
        e.update(verdict="awaiting-footage" if l["layer"] == "shoot" else "awaiting-look", request=req)
        msg = f"{exp} needs {'Gbox footage' if l['layer'] == 'shoot' else 'a game change'}: {req}"
    lg.append(e)
    save_ledger(root, lg)
    print(msg)
    return e


def cmd_add_footage(root, clip, exp=None):
    """A clip (a re-shoot from Gbox) joins the pool; with --exp its shots are the experiment's new footage."""
    st = state(root)
    pool = jload(os.path.join(root, "pool.json"))
    dst = os.path.join(root, "source", os.path.basename(clip))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        shutil.copy2(clip, dst)
    m = measure.measure(dst)
    stem = os.path.splitext(os.path.basename(clip))[0]
    tag = f"{exp}:{stem}" if exp else stem                 # one id per clip, so two clips of one experiment never collide
    new = shots_to_pool(m, tag, dst)
    if any(s["id"] in {p["id"] for p in pool["shots"]} for s in new):
        raise SystemExit(f"{os.path.basename(clip)} is already in the pool")
    for s in new:
        s["kind"] = "gameplay"
        s["order"] = 100 + len(pool["shots"])
        s["from_exp"] = exp
        s["game_audio"] = cutter.has_audio(dst)     # a Gbox take's audio is the game's own sound (the SFX layer uses it)
    pool["shots"].extend(new)
    jsave(os.path.join(root, "pool.json"), pool)
    if exp:
        lg = ledger(root)
        for e in lg:
            if e["id"] == exp:
                e.setdefault("footage", []).append(dst)
        save_ledger(root, lg)
    print(f"{len(new)} shot(s) from {os.path.basename(clip)} joined the pool")


def cmd_recut(root, exp):
    """Render the best recipe over a pool that now holds an experiment's new footage; then critique and decide."""
    sync_judged(root)                    # the cast must see rejected footage and the critic's latest shot scores
    st = state(root)
    lg = ledger(root)
    e = next(x for x in lg if x["id"] == exp)
    rcp = jload(os.path.join(root, "experiments", exp, "recipe.json"))
    it = new_iter(root, st)
    d = it_dir(root, it)
    jsave(os.path.join(d, "recipe.json"), rcp)
    video = cutter.render(jload(os.path.join(root, "pool.json")), rcp, d)
    m = measure.measure(video, os.path.join(d, "shots.json"), os.path.join(d, "stills"))
    jsave(os.path.join(d, "measure.json"), m)
    score(root, it)
    judge.packet(d)
    pair_dir = os.path.join(root, "experiments", exp, "pair")
    judge.pair(it_dir(root, st["best"]), d, pair_dir)
    e.update(iteration=it, verdict="running", pair=pair_dir)
    save_ledger(root, lg)
    print(f"{exp} re-cut as iteration {it}; critique it, then `decide {exp}`")


# ---------------------------------------------------------------- decide


def guard_ratios(root, it):
    """Did processing cost picture quality? Each shot of the cut against the same moment of its source footage."""
    d = it_dir(root, it)
    sj = jload(os.path.join(d, "shots.json"))
    m = jload(os.path.join(d, "measure.json"))
    if not sj:
        return {}
    pool = {s["id"]: s for s in jload(os.path.join(root, "pool.json"))["shots"]}
    sh, bd, cl, bd_abs, cl_abs = [], [], [], [], []
    tmp = tempfile.mkdtemp(prefix="fl_guard_")
    for k, (cs, ms) in enumerate(zip(sj["shots"], m["shots"])):
        src = pool.get(cs["pool_id"])
        if not src:
            continue
        mid = (cs["start"] + cs["end"]) / 2
        rate = (cs["src_out"] - cs["src_in"]) / max(1e-6, cs["end"] - cs["start"])
        t_src = cs["src_in"] + (mid - cs["start"]) * rate
        png = os.path.join(tmp, f"src{k}.png")
        import subprocess
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t_src:.3f}", "-i", src["src"], "-frames:v", "1",
                        "-vf", "scale=1920:1080:flags=lanczos", png], check=True)
        a = measure.sharpness_banding_clip(measure.read_png_gray_rgb(png))
        b = (ms["sharpness"], ms["banding"], ms["clipped"])
        sh.append(b[0] / max(a[0], 1e-6))
        bd.append(b[1] / max(a[1], 1e-3))
        bd_abs.append(b[1] - a[1])
        cl.append(b[2] / max(a[2], 1e-4))
        cl_abs.append(b[2] - a[2])
    shutil.rmtree(tmp, ignore_errors=True)
    if not sh:
        return {}
    med = lambda xs: sorted(xs)[len(xs) // 2]
    return {"sharpness": round(med(sh), 3), "banding": round(med(bd), 3), "banding_abs": round(med(bd_abs), 4),
            "clipped": round(med(cl), 3), "clipped_abs": round(med(cl_abs), 4), "shots": len(sh)}


def cmd_decide(root, exp):
    st, lg = state(root), ledger(root)
    e = next(x for x in lg if x["id"] == exp)
    if e.get("verdict") != "running":
        raise SystemExit(f"{exp} is {e.get('verdict')}, nothing to decide")
    base, cand = e["base"], e["iteration"]
    for it in (base, cand):
        if not os.path.exists(os.path.join(it_dir(root, it), "judgments.json")):
            raise SystemExit(f"iteration {it} has no judgments.json yet (judge.py packet)")
        errs = judge.check(it_dir(root, it))
        if errs:
            raise SystemExit(f"iteration {it} judgments incomplete: {errs}")
    if not os.path.exists(os.path.join(e["pair"], "answers.json")):
        raise SystemExit(f"blind comparison not answered: {e['pair']}/prompt.md")
    pr = judge.pair_record(e["pair"])
    sa, sb = score(root, base), score(root, cand)
    ma = jload(os.path.join(it_dir(root, base), "measure.json"))["metrics"]
    mb = jload(os.path.join(it_dir(root, cand), "measure.json"))["metrics"]
    cr = {c["id"]: c for c in criteria(root)["criteria"]}
    reasons, vetoes = [], []
    g = guard_ratios(root, cand)
    e_guard = g
    lim = {c["metric"]: c["threshold"] for c in cr.values() if c.get("guard")}
    if g.get("sharpness") is not None and g["sharpness"] < 1 - lim["sharpness_median"]:
        vetoes.append(f"sharpness_guard: the picture kept {g['sharpness']:.2f} of the source's detail")
    if g.get("banding") is not None and g["banding"] > 1 + lim["banding_index"] and g["banding_abs"] > 0.05:
        vetoes.append(f"banding_guard: banding x{g['banding']:.2f} against the source")
    if g.get("clipped") is not None and g["clipped"] > 1 + lim["clipped_share"] and g["clipped_abs"] > 0.01:
        vetoes.append(f"crush_guard: clipped pixels x{g['clipped']:.2f} against the source")
    ra = {r["id"]: r for r in sa["criteria"]}
    rb = {r["id"]: r for r in sb["criteria"]}
    regressed = [cid for cid in ra if ra[cid].get("gate") and ra[cid].get("pass") and rb[cid].get("pass") is False]
    deltas = {}
    for cid in ra:
        a, b = ra[cid].get("credit"), rb[cid].get("credit")
        if a is not None and b is not None and abs(b - a) > 1e-3:
            deltas[cid] = round(b - a, 3)
    target_up = [t for t in e["targets"] if deltas.get(t, 0) > 0.02]
    dscore = round((sb["score"] or 0) - (sa["score"] or 0), 1)
    if vetoes:
        verdict, why = "rejected", "cheaper (guard): " + "; ".join(vetoes)
    elif pr["verdict"] == "cheaper":
        verdict, why = "rejected", f"cheaper (blind comparison preferred the old frames {pr['a_wins']}-{pr['b_wins']}): {pr['why']}"
    elif regressed:
        verdict, why = "rejected", "a passing gate now fails: " + ", ".join(regressed)
    elif dscore > 0 or (target_up and dscore >= 0):
        verdict, why = "kept", f"score {sa['score']} -> {sb['score']}; up: {', '.join(target_up) or 'overall'}"
    else:
        down = ", ".join(k for k, v in sorted(deltas.items(), key=lambda kv: kv[1]) if v < 0)
        verdict, why = "rejected", (f"no gain (score {sa['score']} -> {sb['score']}"
                                    + (f"; {', '.join(target_up)} rose but the rest fell" if target_up else ", targets unchanged")
                                    + (f"; down: {down}" if down else "") + ")")
    e.update(verdict=verdict, why=why, decided=now(), score_before=sa["score"], score_after=sb["score"],
             delta=dscore, deltas=deltas, pair_result=pr, vetoes=vetoes, guard=e_guard, regressed=regressed,
             gates_before=sa["gates_passed"], gates_after=sb["gates_passed"])
    if verdict == "kept":
        st["best"] = cand
        jsave(os.path.join(root, "recipe.json"), jload(os.path.join(it_dir(root, cand), "recipe.json")))
    st["history"].append({"iteration": cand, "at": now(), "note": f"{exp} {e['lever']} -> {verdict}"})
    save_state(root, st)
    save_ledger(root, lg)
    cmd_status(root)
    print(f"{exp} {verdict}: {why}")
    return e


def cmd_reject(root, exp, why):
    """A shoot or look experiment whose footage failed on inspection (the contact sheets show it cannot work) is
    rejected without a render: it is evidence against that variant."""
    st, lg = state(root), ledger(root)
    e = next(x for x in lg if x["id"] == exp)
    e.update(verdict="rejected", why=why, decided=now())
    st["history"].append({"iteration": e.get("iteration", "-"), "at": now(), "note": f"{exp} {e['lever']} -> rejected on inspection"})
    save_state(root, st)
    save_ledger(root, lg)
    print(f"{exp} rejected")


def cmd_void(root, exp, why):
    """A broken experiment (a render bug, the wrong footage) is voided: it is no evidence for or against its lever."""
    st, lg = state(root), ledger(root)
    e = next(x for x in lg if x["id"] == exp)
    e.update(verdict="void", why=why, decided=now())
    st["history"].append({"iteration": e.get("iteration", "-"), "at": now(), "note": f"{exp} voided: {why}"})
    save_state(root, st)
    save_ledger(root, lg)
    print(f"{exp} voided")


# ---------------------------------------------------------------- next / status

def cmd_next(root):
    st = state(root)
    if not st:
        return print(f"no loop at {root}: `init {root} --video V`")
    best = st["best"]
    if not os.path.exists(os.path.join(it_dir(root, best), "judgments.json")):
        return print(f"JUDGE iteration {best}: {it_dir(root, best)}/judge/prompt.md -> judgments.json")
    for e in ledger(root):
        if e.get("verdict") == "running":
            d = it_dir(root, e["iteration"])
            if not os.path.exists(os.path.join(d, "judgments.json")):
                return print(f"JUDGE iteration {e['iteration']} ({e['id']}): {d}/judge/prompt.md -> judgments.json")
            if not os.path.exists(os.path.join(e["pair"], "answers.json")):
                return print(f"COMPARE blind ({e['id']}): {e['pair']}/prompt.md -> answers.json")
            return print(f"DECIDE: loop.py decide {root} {e['id']}")
    s = score(root, best)
    if s["ready"]:
        print(f"READY: iteration {best} passes every gate with score {s['score']}. Show it.")
    props = propose(root, 3, ("cut",)) or propose(root, 3)
    waiting = [e for e in ledger(root) if e.get("verdict") in ("awaiting-footage", "awaiting-look")]
    for w in waiting:
        print(f"WAITING {w['id']} {w['lever']}: {w['request']}")
    if props:
        p = props[0]
        print(f"TRY: loop.py try {root} {p['lever']}   ({p['layer']}, expected {p['expected']}, "
              f"targets {', '.join(p['targets'])})")
    elif not waiting:
        print("No lever left for the open problems: add a lever to levers.json (a new idea), or start a look thread.")


def cmd_brief(root, tag_id, base=None):
    """Start (or re-point) a loop that sells one tagline. With --from BASE, the new loop starts from BASE's footage
    pool and its best recipe, so every tagline loop draws on the same footage and what the base loop learned."""
    tl = {t["id"]: t for t in json.load(open(os.path.join(HERE, "taglines.json")))["taglines"]}
    if tag_id not in tl:
        raise SystemExit(f"no tagline {tag_id}; have: {', '.join(tl)}")
    b = tl[tag_id]
    os.makedirs(root, exist_ok=True)
    jsave(os.path.join(root, "brief.json"), b)
    if state(root):
        rc = jload(os.path.join(root, "recipe.json"))
        rc["brief"] = {k: b[k] for k in ("id", "line", "beats", "pace", "slot", "cards") if k in b}
        rc["cut"].update(order="beats", card_text=b["line"])
        jsave(os.path.join(root, "recipe.json"), rc)
        print(f"{root} now sells {b['line']!r}; the next cut casts its beats; re-score with `score`")
        return
    if not base:
        raise SystemExit("a new tagline loop needs --from BASE_ROOT (a loop with a footage pool)")
    bst = state(base)
    pool = jload(os.path.join(base, "pool.json"))
    sync_judged(base)                          # the base's own verdicts decide which of its re-shoots are usable
    pool = jload(os.path.join(base, "pool.json"))
    pool["shots"] = [x for x in pool["shots"] if x.get("use", True)]   # a new loop never inherits rejected footage
    jsave(os.path.join(root, "pool.json"), pool)
    recipe = copy.deepcopy(jload(os.path.join(it_dir(base, bst["best"]), "recipe.json")))
    recipe["cut"].update(order="beats", card_text=b["line"])
    recipe["brief"] = {k: b[k] for k in ("id", "line", "beats", "pace", "slot", "cards") if k in b}
    recipe.setdefault("active", [])
    jsave(os.path.join(root, "recipe.json"), recipe)
    d = it_dir(root, "000")
    os.makedirs(d, exist_ok=True)
    jsave(os.path.join(d, "recipe.json"), recipe)
    cutter.render(pool, recipe, d)
    m = measure.measure(os.path.join(d, "cut.mp4"), shots_json=os.path.join(d, "shots.json"),
                        stills_dir=os.path.join(d, "stills"))
    jsave(os.path.join(d, "measure.json"), m)
    save_state(root, {"created": now(), "best": "000", "next_iter": 1, "iterations": ["000"], "base": base,
                      "history": [{"iteration": "000", "at": now(), "note": f"first cut for {b['line']!r} from {base}"}]})
    save_ledger(root, [])
    judge.packet(d)
    score(root, "000")
    print(f"{b['line']}: iteration 000 cut from {base}'s pool. Judge it: {d}/judge/prompt.md")


def cmd_pool_tags(root, apply=False):
    """The critic tags every usable pool shot (elements and shot tags), so a brief can cast shots it has never cut."""
    pool = jload(os.path.join(root, "pool.json"))
    pd = os.path.join(root, "pool-judge")
    if apply:
        t = jload(os.path.join(pd, "tags.json"))
        by = {s["id"]: s for s in pool["shots"]}
        for pid, v in t.items():
            if pid in by:
                by[pid]["elements"] = v.get("elements", by[pid].get("elements", []))
                by[pid]["tags"] = v.get("tags", [])
                if v.get("j_one_second") is not None:
                    by[pid].setdefault("judged", {})["j_one_second"] = v["j_one_second"]
        jsave(os.path.join(root, "pool.json"), pool)
        print(f"tagged {len(t)} pool shots")
        return
    print(judge.pool_packet(pool, pd))


def cmd_status(root):
    st, lg = state(root), ledger(root)
    lines = ["# Footage loop board", "", f"Updated {now()}. Best iteration: **{st['best']}**.", "",
             "## Score by iteration", "", "| iteration | score | gates | judged | note |", "|---|---|---|---|---|"]
    notes = {h["iteration"]: h["note"] for h in st["history"]}
    for it in st["iterations"]:
        s = jload(os.path.join(it_dir(root, it), "score.json"))
        if not s:
            continue
        mark = " (best)" if it == st["best"] else ""
        shown = "void" if "voided" in notes.get(it, "") else ("-" if s["measured_only"] else s["score"])
        lines.append(f"| {it}{mark} | {shown} | {s['gates_passed']}/{s['gates_total']} | "
                     f"{'no' if s['measured_only'] else 'yes'} | {notes.get(it, '')} |")
    det = detect(root)
    lines += ["", "## Open problems (best iteration)", "", "| criterion | gate | value | failing for | shots | next layer |",
              "|---|---|---|---|---|---|"]
    for p in det["problems"]:
        lines.append(f"| {p['criterion']} | {'yes' if p['gate'] else ''} | {p['value']} | {p['failing_for']}"
                     f"{' (ongoing)' if p['ongoing'] else ''} | {', '.join(p['shots'][:8])} | {p['next_layer']} |")
    lines += ["", "## Experiments", "", "| exp | lever | layer | verdict | score | blind B share | why |",
              "|---|---|---|---|---|---|---|"]
    for e in lg:
        pr = e.get("pair_result", {})
        lines.append(f"| {e['id']} | {e['lever']} v{e['variant']} | {e['layer']} | {e.get('verdict')} | "
                     f"{e.get('score_before', '')} -> {e.get('score_after', '')} | {pr.get('b_share', '')} | "
                     f"{e.get('why', e.get('request', ''))} |")
    rec = lever_record(lg)
    lines += ["", "## What the loop has learned", ""]
    for lid, r in sorted(rec.items()):
        lines.append(f"- {lid}: kept {r['kept']}, rejected {r['rejected']}")
    rcp = jload(os.path.join(root, "recipe.json"))
    lines += ["", "## Current recipe", "", "```json", json.dumps({k: rcp[k] for k in ("cut", "shoot", "look", "active")},
                                                                 indent=1), "```"]
    open(os.path.join(root, "board.md"), "w").write("\n".join(lines) + "\n")
    return os.path.join(root, "board.md")


# ---------------------------------------------------------------- self-test

def self_test():
    d = tempfile.mkdtemp(prefix="fl_loop_selftest_")
    v = os.path.join(d, "reel.mp4")
    flt = ("color=c=0x040406:s=640x360:d=4:r=30,format=yuv420p[a];testsrc2=s=640x360:d=4:r=30,format=yuv420p[b];"
           "mandelbrot=s=640x360:r=30,trim=duration=4,format=yuv420p[c];"
           "testsrc=s=640x360:d=4:r=30,format=yuv420p[e];color=c=0x303080:s=640x360:d=4:r=30,format=yuv420p[f];"
           "[a][b][c][e][f]concat=n=5:v=1:a=0[v];sine=f=440:d=20,volume=8[au]")
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", flt, "-map", "[v]", "-map", "[au]",
                    "-c:v", "libx264", "-c:a", "aac", v], check=True)
    root = os.path.join(d, "loop")
    cmd_init(root, v, 120)
    crit = criteria()

    def fake_judge(it, val):
        dd = it_dir(root, it)
        t = jload(os.path.join(dd, "judgments.template.json"))
        for k in t["scores"]:
            t["scores"][k] = val
        for k in t["per_shot"]:
            for s in t["per_shot"][k]:
                t["per_shot"][k][s] = val
        t["evidence"] = {k: "self-test" for k in t["evidence"]}
        jsave(os.path.join(dd, "judgments.json"), t)

    fake_judge("000", 1)
    props = propose(root, 5, ("cut",))
    assert props and props[0]["layer"] == "cut", props
    assert any(p["lever"] == "c_loudnorm" for p in props), props
    e = cmd_try(root, "c_loudnorm")
    fake_judge(e["iteration"], 1)
    key = jload(os.path.join(e["pair"], ".key.json"))
    jsave(os.path.join(e["pair"], "answers.json"),
          {"pairs": {str(p["pair"]): "=" for p in key["pairs"]}, "video": "="})
    r = cmd_decide(root, e["id"])
    assert r["verdict"] == "kept", r
    assert state(root)["best"] == e["iteration"]
    assert jload(os.path.join(root, "recipe.json"))["cut"].get("loudnorm")
    # a change the blind comparison calls cheaper is rejected even if the numbers rose
    e2 = cmd_try(root, "c_shorten_card")
    fake_judge(e2["iteration"], 1)
    key = jload(os.path.join(e2["pair"], ".key.json"))
    jsave(os.path.join(e2["pair"], "answers.json"),
          {"pairs": {str(p["pair"]): ("R" if p["left_is_b"] else "L") for p in key["pairs"]},
           "video": "Y" if key["x_is_b"] else "X", "why": "self-test"})
    r2 = cmd_decide(root, e2["id"])
    assert r2["verdict"] == "rejected" and "cheaper" in r2["why"], r2
    assert state(root)["best"] == e["iteration"]
    assert "c_shorten_card" not in [p["lever"] for p in propose(root, 20)], "a rejected single variant is retired"
    s = cmd_try(root, "s_fill_frame")
    assert s["verdict"] == "awaiting-footage" and os.path.exists(s["request"])
    assert os.path.exists(cmd_status(root))
    print("loop.py self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["init", "next", "score", "detect", "propose", "try", "decide",
                                               "add-footage", "recut", "status", "void", "reject", "brief",
                                               "pool-tags"])
    ap.add_argument("root", nargs="?")
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--video")
    ap.add_argument("--bpm", type=float, default=123.0)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--can", default="cut,shoot,look")
    ap.add_argument("--variant", type=int)
    ap.add_argument("--exp")
    ap.add_argument("--why", default="")
    ap.add_argument("--from", dest="base")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.cmd or not a.root:
        ap.error("a command and ROOT are needed")
    if a.cmd == "init":
        cmd_init(a.root, a.video, a.bpm)
    elif a.cmd == "next":
        cmd_next(a.root)
    elif a.cmd == "score":
        s = score(a.root, a.arg or state(a.root)["best"])
        print(json.dumps({k: s[k] for k in ("iteration", "score", "gates_passed", "gates_total", "ready",
                                             "measured_only")}, indent=1))
        for r in s["criteria"]:
            if r.get("pass") is False:
                print(f"  FAIL {r['id']}: {r['value']}")
    elif a.cmd == "detect":
        print(json.dumps(detect(a.root), indent=1))
    elif a.cmd == "propose":
        print(json.dumps(propose(a.root, a.n, tuple(a.can.split(","))), indent=1))
    elif a.cmd == "try":
        cmd_try(a.root, a.arg, a.variant)
    elif a.cmd == "decide":
        cmd_decide(a.root, a.arg)
    elif a.cmd == "add-footage":
        cmd_add_footage(a.root, a.arg, a.exp)
    elif a.cmd == "recut":
        cmd_recut(a.root, a.exp or a.arg)
    elif a.cmd == "reject":
        cmd_reject(a.root, a.arg, a.why)
    elif a.cmd == "void":
        cmd_void(a.root, a.arg, a.why)
    elif a.cmd == "brief":
        cmd_brief(a.root, a.arg, a.base)
    elif a.cmd == "pool-tags":
        cmd_pool_tags(a.root, a.apply)
    elif a.cmd == "status":
        print(cmd_status(a.root))


if __name__ == "__main__":
    sys.exit(main())
