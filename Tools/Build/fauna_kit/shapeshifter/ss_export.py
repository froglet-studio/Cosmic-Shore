"""shapeshifter.json: everything the page needs, read from the model (shapeshifter.py), the ladder and the colonies."""
import base64
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shapeshifter as S     # noqa: E402
import galaxy as GX          # noqa: E402
import forms as FO           # noqa: E402
import genome as G           # noqa: E402
import basis as B            # noqa: E402

NEW_FITS = None


def f16(a):
    return base64.b64encode(np.asarray(a, np.float16).tobytes()).decode()


def new_fits():
    """Names whose genome was fitted here, to the body as its spec grows it; the older fits read each species' base
    record, which is its Time form where it has one."""
    global NEW_FITS
    if NEW_FITS is None:
        old = {str(np.load(os.path.join("/mnt/project-files/mesh-genomes/fits_v4", f))["name"]) for f in os.listdir("/mnt/project-files/mesh-genomes/fits_v4") if f.endswith(".npz")}
        NEW_FITS = {f["name"] for f in FO.all_forms()} - old
    return NEW_FITS


def body_of(f):
    b = S.body_json(f)
    fitted = "base"
    forms = b.pop("forms", None)
    if forms and forms.get("Time") and f["name"] not in new_fits():
        b["limbs"], b["membranes"], fitted = forms["Time"]["limbs"], forms["Time"]["membranes"], "Time"
        if forms["Time"].get("sway_hz"):
            b["sway_hz"] = forms["Time"]["sway_hz"]
    for k in ("elements", "larva", "motion", "role"):
        b.pop(k, None)
    b["premise"] = (b.get("premise") or "")[:160]
    b["fitted"] = fitted
    for p in b["prisms"]:
        p.pop("sway", None); p.pop("limb", None); p.pop("name", None)
    return b


def export(path):
    res, forms, net, rt = S.bars(verbose=True)
    idx = {f["name"]: i for i, f in enumerate(forms)}
    D = res["state"]["D"]
    out_forms = []
    for f in forms:
        b = body_of(f)
        st = S.seats(f, b)
        _, root = S.turn_of(f)
        r = rt.get(f["name"], {})
        e = f["g"]["err"]
        row = dict(key=f["key"], name=f["name"], kind=f["kind"], count=f["prisms"], shipped=bool(f["shipped"]), ws=root,
                   centre=[round(float(v), 4) for v in f["g"]["centre"]], body=b, seat=[s[0] for s in st],
                   fit=dict(body_verts=round(e["body_verts"], 2), negative=round(e.get("negative_space_pct", 0.0), 1)))
        if f["kind"] == "small":
            row["down"] = None if not r.get("down") else dict(to=idx[r["down"]["to"]], viable=r["down"]["viable"])
            row["up"] = None if not r.get("up") else dict(to=idx[r["up"]["to"]], viable=r["up"]["viable"])
            row["side"] = [idx[n] for n in r.get("side", [])]
            row["downs"] = [idx[e["to"]] for e in net[f["name"]]["down"] if S.viable(e)][:3]
            row["ups"] = [idx[e["to"]] for e in net[f["name"]]["up"] if S.viable(e)][:3]
            row["adj"] = sorted({idx[e["to"]] for way in ("down", "up", "side") for e in net[f["name"]][way] if S.viable(e)})      # every line that passes: what steering may use
        out_forms.append(row)
    import colony as CO
    colonies = {}
    cj = json.load(open("/tmp/ladder/out/colony.json")) if os.path.exists("/tmp/ladder/out/colony.json") else None
    for key in ("whale", "volvox"):
        col = CO.load_colony(key).COLONY
        if any("part " + s["part"] not in idx for s in CO.stations(key, col["crystals"][1])):
            print("colony", key, "left out: a member has no genome yet")
            continue
        c = col["crystals"][1]
        sts = CO.stations(key, c)
        mo = CO.station_motion(key, c, sts)
        colonies[key] = dict(name=col.get("name", key.title()), crystals=c, tier=col.get("tier", "Big"),
                             premise=(cj["species"][key]["premise"] if cj else ""), science=(cj["species"][key]["science"] if cj else ""),
                             motion={k: v for k, v in col["motion"].items() if isinstance(v, (int, float, str))},
                             stations=[dict(id=s["id"], form=idx["part " + s["part"]], p=s["p"], q=s["q"], s=s["s"], u=s["u"],
                                            mo={k: (v if not hasattr(v, "__len__") else [float(x) for x in v]) for k, v in mo[s["id"]].items()}) for s in sts])
    X = np.array([f["x"] for f in forms])
    data = dict(ns=G.NS, nr=G.NR, nc=G.NC, rings=G.RINGS, sides=G.SIDES, roll_w=B.ROLL_W, width_w=B.WIDTH_W, u_w=B.U_W, dim=B.DIM,
                trunk=G.TRUNK, parent=G.PARENT, genomes=f16(X), forms=out_forms, colonies=colonies, heart=3.55,
                state=dict(D=D, match_min=S.MATCH_MIN, closest=res["state"]["closest"], gap=res["state"]["gap"]),
                bars=res, bar_floors=S.BARS, shrink_min=S.SHRINK_MIN, extent_min=S.EXTENT_MIN,
                galaxy=dict(ly_per_kpc=GX.LY_PER_KPC, sol=GX.SOL_LY, rim=GX.RIM_LY, tumult=GX.TUMULT_LY, gradient=GX.GRADIENT, at_sol=GX.AT_SOL,
                            fixing=GX.FIXING, table=GX.table(), check=GX.check()))
    # a line for the page's own check: the skin a third of the way from the first form to the second, as Python makes it
    # (from the 16-bit numbers the page reads, so the two differ only by arithmetic)
    q = lambda f: B.unvec(np.asarray(f["x"], np.float16).astype(np.float64))
    data["parity"] = []
    for an, bn, t in (("Shark", "Ray", 0.37), ("Tadpole", "Phage", 0.5), ("Clawfish", "Tripos", 0.81)):
        if an in idx and bn in idx:
            data["parity"].append(dict(a=idx[an], b=idx[bn], t=t, v=f16(B.mesh_norm(S.shift(q(forms[idx[an]]), q(forms[idx[bn]]), t))[::7])))
    json.dump(data, open(path, "w"), separators=(",", ":"), default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print("wrote", path, os.path.getsize(path) // 1024, "KB;", len(out_forms), "forms")
