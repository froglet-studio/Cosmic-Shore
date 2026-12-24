#!/usr/bin/env python3
"""The blind naming set: one unlabelled picture of every Small body, and the key that says which is which.

    python3 Tools/Build/fauna_kit/ladder/blind.py [out_dir] [--only a,b,c] [--new] [--lists N]   # make the set
    python3 Tools/Build/fauna_kit/ladder/blind.py [out_dir] --colonies whale,atlas_beetle@2 [--lists N]   # colonies
    python3 Tools/Build/fauna_kit/ladder/blind.py score [out_dir] [--md]                          # score the answers

`--colonies` draws ONLY the named colonies (a colony at its top count, or at the count after `@`), three views, no
words. Put the one under test among four or more it could not be confused with, and never one colony twice in a set.
Their word lists are the `colony:<key>` rows of blind_meant.py.

MAKE writes <out_dir>/<random id>.png (four views, no name, no prism count, no span) and the KEY, {id: name}, to a
SIBLING folder <out_dir>key/key.json (default /tmp/ladder/blindkey/): a judge is told to read only the pictures, and
a key lying beside them is one `ls` from spoiling the test. `--new` limits the set to the ladder's new bodies
(ladder.NEW, the larvae and every spec the lab's list does not hold yet) and the rung flagships; `--lists N` also writes <out_dir>/list_<k>.txt, N shuffled lists of picture
paths, one a judge. Run it again after new creatures land: the folder is emptied of old pictures, lists and answers
(answers are moved to the key folder as answers_<time>_*.json) and every id is new, so an answer from an earlier
round cannot leak into the next. The bodies are every key `ladder.keys()` knows whose spec loads with 1 to 20 prisms.

A JUDGE (a fresh agent or a person who has never seen the kit) is given one list and writes
<out_dir>/answers_<k>.json: {"<id>": {"first": "...", "second": "...", "sure": 1..3}}. The brief that worked is in
.claude/skills/fauna-ladder/SKILL.md (section "The blind naming test").

SCORE applies the stated rule of blind_meant.py (HIT / NEAR / MISS / NONE) to every answer and prints the table and
the counts: the ladder's new bodies against the rest of the lab as the baseline. The rule is OURS, not the judges'.
A SECOND JUDGE who names every picture writes <out_dir>/second_judge.json in the same shape; score then prints both
judges side by side, each judge's counts, and how often the two agree.
"""
import glob
import json
import os
import random
import secrets
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ladder as L  # noqa: E402
import view as V  # noqa: E402
import colony as CO  # noqa: E402
import curation as CUR  # noqa: E402  (ladder put the kit on the path)


def key_dir(out):
    return out.rstrip("/") + "key"


def new_keys():
    """The bodies made for the ladder: ladder.NEW, the larvae, and any spec the Fauna Lab's list does not hold yet
    (so a body made after ladder.NEW was last edited is still judged as new)."""
    new = set(getattr(L, "NEW", ())) | set(L.LARVAE)
    try:
        import dossier as D
        import lab_export as LE
        lab = set(LE.NEW_SPECIES) | set(getattr(LE, "ARCHIVED", ())) | set(D.ROSTER)      # the lab's species and the game's own
        new |= {k for k in L.keys() if k not in lab and k not in L.SHIPPED}
    except Exception:      # the lab's list could not be read: ladder.NEW alone
        pass
    return new


def verdict_of(M, name, a):
    """One answer under blind_meant's stated rule: (verdict, what the body is meant to be)."""
    meant = M.MEANT.get(name.split("@")[0], "?")      # a colony's name carries its count: colony:whale@10
    label = meant[0] if isinstance(meant, tuple) else ("no real-world referent" if meant is None else "?")
    if a is None:
        return "no answer", label
    if meant is None:
        return "NONE", label
    if meant == "?":
        return "no entry in blind_meant.py", label
    first, second = str(a.get("first", "")).lower(), str(a.get("second", "")).lower()
    hit, near = [w.lower() for w in meant[1]], [w.lower() for w in meant[2]]
    if any(w in first for w in hit):
        return "HIT", label
    return ("NEAR" if any(w in second for w in hit) or any(w in first for w in near) else "MISS"), label


def score(argv):
    """Judge A is every answers_*.json (one judge a picture); judge B, when <out_dir>/second_judge.json exists, is one
    more fresh judge who saw every picture. Both are scored by the same rule and printed side by side."""
    import blind_meant as M
    args = [a for a in argv if not a.startswith("--")]
    out = args[0] if args else "/tmp/ladder/blind"
    kd = key_dir(out)
    key = json.load(open(os.path.join(kd, "key.json")))
    ans = {}
    for f in sorted(glob.glob(os.path.join(out, "answers_*.json"))):
        ans.update(json.load(open(f)))
    f2 = os.path.join(out, "second_judge.json")
    ans2 = json.load(open(f2)) if os.path.exists(f2) else None
    new = new_keys()
    rows = []
    for i, k in key.items():
        name = k["name"]
        a = ans.get(i)
        verdict, label = verdict_of(M, name, a)
        r = {"key": name, "prisms": k["prisms"], "new": name in new, "flagship": k.get("flagship", False), "meant": label,
             "first": (a or {}).get("first", ""), "second": (a or {}).get("second", ""), "sure": (a or {}).get("sure", ""),
             "verdict": verdict}
        if ans2 is not None:
            b = ans2.get(i)
            r.update({"b_first": (b or {}).get("first", ""), "b_second": (b or {}).get("second", ""),
                      "b_sure": (b or {}).get("sure", ""), "b_verdict": verdict_of(M, name, b)[0]})
        rows.append(r)
    rows.sort(key=lambda r: (not r["new"], r["prisms"], r["key"]))
    scored = ("HIT", "NEAR", "MISS")

    def tally(sel, field="verdict"):
        rs = [r for r in rows if sel(r) and r.get(field) in scored]
        return {"n": len(rs), "HIT": sum(r[field] == "HIT" for r in rs), "NEAR": sum(r[field] == "NEAR" for r in rs),
                "MISS": sum(r[field] == "MISS" for r in rs)}
    groups = (("the ladder's new bodies", lambda r: r["new"]), ("the rest of the lab (baseline)", lambda r: not r["new"]))
    md = "--md" in argv
    two = ans2 is not None
    if md and two:
        print("| prisms | body | meant to be | judge A: first / second (sure) | A | judge B: first / second (sure) | B |\n|---|---|---|---|---|---|---|")
    elif md:
        print("| prisms | body | meant to be | first guess | second guess | sure | verdict |\n|---|---|---|---|---|---|---|")
    for r in rows:
        tag = r["key"] + (" (new)" if r["new"] else "") + (" *" if r["flagship"] else "")
        if md and two:
            print(f"| {r['prisms']} | {tag} | {r['meant']} | {r['first']} / {r['second']} ({r['sure']}) | {r['verdict']} | "
                  f"{r['b_first']} / {r['b_second']} ({r['b_sure']}) | {r['b_verdict']} |")
        elif md:
            print(f"| {r['prisms']} | {tag} | {r['meant']} | {r['first']} | {r['second']} | {r['sure']} | {r['verdict']} |")
        elif two:
            print(f"{r['prisms']:>2} {tag:<24} A {str(r['first'])[:18]:<18} {str(r['second'])[:16]:<16} {r['sure']!s:<1} {r['verdict']:<5} "
                  f"B {str(r['b_first'])[:18]:<18} {str(r['b_second'])[:16]:<16} {r['b_sure']!s:<1} {r['b_verdict']}")
        else:
            print(f"{r['prisms']:>2} {tag:<24} {r['meant'][:34]:<34} {str(r['first'])[:22]:<22} {str(r['second'])[:20]:<20} {r['sure']!s:<2} {r['verdict']}")
    result = {"rows": rows}
    for field, judge in (("verdict", "A"),) + ((("b_verdict", "B"),) if two else ()):
        for (label, sel), slot in zip(groups, ("new", "lab")):
            t = tally(sel, field)
            result[slot if judge == "A" else slot + "_b"] = t
            if t["n"]:
                print(f"{'' if not md else chr(10)}{'judge ' + judge + ', ' if two else ''}{label}: {t['HIT']} HIT, {t['NEAR']} NEAR, "
                      f"{t['MISS']} MISS of {t['n']} ({100.0 * t['HIT'] / t['n']:.0f}% named outright, "
                      f"{100.0 * (t['HIT'] + t['NEAR']) / t['n']:.0f}% hit or near)")
    if two:      # where the two judges agree: the firmer reading
        for (label, sel), slot in zip(groups, ("new", "lab")):
            rs = [r for r in rows if sel(r) and r["verdict"] in scored and r["b_verdict"] in scored]
            both_hit = sum(r["verdict"] == "HIT" and r["b_verdict"] == "HIT" for r in rs)
            both_miss = sum(r["verdict"] == "MISS" and r["b_verdict"] == "MISS" for r in rs)
            same = sum(r["verdict"] == r["b_verdict"] for r in rs)
            result[slot + "_both"] = {"n": len(rs), "both_HIT": both_hit, "both_MISS": both_miss, "same_verdict": same}
            if rs:
                print(f"{'' if not md else chr(10)}both judges, {label}: named outright by both {both_hit} of {len(rs)}, "
                      f"missed by both {both_miss}, same verdict {same}")
    json.dump(result, open(os.path.join(kd, "score.json"), "w"), indent=1)
    return 0


def draw_colony(name, out):
    """One colony, unlabelled, at `key@count` crystals (its top count when none is given): (its key name, its prisms)."""
    from PIL import ImageDraw
    k, _, c = name.partition("@")
    c = int(c or CO.load_colony(k).COLONY["crystals"][1])
    words, ImageDraw.ImageDraw.text = ImageDraw.ImageDraw.text, lambda *a, **kw: None      # the sheet's titles name the animal
    try:
        CO.sheet_colony(k, c, out)
    finally:
        ImageDraw.ImageDraw.text = words
    return f"colony:{k}@{c}", sum(len(CO.load_part(s["part"])["prisms"]) for s in CO.stations(k, c))


def main(argv):
    if argv and argv[0] == "score":
        return score(argv[1:])
    skip = set()
    for flag in ("--only", "--lists", "--colonies"):
        if flag in argv:
            skip.add(argv.index(flag) + 1)
    args = [a for i, a in enumerate(argv) if not a.startswith("--") and i not in skip]
    out = args[0] if args else "/tmp/ladder/blind"
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    if "--new" in argv:
        only = sorted(set(only or []) | new_keys() | set(L.FLAGSHIP.values()))
    kd = key_dir(out)
    os.makedirs(out, exist_ok=True)
    os.makedirs(kd, exist_ok=True)
    stamp = time.strftime("%H%M%S")
    for f in os.listdir(out):
        if f.startswith("answers_") and f.endswith(".json"):      # an earlier round's answers: kept, out of the judges' sight
            os.replace(os.path.join(out, f), os.path.join(kd, f"old_{stamp}_{f}"))
        elif f.endswith(".png") or f == "key.json" or (f.startswith("list_") and f.endswith(".txt")):
            os.remove(os.path.join(out, f))
    if os.path.exists(os.path.join(kd, "key.json")):
        os.replace(os.path.join(kd, "key.json"), os.path.join(kd, f"old_{stamp}_key.json"))
    flag = {v: k for k, v in L.FLAGSHIP.items()}
    key, skipped = {}, []
    colonies = [k for k in argv[argv.index("--colonies") + 1].split(",") if k] if "--colonies" in argv else []
    for k in colonies:
        i = secrets.token_hex(4)
        name, prisms = draw_colony(k, os.path.join(out, i + ".png"))
        key[i] = {"name": name, "prisms": prisms}
    for k in ([] if colonies else L.keys()):
        if only and k not in only:
            continue
        spec, why = L.load(k)
        if spec is None or not spec.get("prisms") or not 1 <= len(spec["prisms"]) <= L.PER_CRYSTAL:
            skipped.append(k)
            continue
        i = secrets.token_hex(4)
        try:
            V.draw(spec, os.path.join(out, i + ".png"), blind=True)
        except Exception as e:      # a half-written spec of another worker must not stop the set
            skipped.append(f"{k} ({repr(e)[:60]})")
            continue
        key[i] = {"name": k, "prisms": len(spec["prisms"]), "flagship": flag.get(k) == len(spec["prisms"]),
                  "shelved": k in getattr(CUR, "SHELVED", ()), "shipped": k in L.SHIPPED}
    json.dump(key, open(os.path.join(kd, "key.json"), "w"), indent=1, sort_keys=True)
    said = f"{len(key)} pictures in {out}; the key is in {kd}/key.json"
    if "--lists" in argv:
        n = max(1, int(argv[argv.index("--lists") + 1]))
        ids = sorted(key)
        random.shuffle(ids)
        for j in range(n):
            with open(os.path.join(out, f"list_{j + 1}.txt"), "w") as f:
                f.write("\n".join(os.path.join(out, i + ".png") for i in ids[j::n]) + "\n")
        said += f"; {n} judge lists (list_1.txt ...)"
    print(said + (f"; skipped: {', '.join(skipped)}" if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
