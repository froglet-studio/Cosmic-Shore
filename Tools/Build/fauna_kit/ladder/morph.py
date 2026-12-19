#!/usr/bin/env python3
"""The transition between two bodies of the ladder: which limb becomes which, which retract, which grow.

    python3 Tools/Build/fauna_kit/ladder/morph.py            # plan every step of the flagship chain; print the bars

A body is a set of UNITS, each with a centreline from its root to its tip: a grown limb (the curve organic.py sweeps)
or a static part (a braid limb, lying along its axis). A transition pairs units one to one where the pairing costs
least (Hungarian: the mean distance between the two centrelines, sampled evenly by arc length), and EVERY limb that
can have a partner has one. First down the tree: root limbs with root limbs, then the children of each pair with each
other; such a pair rides its own parent all the way. Then the limbs left over, with each other: such a limb's root
walks the old body's wire down to the crystal and out along the new body's wire. Only the surplus, the difference
between the two limb counts, RETRACTS (first body) or GROWS (second). A pair moves as a limb: its root slides, its
direction turns, its length and its shape change, and both bodies' wires are drawn on that one moving centreline, the
first fading out as the second fades in, so the two ends are exactly the two bodies. The parts of a shipped mesh body
(the Tadpole, the Shark) are not limbs and are never paired: they draw in to the crystal or out of it.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, KIT)
sys.path.insert(0, HERE)
import organic  # noqa: E402
import celestial as C  # noqa: E402

SAMPLES = 17
SHARE = 0.9          # the bar: limbs with a partner, as a share of the smaller body's limb count


def units(body):
    """[{id, name, parent, depth, curve}] : curve is SAMPLES points from root to tip; parent is an index or -1."""
    out, at = [], {}
    for i, l in enumerate(body["limbs"]):
        at[l["name"]] = len(out)
        out.append({"id": "L%d" % i, "name": l["name"], "pname": l.get("parent"), "curve": organic.smooth(l["path"], SAMPLES)})
    for i, m in enumerate(body["meshes"]):
        a, b = m["axis"]
        at[m.get("limb") or m["name"]] = len(out)
        out.append({"id": "M%d" % i, "name": m.get("limb") or m["name"], "pname": m.get("parent"),
                    "curve": [[a[c] + (b[c] - a[c]) * k / (SAMPLES - 1) for c in range(3)] for k in range(SAMPLES)]})
    whole = body.get("kind") == "shipped"
    for u in out:
        u["whole"] = whole and u["id"].startswith("M")
        u["parent"] = at.get(u["pname"], -1) if u["pname"] else -1
    for u in out:
        d, p, g = 0, u["parent"], 0
        while p >= 0 and g < 32:
            d, p, g = d + 1, out[p]["parent"], g + 1
        u["depth"] = d
    return out


def reach(us):
    pts = [p for u in us for p in u["curve"]]
    return max(1e-6, sorted(C.norm(p) for p in pts)[int(len(pts) * 0.85)]) if pts else 1.0


def clen(curve):
    return sum(C.norm(C.sub(b, a)) for a, b in zip(curve, curve[1:]))


def assign(cost):
    """Hungarian on a rectangular cost matrix (scipy when it is here; a greedy pass otherwise)."""
    try:
        import numpy as np
        from scipy.optimize import linear_sum_assignment
        r, c = linear_sum_assignment(np.asarray(cost))
        return list(zip(r.tolist(), c.tolist()))
    except Exception:
        cells = sorted((cost[i][j], i, j) for i in range(len(cost)) for j in range(len(cost[0])))
        ui, uj, out = set(), set(), []
        for _, i, j in cells:
            if i not in ui and j not in uj:
                ui.add(i), uj.add(j), out.append((i, j))
        return out


def plan(a, b):
    """Pair the two bodies' limbs: down the tree first, then whatever is left with each other (see the top of the file)."""
    ua, ub = units(a), units(b)
    R = 0.5 * (reach(ua) + reach(ub))
    down, across, used_a, used_b, total = [], [], set(), set(), 0.0

    def group(ia, ib, tree):
        nonlocal total
        if not ia or not ib:
            return
        cost = [[sum(C.norm(C.sub(p, q)) for p, q in zip(ua[i]["curve"], ub[j]["curve"])) / SAMPLES / R for j in ib] for i in ia]
        # two matchings that cost the same (a body with two like sides): keep the limbs in the order they are listed, as the page does
        nn = max(len(ia), len(ib))
        tied = [[c + 1e-4 * abs(x - y) / nn for y, c in enumerate(row)] for x, row in enumerate(cost)]
        for x, y in assign(tied):
            i, j = ia[x], ib[y]
            (down if tree else across).append((i, j))
            used_a.add(i), used_b.add(j)
            total += cost[x][y]
            if tree:
                group([k for k, u in enumerate(ua) if u["parent"] == i], [k for k, u in enumerate(ub) if u["parent"] == j], True)
    fa, fb = list(range(len(ua))), list(range(len(ub)))      # the parts of a shipped mesh body pair too, as on the page
    group([k for k in fa if ua[k]["parent"] < 0], [k for k in fb if ub[k]["parent"] < 0], True)
    group([k for k in fa if k not in used_a], [k for k in fb if k not in used_b], False)
    pairs = down + across
    least = min(len(fa), len(fb))
    return {"from": a["key"], "to": b["key"], "pairs": [[ua[i]["id"], ub[j]["id"]] for i, j in pairs],
            "retract": [u["id"] for k, u in enumerate(ua) if k not in used_a], "grow": [u["id"] for k, u in enumerate(ub) if k not in used_b], "cost": round(total, 6),
            "bars": {"pairs": len(pairs), "down": len(down), "across": len(across), "retract": len(ua) - len(pairs), "grow": len(ub) - len(pairs), "least": least}}


def plans(data):
    """Every step down the flagship chain: ({"a>b": plan}, bars)."""
    chain = [(n, data["rungs"][str(n)][0]) for n in range(data["per_crystal"], 0, -1) if data["rungs"].get(str(n))]
    out, paired, limbed, short = {}, 0, 0, []
    for (na, ka), (nb, kb) in zip(chain, chain[1:]):
        p = plan(data["bodies"][ka], data["bodies"][kb])
        p["counts"] = [na, nb]
        out[ka + ">" + kb] = p
        paired += p["bars"]["pairs"]
        if p["bars"]["least"]:
            limbed += 1
            if p["bars"]["pairs"] < SHARE * p["bars"]["least"]:
                short.append(ka + ">" + kb)
    bars = {"steps": len(out), "limbs_paired": paired, "steps_with_limbs": limbed, "share_bar": SHARE, "short": short, "pass": not short}
    return out, bars


def main(argv):
    path = argv[0] if argv else "/tmp/ladder/out/ladder.json"
    data = json.load(open(path))
    out, bars = plans(data)
    for k, p in out.items():
        b = p["bars"]
        print(f"{p['counts'][0]:2d}>{p['counts'][1]:<2d} {k:24s} pairs {b['pairs']:2d} of {b['least']:2d} ({b['down']:2d} down the tree, {b['across']:2d} across)  retract {b['retract']:2d}  grow {b['grow']:2d}")
    print(f"== {bars['steps']} steps, {bars['limbs_paired']} limbs have a partner; every step with limbs pairs at least {SHARE} of the smaller body ({bars['steps_with_limbs']} steps): {'PASS' if bars['pass'] else 'FAIL ' + ', '.join(bars['short'])}")
    return 0 if bars["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
