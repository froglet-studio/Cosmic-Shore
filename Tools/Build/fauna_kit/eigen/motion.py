"""How each body moves, carried onto its genome's vertices. Garrett, 2026-12-11: "everything should be animated
according to its form."

Bimodal (Garrett, 2026-12-11: perfect science or bonkers, never close): every body moves EXACTLY as the game moves it
where the game says how, and by a published biological model where it does not. Nothing is tuned by eye.

  grown fauna   the game's own wave: each vertex carries a sine and a cosine part (organic.sway6, written into the mesh
                by unity_port and played by SpindleGrownSway.hlsl), offset = S sin(t) + C cos(t), t = 2 pi sway_hz clock.
  Shark         SharkSwimAnim.anim: Body_2 yaws -90 -> -105 -> -90 -> -75 -> -90 degrees over a 2 s loop (Hermite keys,
                slopes 0, 0, 30, 0, 0 deg/s). Every bone of the shark sits under Body_2, so the whole body and its
                prisms turn together about Body_2's pivot.
  QuadFish      SpindleSway.hlsl on QuadFishSpindleMaterial (amplitude 0.13, 5.2 rad/s): x += A z sin(t), y += 0.45 A z
                sin(0.73 t + pi/2), z along the mesh from its origin; its four fins stroke by QuadFishSwimDriver at
                cruise (min speed 16 >= speedForFullStroke 14): 26 degrees at 2.2 Hz, phase pi where x*y < 0.
  Tadpole       SpindleSway.hlsl on SpindleMaterial (0.08, 1.4 rad/s) from the heart.
  Clawfish      no game motion: carangiform swimming, the body's midline h(s, t) = A(s) sin(2 pi (s / lambda - f t)),
                A(s) = L (0.02 - 0.0825 s + 0.1625 s^2) (Videler & Hess 1984, mackerel), lambda = 1 body length, and f
                from the Strouhal number St = f (2 A(1)) / U = 0.3 (Taylor, Nudds & Thomas 2003) at its min speed.
  Brittlestar   no game motion beyond the rig's damped arms: rowing (Astley 2012, J Exp Biol 215: 1923): one leading
                arm, the two pairs beside and behind it sweep in mirror image, the pairs half a cycle apart.
  Worm colony   WormFauna's own rules, run live on the page (worm.js section of the page): leader yaw sin(2.2 t) 12
                degrees, follow-the-leader at FollowSharpness 5 and RotationSharpness 4, link spacing by role.
"""
import os
import sys
import math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))

SHARK_KEYS = [[0.0, 0.0, 0.0], [0.5, -15.0, 0.0], [1.0, 0.0, 30.0], [1.5, 15.0, 0.0], [2.0, 0.0, 0.0]]   # t, deg, slope
STROUHAL = 0.3
VIDELER = [0.02, -0.0825, 0.1625]


def _sample(P, n, seed=0):
    """Up to n of the points, spread evenly (farthest-point order from a random start)."""
    if len(P) <= n:
        return np.arange(len(P))
    rng = np.random.default_rng(seed)
    ix = [int(rng.integers(len(P)))]
    d = np.linalg.norm(P - P[ix[0]], axis=1)
    for _ in range(n - 1):
        j = int(d.argmax())
        ix.append(j)
        d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
    return np.array(ix)


def _nearest(A, B):
    from scipy.spatial import cKDTree
    return cKDTree(B).query(A)[1]


def shark_pivot():
    """Body_2's pivot and turning axis in the shark's body frame (the frame its skin is read in)."""
    import fbx_model as FM
    import body as BODY
    import eigenfauna as EF
    m = FM.load(os.path.join(REPO, "Assets/_Models/Fauna/Shark_model.fbx"))
    N = m["nodes"]
    b2 = [i for i, n in N.items() if n["name"] == "Body_2"][0]
    spec = [sp for f, s, sp in EF.load_specs() if f == "shark"][0]
    w = BODY.from_spec(spec)["wires"][0]
    mesh = m["meshes"][0]
    X = np.c_[np.asarray(mesh["verts"]), np.ones(len(mesh["verts"]))]
    A = np.linalg.lstsq(X, np.asarray(w["verts"]), rcond=None)[0]       # the mesh's own frame -> the body frame (exact)
    Mw, Bw = np.asarray(N[mesh["node"]]["world"]), np.asarray(N[b2]["world"])
    piv = np.r_[np.linalg.solve(Mw, Bw[:, 3])[:3], 1] @ A
    ax = np.linalg.solve(Mw[:3, :3], Bw[:3, 2]) @ A[:3]
    return piv, ax / np.linalg.norm(ax)


def of_body(name, r, g, furn, specs):
    """The motion record for one body, in its genome's normalized frame ((x - centre) / L)."""
    import genome as G
    c0, L = np.asarray(g["centre"], float), float(g["L"])
    V, _ = G.decode(g)                                       # genome vertices in the body frame
    shipped, spec = specs[r["file"]] if r.get("file") in specs else (True, None)
    out = {"kind": "still"}
    if r.get("role"):                                        # a worm colony member: moved by the colony, on the page
        return {"kind": "colony"}
    if not shipped:
        import body as BODY
        import elements as EL
        try:
            f = EL.form(spec, r.get("element") or "Time")
        except BaseException:
            f = EL.form(spec, r.get("element") or "Time", refit=False)
        wires = BODY.from_spec(f)["wires"]
        P, SW, WI = [], [], []
        for i, w in enumerate(wires):
            P += w["verts"]
            SW += w["sway"] if w.get("sway") else [[0.0] * 6] * len(w["verts"])
            WI += [i] * len(w["verts"])
        P, SW, WI = np.asarray(P, float), np.asarray(SW, float), np.asarray(WI)
        k = _sample(P, 600)                                   # the wave's source points; the page gives each genome
        out = {"kind": "grown", "pts": ((P[k] - c0) / L).ravel().tolist(),   # vertex its nearest one (any strand order) "hz": float(f.get("sway_hz", 0.5)),
               "prism_sway": [None if p.get("sway") is None else (np.asarray(p["sway"]) / L).tolist() for p in furn["prisms"]]}
        if np.abs(SW).max() > 0:
            out["S"], out["C"] = (SW[k, :3] / L).ravel().tolist(), (SW[k, 3:] / L).ravel().tolist()
        if any(w.get("beat") for w in wires):                 # per-spindle beats: a rotation about each limb's root,
            idx = {w["name"]: i for i, w in enumerate(wires)}  # riding its parent's (the game's transform hierarchy)
            out["beats"] = [{"pivot": ((np.asarray(w["pivot"], float) - c0) / L).tolist(), "beat": w.get("beat"),
                             "parent": idx.get(w.get("parent"), -1)} for w in wires]
            out["w"] = WI[k].tolist()
            out["pw"] = [idx.get(p.get("limb"), -1) for p in furn["prisms"]]
        return out
    sp = spec.get("species", r["file"])
    root = float(spec.get("root_scale") or 1.0)
    if sp == "Shark":
        piv, ax = shark_pivot()
        return {"kind": "clip", "pivot": ((piv[:3] - c0) / L).tolist(), "axis": ax.tolist(), "keys": SHARK_KEYS,
                "source": "SharkSwimAnim.anim"}
    if sp == "QuadFish":
        return {"kind": "shear", "amp": 0.13, "freq": 5.2, "origin": ((np.zeros(3) - c0) / L).tolist(),
                "fins": {"deg": 26.0, "hz": 2.2}, "source": "QuadFishSpindleMaterial + QuadFishSwimDriver"}
    if sp == "Tadpole":
        h = furn.get("heart")
        o = np.zeros(3) if h is None else np.asarray(h)
        return {"kind": "shear", "amp": 0.08, "freq": 1.4, "origin": ((o - c0) / L).tolist(), "source": "SpindleMaterial"}
    if sp == "Clawfish":
        Lw = L * root
        U = float(spec["numbers"]["min_speed"])
        f = STROUHAL * U / (2 * VIDELER_TAIL() * Lw)
        z = V[:, 2]
        return {"kind": "carangiform", "coef": VIDELER, "lambda": 1.0, "hz": f, "head": float((z.max() - c0[2]) / L),
                "tail": float((z.min() - c0[2]) / L), "source": "Videler & Hess 1984; Taylor, Nudds & Thomas 2003"}
    if sp == "Brittlestar":
        h = furn.get("heart")
        o = np.zeros(3) if h is None else np.asarray(h)
        U = float(spec["numbers"]["min_speed"])
        arm = np.linalg.norm(V[:, :2] - o[:2], axis=1).max() * root
        az = [math.atan2(float(c["at"][-1][1]) - o[1], float(c["at"][-1][0]) - o[0]) for c in spec.get("limbs", [])]
        return {"kind": "rowing", "centre": ((o - c0) / L).tolist(), "arms": az, "deg": 20.0,
                "hz": U / (0.5 * arm), "disk": 0.15, "source": "Astley 2012"}
    return out


def VIDELER_TAIL():
    return sum(VIDELER)


def hermite(keys, t):
    """Unity's curve between keys (t, value, slope): cubic Hermite with the keys' own slopes."""
    T = keys[-1][0]
    t = t % T
    for (t0, v0, m0), (t1, v1, m1) in zip(keys, keys[1:]):
        if t <= t1:
            h = t1 - t0
            s = (t - t0) / h
            return ((2 * s ** 3 - 3 * s ** 2 + 1) * v0 + (s ** 3 - 2 * s ** 2 + s) * h * m0
                    + (-2 * s ** 3 + 3 * s ** 2) * v1 + (s ** 3 - s ** 2) * h * m1)
    return keys[-1][1]


if __name__ == "__main__":
    piv, ax = shark_pivot()
    print("Body_2 pivot", piv.round(3), "axis", ax.round(3))
    print("clip at 0, .5, 1, 1.5:", [round(hermite(SHARK_KEYS, t), 2) for t in (0, 0.5, 1, 1.25, 1.5)])
