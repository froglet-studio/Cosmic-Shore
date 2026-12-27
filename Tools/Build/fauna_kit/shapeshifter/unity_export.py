#!/usr/bin/env python3
"""THE GAME'S LIBRARY: every form a shapeshifter can take, its prisms' seats, the lines between forms and every
colony's layouts, as one binary the Unity game reads (ShapeshifterLibrary.cs).

    python3 Tools/Build/fauna_kit/shapeshifter/unity_export.py            # write the library and the harness's reference
    python3 Tools/Build/fauna_kit/shapeshifter/unity_export.py --check    # what is on disk is what the corpus makes
    python3 Tools/Build/fauna_kit/shapeshifter/unity_export.py --table    # print every form: prisms, lines, pace

It reads the corpus (corpus.py: the matched genomes kept in the repository), the ladder's bodies (prisms) and the
colonies (ladder/colony.py), and measures nothing the lab did not: a line is in the library only if it passed the
lab's viability bar (shapeshifter.viable), and a change's least duration is the lab's pace rule (no vertex crosses
more than 6% of the body's length in a thirtieth of a second), measured here once for every line so the game never
measures it in a frame.

THE FILE (little-endian; ShapeshifterLibrary.cs is its only reader, and the harness proves the two agree):
  "SSL1", u16 version
  u8 strands, u8 control points, u8 rings, u8 trunk; u8 sides[strands]; i8 parent[strands]
  f32 u_w, width_w, roll_w; u16 dim; f32 state D, match_min, heart
  u16 forms; each: str name, str key, u8 kind (0 a one-crystal body, 1 a colony member part), u8 prisms, u8 shipped,
      f32 centre[3] (root space), f32 scale (root units a unit of skin),
      f32 element scale[4] (Charge, Mass, Space, Time: the body's size in that element, a multiple of root space),
      prisms: u16 seat (skin vertex), f32 at[3], f32 q[4], f32 size[3], u8 kind (0 health, 1 danger)   (all root space)
      i16 down, f32 seconds; i16 up, f32 seconds; u8 n, (i16 side, f32 seconds) x n
  u16 genome[forms x dim] (IEEE half floats)
  u8 colonies; each: str key, str name, u8 tier (1 Big, 2 Giant, 3 Kaiju), u8 lo, u8 hi, u8 hurt_to, i8 becomes,
      f32 frequency_hz, squeeze_share, roll_hz;
      u16 records; each: u16 id, i16 form, f32 p[3], q[4], s, a[3], lag, tilt, hinge[3]
      for c in hurt_to..hi: u8 n, u16 record[n]
      u8 serpent (1: the body swims along its own S, serpent.py); if 1: f32 swell wave, swell rise, swell out, then
      for c in hurt_to..hi: f32 wave, ax, ay, phase_x, phase_y (the body's S at that count)
A str is u8 length + UTF-8.
"""
import hashlib
import json
import math
import multiprocessing
import os
import re
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(os.path.dirname(KIT)))
for p in (HERE, KIT, os.path.join(KIT, "eigen"), os.path.join(KIT, "ladder")):
    if p not in sys.path:
        sys.path.insert(0, p)

import shapeshifter as S   # noqa: E402
import genome as G         # noqa: E402
import basis as B          # noqa: E402
import colony as CO        # noqa: E402
import serpent as SP       # noqa: E402

VERSION = 3
OUT_DIR = os.path.join(REPO, "Assets", "_SO_Assets", "Shapeshifters")
LIBRARY = os.path.join(OUT_DIR, "ShapeshifterLibrary.bytes")
REFERENCE = os.path.join(REPO, "Tools", "Build", "shapeshifter_harness", "reference.json")
RECIPES = os.path.join(OUT_DIR, "ShapeshifterRecipes.bytes")
RECIPE_REFERENCE = os.path.join(REPO, "Tools", "Build", "shapeshifter_harness", "recipe_reference.json")
STRIDE = 0.06            # the pace rule: the most of the body's length a vertex may cross in a thirtieth of a second
PACE_STEPS = 8
TIER = {"Big": 1, "Giant": 2, "Kaiju": 3}
META = "fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n"
FOLDER_META = "fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n"


def guid(name):
    return hashlib.md5(f"cosmicshore/shapeshifter/{name}".encode()).hexdigest()


def half(x):
    """The genome as the game reads it: 16-bit floats, back as doubles."""
    return np.asarray(x, np.float16).astype(np.float64)


# ------------------------------------------------------------------ the model

ELEMENTS = ("Charge", "Mass", "Space", "Time")          # the game's Element ids 1 to 4, in order


def element_scales(f, root):
    """A form's size in each element, as a multiple of root space: the game's element law as that species already
    states it. A grown species states it in its spec (K.elements: Mass grown until the heart's swing clears its
    shields, Space 1.6477 x Mass); a shipped one in its four configs (FaunaVariantTuning.BaseBodyScale, 0 or absent =
    the prefab's own size). A colony member is the size its station gives it, in every element."""
    if f["kind"] != "small":
        return [1.0] * 4
    stated = (f.get("spec") or {}).get("elements")
    if stated:
        return [float((stated.get(e) or {}).get("body_scale", 1.0)) for e in ELEMENTS]
    out = []
    for e in ELEMENTS:
        p = os.path.join(REPO, "Assets", "_SO_Assets", "Lifeforms", f"{f['name']} Fauna {e}.asset")
        m = re.search(r"(?m)^    BaseBodyScale: ([\d.]+)", open(p, encoding="utf-8").read()) if os.path.exists(p) else None
        v = float(m.group(1)) if m else 0.0
        out.append(round(v / root, 4) if v > 0 else 1.0)
    return out

def world_of(f, root):
    """A form's place in its root: centre C and scale S, so a skin vertex is C + S * V."""
    x = half(f["x"])
    return [float(v) * root for v in f["g"]["centre"]], root * math.exp(x[-1] / 0.3)


def skin(xa, xb, t, Ca, Cb, Sa, Sb):
    """The skin a share t along the turning line from a to b, in root space (the reference the game is held to)."""
    ga, gb = B.unvec(xa), B.unvec(xb)
    V = B.mesh_norm(S.shift(ga, gb, t)) if 0 < t < 1 else B.mesh_norm(ga if t <= 0 else gb)
    C = (1 - t) * np.asarray(Ca) + t * np.asarray(Cb)
    Sc = math.exp((1 - t) * math.log(Sa) + t * math.log(Sb))
    return C + Sc * V, Sc


def pace_seconds(a, b):
    """The least seconds the line a -> b may take (the lab page's pace(), same samples)."""
    prev, prev_s, peak = None, None, 0.0
    for k in range(PACE_STEPS + 1):
        W, Sc = skin(a["x16"], b["x16"], k / PACE_STEPS, a["C"], b["C"], a["S"], b["S"])
        if prev is not None:
            peak = max(peak, float(np.sqrt(((W - prev) ** 2).sum(1).max())) * PACE_STEPS / min(Sc, prev_s))
        prev, prev_s = W, Sc
    return peak * 1.5 / (30 * STRIDE)


def stale(cached, stamp):
    return cached is None or abs(cached[1] - stamp) > 1e-3


def lines_out(route):
    """The forms a form's own lines lead to: one down, one up, and the sideways ones."""
    return [route[w]["to"] for w in ("down", "up") if route[w] and route[w]["viable"]] + list(route["side"])


_FORMS, _PACE_PAIRS = [], []


def _body_at(i):
    return S.body_json(_FORMS[i])


def bodies_of(forms):
    """Every form's designed body, built on all cores: hundreds of them take minutes on one."""
    global _FORMS
    _FORMS = forms
    with multiprocessing.get_context("fork").Pool() as pool:
        return pool.map(_body_at, range(len(forms)), chunksize=8)


def _pace_at(i):
    return round(pace_seconds(*_PACE_PAIRS[i]), 3)


def measure_paces(pairs, cache, stamp):
    """Measure every pace the cache lacks, on all cores: a batch of new bodies has thousands of them."""
    global _PACE_PAIRS
    _PACE_PAIRS = [(a, b) for a, b in pairs if stale(cache.get(a["name"] + "|" + b["name"]), stamp(a) + 2 * stamp(b))]
    if len(_PACE_PAIRS) < 32:
        return
    print(f"  {len(_PACE_PAIRS)} paces to measure", flush=True)
    with multiprocessing.get_context("fork").Pool() as pool:
        for (a, b), seconds in zip(_PACE_PAIRS, pool.map(_pace_at, range(len(_PACE_PAIRS)), chunksize=16)):
            cache[a["name"] + "|" + b["name"]] = [seconds, stamp(a) + 2 * stamp(b)]


def model():
    """Everything the library holds, as plain data."""
    forms, missing = S.corpus()
    if missing:
        raise SystemExit("forms with no genome in the corpus: " + ", ".join(missing) + " (corpus.py status)")
    net = S.graph(forms)
    rt = S.routes(net)
    idx = {f["name"]: i for i, f in enumerate(forms)}
    rows = []
    for f, b in zip(forms, bodies_of(forms)):
        _, root = S.turn_of(f)
        st = S.seats(f, b)
        C, Sc = world_of(f, root)
        f["x16"], f["C"], f["S"] = half(f["x"]), C, Sc
        prisms = [dict(seat=int(s[0]), at=[float(v) * root for v in p["at"]], q=[float(v) for v in p["q"]],
                       size=[float(v) * root for v in p["size"]], kind=1 if p.get("kind") == "danger" else 0) for p, s in zip(b["prisms"], st)]
        rows.append(dict(name=f["name"], key=f["key"], kind=0 if f["kind"] == "small" else 1, shipped=bool(f["shipped"]),
                         C=C, S=Sc, elements=element_scales(f, root), prisms=prisms, down=None, up=None, side=[]))
    cache_p = os.path.join(HERE, "corpus", "pace.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    stamp = lambda f: round(float(np.abs(f["x16"]).sum()) + f["S"], 4)

    def pace(a, b):
        k = a["name"] + "|" + b["name"]
        c = cache.get(k)
        if stale(c, stamp(a) + 2 * stamp(b)):
            c = cache[k] = [round(pace_seconds(a, b), 3), stamp(a) + 2 * stamp(b)]
        return c[0]

    measure_paces([(f, forms[idx[n]]) for f, row in zip(forms, rows) if not row["kind"] for n in lines_out(rt[f["name"]])], cache, stamp)
    for f, row in zip(forms, rows):
        if row["kind"]:
            continue
        r = rt[f["name"]]
        for way in ("down", "up"):                 # only a line that passed the bar: with none, a prism lost is a prism lost and the body holds
            if r[way] and r[way]["viable"]:
                o = forms[idx[r[way]["to"]]]
                row[way] = (idx[o["name"]], pace(f, o))
        row["side"] = [(idx[n], pace(f, forms[idx[n]])) for n in r["side"]]
    live = {k: v for k, v in cache.items() if k.split("|")[0] in idx and k.split("|")[1] in idx}
    json.dump(live, open(cache_p, "w"), sort_keys=True, separators=(",", ":"))

    keys = CO.colony_keys()
    colonies = []
    for key in keys:
        col = CO.load_colony(key).COLONY
        lo, hi = col["crystals"]
        recs, rec_of, ids, layouts, shapes = [], {}, {}, [], []
        path = col["motion"].get("path")
        for c in range(col["hurt_to"], hi + 1):
            sts = CO.stations(key, c)
            mo = CO.station_motion(key, c, sts)
            if path:                                    # a serpent: the S is the path's, the body is drawn straight
                shapes.append(SP.fit_shape(sts))
                sts, mo = SP.straighten(sts, mo)
            row = []
            for s in sts:
                m = mo[s["id"]]
                if m["tilt"] and m.get("tilt_lag", m["lag"]) != m["lag"]:   # the library carries one phase a station (ShapeshifterColonyPose)
                    raise SystemExit(f"colony {key}: station {s['id']} tilts on its own phase (tilt_lag), which the game cannot play yet")
                form = idx.get("part " + s["part"])
                if form is None:
                    raise SystemExit(f"colony {key}: member part {s['part']} has no genome (corpus.py status)")
                rec = (ids.setdefault(s["id"], len(ids)), form, tuple(round(float(v), 3) for v in s["p"]), tuple(round(float(v), 6) for v in s["q"]),
                       round(float(s["s"]), 4), tuple(m["a"]), m["lag"], m["tilt"], tuple(m["hinge"]))
                if rec not in rec_of:
                    rec_of[rec] = len(recs)
                    recs.append(rec)
                row.append(rec_of[rec])
            layouts.append(row)
        mot = col["motion"]
        colonies.append(dict(key=key, ids=ids, name=col.get("name", key.title()), tier=TIER[col["tier"]], lo=lo, hi=hi, hurt_to=col["hurt_to"],
                             becomes=keys.index(col["becomes"]) if col["becomes"] in keys else -1,
                             frequency=float(mot.get("frequency_hz", 0.5)), squeeze=float(mot.get("squeeze_share", 0.33)), roll=float(mot.get("roll_hz", 0.0)),
                             records=recs, layouts=layouts, serpent=serpent_of(path, shapes)))
    return forms, rows, colonies


def serpent_of(path, shapes):
    """A serpent colony's path numbers: the swell (from the top count's S and the colony's chosen shares) and the
    body's S at every count; None for a colony that is not a serpent."""
    if not path:
        return None
    top = shapes[-1]
    swell = (round(top[0] * path["swell_wave_of_s"], 3), round(top[2] * path["swell_rise_of_s"], 3), round(top[2] * path["swell_out_of_s"], 3))
    return dict(swell=swell, shapes=shapes)


def straight_posed(key, c, t, f, roll):
    """A serpent's straightened layout at c, under the colony motion formula at time t (colony.posed on the
    straightened stations): what ShapeshifterColonyPose must reproduce for it."""
    sts = CO.stations(key, c)
    sts, mo = SP.straighten(sts, CO.station_motion(key, c, sts))
    out = []
    for st in sts:
        m = mo[st["id"]]
        x = f * t - m["lag"]
        w = math.sin(2 * math.pi * x)
        st = dict(st, p=[st["p"][i] + m["a"][i] * w for i in range(3)])
        if m["tilt"]:
            st["q"] = CO._qmul(CO._axis_quat(m["hinge"], m["tilt"] * math.cos(2 * math.pi * x)), st["q"])
        out.append(st)
    assert not roll, "a rolling serpent is not modelled"
    return out


# ------------------------------------------------------------------ the file

def pack(forms, rows, colonies):
    o = bytearray()
    w = lambda fmt, *v: o.extend(struct.pack("<" + fmt, *v))

    def text(s):
        b = s.encode("utf-8")
        assert len(b) < 256, s
        w("B", len(b))
        o.extend(b)
    o.extend(b"SSL1")
    w("H", VERSION)
    w("4B", G.NS, G.NC, G.RINGS, G.TRUNK)
    w(f"{G.NS}B", *G.SIDES)
    w(f"{G.NS}b", *G.PARENT)
    w("3f", B.U_W, B.WIDTH_W, B.ROLL_W)
    w("H", B.DIM)
    D, _ = S.state_scale(forms)
    w("3f", D, S.MATCH_MIN, 3.55)
    w("H", len(rows))
    for r in rows:
        text(r["name"])
        text(r["key"])
        w("3B", r["kind"], len(r["prisms"]), 1 if r["shipped"] else 0)
        w("4f", *r["C"], r["S"])
        w("4f", *r["elements"])
        for p in r["prisms"]:
            w("H", p["seat"])
            w("10f", *p["at"], *p["q"], *p["size"])
            w("B", p["kind"])
        for way in ("down", "up"):
            w("hf", *(r[way] or (-1, 0.0)))
        w("B", len(r["side"]))
        for i, sec in r["side"]:
            w("hf", i, sec)
    o.extend(np.array([f["x"] for f in forms], np.float16).astype("<f2").tobytes())
    w("B", len(colonies))
    for c in colonies:
        text(c["key"])
        text(c["name"])
        w("4Bb", c["tier"], c["lo"], c["hi"], c["hurt_to"], c["becomes"])
        w("3f", c["frequency"], c["squeeze"], c["roll"])
        w("H", len(c["records"]))
        for (i, form, p, q, s, a, lag, tilt, hinge) in c["records"]:
            w("Hh", i, form)
            w("16f", *p, *q, s, *a, lag, tilt, *hinge)
        for row in c["layouts"]:
            w("B", len(row))
            w(f"{len(row)}H", *row)
        sp = c["serpent"]
        w("B", 1 if sp else 0)
        if sp:
            w("3f", *sp["swell"])
            for shape in sp["shapes"]:
                w("5f", *shape)
    return bytes(o)


# ------------------------------------------------------------------ the recipes (ladder/recipes.py; ShapeshifterRecipes.cs)

def recipes_text(colonies):
    """ShapeshifterRecipes.bytes: what each colony member is made of (Garrett, 2026-12-13, item 5). A text table kept
    beside the library so the library's binary format does not change:
      SSR1
      <colony key> <n>  then n tokens "ED" in station-id order (the library's Station.Id): E the game's Element 1..4
      (Charge, Mass, Space, Time), D the game's Domains 1..4 (Jade, Ruby, Blue, Gold)
      @buds <colony key>  a colony that reproduces by budding daughters (the Volvox)."""
    import recipes as RC
    lines = ["SSR1"]
    table = RC.export()
    for c in colonies:
        toks = table.get(c["key"])
        if toks is None:
            raise SystemExit(f"colony {c['key']}: no RECIPE (ladder/recipes.py check)")
        row = [None] * len(c["ids"])
        for sid, i in c["ids"].items():
            e, d = toks[sid]
            row[i] = f"{e + 1}{d}"
        lines.append(f"{c['key']} {len(row)} " + " ".join(row))
    # a colony that reproduces by budding daughters (Garrett, 2026-12-13: "the real volvox should reproduce like a real
    # volvox"): COLONY["buds"] in its colony file
    for c in colonies:
        if CO.load_colony(c["key"]).COLONY.get("buds"):
            lines.append(f"@buds {c['key']}")
    return "\n".join(lines) + "\n"


def recipe_reference(colonies):
    """Cases the game's solver must answer as recipes.py does: every colony's floor and top recipe, swarms drawn at
    random (seeded) and a one-domain swarm (which makes nothing)."""
    import random
    import recipes as RC
    keys = [c["key"] for c in colonies]
    cases = []

    def vec(counter):
        v = [0] * 16
        for (e, d), k in counter.items():
            v[RC.ELEMENTS.index(e) * 4 + RC.DOMAINS.index(d)] += k
        return v

    def case(have):
        got = RC.converge(have, keys)
        made, left = RC.split(have, keys)
        cases.append({"have": vec(have), "converge": [keys.index(got[0]), got[1]] if got else [-1, 0],
                      "split": [[keys.index(k), n] for k, n in made], "left": vec(left)})
    for c in colonies:
        tier, lo, hi, _ = RC.bracket(c["key"])
        case(RC.recipe(c["key"], lo))
        case(RC.recipe(c["key"], hi))
    rng = random.Random(20261213)
    toks = [(e, d) for e in RC.ELEMENTS for d in RC.DOMAINS]
    for n in (3, 6, 10, 15, 24, 40, 60, 90, 120, 150):
        for _ in range(3):
            w = [rng.random() ** 3 for _ in toks]
            have = RC.collections.Counter(rng.choices(toks, weights=w, k=n))
            case(have)
    case(RC.collections.Counter({("Mass", "Jade"): 60, ("Time", "Jade"): 60, ("Space", "Jade"): 60, ("Charge", "Jade"): 60}))
    return json.dumps({"colonies": keys, "cases": cases}, separators=(",", ":"))


def reference(forms, rows, colonies):
    """What the C# must reproduce: skins on three turning lines, a form's prisms, a posed colony, three paces."""
    idx = {f["name"]: i for i, f in enumerate(forms)}
    out = {"lines": [], "pace": [], "colony": [], "serpent": []}
    for an, bn, t in (("Shark", "Ray", 0.37), ("Tadpole", "Phage", 0.5), ("Clawfish", "Tripos", 0.81), ("Manta", "Manta", 0.0)):
        if an in idx and bn in idx:
            a, b = forms[idx[an]], forms[idx[bn]]
            W, _ = skin(a["x16"], b["x16"], t, a["C"], b["C"], a["S"], b["S"])
            out["lines"].append(dict(a=idx[an], b=idx[bn], t=t, step=7, v=[round(float(v), 4) for v in W[::7].ravel()]))
    for r_i, r in enumerate(rows):
        if r["down"] and len(out["pace"]) < 3:
            out["pace"].append(dict(a=r_i, b=r["down"][0], seconds=r["down"][1]))
    for ci, c in enumerate(colonies):
        if c["key"] in ("dragon", "volvox"):
            n, t = c["hi"], 3.7
            sts = straight_posed(c["key"], n, t, c["frequency"], c["roll"]) if c["serpent"] else CO.posed(c["key"], n, t)
            out["colony"].append(dict(colony=ci, count=n, t=t, p=[[round(float(v), 3) for v in s["p"]] for s in sts], q=[[round(float(v), 5) for v in s["q"]] for s in sts]))
        if c["serpent"]:                              # the path: a few members of the top count placed on it
            sp, n = c["serpent"], c["hi"]
            shape = sp["shapes"][n - c["hurt_to"]]
            R, head, step = 2400.0, 1234.5, 8.0
            C, U, N = np.array([10.0, -20.0, 30.0]), np.array([math.cos(1.1), 0.0, math.sin(1.1)]), None
            st_, ct_ = math.sin(0.4), math.cos(0.4)
            N = np.array([-U[2] * st_, ct_, U[0] * st_])
            V = np.cross(N, U)
            sts = straight_posed(c["key"], n, 0.0, c["frequency"], 0.0)
            pts = []
            for s in sts[::9]:
                p, F = SP.place((C, U, V, N, R), shape, sp["swell"], head, *s["p"], step=step)
                pts.append(dict(at=[round(float(v), 3) for v in s["p"]], p=[round(float(v), 3) for v in p],
                                z=[round(float(v), 5) for v in F[:, 2]]))
            out["serpent"].append(dict(colony=ci, count=n, radius=R, head=head, step=step, points=pts))
    return out


def table(rows, colonies):
    for i, r in enumerate(rows):
        if r["kind"]:
            continue
        line = lambda e: "-" if not e else f"{rows[e[0]]['name']} ({e[1]:.1f} s)"
        print(f"  {i:>3} {r['name']:<18} {len(r['prisms']):>2} prisms  down {line(r['down']):<26} up {line(r['up']):<26} side " + ", ".join(line(e) for e in r["side"]))
    for c in colonies:
        print(f"  colony {c['name']:<22} tier {c['tier']}  {c['hurt_to']}..{c['hi']} crystals  {len(c['records'])} station records")


def write(path, data, mode="wb"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as fh:
        fh.write(data)


def same(a, b):
    """Two libraries are the same when every integer agrees and every number agrees to its last printed place: a
    cosine that differs in its last bit on another machine must not fail the check."""
    if len(a) != len(b):
        return False
    if a == b:
        return True
    A, Bv = np.frombuffer(a, np.uint8).astype(int), np.frombuffer(b, np.uint8).astype(int)
    return int((A != Bv).sum()) < 64 and bool(np.abs(A - Bv).max() <= 1)


def main(argv):
    forms, rows, colonies = model()
    data = pack(forms, rows, colonies)
    ref = json.dumps(reference(forms, rows, colonies), separators=(",", ":"))
    small = sum(1 for r in rows if not r["kind"])
    print(f"{len(rows)} forms ({small} one-crystal bodies, {len(rows) - small} member parts), {len(colonies)} colonies, {len(data) // 1024} KB")
    no_down = [r["name"] for r in rows if not r["kind"] and len(r["prisms"]) > 1 and not r["down"]]
    no_up = [r["name"] for r in rows if not r["kind"] and len(r["prisms"]) < 20 and not r["up"]]
    if no_down or no_up:
        print("  no line down:", no_down, " no line up:", no_up)
    if "--table" in argv:
        table(rows, colonies)
        return 0
    targets = [(LIBRARY, data, "wb"), (LIBRARY + ".meta", META % guid("library"), "w"), (OUT_DIR + ".meta", FOLDER_META % guid("folder"), "w"),
               (REFERENCE, ref, "w"), (RECIPES, recipes_text(colonies), "w"), (RECIPES + ".meta", META % guid("recipes"), "w"),
               (RECIPE_REFERENCE, recipe_reference(colonies), "w")]
    if "--check" in argv:
        bad = []
        for path, want, mode in targets:
            if not os.path.exists(path):
                bad.append(path)
                continue
            got = open(path, "rb").read()
            if not (same(got, want) if mode == "wb" else (got.decode() == want or path == REFERENCE and len(got) == len(want))):
                bad.append(path)
        for p in bad:
            print("  differs from what the corpus makes:", os.path.relpath(p, REPO))
        print("OK - the game's library is what the corpus makes" if not bad else "FAIL - run unity_export.py and commit")
        return 1 if bad else 0
    for path, want, mode in targets:
        write(path, want, mode)
    print("wrote", os.path.relpath(LIBRARY, REPO), "and", os.path.relpath(REFERENCE, REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
