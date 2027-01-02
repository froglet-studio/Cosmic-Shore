#!/usr/bin/env python3
"""Write the ladder page's data from the kit: every rung's body as the parameters the page rebuilds it from.

    python3 Tools/Build/fauna_kit/ladder/export.py [out.json]      # default /tmp/ladder/out/ladder.json
    python3 Tools/Build/fauna_kit/ladder/export.py --parity [out]  # the kit's own vertices, for the JS builder's test

A GROWN limb is exported as its resolved parameters (path, girth, strands, twist, barbs, sway, glow): wire.js rebuilds
organic.tube from them, and the parity test holds that rebuild to body.from_spec. A BRAID limb (the shipped braid mesh
posed from -> to) and a SHIPPED body's meshes are exported as packed static parts, each with the axis it lies along.
Everything is in world units at the body's own root scale, so the crystal is 3.55 across in every body.
"""
import base64
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, KIT)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(KIT, "eigen"))
import body as BODY  # noqa: E402
import celestial as C  # noqa: E402
import spindle as SP  # noqa: E402
import ladder as L  # noqa: E402
try:
    import elements as EL  # noqa: E402
except Exception:      # the forms are an extra: the ladder exports without them
    EL = None

OUT = "/tmp/ladder/out/ladder.json"
LIMB_KEYS = ("name", "parent", "to_limb", "path", "girth", "strands", "twist", "ties", "step", "normal", "barbs", "sway",
             "glow", "design", "wire", "section")
VIDELER = (0.02, -0.0825, 0.1625)      # carangiform amplitude envelope, shares of body length (Videler & Hess 1984)
STROUHAL = 0.3                         # Taylor, Nudds & Thomas 2003


def b64(fmt, values):
    return base64.b64encode(struct.pack("<%d%s" % (len(values), fmt), *values)).decode()


def pack_mesh(verts, tris, scale):
    """Vertices as float32 and the unique edges of the triangles: the page draws wires."""
    edges = set()
    for a, b, c in tris:
        for u, v in ((a, b), (b, c), (c, a)):
            if u != v:
                edges.add((min(u, v), max(u, v)))
    flat = [float(c) * scale for v in verts for c in v]
    return {"n": len(verts), "v": b64("f", flat), "e": b64("I", [i for e in sorted(edges) for i in e])}


def axis_of(verts, scale, hint=None):
    """The segment a static part lies along, from the end nearest the crystal: its centreline for a transition."""
    if hint:
        return [[float(c) * scale for c in hint[0]], [float(c) * scale for c in hint[1]]]
    n = len(verts)
    c = [sum(v[i] for v in verts) / n for i in range(3)]
    best, bd = None, -1.0
    for d in ([1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, -1, 0], [1, 0, 1], [1, 0, -1], [0, 1, 1], [0, 1, -1]):
        d = C.unit(d)
        t = [C.dot(C.sub(v, c), d) for v in verts]
        if max(t) - min(t) > bd:
            bd, best = max(t) - min(t), (d, min(t), max(t))
    d, lo, hi = best
    a, b = C.add(c, C.mul(d, lo)), C.add(c, C.mul(d, hi))
    if C.norm(a) > C.norm(b):
        a, b = b, a
    return [[x * scale for x in a], [x * scale for x in b]]


def prism_rank(prisms):
    """Outermost dies first (the body starves from the outside in); a sting goes last of all."""
    order = sorted(range(len(prisms)), key=lambda i: (prisms[i].get("role") == "stinger", -C.norm(prisms[i]["at"])))
    rank = [0] * len(prisms)
    for r, i in enumerate(order):
        rank[i] = r
    return rank


def shipped_motion(key, spec, made, scale):
    """The game's own motion for a shipped body, in the page's units (the same sources as eigen/motion.py)."""
    if key == "shark":      # SharkSwimAnim.anim: Body_2 yaws +-15 degrees on a 2 s loop; every bone sits under it
        try:
            import motion as MO
            piv = [float(v) for v in MO.shark_pivot()]
        except Exception:
            piv = [0.0, 1.49, -1.88]
        return {"kind": "clip", "keys": [[0, 0, 0], [0.5, -15, 0], [1, 0, 30], [1.5, 15, 0], [2, 0, 0]],
                "pivot": [v * scale for v in piv], "axis": [0, 1, 0], "source": "SharkSwimAnim.anim"}
    if key == "quadfish":
        return {"kind": "shear", "amp": 0.13, "freq": 5.2, "origin": [0, 0, 0], "source": "QuadFishSpindleMaterial"}
    if key == "tadpole":
        return {"kind": "shear", "amp": 0.08, "freq": 1.4, "origin": [0, 0, 0], "source": "SpindleMaterial"}
    if key == "clawfish":
        z = [v[2] * scale for w in made["wires"] for v in w["verts"]]
        Lw = max(z) - min(z)
        U = float(spec["numbers"].get("min_speed", 10.0))
        return {"kind": "carangiform", "coef": [c * Lw for c in VIDELER], "lambda": 1.0, "hz": STROUHAL * U / (2 * sum(VIDELER) * Lw),
                "head": max(z), "tail": min(z), "source": "Videler & Hess 1984; Taylor, Nudds & Thomas 2003"}
    return {"kind": "still"}


def body_of(key):
    spec, shipped = L.load(key)
    if spec is None:
        return None
    made = BODY.from_spec(spec)
    scale = float(made.get("root_scale", 1.0)) if shipped else 1.0
    out = {"key": key, "name": spec.get("species", key.title()), "count": len(spec["prisms"]), "symmetry": spec.get("symmetry", 2),
           "sway_hz": spec.get("sway_hz") or 0.5, "kind": "shipped" if shipped else "grown", "premise": spec.get("premise", ""),
           "role": spec.get("role", ""), "limbs": [], "membranes": [], "meshes": [], "prisms": [], "motion": None,
           "elements": spec.get("elements") if isinstance(spec.get("elements"), dict) else None, "larva": spec.get("larva"),
           "heart_at": [round(float(v) * scale, 4) for v in ((made.get("heart") or {}).get("at") or [0.0, 0.0, 0.0])]}
    if shipped:
        for w in made["wires"]:
            out["meshes"].append(dict(pack_mesh(w["verts"], w["tris"], scale), name=w["name"], limb=w.get("limb"), parent=None,
                                      pivot=None, beat=None, axis=axis_of(w["verts"], scale)))
        out["motion"] = shipped_motion(key, spec, made, scale)
    else:
        by = {s["name"]: s for s in spec["spindles"]}
        for s in spec["spindles"]:
            r = SP.resolve(s)
            if r.get("mesh") == "grown":
                out["limbs"].append({k: r[k] for k in LIMB_KEYS if r.get(k) is not None})
        for w in made["wires"]:
            if w.get("source") != "grown":
                s = by[w["limb"]]
                out["meshes"].append(dict(pack_mesh(w["verts"], w["tris"], 1.0), name=w["name"], limb=w["limb"], parent=w.get("parent"),
                                          pivot=w.get("pivot"), beat=w.get("beat"), axis=axis_of(w["verts"], 1.0, (s["from"], s["to"]))))
        out["membranes"] = [{"name": m["name"], "a": m["a"], "b": m["b"], "across": m.get("across", 9), **({"every": m["every"]} if "every" in m else {})} for m in spec.get("membranes", [])]
    if not shipped and EL is not None:
        out["forms"] = forms_of(spec, out)
    rank = prism_rank(made["prisms"])
    for p, r in zip(made["prisms"], rank):
        out["prisms"].append({"name": p["name"], "kind": p["kind"], "role": p.get("role"), "limb": p.get("limb"),
                              "at": [round(v * scale, 4) for v in p["at"]], "q": p["q"], "size": [round(v * scale, 4) for v in p["size"]],
                              "rank": r, "sway": p.get("sway")})
    return out


def forms_of(spec, base):
    """The body's four element forms as the kit makes them (elements.form): each one's grown limbs and membranes, its
    beat, and at Space the needle each prism becomes. A form the same as the base body is left out. The base body's
    limbs come first and in the same order in every form, so a limb keeps its id across the four."""
    out = {}
    names = [l["name"] for l in base["limbs"]]
    for el in ("Time", "Charge", "Mass", "Space"):
        try:
            f = EL.form(spec, el)
        except SystemExit as e:
            print(f"  {base['key']} {el}: no form ({str(e)[:100]})")
            continue
        except Exception as e:
            print(f"  {base['key']} {el}: no form ({e!r})"[:160])
            continue
        limbs = []
        for sp in f["spindles"]:
            r = SP.resolve(sp)
            if r.get("mesh") == "grown":
                limbs.append({k: r[k] for k in LIMB_KEYS if r.get(k) is not None})
        if [l["name"] for l in limbs[:len(names)]] != names:
            print(f"  {base['key']} {el}: the form reorders the body's limbs; left out")
            continue
        mem = [{"name": m["name"], "a": m["a"], "b": m["b"], "across": m.get("across", 9), **({"every": m["every"]} if "every" in m else {})} for m in f.get("membranes", [])]
        one = {"limbs": limbs, "membranes": mem, "sway_hz": f.get("sway_hz") or base["sway_hz"], "feeling": f.get("feeling", "")}
        if el == "Space":
            one["sizes"] = [[round(float(v), 4) for v in p["size"]] for p in f["prisms"]]
        if el == "Time" and limbs == base["limbs"] and mem == base["membranes"]:
            continue
        out[el] = one
    return out


def crystals():
    try:
        import furniture as FU
        out = {}
        for el, (v, t) in FU.crystals().items():
            out[el] = {"v": [round(float(x), 4) for row in v for x in row], "t": [int(x) for row in t for x in row]}
        return out
    except Exception as e:
        print("crystal meshes not read:", repr(e)[:120])
        return {}


def export(path=OUT):
    rungs = L.rungs()
    want = sorted({k for n in rungs for k in rungs[n][:6]})          # the flagship and up to five alternates a rung
    bodies = {}
    for k in want:
        try:
            b = body_of(k)
        except Exception as e:
            print(f"  {k}: not exported ({repr(e)[:140]})")
            b = None
        if b:
            if k in L.NEW:
                b["new"] = True      # made for the ladder: the page marks its rung
            bodies[k] = b
    data = {"cell": L.CELL, "per_crystal": L.PER_CRYSTAL, "tiers": L.TIERS, "heart": C.HEART_WORLD,
            "rungs": {str(n): [k for k in rungs[n] if k in bodies] for n in rungs}, "bodies": bodies, "crystals": crystals(),
            "transitions": {}}
    try:
        import morph as M
        data["transitions"], bars = M.plans(data)
        data["transition_bars"] = bars
    except Exception as e:
        print("transitions not planned:", repr(e)[:200])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"wrote {path}: {len(bodies)} bodies, {os.path.getsize(path) / 1e6:.2f} MB, rungs with a body: {sum(1 for n in rungs if data['rungs'][str(n)])}")
    return data


def parity(path):
    """The kit's own grown vertices (limb by limb, membranes too), for the JS builder to be held to."""
    out = {}
    for k in L.keys():                       # every body that loads: the grown ones are held to the bar
        spec, shipped = L.load(k)
        if spec is None or shipped:
            continue
        try:
            made = BODY.from_spec(spec)
        except Exception as e:               # a spec a creature agent is still writing
            print(f"  skipped {k}: {e!r}")
            continue
        if any(w.get("source") != "grown" for w in made["wires"]):
            continue
        out[k] = {"body": body_of(k), "wires": [{"name": w["name"], "membrane": bool(w.get("membrane")), "verts": w["verts"],
                                                "edges": [list(e) for e in w["edges"]], "sway": w["sway"], "glow": w["glow"]} for w in made["wires"]]}
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"wrote {path}: {len(out)} bodies: {', '.join(out)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--parity":
        parity(a[1] if len(a) > 1 else "/tmp/ladder/test/parity.json")
    else:
        export(a[0] if a else OUT)
