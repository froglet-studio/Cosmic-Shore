#!/usr/bin/env python3
"""Give a NEW or RESHAPED colony its mimic murmuration: the solid shape a free swarm gathers into before it merges.

    python3 Tools/Build/fauna_kit/shapeshifter/murmuration/fields.py status             # which colonies have a current field
    python3 Tools/Build/fauna_kit/shapeshifter/murmuration/fields.py build KEY.. | --stale   # make the shape, put it in the game's bank
    python3 Tools/Build/fauna_kit/shapeshifter/murmuration/fields.py train KEY [min]    # search for its own recipe (about 10 minutes on 4 cores)
    python3 Tools/Build/fauna_kit/shapeshifter/murmuration/fields.py sheet KEY out.png  # look at it: three views, four phases
    python3 Tools/Build/fauna_kit/shapeshifter/murmuration/fields.py --check            # fails when a colony has no field, or an old one
    python3 Tools/Build/fauna_kit/shapeshifter/murmuration/fields.py --self-test

A colony with no field in Assets/_SO_Assets/Shapeshifters/ShapeshifterMurmurationFields.bytes is never mimicked, and
nothing in the game says so. bake_fields.py writes the whole bank from a folder of lab sources that is not in the
repository; this file needs only the repository and touches only the colonies it is given: every other entry keeps its
exact bytes, its learned recipe included. A colony that is new to the bank starts on recipe_balanced.json, which
carries to colonies it never saw (train.js searches for a better one, colony by colony).

THE SHAPE. The colony at its top count, posed by its own motion at K phases of one beat; a member is its SKIN (the mesh
genome the game draws, corpus.py), so a new member part must be fitted first (sync.py). Each member's skin is sampled
into a grid whose longest side is 96 voxels and 5 of margin, thickened by one voxel, closed by two and filled slice by
slice, member by member (two members never fuse into one lump). The bank's first 26 shapes were made by a lab tool that
is not in the repository; `compare` rebuilds one and prints how much of the banked shape it matches.
"""
import base64
import gzip
import hashlib
import io
import json
import math
import os
import struct
import sys

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SHAPE = os.path.dirname(HERE)
KIT = os.path.dirname(SHAPE)
for p in (HERE, SHAPE, KIT, os.path.join(KIT, "eigen"), os.path.join(KIT, "ladder")):
    if p not in sys.path:
        sys.path.insert(0, p)

import bake_fields as BF   # noqa: E402
import colony as CO        # noqa: E402

LONG, MARGIN, PHASES = 96, 5, 24
STAMPS = os.path.join(HERE, "fields.json")      # key -> the fingerprint of the colony its field was made from
RECIPE = os.path.join(HERE, "recipe_balanced.json")
_SKIN = {}


# ------------------------------------------------------------------ the bank, entry by entry

def read_bank(path=BF.OUT):
    """{key: {"raw": the entry's own bytes, dims, K, h, area, spine, P, settings, occ}} in the file's order."""
    b, o, out = gzip.decompress(open(path, "rb").read()), 0, {}

    def take(f):
        nonlocal o
        v = struct.unpack_from("<" + f, b, o)
        o += struct.calcsize("<" + f)
        return v if len(v) > 1 else v[0]

    def text():
        nonlocal o
        n = take("i")
        v = b[o:o + n].decode("utf-8")
        o += n
        return v

    magic, version, count = take("iii")
    if (magic, version) != (BF.MAGIC, BF.VERSION):
        raise SystemExit(f"{path}: not a version {BF.VERSION} murmuration bank")
    for _ in range(count):
        start, key = o, text()
        D, H, W, K, h, area, spine = take("iiiifff")
        n = take("i")
        P = np.frombuffer(b, "<f4", K * n * 3, o).reshape(K, n, 3)
        o += P.nbytes
        settings = {}
        for _ in range(take("i")):
            name = text()
            settings[name] = take("f")
        size = take("i")
        occ = np.unpackbits(np.frombuffer(b, np.uint8, size, o).reshape(K, -1), axis=1)[:, :D * H * W].reshape(K, D, H, W).astype(bool)
        o += size
        out[key] = dict(raw=b[start:o], dims=(D, H, W), K=K, h=h, area=area, spine=spine, P=P, settings=settings, occ=occ)
    if o != len(b):
        raise SystemExit(f"{path}: {len(b) - o} bytes left over")
    return out


def write_bank(raws, path=BF.OUT):
    """raws: {key: entry bytes}. Sorted by key and compressed exactly as bake_fields.py does."""
    body = struct.pack("<iii", BF.MAGIC, BF.VERSION, len(raws)) + b"".join(raws[k] for k in sorted(raws))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", compresslevel=9, mtime=0) as z:
        z.write(body)
    with open(path, "wb") as f:
        f.write(out.getvalue())


# ------------------------------------------------------------------ the shape

def skin_of(part):
    """A member part's skin in its root's space (vertices), and the template's triangles."""
    if not _SKIN:
        import basis as B
        import genome as G
        import shapeshifter as S
        import unity_export as U
        _SKIN["forms"] = {f["name"]: f for f in S.corpus()[0]}
        _SKIN["faces"] = G.faces()[0]
        _SKIN["of"] = lambda f: np.array(U.world_of(f, S.turn_of(f)[1])[0]) + U.world_of(f, S.turn_of(f)[1])[1] * B.mesh_norm(B.unvec(U.half(f["x"])))
    if part not in _SKIN:
        form = _SKIN["forms"].get("part " + part)
        if form is None:
            raise SystemExit(f"member part {part} has no skin yet: run sync.py run first (it fits one)")
        _SKIN[part] = _SKIN["of"](form)
    return _SKIN[part], _SKIN["faces"]


def poses(key, K=PHASES):
    """The colony at its top count at K phases of one beat. A serpent (its S is the path's, serpent.py) is drawn straight."""
    import unity_export as U
    col = CO.load_colony(key).COLONY
    c, f = col["crystals"][1], float(col["motion"].get("frequency_hz", 0.5))
    if col["motion"].get("path"):
        return [U.straight_posed(key, c, k / K / f, f, 0.0) for k in range(K)]
    return [CO.posed(key, c, k / K / f) for k in range(K)]


def _world(st):
    V, F = skin_of(st["part"])
    k = st.get("across", 1.0)
    return (V * [k, k, 1.0]) @ np.array(CO.quat_matrix(st["q"])).T * st["s"] + np.array(st["p"]), F


def _solid(cells):
    """One member's sampled cells as a solid: thickened by a voxel, closed by two, each slice's holes filled."""
    lo = cells.min(0) - 5
    box = np.zeros(cells.max(0) - lo + 6, bool)
    box[tuple((cells - lo).T)] = True
    z = np.mgrid[-2:3, -2:3, -2:3]
    y = ndimage.binary_closing(ndimage.binary_dilation(box), (z ** 2).sum(0) <= 4)
    for ax in range(3):
        for i in range(y.shape[ax]):
            sl = tuple(i if a == ax else slice(None) for a in range(3))
            if y[sl].any():
                y[sl] = ndimage.binary_fill_holes(y[sl])
    return np.argwhere(y) + lo


def shape(key, K=PHASES):
    """The lab's g_<key>.json as a dict: grid axes (W along the body with the head at +, H to the side, D up)."""
    frames = poses(key, K)
    world = [[_world(st) for st in sts] for sts in frames]
    lo = np.min([v.min(0) for f in world for v, _ in f], axis=0)
    hi = np.max([v.max(0) for f in world for v, _ in f], axis=0)
    h = float((hi - lo).max()) / LONG
    dims = np.ceil((hi - lo) / h).astype(int) + 2 * MARGIN        # x, y, z of the colony's own frame
    W, H, D = int(dims[2]), int(dims[0]), int(dims[1])
    rng, occ = np.random.default_rng(0), np.zeros((K, D, H, W), bool)
    grid = lambda p: (np.asarray(p) - lo) / h + MARGIN
    for k, members in enumerate(world):
        for V, F in members:
            T = grid(V)[F]
            a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
            t = np.repeat(np.arange(len(T)), np.maximum(1, np.ceil(a * 8)).astype(int))
            u, v = rng.random((2, len(t)))
            u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
            p = T[t, 0] + u[:, None] * (T[t, 1] - T[t, 0]) + v[:, None] * (T[t, 2] - T[t, 0])
            c = _solid(np.unique(np.floor(p).astype(int), axis=0))
            c = c[((c >= 0) & (c < dims)).all(1)]
            occ[k, c[:, 1], c[:, 0], c[:, 2]] = True
    shell = int((occ[0] & ~ndimage.binary_erosion(occ[0])).sum())
    P = np.array([[grid(st["p"])[[2, 0, 1]] for st in sts] for sts in frames])                # [K, stations, 3]
    col = CO.load_colony(key).COLONY
    return dict(key=key, name=col.get("name", key.title()), tier=col["tier"], h=h, dims=[D, H, W], K=K, area=shell * h * h,
                occ=base64.b64encode(np.packbits(occ.reshape(K, -1), axis=1).tobytes()).decode(),
                stations=[dict(id=st["id"], P=P[:, j].round(3).tolist()) for j, st in enumerate(frames[0])])


def fingerprint(key):
    """What a field depends on: the colony's motion, its stations at the top count and the skins they wear."""
    col = CO.load_colony(key).COLONY
    sts = CO.stations(key, col["crystals"][1])
    mark = [json.dumps(col["motion"], sort_keys=True, default=str)]
    mark += [f"{s['id']} {s['part']} {np.round(s['p'], 2).tolist()} {np.round(s['q'], 4).tolist()} {s['s']:.4f}" for s in sts]
    return hashlib.md5("\n".join(mark + [genome_mark(p) for p in sorted({s["part"] for s in sts})]).encode()).hexdigest()[:12]


def genome_mark(part):
    """A member part's genome in the corpus, by its arrays (the file's own bytes carry a date)."""
    import corpus as CORPUS
    path = CORPUS.path_of("part " + part)
    if not os.path.exists(path):
        return f"{part} no genome"
    z = np.load(path)
    return part + " " + hashlib.md5(b"".join(np.asarray(z[k], "<f4").tobytes() for k in CORPUS.KEYS + ("centre", "L"))).hexdigest()


def entry(g, settings):
    """One entry's bytes, through bake_fields.py itself, so its thinning rule stays the only one."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        json.dump(g, open(os.path.join(d, f"g_{g['key']}.json"), "w"))
        json.dump(settings, open(os.path.join(d, f"settings_{g['key']}.json"), "w"))
        data, _ = BF.bake(d)
    return gzip.decompress(data)[12:]


# ------------------------------------------------------------------ commands

def stamps():
    return json.load(open(STAMPS)) if os.path.exists(STAMPS) else {}


def verdict(bank=None, st=None):
    """{key: "current" | "MISSING" | "OLD"} for every colony, and the bank's entries that are no colony."""
    bank, st = bank if bank is not None else read_bank(), st if st is not None else stamps()
    keys = CO.colony_keys()
    out = {k: "MISSING" if k not in bank else "current" if st.get(k) == fingerprint(k) else "OLD" for k in keys}
    return out, sorted(set(bank) - set(keys))


def build(keys, settings=None):
    if not keys:
        print("OK - every colony's mimic field is current")
        return
    bank, st = read_bank(), stamps()
    raws = {k: e["raw"] for k, e in bank.items()}
    for key in keys:
        recipe = settings or (bank[key]["settings"] if key in bank else json.load(open(RECIPE)))
        g = shape(key)
        raws[key] = entry(g, recipe)
        st[key] = fingerprint(key)
        print(f"  {key}: grid {g['dims'][2]}x{g['dims'][1]}x{g['dims'][0]}, voxel {g['h']:.2f} u, {len(g['stations'])} members, recipe "
              + ("given" if settings else "kept" if key in bank else "balanced"))
    write_bank(raws)
    json.dump(st, open(STAMPS, "w"), indent=0, sort_keys=True)


def iou(a, b):
    n = [max(x, y) for x, y in zip(a.shape, b.shape)]
    pad = lambda v: np.pad(v, [(0, m - s) for m, s in zip(n, v.shape)])
    a, b = pad(a), pad(b)
    return float((a & b).sum() / max(1, (a | b).sum()))


def unpack(g):
    D, H, W = g["dims"]
    return np.unpackbits(np.frombuffer(base64.b64decode(g["occ"]), np.uint8).reshape(g["K"], -1), axis=1)[:, :D * H * W].reshape(g["K"], D, H, W).astype(bool)


def compare(keys):
    bank = read_bank()
    for key in keys:
        g, e = shape(key, bank[key]["K"]), bank[key]
        same = tuple(g["dims"]) == e["dims"]
        print(f"  {key}: grid {g['dims']} against {list(e['dims'])}" + (f", IoU {iou(unpack(g)[0], e['occ'][0]):.3f}" if same else " (the bank's grid was thinned: shapes not compared)"))


def swimmers():
    """One free shapeshifter body for every prism count, as school.js wants it (half length, half width, skin points)."""
    skin_of(CO.part_keys()[0])
    import shapeshifter as S
    import unity_export as U
    import basis as B
    out, bodies = [], {}
    by = {}
    for name, f in _SKIN["forms"].items():
        if f["kind"] == "small" and f["prisms"] <= 20:
            by.setdefault(f["prisms"], []).append(name)
    for n in sorted(by):
        f = _SKIN["forms"][sorted(by[n])[0]]
        C, Sc = U.world_of(f, S.turn_of(f)[1])
        V = np.array(C) + Sc * B.mesh_norm(B.unvec(U.half(f["x"])))
        V = V - (V.min(0) + V.max(0)) / 2
        ext = np.ptp(V, axis=0)
        bodies[n] = dict(hl=float(ext[2] / 2), hw=float((ext[0] + ext[1]) / 4), el=[1, 1, 1, 1], pts=V[::24].round(2).ravel().tolist())
        out.append(n)
    return dict(counts=out, bodies=bodies)


def train(key, minutes=10.0):
    """Search for the colony's own recipe (train.js) and keep it only if it beats the one it has on held-out swarms."""
    import subprocess
    import tempfile
    bank = read_bank()
    if key not in bank:
        raise SystemExit(f"{key} has no field yet: fields.py build {key}")
    e, tier = bank[key], CO.load_colony(key).COLONY["tier"]
    K, (D, H, W) = e["K"], e["dims"]
    g = dict(dims=[D, H, W], K=K, h=e["h"], area=e["area"], spine=e["spine"], occ=base64.b64encode(np.packbits(e["occ"].reshape(K, -1), axis=1).tobytes()).decode(),
             stations=[dict(P=e["P"][:, j].tolist()) for j in range(e["P"].shape[1])])
    lo, hi = CO.load_colony(key).COLONY["crystals"]
    with tempfile.TemporaryDirectory() as d:
        kit, best = os.path.join(d, "kit.json"), os.path.join(d, "best.json")
        json.dump(dict(g=g, swimmers=swimmers(), start=e["settings"], balanced=json.load(open(RECIPE)), minutes=minutes,
                       procs=max(1, (os.cpu_count() or 2) - 1), members=[max(6, lo), {"Big": 10, "Giant": 30}.get(tier, 60)]), open(kit, "w"))
        subprocess.run(["node", os.path.join(HERE, "train.js"), kit, best], check=True)
        r = json.load(open(best))
    if r["won"]:
        raws = {k: v["raw"] for k, v in bank.items()}
        old = e["raw"]                          # only the recipe changes: the shape's bytes are the entry's own
        raws[key] = with_recipe(old, e, r["settings"])
        write_bank(raws)
        print(f"  {key}: its own recipe is kept, held-out loss {r['old']:.3f} -> {r['new']:.3f}")
    else:
        print(f"  {key}: nothing found beats the recipe it has on held-out swarms ({r['old']:.3f} against {r['new']:.3f}); it keeps it")


def with_recipe(raw, e, settings):
    pack = lambda s: b"".join(struct.pack("<i", len(k.encode())) + k.encode() + struct.pack("<f", float(v)) for k, v in sorted(s.items()))
    at = len(raw) - 4 - e["K"] * ((int(np.prod(e["dims"])) + 7) // 8)          # where the shape's own bytes begin
    was = 4 + len(pack(e["settings"]))
    if raw[at - was + 4:at] != pack(e["settings"]):
        raise SystemExit("the entry's recipe is not where its layout says")
    return raw[:at - was] + struct.pack("<i", len(settings)) + pack(settings) + raw[at:]


def sheet(key, out):
    from PIL import Image
    e, rows = read_bank()[key], []
    for k in range(0, e["K"], max(1, e["K"] // 4)):
        o = e["occ"][k]
        views = [o.sum(0), o.sum(1)[::-1], o.sum(2)[::-1]]          # from above, from the side, from ahead
        h = max(v.shape[0] for v in views)
        rows.append(np.concatenate([np.pad(v / max(1, v.max()), ((0, h - v.shape[0]), (0, 6))) for v in views], 1))
    im = (255 * np.sqrt(np.concatenate([np.pad(r, ((0, 6), (0, 0))) for r in rows], 0))).astype(np.uint8)
    Image.fromarray(im).resize((im.shape[1] * 5, im.shape[0] * 5), Image.NEAREST).save(out)
    print("wrote", out)


def self_test():
    """Planted defects: a colony the bank lacks, one whose stamp is another shape's, and an entry that must not move."""
    bank, st = read_bank(), stamps()
    k = sorted(set(CO.colony_keys()) & set(bank))[0]
    gone = {a: b for a, b in bank.items() if a != k}
    assert verdict(gone, st)[0][k] == "MISSING", "a colony with no field was not seen"
    assert verdict(bank, dict(st, **{k: "0" * 12}))[0][k] == "OLD", "a reshaped colony was not seen"
    assert verdict(dict(bank, nobody=bank[k]), st)[1] == ["nobody"], "a field with no colony was not seen"
    import tempfile
    with tempfile.NamedTemporaryFile() as f:
        write_bank({a: b["raw"] for a, b in bank.items()}, f.name)
        assert gzip.decompress(open(f.name, "rb").read()) == gzip.decompress(open(BF.OUT, "rb").read()), "a rewrite moved the bank"
    e = bank[k]
    assert with_recipe(e["raw"], e, e["settings"]) == e["raw"], "changing a recipe moved the shape"
    print("OK - four planted cases caught")


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if argv[:1] == ["build"] and argv[1:]:
        return build([k for k, v in verdict()[0].items() if v != "current"] if argv[1] == "--stale" else argv[1:])
    if argv[:1] == ["compare"] and argv[1:]:
        return compare(argv[1:])
    if argv[:1] == ["train"] and argv[1:]:
        return train(argv[1], float(argv[2]) if len(argv) > 2 else 10.0)
    if argv[:1] == ["sheet"] and len(argv) == 3:
        return sheet(argv[1], argv[2])
    if argv[:1] in (["status"], ["--check"]):
        v, extra = verdict()
        bad = [k for k, s in v.items() if s != "current"]
        if argv[0] == "status":
            for k, s in v.items():
                print(f"  {k:<18} {s}")
        for k in extra:
            print(f"  {k}: in the bank and no longer a colony")
        if bad or extra:
            print(f"FAIL - no current mimic field: {', '.join(bad) or '-'}. FIX: fields.py build {' '.join(bad)}")
            return 1
        print(f"OK - {len(v)} colonies, every one has a current mimic field")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
