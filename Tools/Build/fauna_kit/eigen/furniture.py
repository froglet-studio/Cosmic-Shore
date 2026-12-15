"""A body's furniture: its prisms and its elemental crystal, in the frame its skin is read in.

Garrett, 2026-12-11: "the places where their prisms and crystal are located should be considered as part of the
respected negative space. the prisms and crystal geometries for different elements should be included." A genome's
skin must keep out of every prism box and out of the crystal, as it keeps out of open water.

    python3 furniture.py measure            share of skin inside prisms or crystal: real bodies, then the v3 genomes
    python3 furniture.py crystals out.json  the four elemental crystals, each at the game's one size

Facts used (Docs/ECOSYSTEM.md):
  §64  every elemental crystal is one size: world scale 3.55 on the Charge body's 1.02 u of half-extent, so its largest
       half-extent is 3.62 world units whatever the element (each prefab's model child equalizes the four models).
  §65  element armour: Mass shields every plain body prism (the shield is the octahedron circumscribing the box, its
       semi-axes 1.5x the prism's); Charge makes every body prism danger; Space and Time keep the prisms as authored.
"""
import os
import sys
import json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))

CRYSTAL_HALF = 1.02 * 3.55          # largest half-extent of every elemental crystal, world units (§64)
SHIELD_SEMI = 1.5                   # a Mass shield's semi-axes, times the prism's half-size (§65)
ELEMENTS = ("Time", "Charge", "Mass", "Space")


def quat_matrix(q):
    """Unity quaternion [x, y, z, w] -> 3x3 rotation (columns are the box's local axes in the body frame)."""
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


_CRYSTALS = {}


def crystals():
    """{element: (verts, tris)} centred, largest half-extent 1 (scale by CRYSTAL_HALF / root_scale to place one)."""
    if _CRYSTALS:
        return _CRYSTALS
    sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
    import crystal_bloom_preview as CB
    for e, (tris, _) in CB.meshes().items():
        if e == "Omni":
            continue
        p = tris.reshape(-1, 3)
        v, inv = np.unique(np.round(p, 6), axis=0, return_inverse=True)
        lo, hi = v.min(0), v.max(0)
        v = (v - (lo + hi) / 2) / ((hi - lo).max() / 2)
        _CRYSTALS[e] = (v, inv.reshape(-1, 3))
    return _CRYSTALS


_HULLS = {}


def hull(e):
    """The crystal's convex hull as plane equations (n . x + d <= 0 inside), at unit size."""
    if e not in _HULLS:
        from scipy.spatial import ConvexHull
        _HULLS[e] = ConvexHull(crystals()[e][0]).equations
    return _HULLS[e]


def specs():
    import eigenfauna as EF
    return {f: (s, sp) for f, s, sp in EF.load_specs()}


def of_spec(spec, shipped, form=None):
    """{'prisms': [{c, R, h, kind, shielded, sway}], 'heart': [x,y,z] or None, 'root': root_scale} in the skin's frame.
    `form` is the elemental form a grown body's skin was read from (elements.form)."""
    import body as BODY
    import eigenfauna as EF
    src = form if form is not None else spec
    made = BODY.from_spec(src)
    turn = None
    if shipped and spec.get("limbs"):
        ax = EF.orient_axis([[list(map(float, q)) for q in L["at"]] for L in spec.get("limbs", [])])
        turn = np.array([EF.AXES[ax](list(r)) for r in np.eye(3)]).T     # columns: where x, y, z go
    root = float(made.get("root_scale") or spec.get("root_scale") or 1.0)
    out = []
    for p in made["prisms"]:
        c, R = np.asarray(p["at"], float), quat_matrix(p["q"])
        if turn is not None:
            c, R = turn @ c, turn @ R
        out.append({"name": p["name"], "c": c, "R": R, "h": np.asarray(p["size"], float) / 2, "kind": p["kind"],
                    "shielded": bool(p.get("shielded")), "sway": p.get("sway")})
    heart = made.get("heart")
    hc = None
    if heart:
        hc = np.asarray(heart["at"], float)
        if turn is not None:
            hc = turn @ hc
    return {"prisms": out, "heart": hc, "root": root}


def signed_depth(P, furn, element="Time", crystal_scale=None):
    """How deep each point lies inside the furniture (0 outside), in the frame's units: the largest over prism boxes
    and the crystal hull."""
    P = np.asarray(P, float)
    d = np.zeros(len(P))
    for pr in furn["prisms"]:
        q = (P - pr["c"]) @ pr["R"]                     # into the box's frame
        inside = np.min(pr["h"] - np.abs(q), axis=1)  # > 0 inside: distance to the nearest face
        d = np.maximum(d, inside)
    if furn["heart"] is not None:
        s = crystal_scale if crystal_scale is not None else CRYSTAL_HALF / furn["root"]
        H = hull(element)
        x = (P - furn["heart"]) / s
        inside = -(x @ H[:, :3].T + H[:, 3]).max(1) * s
        d = np.maximum(d, inside)
    return np.maximum(d, 0)


def inside_share(V, T, furn, tol=0.0, element="Time"):
    """Share of a mesh's area whose face centres lie more than tol inside a prism or the crystal."""
    V, T = np.asarray(V, float), np.asarray(T, int)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    ar = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    d = signed_depth((a + b + c) / 3, furn, element)
    return float(100 * ar[d > tol].sum() / max(ar.sum(), 1e-12))


def furniture_of_row(r, S=None):
    """The furniture of a lifeform-library row (the frame its 'mesh' is in)."""
    S = S or specs()
    shipped, spec = S[r["file"]]
    if shipped and "segments" in spec:
        return None                                   # the worm colony is laid out by worm.py, segment by segment
    if shipped:
        return of_spec(spec, True)
    import elements as EL
    try:
        f = EL.form(spec, r.get("element") or "Time")
    except BaseException:
        f = EL.form(spec, r.get("element") or "Time", refit=False)
    return of_spec(spec, False, f)


def measure(fits=os.environ.get("GENOME_OUT", "/tmp/genome_v3")):
    import genome as G
    S = specs()
    B = G.bodies(("fauna",))
    rows = []
    for name, r in sorted(B.items()):
        fu = furniture_of_row(r, S)
        if fu is None:
            continue
        v, t = r["mesh"]
        tol = 0.005 * r["L"]
        real = inside_share(v, t, fu, tol)
        gen = None
        import glob
        got = sorted(glob.glob(os.path.join(fits, name.replace(" ", "_") + "_s*.npz")))
        if got:
            g = dict(np.load(got[0], allow_pickle=True))
            gv, gt = G.decode(g)
            gen = inside_share(gv, gt, fu, tol)
        rows.append((name, len(fu["prisms"]), fu["heart"] is not None, real, gen))
        print(f"{name:24s} prisms {len(fu['prisms']):2d} crystal {'y' if fu['heart'] is not None else 'n'}  real {real:5.2f}%  genome {gen if gen is None else round(gen, 2)}%", flush=True)
    re = np.array([x[3] for x in rows])
    ge = np.array([x[4] for x in rows if x[4] is not None])
    print(f"\nreal bodies: median {np.median(re):.2f}%  max {re.max():.2f}%   genomes: median {np.median(ge):.2f}%  p90 {np.percentile(ge, 90):.2f}%  max {ge.max():.2f}%")
    return rows


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "measure"
    if cmd == "measure":
        measure()
    elif cmd == "crystals":
        C = crystals()
        json.dump({e: {"v": np.round(v, 4).ravel().tolist(), "t": t.ravel().tolist()} for e, (v, t) in C.items()},
                  open(sys.argv[2], "w"))
        for e, (v, t) in C.items():
            print(e, len(v), "verts", len(t), "tris")


# ---------------------------------------------------------------- the worm colony, member by member

# WormSegmentFauna.heartLocalPosition on the three member prefabs (Assets/_Prefabs/FloraAndFauna/Worm*Segment.prefab):
# the head's heart nests inside its armour cage, a body segment's at the front face of its core prism (the crystal
# leads), the tail's at its centre.
WORM_HEART = {"head": [0.0, 0.0, -13.14], "body": [0.0, 0.0, 3.0], "tail": [0.0, 0.0, 0.0]}
WORM_ROLE_NAME = {"head": "Worm Colony Head", "body": "Worm Colony Segment", "tail": "Worm Colony Tail"}


def worm_index(role, n):
    """The member's place in a fresh colony of n body segments (head 0, first body 1, tail n + 1)."""
    return {"head": 0, "body": 1, "tail": n + 1}[role]


def worm_roles(spec):
    """{role: (verts, tris, furniture)} for the colony's three members, each in its own segment space. A member's
    heart is one world size, so in segment space it is CRYSTAL_HALF / (KaijuScale * taper^index)."""
    import body as BODY
    import surface as SF
    made = BODY.from_spec(spec)["segments"]
    n = spec["numbers"]
    kaiju = float(n.get("kaiju_scale", 4.97))
    out = {}
    for role, part in made.items():
        v, t = SF.soup([(np.asarray(w["verts"], float), np.asarray(w["tris"], int)) for w in part["wires"]])
        prisms = [{"name": p["name"], "c": np.asarray(p["at"], float), "R": quat_matrix(p["q"]),
                   "h": np.asarray(p["size"], float) / 2, "kind": p["kind"], "shielded": bool(p.get("shielded")), "sway": None}
                  for p in part["prisms"]]
        s = kaiju * n["taper_per_segment"] ** worm_index(role, int(n["spawn_segment_count"]))
        out[role] = (v, t, {"prisms": prisms, "heart": np.asarray(WORM_HEART[role], float), "root": s})
    return out


# ---------------------------------------------------------------- in a genome's normalized frame (fitting)

def torch_furniture(furn, c0, L):
    """The furniture in the frame genome.fit works in ((x - c0) / L). The crystal is the union of the four elements'
    crystals (one fit serves every element form), each its convex hull."""
    import torch
    f = lambda a: torch.tensor(np.asarray(a, float), dtype=torch.float32)
    pr = furn["prisms"]
    out = {"C": f([(p["c"] - c0) / L for p in pr]) if pr else None, "R": f([p["R"] for p in pr]) if pr else None,
           "H": f([p["h"] / L for p in pr]) if pr else None, "heart": None}
    if furn.get("heart") is not None:
        s = CRYSTAL_HALF / furn["root"] / L
        out["heart"] = f((np.asarray(furn["heart"]) - c0) / L)
        out["s"] = s
        out["planes"] = [f(hull(e)) for e in ELEMENTS]
    return out


def depth_torch(X, F):
    import torch
    d = torch.zeros(len(X))
    if F["C"] is not None:
        q = torch.einsum("pkj,kji->pki", (X[:, None, :] - F["C"][None]), F["R"])
        d = torch.maximum(d, (F["H"][None] - q.abs()).min(-1).values.max(1).values)
    if F["heart"] is not None:
        x = (X - F["heart"]) / F["s"]
        for H in F["planes"]:
            d = torch.maximum(d, -(x @ H[:, :3].T + H[:, 3]).max(1).values * F["s"])
    return d.clamp(min=0)


def depth_np(X, F):
    import torch
    with torch.no_grad():
        return depth_torch(torch.tensor(np.asarray(X, float), dtype=torch.float32), F).numpy()
