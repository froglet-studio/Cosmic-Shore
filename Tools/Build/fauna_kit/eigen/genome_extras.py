"""What the Mesh genomes page draws beside each genome: its prisms and crystal in every element, how it moves, and the
worm colony's numbers. Written next to the genome export and inlined by genome_build.js as GD.extra.

    GENOME_OUT=/tmp/genome_v4 python3 genome_extras.py /tmp/ef/genome_extra.json
"""
import os
import sys
import json
import glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import genome as G
import furniture as FU
import motion as MO


def _f16(a):
    import base64
    return base64.b64encode(np.asarray(a, np.float32).astype(np.float16).tobytes()).decode()


def r4(a):
    return np.round(np.asarray(a, float), 4).ravel().tolist()


def element_scales(r, spec, shipped):
    """{element: the body's scale in that element / its base scale}: the crystal is one world size, so a bigger form
    carries a relatively smaller crystal."""
    out = {e: 1.0 for e in FU.ELEMENTS}
    if r.get("role"):
        return out
    if shipped:
        root = spec.get("root_scale") or 1.0
        for e in FU.ELEMENTS:
            bs = ((spec.get("variants") or {}).get(e) or {}).get("body_scale") or 0.0
            out[e] = bs / root if bs > 0 else 1.0
    else:
        for e in FU.ELEMENTS:
            out[e] = float(((spec.get("elements") or {}).get(e) or {}).get("body_scale") or 1.0)
    return out


def furniture_json(fu, c0, L):
    return {"prisms": [{"n": p["name"], "c": r4((p["c"] - c0) / L), "R": r4(p["R"]), "h": r4(p["h"] / L), "k": p["kind"],
                        "sh": p["shielded"]} for p in fu["prisms"]],
            "heart": None if fu.get("heart") is None else r4((np.asarray(fu["heart"]) - c0) / L),
            "crystal": FU.CRYSTAL_HALF / fu["root"] / L}


WORM_ASSET = "Assets/_SO_Assets/Lifeforms/WormColonyConfig.asset"


def worm_config():
    """WormColonyConfig.asset's numbers, as WormFauna reads them (scalar fields only)."""
    import re
    path = os.path.join(MO.REPO, WORM_ASSET)
    out = {"source": WORM_ASSET + ", WormFauna.cs"}
    for k, v in re.findall(r"(?m)^  ([A-Z]\w+): (-?[0-9.]+)$", open(path).read()):
        out[k] = float(v)
    return out


def main(out):
    B = G.bodies(("fauna",))
    S = FU.specs()
    extra = {"bodies": {}, "crystals": {e: {"v": r4(v), "t": np.asarray(t).ravel().tolist()} for e, (v, t) in FU.crystals().items()},
             "shield": FU.SHIELD_SEMI}
    for name, r in sorted(B.items()):
        got = sorted(glob.glob(os.path.join(G.OUT, "".join(ch if ch.isalnum() else "_" for ch in name) + ".*.npz")))
        if not got:
            continue
        g = dict(np.load(got[0], allow_pickle=True))
        c0, L = np.asarray(g["centre"], float), float(g["L"])
        fu = G.furniture(r)
        if fu is None:
            continue
        shipped, spec = S[r["file"]]
        try:
            mo = MO.of_body(name, r, g, fu, S)
        except Exception as e:
            print(name, "motion:", type(e).__name__, e, file=sys.stderr)
            mo = {"kind": "still"}
        for k in ("pts", "S", "C"):                            # the wave's points as half floats (the page reads f16)
            if k in mo:
                mo[k] = _f16(mo[k])
        extra["bodies"][name] = {"c0": r4(c0), "L": round(L, 4), "furniture": furniture_json(fu, c0, L),
                                 "scale": element_scales(r, spec, shipped), "motion": mo, "role": r.get("role")}
        print(name, mo["kind"], len(fu["prisms"]), "prisms", flush=True)
    extra["worm"] = worm_config()
    with open(out, "w") as f:
        json.dump(extra, f, separators=(",", ":"))
    print("wrote", out, round(os.path.getsize(out) / 1e6, 2), "MB")


if __name__ == "__main__":
    main(sys.argv[1])
