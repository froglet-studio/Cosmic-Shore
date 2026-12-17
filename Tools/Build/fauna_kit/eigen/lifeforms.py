#!/usr/bin/env python3
"""Every lifeform the eigen space reads: fauna and flora, in and out of the game, in all four element forms, and flora
at four stages of growth.

    python3 Tools/Build/fauna_kit/eigen/lifeforms.py            # list what is read, by family

Each record is a body in the frame the eigen space uses: the travel axis is z, the heart at the origin, the body
trailing back along -z. A plant has no travel axis, so its growth axis takes that place: the holdfast at the origin,
the plant growing back along -z. A record carries its plan vector (eigenfauna.py; a body with no bones has empty ring
slots) and its parts (surface.py), so fauna and flora land in one space.

  Grown fauna      every spec in the fauna kit (specs/*.py), each in its four element forms (elements.form). Families
                   follow lab_export.py: the Manta and the species made the Manta's way, the murmuration flyers, the
                   predator-prey pairs, the archived round 1, and the rest.
  Shipped fauna    the shark and brittlestar (bones and skin; Mass and Space at the runtime's body scale), the worm
                   colony assembled head, eight body segments and tail from its config, and the clawfish, quadfish and
                   tadpole (skin only).
  Alpine flora     the twelve cushion plants in the game, grown by alpine_flora_preview.grow (the Python transcription
                   of PhyllotacticFlora's walk) in each element's contract, cut at a quarter, half, three quarters and
                   the whole of their growth.
  Reef flora       the reef NCA lab's fifteen kelp, coral and reef species (out of the game), as their voxel targets,
                   grown out from the holdfast in four stages.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
BUILD = os.path.dirname(KIT)
sys.path.insert(0, HERE)
sys.path.insert(0, KIT)
sys.path.insert(0, BUILD)
import eigenfauna as EF  # noqa: E402
import surface as SF  # noqa: E402

ELEMENTS = ("Time", "Charge", "Mass", "Space")
STAGES = (0.25, 0.5, 0.75, 1.0)
REPO = os.path.abspath(os.path.join(BUILD, "..", ".."))
PREFABS = os.path.join(REPO, "Assets", "_Prefabs", "FloraAndFauna")


UNTESTED_CELL = "Assets/_SO_Assets/Cell Configs/Untested Lifeforms Cell"
UNTESTED_FAMILY = "The untested cell's fauna (alpine family)"


def untested_fauna():
    """The fauna seated in the Untested Lifeforms Cell beside the alpine flora, read from its configs (on disk, or on
    origin/bleeding-edge when a sparse checkout leaves the folder out)."""
    import re
    import subprocess
    d = os.path.join(REPO, UNTESTED_CELL)
    if os.path.isdir(d) and any(n.endswith(".asset") for n in os.listdir(d)):    # a sparse checkout may hold only .meta
        names = os.listdir(d)
    else:
        try:
            names = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only", "origin/bleeding-edge", UNTESTED_CELL + "/"],
                                   capture_output=True, text=True, check=True).stdout.split("\n")
        except Exception:
            names = []
    return {m.group(1).lower() for n in names for m in [re.search(r"Untested (\w+) Fauna Time Config Data\.asset$", n)] if m}


def family_of(file, _untested=[]):
    import lab_export as LE
    import curation as CU
    base = file.lower()
    if CU.family_override(base):                  # curation.py: the top of the bestiary, and the shelved look-alikes
        return CU.family_override(base)
    if not _untested:
        _untested.append(untested_fauna())
    if base in _untested[0]:
        return UNTESTED_FAMILY
    if base == "manta" or base in LE.NEW_SPECIES[:9]:
        return "The Manta and the species it led to"
    if base in LE.MURMURATION_FLYERS:
        return "Murmuration flyers (the Manta's method)"
    if base in LE.PREDATOR_PREY:
        return "Predators and prey (the Manta's method)"
    if base in LE.ARCHIVED:
        return "Archived round 1"
    return "Grown fauna"


def in_game(species, element):
    nm = species.replace(" ", "")
    if element in ("Time", None):
        return os.path.exists(os.path.join(PREFABS, nm + ".prefab"))
    return os.path.exists(os.path.join(PREFABS, nm + element + ".prefab"))


def plan_without_bones(v, lead_ok=True):
    """A plan vector for a body read as surface alone: its size, how far it trails, how far it leads; empty slots."""
    L = max(-v[:, 2].min(), np.hypot(v[:, 0], v[:, 1]).max(), 1.0)
    x = np.zeros(EF.DIM)
    x[:4] = [math.log(L), max(0.0, -v[:, 2].min()) / L, max(v[:, 2].max(), 0.0) / L if lead_ok else 0.0, 1.3]
    return x, L


def scaled(P, x, f):
    """The same body at f times the size (the runtime's body scale for a shipped creature's element form)."""
    Q = dict(P)
    Q["L"] = P["L"] * f
    Q["trunk"] = [(v * f, t) for v, t in P["trunk"]]
    Q["limb"] = {k: [(v * f, t) for v, t in pcs] for k, pcs in P["limb"].items()}
    y = x.copy()
    y[0] += math.log(f)
    return Q, y


def box_mesh(p, d, sc):
    """A prism (centre p, long axis d, size sc = [width, depth, length]) as 8 corners and 12 triangles."""
    d = np.asarray(d, float) / max(np.linalg.norm(d), 1e-9)
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(d, a); u /= np.linalg.norm(u)
    w = np.cross(d, u)
    c = [np.asarray(p) + sx * sc[0] / 2 * u + sy * sc[1] / 2 * w + sz * sc[2] / 2 * d for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    t = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return np.array(c), np.array(t)


def up_to_back(v):
    """A plant's frame (+y up) to the eigen space's (growth trailing along -z)."""
    return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def bones_free(name, v, t, **meta):
    x, L = plan_without_bones(v)
    P = {"L": L, "rings": [], "trunk": [(v, t)], "limb": {}}
    return {"name": name, "x": x, "P": P, **meta}


# ---------------------------------------------------------------- fauna

def grown_fauna():
    import elements as EL
    out = []
    for file, shipped, spec in EF.load_specs():
        if shipped:
            continue
        for e in ELEMENTS:
            try:
                f = EL.form(spec, e)
            except BaseException:
                try:
                    f = EL.form(spec, e, refit=False)
                except BaseException:
                    continue
            x, _ = EF.encode(f, False)
            P = SF.parts(f, False)
            if x is None or P is None:
                continue
            sp = spec.get("species", file)
            out.append({"name": sp if e == "Time" else f"{sp} {e}", "species": sp, "file": file, "x": x, "P": P, "kind": "fauna",
                        "family": family_of(file), "element": e, "stage": None, "in_game": in_game(sp, e), "shipped": False,
                        "spec": f})
    return out


def worm_colony(spec):
    """The worm in its colonial form: head, spawn_segment_count body segments and the tail, laid back along -z at the
    config's spacing (head and tail gaps as multiples of it), each body segment the one before scaled by the taper. A
    reading of WormFauna's layout from its numbers, not the runtime's own placement."""
    import body as BODY
    made = BODY.from_spec(spec)["segments"]
    n = spec["numbers"]
    gap, taper = n["segment_spacing"], n["taper_per_segment"]
    pieces, z, s = [], 0.0, 1.0

    def seg(role, z, s):
        for w in made[role]["wires"]:
            v = np.asarray(w["verts"], float) * s
            v[:, 2] += z
            pieces.append((v, np.asarray(w["tris"], int)))
    seg("head", 0.0, 1.0)
    z = -gap * n["head_gap_multiplier"]
    for i in range(int(n["spawn_segment_count"])):
        seg("body", z, s)
        s *= taper
        z -= gap * s
    seg("tail", z - gap * (n["tail_gap_multiplier"] - 1) * s, s)
    v, t = SF.soup(pieces)
    return v, t


def shipped_fauna():
    out = []
    for file, shipped, spec in EF.load_specs():
        if not shipped:
            continue
        sp = spec.get("species", file)
        base = {"species": sp, "file": file, "kind": "fauna", "family": "Shipped fauna (in the game)", "stage": None,
                "in_game": True, "shipped": True, "spec": spec}
        if spec.get("limbs"):
            x, _ = EF.encode(spec, True)
            P = SF.parts(spec, True)
            root = spec.get("root_scale", 1.0) or 1.0
            for e in ELEMENTS:
                bs = (spec.get("variants", {}).get(e, {}) or {}).get("body_scale", 0.0) or 0.0
                f = bs / root if bs > 0 else 1.0
                Q, y = scaled(P, x, f) if f != 1.0 else (P, x)
                out.append({**base, "name": sp if e == "Time" else f"{sp} {e}", "x": y, "P": Q, "element": e,
                            "forms_note": "the runtime's body scale" if f != 1.0 else "the base body"})
        elif "segments" in spec:
            v, t = worm_colony(spec)
            out.append({**base, **bones_free(sp, v, t), "element": "Time"})
        else:
            pcs = SF.creature_mesh(spec, False)
            v, t = SF.soup([(a, b) for _, _, a, b in pcs])
            if len(v):
                out.append({**base, **bones_free(sp, v, t), "element": "Time"})
    return out


# ---------------------------------------------------------------- flora

def alpine_flora():
    import author_alpine_flora_assets as A
    import alpine_flora_preview as AP
    contract = A.element_contract()
    out = []
    for name in A.SPECIES:
        s = A.SPECIES[name][1]
        for e in ELEMENTS:
            c = contract[e]
            leaf = (s["leafSize"][0] * c["leaf"][0] * AP.LEAF_LAW[e], s["leafSize"][1] * c["leaf"][1] * AP.LEAF_LAW[e])
            s2 = dict(s, maxTotalSpawnedObjects=int(s["maxTotalSpawnedObjects"] * c["budget"]))
            prisms = AP.grow(s2, leaf, reach=AP.REACH[e])
            for st in STAGES:
                keep = prisms[: max(1, int(round(len(prisms) * st)))]
                pcs = [box_mesh(p, d, sc) for p, d, sc, kind in keep]
                v, t = SF.soup(pcs)
                v = up_to_back(v)
                label = f"{name} {e}" if e != "Time" else name
                out.append({**bones_free(f"{label}, {int(st * 100)}% grown", v, t), "species": name, "file": name, "kind": "flora",
                            "family": "Alpine flora (the untested cell)", "element": e, "stage": st, "in_game": True, "shipped": False})
    return out


def reef_flora(size=32, world=40.0):
    sys.path.insert(0, os.path.join(BUILD, "flora_kit", "reef_nca_lab"))
    if "torch" not in sys.modules:          # the species SHAPES are numpy; torch is only the trainer's, so a stand-in will do
        try:
            import torch  # noqa: F401
        except ImportError:
            import types
            t = types.ModuleType("torch"); nn = types.ModuleType("torch.nn"); fn = types.ModuleType("torch.nn.functional")
            nn.Module = object; nn.functional = fn; t.nn = nn; t.Tensor = object; t.device = lambda *a, **k: None
            t.__getattr__ = lambda name: object
            t.__dict__["_stand_in"] = True
            sys.modules.update({"torch": t, "torch.nn": nn, "torch.nn.functional": fn})
    import reef_species as RS
    if "torch" in sys.modules and sys.modules["torch"].__dict__.get("_stand_in"):   # take the stand-in away: numpy and
        for k in ("torch", "torch.nn", "torch.nn.functional"):           # matplotlib probe sys.modules for torch
            sys.modules.pop(k, None)
    from collections import deque
    out = []
    for name in RS.SPECIES:
        T = RS.make_species(name, size)
        T = T.numpy() if hasattr(T, "numpy") else np.asarray(T)
        occ = T[3] > 0.5                                   # (D, H, W), up is -H
        D_, H_, W_ = occ.shape
        idx = np.argwhere(occ)
        dist = -np.ones(occ.shape, int)
        q = deque()
        hmax = idx[:, 1].max()                             # the seabed is the largest H index
        for d, h, w in idx[idx[:, 1] >= hmax - 1]:
            dist[d, h, w] = 0
            q.append((d, h, w))
        while q:
            d, h, w = q.popleft()
            for dd, hh, ww in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                a, b, c = d + dd, h + hh, w + ww
                if 0 <= a < D_ and 0 <= b < H_ and 0 <= c < W_ and occ[a, b, c] and dist[a, b, c] < 0:
                    dist[a, b, c] = dist[d, h, w] + 1
                    q.append((a, b, c))
        far = max(1, dist.max())
        for st in STAGES:
            grown = (dist >= 0) & (dist <= st * far)
            F = 1.0 - grown.astype(float)
            Fp = np.pad(F, 1, constant_values=1.0)
            v, t = SF.surface_net(Fp, 0.5)
            if not len(v):
                continue
            v = v - 1.0
            # voxel (d, h, w) -> plant frame: x across (w), y up (seabed at h = H), z depth (d)
            X = ((v[:, 2] + 0.5) / W_ - 0.5) * world
            Y = (hmax + 0.5 - v[:, 1]) / H_ * world
            Z = ((v[:, 0] + 0.5) / D_ - 0.5) * world
            vv = up_to_back(np.stack([X, Y, Z], 1))
            label = name.replace("_", " ").capitalize()
            out.append({**bones_free(f"{label}, {int(st * 100)}% grown", vv, t), "species": label, "file": name, "kind": "flora",
                        "family": "Reef flora (NCA lab, not in the game)", "element": None, "stage": st, "in_game": False, "shipped": False})
    return out


def all_lifeforms():
    out = []
    for fn in (shipped_fauna, grown_fauna, alpine_flora, reef_flora):
        try:
            got = fn()
        except Exception as e:                      # a source that cannot be read is reported, not hidden
            print(f"{fn.__name__}: not read ({type(e).__name__}: {e})", file=sys.stderr)
            got = []
        out += got
    return out


if __name__ == "__main__":
    from collections import Counter
    L = all_lifeforms()
    print(len(L), "lifeforms")
    for fam, n in Counter(r["family"] for r in L).most_common():
        print(f"  {n:4d}  {fam}")
