#!/usr/bin/env python3
"""THE FORMS A SHAPESHIFTER CAN TAKE: every body of the fauna ladder, and every colony member part, as a mesh genome.

    python3 Tools/Build/fauna_kit/shapeshifter/forms.py list          # every form, its prism count, whether it is fitted
    python3 Tools/Build/fauna_kit/shapeshifter/forms.py fit [n_procs] # fit a genome (eigen/genome.py) to every form without one

A FORM is one body a shapeshifter can be: a Small body of the ladder (ladder.keys(): the game's own bodies, the lab's
species, the ladder's new species and its two larvae), or one MEMBER PART of a colony (ladder/parts/*.py). Fits are
written where eigen/genome.py writes them ($GENOME_OUT, default /tmp/ss/fits), named by the form's NAME (a species name
for a Small body; "part <key>" for a member part), so the mesh-genome tools (basis.py) read them unchanged.

The body fitted is the body the ladder shows: the spec as the kit grows it, no element form. (The 87 fits made for the
Mesh genomes page on 2026-12-11 are of each species' Time form, which may add streamers; they are reused as they are.)
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
for p in (KIT, os.path.join(KIT, "eigen"), os.path.join(KIT, "ladder")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("GENOME_OUT", "/tmp/ss/fits")

import ladder as L  # noqa: E402
import colony as CO  # noqa: E402

SHIPPED_NAME = {"tadpole": "Tadpole", "clawfish": "Clawfish", "quadfish": "QuadFish", "shark": "Shark", "brittlestar": "Brittlestar"}


def safe(name):
    return "".join(ch if ch.isalnum() else "_" for ch in name)


def small_forms():
    """[{key, name, prisms, spec, shipped}] for every Small body the ladder knows (1 to 20 prisms)."""
    out = []
    for key in L.keys():
        spec, shipped = L.load(key)
        if spec is None:
            continue
        n = len(spec.get("prisms", []))
        if not 1 <= n <= L.PER_CRYSTAL:
            continue
        name = SHIPPED_NAME.get(key) or spec.get("species") or key.capitalize()
        out.append({"key": key, "name": name, "prisms": n, "spec": spec, "shipped": bool(shipped), "kind": "small"})
    return out


def part_forms():
    """[{key, name, prisms, spec}] for every colony member part."""
    out = []
    for key in CO.part_keys():
        spec = CO.load_part(key)
        out.append({"key": key, "name": "part " + key, "prisms": len(spec.get("prisms", [])), "spec": spec, "shipped": False, "kind": "part"})
    return out


def all_forms():
    return small_forms() + part_forms()


def fit_path(name, seed=0):
    return os.path.join(os.environ["GENOME_OUT"], f"{safe(name)}.{seed}.npz")


def mesh_of(form):
    """(vertices, triangles) of the form's whole body in the kit's frame (crystal at the origin, travel +z)."""
    import surface as SF
    pcs = [(v, t) for _, _, v, t in SF.creature_mesh(form["spec"], form["shipped"])]
    return SF.soup(pcs)


def furniture_of(form):
    import furniture as FU
    try:
        return FU.of_spec(form["spec"], form["shipped"])
    except Exception:
        return None


def _job(i):
    os.environ["OMP_NUM_THREADS"] = "1"
    import torch
    torch.set_num_threads(1)
    import genome as G
    form = _FORMS[i]
    if os.path.exists(fit_path(form["name"])):
        return form["name"], None
    try:
        v, t = mesh_of(form)
    except Exception as e:
        print(form["name"], "no mesh:", repr(e)[:200], flush=True)
        return form["name"], None
    furn = furniture_of(form)
    for attempt in range(3):
        try:
            g, err = G.fit(v, t, 100 * attempt, iters=int(os.environ.get("ITERS", 700)), n=int(os.environ.get("NPTS", 3000)), furn=furn)
            if all(np.isfinite(g[k]).all() for k in ("ctrl", "width", "roll")):
                break
        except Exception as e:
            print(form["name"], "attempt", attempt, "failed:", repr(e)[:200], flush=True)
    else:
        print(form["name"], "no finite fit in 3 starts", flush=True)
        return form["name"], None
    G.OUT = os.environ["GENOME_OUT"]
    G.save(form["name"], 0, g, err)
    print(form["name"], {k: round(x, 2) for k, x in err.items()}, flush=True)
    return form["name"], err


_FORMS = []


def fit_missing(procs=4, kinds=("small", "part"), only=None):
    """Fit a genome to every form that has no fit file; with `only`, to those names alone (corpus.py fit: the forms
    the corpus lacks, so a fresh scratch folder does not mean fitting all of them again)."""
    from multiprocessing import get_context
    os.makedirs(os.environ["GENOME_OUT"], exist_ok=True)
    _FORMS[:] = [f for f in all_forms() if f["kind"] in kinds and not os.path.exists(fit_path(f["name"]))
                 and (only is None or f["name"] in only)]
    if not _FORMS:
        print("0 forms to fit", flush=True)
        return
    procs = max(1, min(procs, len(_FORMS)))
    print(len(_FORMS), "forms to fit:", [f["name"] for f in _FORMS], flush=True)
    with get_context("fork").Pool(procs) as pool:
        for _ in pool.imap_unordered(_job, range(len(_FORMS))):
            pass


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        F = all_forms()
        for f in F:
            print(f"{f['kind']:6s} {f['key']:22s} {f['name']:26s} {f['prisms']:3d} prisms  {'fitted' if os.path.exists(fit_path(f['name'])) else 'NO FIT'}")
        print(len(F), "forms;", sum(not os.path.exists(fit_path(f["name"])) for f in F), "without a fit")
    elif cmd == "fit":
        kinds = tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else ("small", "part")
        fit_missing(int(sys.argv[2]) if len(sys.argv) > 2 else 4, kinds)
