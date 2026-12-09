#!/usr/bin/env python3
"""Eigenlifeforms: fauna and flora, in and out of the game, every element form and every stage of growth, in one space.

    python3 Tools/Build/fauna_kit/eigen/space.py fields          # every lifeform's plan and surface fields (cached)
    python3 Tools/Build/fauna_kit/eigen/space.py fit             # the part bases, the joint axes, and what each axis does
    python3 Tools/Build/fauna_kit/eigen/space.py montage A B     # PNG of joint axes A..B at -2 and +2 sd, for naming them
    python3 Tools/Build/fauna_kit/eigen/space.py export [json]   # what the page draws (needs scipy)

Three bases, as before (surface.py): the plan, the eigen-trunks and the eigen-limbs, each a PCA over its part. Then
one more PCA over every lifeform's three codes together (each block scaled to the same total spread) gives the JOINT
axes: the eigenlifeforms. A joint axis moves plan, trunk and limbs together, so it can carry a fish toward a fern.
Lifeforms from the game weigh more, so the first axes span what players meet: a shipped species 8 in all (shared
among its forms), a species with a prefab in the game 2 per form, the rest 1.
"""
import math
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eigenfauna as EF  # noqa: E402
import surface as SF  # noqa: E402

CACHE = os.path.join("/tmp", "eigenlifeforms_fields.pkl")
KT, KL = 40, 24          # trunk and limb codes kept per lifeform (and modes shipped to the page)
_R = []


def _one(i):
    os.environ["OMP_NUM_THREADS"] = "1"
    r = _R[i]
    try:
        f = SF.fields_from_parts(r["P"])
    except Exception as e:
        return i, None, f"{type(e).__name__}: {e}"
    extra = list(f["tbox"])
    for s in range(EF.SLOTS):
        extra += list(f["rings"][s]["box"]) if s < len(f["rings"]) else [0.0, 0.0]
    return i, {"extra": np.array(extra), "tfield": f["tfield"].astype(np.float32),
               "rings": [(rg["box"], rg["field"].astype(np.float32), rg["bare"]) for rg in f["rings"]],
               "L": f["L"], "mesh": f["mesh"]}, None


META = ("name", "species", "file", "kind", "family", "element", "stage", "in_game", "shipped", "x")


def rows(refresh=False):
    """Every lifeform with its fields. Cached; the plan vector is cheap and re-read every time for grown fauna."""
    if os.path.exists(CACHE) and not refresh:
        with open(CACHE, "rb") as f:
            R = pickle.load(f)
        import lifeforms as LF          # families are re-read: they are labels, not fields
        for r in R:
            if r["kind"] == "fauna" and not r["shipped"]:
                r["family"] = LF.family_of(r["file"])
            elif r["family"].startswith("Alpine flora"):
                r["family"] = "Alpine flora (the untested cell)"
        return R
    import lifeforms as LF
    from multiprocessing import get_context
    _R[:] = LF.all_lifeforms()
    with get_context("fork").Pool(os.cpu_count() or 2) as pool:
        got = pool.map(_one, range(len(_R)), chunksize=2)
    out = []
    for i, f, err in got:
        if f is None:
            print("  not read:", _R[i]["name"], err, file=sys.stderr)
            continue
        out.append({**{k: _R[i].get(k) for k in META}, **f})
    with open(CACHE, "wb") as fh:
        pickle.dump(out, fh)
    return out


def weights(R):
    from collections import Counter
    forms = Counter(r["species"] for r in R if r["shipped"])
    return np.array([SF.SHIPPED_WEIGHT / forms[r["species"]] if r["shipped"] else (2.0 if r["in_game"] else 1.0) for r in R])


def model(R):
    W = np.concatenate([EF.WEIGHT, np.full(len(SF.PLAN_EXTRA), 2.0)])
    sw = weights(R)
    X = np.array([np.concatenate([r["x"], r["extra"]]) for r in R])
    plan = SF.PCA(X * W, sw)
    plan.scale = 1.0 / W
    trunk = SF.PCA(np.array([r["tfield"].ravel() for r in R], float), sw)
    limbs = [(i, s) for i, r in enumerate(R) for s, (b, F, bare) in enumerate(r["rings"]) if not bare]
    limb = SF.PCA(np.array([R[i]["rings"][s][1].ravel() for i, s in limbs], float), [sw[i] for i, s in limbs])
    return plan, trunk, limb, sw


def codes(R, plan, trunk, limb):
    """Per lifeform: plan code (all), trunk code (KT), limb code per slot (KL, or None), occupancies."""
    out = []
    for r in R:
        y = np.concatenate([r["x"], r["extra"]])
        lc, lo = [], []
        for s in range(EF.SLOTS):
            if s < len(r["rings"]) and not r["rings"][s][2]:
                lc.append(limb.code(r["rings"][s][1].ravel().astype(float), KL))
                lo.append(SF.occ(r["rings"][s][1]))
            else:
                lc.append(None)
                lo.append(None)
        out.append({"plan": plan.code(y / plan.scale), "trunk": trunk.code(r["tfield"].ravel().astype(float), KT),
                    "limbs": lc, "tocc": SF.occ(r["tfield"]), "locc": lo})
    return out


class Joint:
    """PCA over the three codes together. A block is divided by its total spread, so plan, trunk and limbs weigh alike;
    a missing ring slot is the average limb (zeros)."""
    def __init__(self, C, plan, trunk, limb, sw, kp=60):
        self.kp = min(kp, len(plan.sd))
        self.norm = np.array([math.sqrt((plan.sd[: self.kp] ** 2).sum()), math.sqrt((trunk.sd[:KT] ** 2).sum()), math.sqrt((limb.sd[:KL] ** 2).sum())])
        J = np.array([self.vec(c) for c in C])
        self.pca = SF.PCA(J, sw)

    def vec(self, c):
        z = [np.asarray(c["plan"][: self.kp]) / self.norm[0], np.asarray(c["trunk"][:KT]) / self.norm[1]]
        for l in c["limbs"]:
            z.append((np.asarray(l[:KL]) if l is not None else np.zeros(KL)) / self.norm[2])
        return np.concatenate(z)

    def split(self, j):
        """A joint vector back to (plan code, trunk code, limb codes)."""
        a = self.kp
        p = j[:a] * self.norm[0]
        t = j[a: a + KT] * self.norm[1]
        ls = [j[a + KT + s * KL: a + KT + (s + 1) * KL] * self.norm[2] for s in range(EF.SLOTS)]
        return p, t, ls


# ---------------------------------------------------------------- what each joint axis does

def features(R, C):
    """Numbers a person can read, per lifeform, to tell what an axis does."""
    F = {}
    for k, f in {
        "plant (not animal)": lambda r, c: 1.0 if r["kind"] == "flora" else 0.0,
        "size": lambda r, c: r["x"][0],
        "trails far behind the heart": lambda r, c: r["x"][1],
        "leads ahead of the heart": lambda r, c: r["x"][2],
        "rings of limbs": lambda r, c: sum(1 for s in range(EF.SLOTS) if EF._slot(r["x"], s)["present"] > 0.5),
        "limbs round the axis": lambda r, c: EF._slot(r["x"], 0)["count"],
        "a mirrored pair": lambda r, c: max(EF._slot(r["x"], s)["mirror"] for s in range(EF.SLOTS)),
        "membranes (wings, vanes)": lambda r, c: max(EF._slot(r["x"], s)["membrane"] for s in range(EF.SLOTS)),
        "limbs branching off limbs": lambda r, c: max(EF._slot(r["x"], s)["branch"] for s in range(EF.SLOTS)),
        "limbs reach out wide": lambda r, c: max(float(np.hypot(*EF._slot(r["x"], s)["canon"][:, :2].T).max()) for s in range(EF.SLOTS)),
        "limbs sweep back": lambda r, c: -min(float(EF._slot(r["x"], s)["canon"][:, 2].min()) for s in range(EF.SLOTS)),
        "trunk is broad": lambda r, c: max(r["extra"][2], r["extra"][3]),
        "trunk is long": lambda r, c: r["extra"][0] - r["extra"][1],
        "solid, filled body": lambda r, c: c["tocc"],
        "Mass form": lambda r, c: 1.0 if r["element"] == "Mass" else 0.0,
        "Space form": lambda r, c: 1.0 if r["element"] == "Space" else 0.0,
        "Charge form": lambda r, c: 1.0 if r["element"] == "Charge" else 0.0,
        "fully grown": lambda r, c: r["stage"] if r["stage"] is not None else 1.0,
        "in the game": lambda r, c: 1.0 if r["in_game"] else 0.0,
    }.items():
        F[k] = np.array([f(r, c) for r, c in zip(R, C)], float)
    return F


def axis_report(R, C, J, n=16):
    F = features(R, C)
    S = np.array([J.pca.code(J.vec(c), n) for c in C])
    rep = []
    for k in range(n):
        cor = []
        for name, v in F.items():
            if v.std() < 1e-9:
                continue
            cor.append((float(np.corrcoef(S[:, k], v)[0, 1]), name))
        cor.sort(key=lambda t: -abs(t[0]))
        lo = [R[i]["name"] for i in np.argsort(S[:, k])[:4]]
        hi = [R[i]["name"] for i in np.argsort(-S[:, k])[:4]]
        rep.append({"k": k, "var": float(J.pca.var[k]), "cor": cor[:5], "lo": lo, "hi": hi})
    return rep


# Names read off the montage (space.py montage) and the axis report, in the page's voice: the minus end, then the plus
# end. Written by hand after looking; an axis past the list is named from its strongest correlations.
NAMES = {
    0: ["cushion plant, a broad mound", "radiate animal, limbs splayed wide"],
    1: ["large, with trailing strands", "small, long-winged flyer"],
    2: ["a ring of limbs round the axis", "a pair of wings"],
    3: ["long body trailing behind", "short body reaching ahead"],
    4: ["bulky and broad", "slim, with trailing tendrils"],
    5: ["long tail, wings held straight out", "short, limbs swept back"],
    6: ["a streamer trailing far", "a lumpy, packed body"],
    7: ["paired limbs on a narrow body", "a round disc or bell"],
    8: ["scattered, thin parts", "one compact body"],
    9: ["a bell ringed with tentacles", "sleek, young and low"],
    10: ["solid and rounded", "hollow and branching"],
    11: ["split into lobes", "one smooth ovoid"],
    12: ["long-legged wader", "dense and long-trunked"],
    13: ["a hollow round shell", "a solid body with swept fins"],
    14: ["long trunk, arms straight out", "short and lobed"],
    15: ["shark-like: long, with fins and a tail", "brittlestar-like: arms round a disc"],
}


def name_of(rep_k):
    k = rep_k["k"]
    if k in NAMES:
        return NAMES[k]
    c = rep_k["cor"][:2]
    def side(sign):
        return " and ".join(("more " if (r > 0) == (sign > 0) else "less ") + n for r, n in c)
    return [side(-1), side(1)]


def fit():
    R = rows()
    plan, trunk, limb, sw = model(R)
    C = codes(R, plan, trunk, limb)
    J = Joint(C, plan, trunk, limb, sw)
    from collections import Counter
    print(len(R), "lifeforms:", dict(Counter(r["family"] for r in R)))
    print("joint axes, variance of the first 16:", " ".join(f"{100 * v:.1f}" for v in J.pca.var[:16]),
          f"| 90% at {int(np.searchsorted(np.cumsum(J.pca.var), 0.9)) + 1}")
    for a in axis_report(R, C, J):
        print(f"  axis {a['k'] + 1} ({100 * a['var']:.1f}%):", "; ".join(f"{n} {r:+.2f}" for r, n in a["cor"][:4]))
        print("      low:", ", ".join(a["lo"]), "| high:", ", ".join(a["hi"]))
    return R, plan, trunk, limb, sw, C, J


def body_at(J, plan, trunk, limb, j, base_occ):
    """Joint vector -> (plan vector parts, trunk field, ring fields) for a rebuild."""
    p, t, ls = J.split(j)
    pc = np.zeros(len(plan.sd)); pc[: len(p)] = p
    y = plan.scale * plan.decode(pc)
    x, tbox, rboxes = SF.plan_parts(y)
    TF = trunk.decode(t).reshape(SF.GT)
    rings = [(rboxes[s], limb.decode(ls[s]).reshape(SF.GL), base_occ[1][s] or base_occ[1][0] or 0.05) for s in range(EF.SLOTS)]
    return x, tbox, TF, rings, base_occ[0]


def montage(a, b):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    R, plan, trunk, limb, sw, C, J = fit()
    mean_occ = (float(np.median([c["tocc"] for c in C])), [float(np.median([c["locc"][s] for c in C if c["locc"][s]] or [0.05])) for s in range(EF.SLOTS)])
    axes = list(range(a - 1, b))
    fig, ax = plt.subplots(len(axes), 4, figsize=(20, 4.2 * len(axes)), facecolor="#0b1424")
    for row, k in enumerate(axes):
        for col, (sgn, view) in enumerate([(-2, (2, 1)), (-2, (0, 1)), (2, (2, 1)), (2, (0, 1))]):
            j = J.pca.mean.copy() + sgn * J.pca.sd[k] * J.pca.modes[k]
            x, tbox, TF, rings, tocc = body_at(J, plan, trunk, limb, j, mean_occ)
            pcs = SF.rebuild(x, tbox, TF, rings, tocc)
            A = ax[row][col]
            A.set_facecolor("#0b1424")
            for v, t in pcs:
                if len(t):
                    A.triplot(v[:, view[0]], v[:, view[1]], t, lw=0.12, color="#ff8a7a" if sgn < 0 else "#5fe3ff")
            A.set_aspect("equal"); A.axis("off")
            A.set_title(f"axis {k + 1} {'-' if sgn < 0 else '+'}2sd {'side' if view == (2, 1) else 'front'}", color="w")
    out = f"/tmp/ef/axes_{a}_{b}.png"
    fig.savefig(out, dpi=45)
    print(out)


# ---------------------------------------------------------------- export: what the page draws

KS = list(range(0, 41))       # the page's slider
KM = (0, 2, 4, 8, 12, 16, 24, 32, 40)   # the K the medians are measured at
NA = 24                       # joint axes shipped to the page


NSL = len(EF.SLOT_KEYS)


def labels(x):
    """Each ring slot's present, count and mirror: the plan's labels. A rebuild at K numbers keeps the lifeform's own
    labels (as the symmetry label was kept before), so a few plan numbers never take a shark's fins away."""
    return [[round(float(x[4 + s * NSL + q]), 3) for q in range(3)] for s in range(EF.SLOTS)]


def rebuild_k(R, i, plan, trunk, limb, k):
    r = R[i]
    y = np.concatenate([r["x"], r["extra"]])
    yk = plan.mean * plan.scale + plan.scale * (plan.code(y / plan.scale, k) @ plan.modes[:k]) if k else plan.mean * plan.scale
    for s in range(EF.SLOTS):
        yk[4 + s * NSL: 7 + s * NSL] = r["x"][4 + s * NSL: 7 + s * NSL]
    x, tbox, rboxes = SF.plan_parts(yk)
    TF = trunk.decode(trunk.code(r["tfield"].ravel(), k)).reshape(SF.GT)
    rings = []
    for s in range(EF.SLOTS):
        if s < len(r["rings"]) and not r["rings"][s][2]:
            F = limb.decode(limb.code(r["rings"][s][1].ravel(), k)).reshape(SF.GL)
            rings.append((rboxes[s], F, SF.occ(r["rings"][s][1])))
        else:
            rings.append(None)
    return SF.rebuild(x, tbox, TF, rings, SF.occ(r["tfield"]))


def _err_job(args):
    i, k = args
    G = SF._G
    r = G["rows"][i]
    pcs = rebuild_k(G["rows"], i, G["plan"], G["trunk"], G["limb"], k)
    got = np.concatenate([v for v, t in pcs]) if pcs else np.zeros((0, 3))
    m = SF.chamfer(SF.surface_points([r["mesh"]], 0.004 * r["L"]), got)[0]
    return i, k, (100 * m / r["L"]) if math.isfinite(m) else None


def breed(R, C, plan, n=24, seed=7):
    """Newborn fauna, as surface.breed but in the eigenlifeform bases: two kin parents' codes blended and nudged, the plan
    decoded to a spec and judged by the kit's laws, kept only if its outline stands apart from every grown body."""
    import random
    rng = random.Random(seed)
    specs = {file: spec for file, shipped, spec in EF.load_specs() if not shipped}
    pool = [i for i, r in enumerate(R) if r["kind"] == "fauna" and r["element"] == "Time" and any(l is not None for l in C[i]["limbs"]) and (r["shipped"] or r["file"] in specs)]
    others = [(R[i]["name"], EF.views_of(R[i]["name"], specs[R[i]["file"]])) for i in pool if not R[i]["shipped"]]
    shipped = [i for i in pool if R[i]["shipped"]]
    born, tries, why_not = [], 0, {}
    while len(born) < n and tries < n * 25:
        tries += 1
        a = rng.choice(shipped) if shipped and rng.random() < 0.4 else rng.choice(pool)
        kin = sorted(pool, key=lambda q: np.linalg.norm((C[a]["plan"][:12] - C[q]["plan"][:12]) / plan.sd[:12]))[1:9]
        b = rng.choice(kin)
        t = rng.uniform(0.3, 0.7)
        mix = lambda u, v: (1 - t) * np.asarray(u) + t * np.asarray(v)
        pc = mix(C[a]["plan"], C[b]["plan"])
        pc[:8] += np.array([rng.gauss(0, 0.35) for _ in range(8)]) * plan.sd[:8]
        y = plan.scale * plan.decode(pc)
        x, tbox, rboxes = SF.plan_parts(y)
        spec, why = EF.decode_spec(x, f"Eigen{len(born) + 1:02d}")
        if why:
            why_not[why] = why_not.get(why, 0) + 1
            continue
        errs, verts, near, d, v = EF.judge(spec, others)
        if errs:
            key = errs[0].split(" ")[0]
            why_not[key] = why_not.get(key, 0) + 1
            continue
        others.append((spec["species"], v))
        lc, lo = [], []
        for s in range(EF.SLOTS):
            la, lb, oa, ob = C[a]["limbs"][s], C[b]["limbs"][s], C[a]["locc"][s], C[b]["locc"][s]
            lc.append(mix(la, lb) if la is not None and lb is not None else next((l for l in (la, lb, C[a]["limbs"][0], C[b]["limbs"][0]) if l is not None), None))
            lo.append((1 - t) * oa + t * ob if la is not None and lb is not None else next((o for o in (oa, ob, C[a]["locc"][0], C[b]["locc"][0]) if o), 0.05))
        slots_used = [d_["slot"] for d_ in (EF._slot(x, s) for s in range(EF.SLOTS)) if d_["present"] > 0.5 and d_["count"] > 1.2]
        bones = []
        for ri, s in enumerate(slots_used):
            paths = [sp["path"] for sp in spec["spindles"] if sp["name"].startswith(f"R{ri}Arm") or sp["name"].startswith(f"R{ri}Barb")]
            bones.append({"slot": s, "copies": [[[round(c, 2) for c in q] for q in p] for p in paths]})
        r5 = lambda a_, n_=4: [round(float(c), n_) for c in a_]
        born.append({"name": spec["species"], "parents": [R[a]["name"], R[b]["name"]], "t": round(t, 2),
                     "plan": r5(pc[: 60], 5), "trunk": r5(mix(C[a]["trunk"], C[b]["trunk"])),
                     "limbs": [r5(l) if l is not None else None for l in lc],
                     "tocc": round((1 - t) * C[a]["tocc"] + t * C[b]["tocc"], 5), "locc": [round(o, 5) if o else None for o in lo],
                     "tbox": r5(tbox, 5), "boxes": [r5(bx, 5) for bx in rboxes],
                     "L": round(math.exp(x[0]), 3), "bones": bones, "sym": spec["symmetry"], "verts": verts, "near": near,
                     "dist": round(d, 3), "spec": spec})
    return born, tries, why_not


LIMITS = ("What is read, and how. Grown fauna are every spec in the fauna kit in the four element forms the kit makes "
          "(seven Space forms the kit cannot make are left out: basker, bee, manta, marlin, medusa, nautilus, teredo). "
          "The shark and brittlestar are their game meshes; their Mass and Space forms are the same body at the runtime's "
          "body scale, and Time and Charge are the same body, so those forms differ only in size. The worm colony is "
          "laid out head, eight body segments and tail from its config numbers, a reading of the layout, not the "
          "runtime's own placement. The clawfish, quadfish and tadpole have no measured bones, so their whole body is "
          "the trunk field. Alpine flora are grown by the Python transcription of the game's phyllotactic walk in each "
          "element's contract and cut at a quarter, half, three quarters and all of their growth; reef flora are the "
          "reef NCA lab's voxel targets grown out from the holdfast, not the NCA itself. Not yet read: the other "
          "in-game flora (mandelbulb, gyroid, borromean, coral and the rest), swarm and substrate fauna, and the vessels.")


def export(path):
    import json
    from multiprocessing import get_context
    R, plan, trunk, limb, sw, C, J = fit()
    rep = axis_report(R, C, J, NA)
    SF._G.update(rows=R, plan=plan, trunk=trunk, limb=limb)
    base = [i for i, r in enumerate(R) if r["shipped"] and r["element"] == "Time"]
    rng = np.random.default_rng(3)
    groups = {}
    for i, r in enumerate(R):
        groups.setdefault("fauna" if r["kind"] == "fauna" else "flora", []).append(i)
    sample = {g: sorted(rng.choice(ix, min(70, len(ix)), replace=False).tolist()) for g, ix in groups.items()}
    jobs = [(i, k) for i in base for k in KS] + [(i, k) for g in sample.values() for i in g for k in KM]
    with get_context("fork").Pool(os.cpu_count() or 2) as pool:
        res = pool.map(_err_job, jobs, chunksize=4)
    err = {}
    for i, k, e in res:
        err.setdefault(i, {})[k] = None if e is None else round(e, 2)
    median = {g: {k: round(float(np.median([err[i][k] for i in ix if err[i].get(k) is not None])), 2) for k in KM} for g, ix in sample.items()}
    full = {}
    for i in base:
        r = R[i]
        x, tbox, rboxes = SF.plan_parts(np.concatenate([r["x"], r["extra"]]))
        pcs = SF.rebuild(x, tbox, r["tfield"], [(rboxes[s], r["rings"][s][1], SF.occ(r["rings"][s][1])) if s < len(r["rings"]) and not r["rings"][s][2] else None for s in range(EF.SLOTS)], SF.occ(r["tfield"]))
        full[r["name"]] = round(100 * SF.chamfer(SF.surface_points([r["mesh"]], 0.004 * r["L"]), np.concatenate([v for v, t in pcs]))[0] / r["L"], 2)
    born, tries, why_not = breed(R, C, plan)
    tm, ts = SF.q8(trunk.modes[:KT])
    lm, ls = SF.q8(limb.modes[:KL])
    real = {}
    for i in base:
        v, t = R[i]["mesh"]
        real[R[i]["name"]] = {"v": SF.b64(np.round(v * 100).clip(-32767, 32767).astype(np.int16)), "t": SF.b64(t.astype(np.uint16 if len(v) < 65536 else np.uint32)), "n": len(v)}
    fams = []
    for r in R:
        if r["family"] not in fams:
            fams.append(r["family"])
    order = ["Shipped fauna (in the game)", "The untested cell's fauna (alpine family)", "The Manta and the species it led to", "Murmuration flyers (the Manta's method)",
             "Predators and prey (the Manta's method)", "Grown fauna", "Archived round 1", "Alpine flora (the untested cell)", "Reef flora (NCA lab, not in the game)"]
    fams = [f for f in order if f in fams] + [f for f in fams if f not in order]
    r4 = lambda a, n=4: [round(float(c), n) for c in a]
    corpus = []
    for i, (r, c) in enumerate(zip(R, C)):
        corpus.append({"name": r["name"], "species": r["species"], "family": r["family"], "kind": r["kind"], "element": r["element"],
                       "stage": r["stage"], "in_game": bool(r["in_game"]), "shipped": bool(r["shipped"]), "L": round(float(r["L"]), 3),
                       "plan_free": not any(l is not None for l in c["limbs"]), "lab": labels(r["x"]),
                       "j": r4(J.pca.code(J.vec(c), NA), 3), "plan": r4(c["plan"][: J.kp], 5), "trunk": r4(c["trunk"]),
                       "limbs": [r4(l) if l is not None else None for l in c["limbs"]],
                       "tocc": round(c["tocc"], 5), "locc": [round(o, 5) if o is not None else None for o in c["locc"]]})
    nvar = int(np.searchsorted(np.cumsum(J.pca.var), 0.9)) + 1
    data = {
        "keys": EF.KEYS + SF.PLAN_EXTRA, "slot_keys": EF.SLOT_KEYS, "slots": EF.SLOTS, "pts": EF.PTS, "dim": EF.DIM,
        "plan": {"mean": plan.mean.round(6).tolist(), "scale": plan.scale.round(6).tolist(), "modes": plan.modes[: J.kp].round(6).tolist(),
                 "sd": plan.sd[: J.kp].round(6).tolist(), "var": plan.var[: J.kp].round(5).tolist()},
        "grid": {"GT": SF.GT, "GL": SF.GL, "S0": SF.S0, "S1": SF.S1, "M": SF.M, "iso": SF.ISO, "clamp": SF.CLAMP},
        "trunk": {"mean": SF.b64(np.round(trunk.mean / SF.CLAMP * 255).clip(0, 255).astype(np.uint8)), "modes": SF.b64(tm), "scale": ts,
                  "sd": trunk.sd[:KT].round(4).tolist(), "var": trunk.var[:KT].round(5).tolist()},
        "limb": {"mean": SF.b64(np.round(limb.mean / SF.CLAMP * 255).clip(0, 255).astype(np.uint8)), "modes": SF.b64(lm), "scale": ls,
                 "sd": limb.sd[:KL].round(4).tolist(), "var": limb.var[:KL].round(5).tolist()},
        "joint": {"kp": J.kp, "kt": KT, "kl": KL, "norm": J.norm.round(6).tolist(), "modes": J.pca.modes[:NA].round(5).tolist(),
                  "sd": J.pca.sd[:NA].round(5).tolist(), "var": J.pca.var[:NA].round(5).tolist()},
        "axes": [{"name": name_of(a), "var": round(a["var"], 5), "cor": [[round(r_, 2), n_] for r_, n_ in a["cor"][:5]], "lo": a["lo"], "hi": a["hi"]} for a in rep],
        "families": fams, "corpus": corpus, "real": real,
        "err": {"ks": KS, "ship": {R[i]["name"]: [err[i].get(k) for k in KS] for i in base}, "median": median, "full": full,
                "stick": {}, "shipped_weight": SF.SHIPPED_WEIGHT, "sample": {g: len(ix) for g, ix in sample.items()}},
        "joint_note": f"The first {NA} eigenlifeforms are shipped; {nvar} carry 90% of the variety.",
        "limits": LIMITS,
        "born": [{k: v for k, v in b.items() if k != "spec"} for b in born], "born_tries": tries, "why_not": why_not,
    }
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    import pprint
    born_dir = os.path.join(HERE, "born")
    os.makedirs(born_dir, exist_ok=True)
    for old in os.listdir(born_dir):
        if old.endswith(".py"):
            os.remove(os.path.join(born_dir, old))
    for b in born:
        spec = b["spec"]
        with open(os.path.join(born_dir, spec["species"].lower() + ".py"), "w") as f:
            f.write(f'"""{spec["species"]}: bred in the eigenlifeform space (eigen/space.py export), not drawn by hand.\n\n'
                    f'Parents: {b["parents"][0]} and {b["parents"][1]}, blended {b["t"]}, nudged. Outline {b["dist"]} from the {b["near"]}; '
                    f'{b["verts"]} vertices. It passes celestial.check. Its surface (the eigen fields) is drawn on the page; the game\n'
                    f'builds this spec as grown spindles until a mesh is baked from the fields. Whether it is a creature is a person\'s to judge.\n"""\n')
            f.write("SPEC = " + pprint.pformat(spec, width=120, sort_dicts=False) + "\n")
    print("wrote", path, os.path.getsize(path) // 1024, "KB;", len(born), "newborns from", tries, "draws; turned away", why_not)
    print("shipped error at K 8/12/24/40:", {R[i]["name"]: [err[i].get(k) for k in (8, 12, 24, 40)] for i in base}, "full", full, "median", median)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fit"
    if cmd == "fields":
        R = rows(refresh=True)
        print(len(R), "lifeforms read")
    elif cmd == "fit":
        fit()
    elif cmd == "montage":
        montage(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "export":
        export(sys.argv[2] if len(sys.argv) > 2 else os.path.join("/tmp", "eigenlifeforms.json"))
