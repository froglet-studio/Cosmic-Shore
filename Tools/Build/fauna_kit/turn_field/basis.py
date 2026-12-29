"""The learned turn field's per-vertex BASIS for a grown creature: what unity_port.py bakes into TEXCOORD3 and TEXCOORD4.

A vertex's basis is phi(features), the field's own small network (FaunaTurnField.Field.Phi), of four facts about where
the vertex sits, the same four the bench trained on (/mnt/project-files/vertex-turns/code/forms.py):

    place      (vertex - body centre) / L          L = the body's bounding box's longest side, centre = its middle
    from heart how far from the heart along the body (along the limb tree), / L
    along limb how far along its own limb, / L
    ribbon     1 for a ribbon (a two-sided section, a barb, a membrane), 0 for a tube

A grown body is wires (body.from_spec): each limb's strands, its parent limb, the heart at the origin. The tree arc is
taken per wire vertex: a root limb's is the straight distance to the heart, a child's is its parent's arc where it
attaches plus the run along its own strand. A mesh vertex (a strand swept into a tube or ribbon) takes the facts of the
wire vertex nearest it; a membrane's vertex takes them from the nearest vertex of its own limb, as a ribbon.

The basis belongs to ONE field (the networks differ): the spec's `unity.turn_field` names it ("balanced", the default,
Garrett's pick on 2026-12-17; "smooth"; or "off").
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("balanced", "smooth")      # the bank's order (export_fields.py), and FaunaTurnField.Choice's values
REACH_SHARE = 0.4                    # bounds grow by this many body lengths: the field's offsets stay under it (bench p90 0.28 L)


def load(name):
    d = json.load(open(os.path.join(HERE, f"field_{name}.json")))
    m, w = d["M"], d["W"]
    hid = len(w["b1"])
    return {"M": m, "p1": np.array(w["p1"]).reshape(6, hid), "b1": np.array(w["b1"]),
            "p2": np.array(w["p2"]).reshape(hid, hid), "b2": np.array(w["b2"]),
            "p3": np.array(w["p3"]).reshape(hid, m), "b3": np.array(w["b3"])}


def phi(W, feat):
    t = np.tanh
    return t(t(feat @ W["p1"] + W["b1"]) @ W["p2"] + W["b2"]) @ W["p3"] + W["b3"]


def frame(V):
    """(centre, L) of a body from all its vertices."""
    V = np.asarray(V, float)
    lo, hi = V.min(0), V.max(0)
    return (lo + hi) / 2, float((hi - lo).max())


def wire_facts(made):
    """(points (n, 3), facts (n, 3): arc from the heart, arc along the limb, ribbon) of every grown wire vertex."""
    heart = np.asarray(made["heart"]["at"], float)
    wires = [w for w in made["wires"] if w.get("source") == "grown"]
    by_name = {w["name"]: w for w in wires}
    facts = {}

    def of(w):
        if w["name"] in facts:
            return facts[w["name"]]
        P = np.asarray(w["verts"], float)
        f = np.zeros((len(P), 3))
        if w.get("membrane"):
            limb = by_name.get(w.get("limb"))
            if limb is not None and not limb.get("membrane"):
                LP, LF = of(limb)
                near = ((P[:, None, :] - LP[None, :, :]) ** 2).sum(2).argmin(1)
                f[:] = LF[near]
            else:
                f[:, 0] = f[:, 1] = np.linalg.norm(P - heart, axis=1)
            f[:, 2] = 1.0
            facts[w["name"]] = (P, f)
            return facts[w["name"]]
        parent = by_name.get(w.get("parent"))
        section = w.get("section", 3)
        for idx, kind in w.get("lines", []):
            idx = list(idx)
            run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P[idx], axis=0), axis=1))])
            if parent is None:
                f[idx, 0] = np.linalg.norm(P[idx] - heart, axis=1)
                f[idx, 1] = f[idx, 0]
            else:
                PP, PF = of(parent)
                at = ((PP - P[idx[0]]) ** 2).sum(1).argmin()
                f[idx, 0] = PF[at, 0] + run
                f[idx, 1] = run
            f[idx, 2] = 1.0 if kind == "barb" or section == 2 else 0.0
        facts[w["name"]] = (P, f)
        return facts[w["name"]]

    pts, fs = [], []
    for w in wires:
        P, f = of(w)
        pts.append(P)
        fs.append(f)
    return np.concatenate(pts), np.concatenate(fs)


def features(points, made, centre, L, wire=None):
    """The field's six input numbers for each point (body space)."""
    WP, WF = wire if wire is not None else wire_facts(made)
    X = np.asarray(points, float)
    near = np.empty(len(X), int)
    for s in range(0, len(X), 2048):
        near[s:s + 2048] = ((X[s:s + 2048, None, :] - WP[None, :, :]) ** 2).sum(2).argmin(1)
    F = WF[near]
    return np.concatenate([(X - centre) / L, F[:, 0:1] / L, F[:, 1:2] / L, F[:, 2:3]], 1)


def basis(points, made, centre, L, W, wire=None):
    """(n, M) basis numbers, rounded to float32."""
    if len(points) == 0:
        return np.zeros((0, W["M"]), np.float32)
    return phi(W, features(points, made, centre, L, wire)).astype(np.float32)
