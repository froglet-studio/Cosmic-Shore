"""Shapeshifters: one body model made from the fauna ladder and the mesh genomes.

A shapeshifter is a crystal, its prisms, and a SKIN that is one mesh genome (genome.py's template: 16 ribbons and 16
tubes, 2,880 vertices). The ladder says which body a prism count has; the genome says how to get from one body to the
next: a turning line between two genomes (shift(), see LINE below), on which the same 2,880 vertices are there the
whole way and no strand is ever shorter than at its shorter end. A prism's seat is a vertex of the skin, so prisms
ride every change.

  python3 shapeshifter.py match                 one strand correspondence over every fitted form (cached)
  python3 shapeshifter.py bars                  measure everything below and say pass or fail
  python3 shapeshifter.py export [out.json]     the page's data
  python3 shapeshifter.py sheet A B out.png     the skin at five points of the line from form A to form B

Bars, set before the first run (forms.py lists the forms: 102 one-crystal bodies and 34 colony members).
  FIT     every form has a genome. Floor: the median body vertex lies within 1.0% of the body's length of its skin.
          The worst form is reported, never hidden.
  LINE    a line between two forms is VIABLE when, at a quarter, half and three quarters of the way, no strand has
          left the body (`apart` is 0), no strand is crumpled under half the length it has at its shorter end
          (`shrink` >= 0.5), and the body has not drawn in on itself (`extent`, the skin's RMS reach from its middle,
          is at least 0.8 of the smaller end's: the ladder's starburst at the crystal, measured).
          First run, 87 bodies, the genome's own straight line (basis.viability): no strand ever left the body, but
          the worst strand kept a median 51% of its length, and 48% of 1,078 lines failed. A limb that points one way
          in A and another in B is shortest half way when its control points move straight. So a shift here is a
          TURNING line (shift()): every strand is its segments, each segment's length changes evenly and its direction
          turns the short way round. Both ends are exact, the 2,880 vertices are there all the way, and no segment is
          ever shorter than at its shorter end. The bar is unchanged and both lines are measured.
  STEP    floor: every one-crystal form has a viable line to a form with one prism fewer and to a form with one more.
          stretch: for 90% of forms the NEAREST such form (in genome distance) is itself viable.
  REACH   floor: starting as the Tadpole and moving only on viable lines (a prism down, a prism up, or sideways among
          forms of one count), every one-crystal form is reached. This is what makes every species restorable.
  STATE   a shapeshifter is in the right state for species S when it has S's prism count and its genome matches S's by
          90% or more, where match = 1 - distance / D and D is the median distance between a form and its nearest
          form of the same count. Floor: no genome reads 90% for two species (every same-count pair is over 0.2 D apart).
  SEATS   a prism's seat is its nearest skin vertex. Floor: the median prism is within 2.5 u of its seat (the kit's own
          rule for a prism and its limb). The worst is reported.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
for p in (KIT, os.path.join(KIT, "eigen"), os.path.join(KIT, "ladder"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("GENOME_OUT", "/tmp/ss/fits")

from scipy.spatial.distance import cdist  # noqa: E402

import forms as FO           # noqa: E402
import genome as G           # noqa: E402
import basis as B            # noqa: E402

WORK = os.environ.get("SS_WORK", "/tmp/ss/work")
OUT = os.environ.get("SS_OUT", "/tmp/ss/out")
SHRINK_MIN, EXTENT_MIN, MATCH_MIN, SIDE_K = 0.5, 0.8, 0.9, 3
BARS = {"fit_median_pct": 1.0, "nearest_viable_share": 0.90, "state_gap": 2 * (1 - MATCH_MIN), "seat_median_u": 2.5}


# ------------------------------------------------------------------ the corpus: every form, one correspondence

def match():
    G.OUT = os.environ["GENOME_OUT"]
    fits = B.load_fits()
    gs = B.match(fits)
    os.makedirs(WORK, exist_ok=True)
    np.save(os.path.join(WORK, "matched.npy"), gs, allow_pickle=True)
    print("matched", len(gs), "bodies")
    return gs


def corpus():
    """[form + {"g": matched genome, "x": its vector}] for every form that has a fit, one-crystal bodies first."""
    import corpus as CORPUS
    p = os.path.join(WORK, "matched.npy")
    if "SS_WORK" not in os.environ and os.path.isdir(CORPUS.DIR):
        gs = CORPUS.load()                      # the record: every form's matched genome, in the repository
    else:
        gs = np.load(p, allow_pickle=True).item() if os.path.exists(p) else match()
    out, missing = [], []
    for f in FO.all_forms():
        g = gs.get(f["name"])
        if g is None:
            missing.append(f["name"])
            continue
        out.append(dict(f, g=g, x=B.vec(g)))
    return out, missing


# ------------------------------------------------------------------ the shift: a turning line between two genomes

def _slerp(d0, d1, t):
    """Unit vectors d0 to d1 the short way round (.., 3). Opposite vectors turn about a fixed side of d0."""
    c = np.clip((d0 * d1).sum(-1, keepdims=True), -1.0, 1.0)
    th = np.arccos(c)
    ref = np.where(np.abs(d0[..., 1:2]) > 0.9, np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
    ax = np.cross(d0, ref)
    ax /= np.maximum(np.linalg.norm(ax, axis=-1, keepdims=True), 1e-12)
    half = d0 * np.cos(t * math.pi) + np.cross(ax, d0) * np.sin(t * math.pi)            # the half turn, when they are opposite
    sn = np.maximum(np.sin(th), 1e-9)
    mid = (np.sin((1 - t) * th) * d0 + np.sin(t * th) * d1) / sn
    return np.where(th < 1e-4, d0, np.where(th > math.pi - 1e-3, half, mid))


def _segments(P0, P1, t):
    """Polylines P0, P1 (.., n, 3) from their first points: each segment's length goes evenly, its direction turns."""
    E0, E1 = np.diff(P0, axis=-2), np.diff(P1, axis=-2)
    l0, l1 = np.linalg.norm(E0, axis=-1, keepdims=True), np.linalg.norm(E1, axis=-1, keepdims=True)
    z = np.array([0.0, 0.0, 1.0])
    d0 = np.where(l0 > 1e-9, E0 / np.maximum(l0, 1e-12), np.where(l1 > 1e-9, E1 / np.maximum(l1, 1e-12), z))
    d1 = np.where(l1 > 1e-9, E1 / np.maximum(l1, 1e-12), d0)
    E = _slerp(d0, d1, t) * ((1 - t) * l0 + t * l1)
    first = (1 - t) * P0[..., :1, :] + t * P1[..., :1, :]
    return np.concatenate([first, first + np.cumsum(E, axis=-2)], axis=-2)


def shift(ga, gb, t):
    """The genome a share t of the way from ga to gb on the turning line (see the bars above)."""
    zero = np.zeros((G.NS, 1, 3))
    off = _segments(np.concatenate([zero, ga["off"]], 1), np.concatenate([zero, gb["off"]], 1), t)[:, 1:]
    g = {"trunk": _segments(np.asarray(ga["trunk"], float), np.asarray(gb["trunk"], float), t), "off": off,
         "u": (1 - t) * ga["u"] + t * gb["u"], "width": (1 - t) * ga["width"] + t * gb["width"],
         "roll": (1 - t) * ga["roll"] + t * gb["roll"], "L": math.exp((1 - t) * math.log(ga["L"]) + t * math.log(gb["L"])),
         "centre": (1 - t) * np.asarray(ga["centre"], float) + t * np.asarray(gb["centre"], float)}
    g["ctrl"] = B.absolute_np(g)
    return g


def _reach(g):
    V = B.mesh_norm(g)
    return float(np.sqrt(((V - V.mean(0)) ** 2).sum(1).mean()))


def line_viability(ga, gb, ts=(0.25, 0.5, 0.75), how="turn"):
    """shrink, apart (as basis.viability) and extent for the line from ga to gb. how: 'turn' (shift) or 'straight'
    (the genome vector's own straight line). A strand under 2% of the body at both ends is not a limb and is skipped."""
    xa, xb = B.vec(ga), B.vec(gb)
    la = np.linalg.norm(np.diff(B.centre_lines(ga, 24), axis=1), axis=-1).sum(1)
    lb = np.linalg.norm(np.diff(B.centre_lines(gb, 24), axis=1), axis=-1).sum(1)
    real = np.maximum(la, lb) > 0.02
    ends = min(_reach(ga), _reach(gb))
    shrink, apart, extent = 9.0, 0.0, 9.0
    for t in ts:
        g = shift(ga, gb, t) if how == "turn" else B.unvec((1 - t) * xa + t * xb)
        cl = B.centre_lines(g, 24)
        lm = np.linalg.norm(np.diff(cl, axis=1), axis=-1).sum(1)
        shrink = min(shrink, float((lm / np.maximum(np.minimum(la, lb), 1e-3))[real].min()))
        n, m = cl.shape[:2]
        pts = cl.reshape(n * m, -1)
        d = cdist(pts, pts).reshape(n, m, n, m).min((1, 3))
        np.fill_diagonal(d, np.inf)
        apart = max(apart, float((d.min(1) > 0.25).mean()))
        extent = min(extent, _reach(g) / ends)
    return {"shrink": shrink, "apart": apart, "extent": extent}


def dist(a, b):
    return float(np.linalg.norm(a["x"] - b["x"]))


def viable(v):
    return v["apart"] == 0 and v["shrink"] >= SHRINK_MIN and v["extent"] >= EXTENT_MIN


# ------------------------------------------------------------------ the shift graph

def _measure(a, b):
    """One line of the cache: the turning line's numbers and the straight one's."""
    c, st = line_viability(a["g"], b["g"]), line_viability(a["g"], b["g"], how="straight")
    return dict(c, straight_shrink=st["shrink"], straight_extent=st["extent"], straight_apart=st["apart"])


_POOL_FORMS = {}


def _measure_named(pair):
    return pair, _measure(_POOL_FORMS[pair[0]], _POOL_FORMS[pair[1]])


def measure_missing(small, cache, stamp):
    """Fill the cache with every line `graph` will ask for and does not have, on all cores. A new body brings about a
    hundred lines, 588 reshaped ones brought 80,000: an hour and a half on one core."""
    global _POOL_FORMS
    by, todo = {}, {}
    for f in small:
        by.setdefault(f["prisms"], []).append(f)
    for f in small:
        for n in (f["prisms"] - 1, f["prisms"] + 1, f["prisms"]):
            for o in by.get(n, []):
                k = "|".join(sorted((f["name"], o["name"])))
                if o is f or k in todo:
                    continue
                c = cache.get(k)
                if c is None or abs(c["stamp"] - (stamp[f["name"]] + stamp[o["name"]])) > 1e-6:
                    todo[k] = (f["name"], o["name"])
    if len(todo) < 200:
        return                                             # `graph` measures a few by itself
    import multiprocessing
    import torch
    torch.set_num_threads(1)
    _POOL_FORMS = {f["name"]: f for f in small}
    print(f"  {len(todo)} lines to measure", flush=True)
    with multiprocessing.get_context("fork").Pool() as pool:
        for i, ((a, b), c) in enumerate(pool.imap_unordered(_measure_named, todo.values(), chunksize=32), 1):
            cache["|".join(sorted((a, b)))] = dict(c, stamp=stamp[a] + stamp[b])
            if i % 10000 == 0:
                print(f"  {i} of {len(todo)}", flush=True)


def graph(forms):
    """For every one-crystal form: its lines one prism down, one up and sideways, nearest first, each with its
    viability. Cached on the forms' names (a line's viability depends only on its two genomes)."""
    small = [f for f in forms if f["kind"] == "small"]
    import corpus as CORPUS
    cache_p = CORPUS.LINES if "SS_WORK" not in os.environ and os.path.isdir(CORPUS.DIR) else os.path.join(WORK, "lines.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    stamp = {f["name"]: float(np.abs(f["x"]).sum()) for f in small}
    measure_missing(small, cache, stamp)

    def line(a, b):
        k = "|".join(sorted((a["name"], b["name"])))
        c = cache.get(k)
        if c is None or abs(c["stamp"] - (stamp[a["name"]] + stamp[b["name"]])) > 1e-6:
            c = cache[k] = dict(_measure(a, b), stamp=stamp[a["name"]] + stamp[b["name"]])
        return c

    by = {}
    for f in small:
        by.setdefault(f["prisms"], []).append(f)
    net = {}
    for f in small:
        row = {}
        for way, n in (("down", f["prisms"] - 1), ("up", f["prisms"] + 1), ("side", f["prisms"])):
            cand = sorted((o for o in by.get(n, []) if o is not f), key=lambda o: dist(f, o))
            row[way] = [dict(to=o["name"], d=dist(f, o), **{k: line(f, o)[k] for k in ("shrink", "apart", "extent", "straight_shrink", "straight_extent", "straight_apart")}) for o in cand]
        net[f["name"]] = row
    json.dump(cache, open(cache_p, "w"), sort_keys=True, separators=(",", ":"))
    return net


def routes(net):
    """The line a shapeshifter takes by default: the nearest viable form each way (the nearest of all if none is
    viable, marked), and up to SIDE_K viable sideways lines."""
    out = {}
    for name, row in net.items():
        r = {}
        for way in ("down", "up"):
            ok = [e for e in row[way] if viable(e)]
            pick = ok[0] if ok else (row[way][0] if row[way] else None)
            r[way] = None if pick is None else dict(to=pick["to"], viable=bool(ok), nearest=pick is row[way][0])
        r["side"] = [e["to"] for e in row["side"] if viable(e)][:SIDE_K]
        out[name] = r
    return out


def reach(net, start="Tadpole"):
    """Forms reached from `start` over viable lines only (a line is the same both ways)."""
    adj = {n: set() for n in net}
    for n, row in net.items():
        for way in ("down", "up", "side"):
            for e in row[way]:
                if viable(e):
                    adj[n].add(e["to"]); adj[e["to"]].add(n)
    seen, todo = {start}, [start]
    while todo:
        for o in adj[todo.pop()]:
            if o not in seen:
                seen.add(o); todo.append(o)
    return seen


# ------------------------------------------------------------------ the right state

def state_scale(forms):
    """D: the median distance from a one-crystal form to its nearest form of the same count; and the closest pair."""
    small = [f for f in forms if f["kind"] == "small"]
    near, closest = [], None
    for f in small:
        ds = [(dist(f, o), o["name"]) for o in small if o is not f and o["prisms"] == f["prisms"]]
        if ds:
            d, o = min(ds)
            near.append(d)
            if closest is None or d < closest[0]:
                closest = (d, f["name"], o)
    D = float(np.median(near))
    return D, closest


# ------------------------------------------------------------------ prisms on the skin

def world_skin(f):
    return G.decode(f["g"])[0]


def turn_of(f):
    """Where a shipped body's x, y, z go in the frame its genome was fitted in (furniture.of_spec's turn), and its
    root scale. A grown body is not turned and has scale 1."""
    if not f["shipped"]:
        return np.eye(3), 1.0
    import body as BODY
    import eigenfauna as EF
    spec = f["spec"]
    turn = np.eye(3)
    if spec.get("limbs"):
        ax = EF.orient_axis([[list(map(float, q)) for q in L_["at"]] for L_ in spec.get("limbs", [])])
        turn = np.array([EF.AXES[ax](list(r)) for r in np.eye(3)]).T
    made = BODY.from_spec(spec)
    return turn, float(made.get("root_scale") or spec.get("root_scale") or 1.0)


def _quat(m):
    """Rotation matrix -> quaternion (x, y, z, w)."""
    w = math.sqrt(max(0.0, 1 + m[0][0] + m[1][1] + m[2][2])) / 2
    x = math.sqrt(max(0.0, 1 + m[0][0] - m[1][1] - m[2][2])) / 2
    y = math.sqrt(max(0.0, 1 - m[0][0] + m[1][1] - m[2][2])) / 2
    z = math.sqrt(max(0.0, 1 - m[0][0] - m[1][1] + m[2][2])) / 2
    x, y, z = math.copysign(x, m[2][1] - m[1][2]), math.copysign(y, m[0][2] - m[2][0]), math.copysign(z, m[1][0] - m[0][1])
    return [x, y, z, w]


def body_json(f):
    """The designed body as the ladder exports it (wire limbs or meshes, membranes, prisms), in the frame of the skin:
    what a shapeshifter converts into. A shipped body is turned as its genome was (its export is in game units, the
    skin's frame is the spec's, so positions are divided by its root scale and turned)."""
    if f["kind"] == "part":
        import colony as CO
        return CO.body_json(f["key"])
    import export as EX
    import furniture as FU
    out = EX.body_of(f["key"])
    if f["shipped"]:
        turn, root = turn_of(f)
        import body as BODY
        made = BODY.from_spec(f["spec"])
        out["meshes"] = [dict(EX.pack_mesh((np.asarray(w["verts"], float) @ turn.T).tolist(), w["tris"], 1.0), name=w["name"], limb=w.get("limb"),
                              parent=None, pivot=None, beat=None, axis=None) for w in made["wires"]]
        for p in out["prisms"]:
            R = turn @ FU.quat_matrix(p["q"])
            p.update(at=[round(float(v), 4) for v in turn @ (np.asarray(p["at"], float) / root)], q=[round(v, 6) for v in _quat(R)],
                     size=[round(v / root, 4) for v in p["size"]])
        out["heart_at"] = [round(float(v), 4) for v in turn @ (np.asarray(out["heart_at"], float) / root)]
        out["root_scale"] = root
        out["motion"] = None
    return out


def seats(f, body):
    V = world_skin(f)
    out = []
    for p in body["prisms"]:
        d = np.linalg.norm(V - np.asarray(p["at"], float), axis=1)
        i = int(d.argmin())
        out.append((i, float(d[i])))
    return out


# ------------------------------------------------------------------ bars

def bars(verbose=True):
    forms, missing = corpus()
    small = [f for f in forms if f["kind"] == "small"]
    res = {"forms": len(forms), "small": len(small), "parts": len(forms) - len(small), "missing": missing}
    bv = sorted(((f["g"]["err"]["body_verts"], f["name"]) for f in forms))
    res["fit"] = dict(median=float(np.median([b[0] for b in bv])), worst=bv[-1], over_3=[b for b in bv if b[0] > 3.0],
                      pass_=bool(not missing and np.median([b[0] for b in bv]) <= BARS["fit_median_pct"]))
    kinds = {}
    for k in ("small", "part"):                                 # reported: a skin of ribbons and tubes fits limbs better than barrels of membrane
        fk = [f for f in forms if f["kind"] == k]
        if fk:
            e = [f["g"]["err"] for f in fk]
            kinds[k] = dict(n=len(fk), median=float(np.median([x["body_verts"] for x in e])), over_3=int(sum(x["body_verts"] > 3.0 for x in e)),
                            negative_median=float(np.median([x.get("negative_space_pct", 0.0) for x in e])))
    res["fit"]["by_kind"] = kinds
    net = graph(forms)
    rt = routes(net)
    no_down = [n for n, r in rt.items() if r["down"] is not None and not r["down"]["viable"]]
    no_up = [n for n, r in rt.items() if r["up"] is not None and not r["up"]["viable"]]
    steps = [r[w] for r in rt.values() for w in ("down", "up") if r[w] is not None]
    lines = [e for row in net.values() for w in ("down", "up", "side") for e in row[w]]
    res["step"] = dict(no_viable_down=no_down, no_viable_up=no_up, nearest_viable=float(np.mean([s["nearest"] and s["viable"] for s in steps])),
                       lines=len(lines) // 2, viable_share=float(np.mean([viable(e) for e in lines])),
                       straight_viable_share=float(np.mean([e["straight_apart"] == 0 and e["straight_shrink"] >= SHRINK_MIN and e["straight_extent"] >= EXTENT_MIN for e in lines])),
                       shrink_worst=float(min(e["shrink"] for e in lines)), extent_worst=float(min(e["extent"] for e in lines)),
                       straight_shrink_median=float(np.median([e["straight_shrink"] for e in lines])), straight_extent_worst=float(min(e["straight_extent"] for e in lines)),
                       pass_=bool(not no_down and not no_up), stretch=bool(np.mean([s["nearest"] and s["viable"] for s in steps]) >= BARS["nearest_viable_share"]))
    seen = reach(net)
    res["reach"] = dict(reached=len(seen), of=len(small), not_reached=sorted(set(net) - seen), pass_=bool(len(seen) == len(small)))
    D, closest = state_scale(forms)
    res["state"] = dict(D=D, closest=closest, gap=closest[0] / D, pass_=bool(closest[0] / D > BARS["state_gap"]))
    sd = []
    for f in forms:
        try:
            sd += [(d, f["name"]) for _, d in seats(f, body_json(f))]
        except Exception as e:                                   # a body the ladder cannot export: say which
            res.setdefault("no_body", []).append((f["name"], repr(e)[:80]))
    sd.sort()
    res["seats"] = dict(prisms=len(sd), median=float(np.median([s[0] for s in sd])), p95=float(np.percentile([s[0] for s in sd], 95)), worst=sd[-1],
                        pass_=bool(np.median([s[0] for s in sd]) <= BARS["seat_median_u"]))
    if verbose:
        for k in ("fit", "step", "reach", "state", "seats"):
            print(k.upper(), "PASS" if res[k]["pass_"] else "FAIL", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in res[k].items() if a != "pass_"})
        print("forms", res["forms"], "missing", missing, "no body", res.get("no_body"))
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, "bars.json"), "w"), indent=1, default=str)
    return res, forms, net, rt


def sheet(a, b, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    forms, _ = corpus()
    fa, fb = (next(f for f in forms if f["name"] == n) for n in (a, b))
    T = G.decode(fa["g"])[1]
    fig, axs = plt.subplots(2, 5, figsize=(20, 8), facecolor="#0b1424")
    for i, t in enumerate((0, 0.25, 0.5, 0.75, 1)):
        V = G.decode(shift(fa["g"], fb["g"], t))[0]
        for r, view in enumerate([(2, 1), (2, 0)]):
            A = axs[r][i]
            A.set_facecolor("#0b1424"); A.triplot(V[:, view[0]], V[:, view[1]], T, lw=0.2, color="#5fe3ff")
            A.set_aspect("equal"); A.axis("off"); A.set_title(f"{a} to {b}  t={t}", color="w", fontsize=9)
    fig.savefig(png, dpi=60)
    print(png)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "match":
        match()
    elif cmd == "bars":
        bars()
    elif cmd == "sheet":
        sheet(*sys.argv[2:5])
    elif cmd == "export":
        import ss_export
        ss_export.export(sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, "shapeshifter.json"))
