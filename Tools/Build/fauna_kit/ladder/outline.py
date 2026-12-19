#!/usr/bin/env python3
"""The ladder's outline table, measured AFTER a batch: every Small body against every body, all at once.

    python3 Tools/Build/fauna_kit/ladder/outline.py                    # the table, and /tmp/ladder/out/outline.json
    python3 Tools/Build/fauna_kit/ladder/outline.py --hulls <repo>     # read the vessel hulls from another checkout
    python3 Tools/Build/fauna_kit/ladder/outline.py --json <path>
    python3 Tools/Build/fauna_kit/ladder/outline.py --md               # also print the rung table for FAUNA_LADDER.md

Why: `elements.py --silhouette <name>` compares one body with what was on disk when it ran, and only with the lab's
own list, so bodies made in parallel never met each other (fauna-maker, step 5: "forty bodies made in parallel all
passed alone and stood 0.25 apart together"). This is the after-the-batch read. A READER: the measure is the kit's own
(silhouette.views, silhouette.distance, silhouette.roster), and the bar is computed the way silhouette.py computes it:
the upper quartile of how far the SHIPPED bodies (vessel hulls and shipped fauna) stand from their nearest look-alike.

THE BAR NEEDS THE VESSEL HULLS. In a sparse checkout without `Assets/_Models/Vessel Models/*.fbx` the shipped set is
the seven shipped fauna alone and the bar comes out near 0.52; with the hulls it is near 0.41 (FAUNA_LAB.md: "bar
0.41"). This tool looks for the hulls in the repo, then in $FAUNA_HULLS, then in /tmp/ladder/hulls (made with
`git archive HEAD "Assets/_Models/Vessel Models" | tar -x -C /tmp/ladder/hulls`), and says which it used.

Two columns: nearest among EVERY body (hulls, shipped fauna, every lab species, every ladder body), and nearest among
the KEPT bodies only (curation.SHELVED left out: a shelved look-alike is not a body the player meets).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, KIT)
sys.path.insert(0, HERE)
import body as BODY  # noqa: E402
import celestial as C  # noqa: E402
import curation as CUR  # noqa: E402
import dossier as D  # noqa: E402
import ladder as L  # noqa: E402
import silhouette as S  # noqa: E402

OUT = "/tmp/ladder/out/outline.json"


def hull_root(argv):
    cands = [argv[argv.index("--hulls") + 1]] if "--hulls" in argv else []
    cands += [D.REPO, os.environ.get("FAUNA_HULLS", ""), "/tmp/ladder/hulls"]
    for r in cands:
        if r and any(os.path.exists(os.path.join(r, S.VESSELS, f)) for f in S.HULLS.values()):
            return r
    return None


def gather(root):
    """[{name, kind, key, views}]: hulls, shipped fauna, lab species, then ladder bodies the lab does not list."""
    import lab_export
    items = []
    if root and root != D.REPO:                      # the hulls live in another checkout: read them from there
        keep = D.REPO
        try:
            D.REPO = root
            for name, file in S.HULLS.items():
                if os.path.exists(os.path.join(root, S.VESSELS, file)):
                    items.append({"name": name + " (vessel)", "kind": "vessel", "key": None, "pts": S.vessel_points(file)})
        finally:
            D.REPO = keep
    key_of = {D.ROSTER[k]["name"]: k for k in D.ROSTER}
    for k in lab_export.NEW_SPECIES:
        try:
            key_of.setdefault(C.load(k)["species"], k)
        except Exception:
            pass
    for name, kind, pts in S.roster():
        if kind != "archive":
            items.append({"name": name, "kind": kind, "key": key_of.get(name), "pts": pts})
    have = {it["key"] for it in items if it["key"]} | {it["name"] for it in items}
    ladder_keys = {}
    for n, ks in L.rungs().items():
        for k in ks:
            ladder_keys[k] = n
    for k, n in sorted(ladder_keys.items(), key=lambda kv: (kv[1], kv[0])):
        spec, _ = L.load(k)
        if not spec:
            continue
        if k in have or spec["species"] in have:
            continue
        items.append({"name": spec["species"], "kind": "ladder", "key": k, "pts": S.body_points(BODY.from_spec(spec))})
    for it in items:
        it["views"] = S.views(it.pop("pts"))
    return items, ladder_keys


def table(argv):
    root = hull_root(argv)
    items, ladder_keys = gather(root)
    n = len(items)
    d = np.ones((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            d[i, j] = d[j, i] = S.distance(items[i]["views"], items[j]["views"])
    shipped = [i for i, it in enumerate(items) if it["kind"] in ("vessel", "fauna")]
    bar = float(np.percentile([min(d[i, j] for j in shipped if j != i) for i in shipped], 75))     # silhouette.main's own bar
    shelved = set(getattr(CUR, "SHELVED", ()))
    kept = [i for i, it in enumerate(items) if it["key"] not in shelved]
    rows = []
    for i, it in enumerate(items):
        if it["key"] not in ladder_keys:
            continue
        ja = min((j for j in range(n) if j != i), key=lambda j: d[i, j])
        jk = min((j for j in kept if j != i), key=lambda j: d[i, j])
        rows.append({"count": ladder_keys[it["key"]], "key": it["key"], "name": it["name"], "kind": it["kind"],
                     "shelved": it["key"] in shelved, "accepted": it["name"] in S.ACCEPTED,
                     "all": round(float(d[i, ja]), 3), "all_near": items[ja]["name"],
                     "kept": round(float(d[i, jk]), 3), "kept_near": items[jk]["name"]})
    rows.sort(key=lambda r: (r["count"], r["key"]))
    hulls = sum(1 for it in items if it["kind"] == "vessel")
    return {"bar": round(bar, 3), "hulls": hulls, "hull_root": root, "bodies": n, "rows": rows}


def markdown(t):
    """The rung table of Docs/Studios/FAUNA_LADDER.md, measured now: check, vertices and outline for every body."""
    import elements as E
    lead = {n: (ks[0] if ks else None) for n, ks in L.rungs().items()}
    out = ["| prisms | body | leads the rung | check | vertices | outline vs every body (nearest) | vs kept bodies | result |",
           "|---|---|---|---|---|---|---|---|"]
    for r in t["rows"]:
        spec, shipped = L.load(r["key"])
        if shipped:
            chk, verts = "the game's own body", ""
        else:
            errs = C.check(spec)
            only_l4 = errs and all(e.startswith("L4") for e in errs)
            chk = "PASS" if not errs else ("FAILS law L4 only (a larva)" if only_l4 else f"FAIL ({len(errs)})")
            try:
                verts = f"{E.mesh_size(spec):,}"
            except Exception:
                verts = "?"
        out.append(f"| {r['count']} | {r['name']}{' (shelved)' if r['shelved'] else ''} | {'yes' if lead.get(r['count']) == r['key'] else ''} | {chk} | {verts} | "
                   f"{r['all']:.3f} ({r['all_near']}) | {r['kept']:.3f} ({r['kept_near']}) | {r['result']} |")
    return "\n".join(out)


def main(argv):
    t = table(argv)
    src = f"{t['hulls']} vessel hulls from {t['hull_root']}" if t["hulls"] else \
        "NO VESSEL HULLS FOUND: this bar is the seven shipped fauna's alone, NOT the game's bar (see this file's docstring)"
    print(f"{t['bodies']} bodies compared; {src}; the bar is {t['bar']:.3f}")
    print(f"{'n':>2} {'body':<17} {'kind':<7} {'vs every body':>13} {'nearest':<22} {'vs kept':>8} {'nearest kept':<22} result")
    for r in t["rows"]:
        res = "PASS" if r["all"] >= t["bar"] else ("under, ACCEPTED" if r["accepted"] else
                                                   ("under (PASS vs kept)" if r["kept"] >= t["bar"] else "UNDER"))
        r["result"] = res
        print(f"{r['count']:>2} {r['key']:<17} {r['kind'] + (' sh' if r['shelved'] else ''):<7} {r['all']:>13.3f} {r['all_near'][:22]:<22} "
              f"{r['kept']:>8.3f} {r['kept_near'][:22]:<22} {res}")
    lad = [r for r in t["rows"] if r["kind"] == "ladder"]
    print(f"ladder-only bodies (not in the lab's list): {sum(r['all'] >= t['bar'] for r in lad)} of {len(lad)} at or over the bar "
          f"against every body, {sum(r['kept'] >= t['bar'] for r in lad)} of {len(lad)} against kept bodies")
    out = argv[argv.index("--json") + 1] if "--json" in argv else OUT
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        json.dump(t, f, indent=1)
    print("wrote", out)
    if "--md" in argv:
        print(markdown(t))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
