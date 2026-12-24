"""Pictures of a cell before Unity: its real prisms, its real plants grown on its real sites, its real creatures at
their real size, through the renderer the arcade cards use (Tools/Build/card_art_harness).

    shoot(world, cast, shots, out_dir, name)     # one PNG per shot
    sheet(paths, out, columns, labels)           # a contact sheet

What it cannot judge, and only the Unity editor can: motion, the game's own shaders, frame rate, and how a crowded
cell reads at flying speed.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import lifeforms as L  # noqa: E402
import render_card_backgrounds as rcb  # noqa: E402
import world as W  # noqa: E402

WIRE = 0.5             # a creature's wire, drawn as a thin prism
NUCLEUS_LAYER = {"kind": "shell", "c": [0, 0, 0], "r": 392, "color": [0.10, 0.14, 0.34], "strength": 0.22}


def rows(C, R, s, dom, kind):
    q = W.quaternion(R)
    dom = np.broadcast_to(dom, len(C))
    kind = np.broadcast_to(kind, len(C))
    return np.column_stack([C, q, s, dom, kind]).round(4).tolist()


def seat(life, at, up=None, fwd=None, spin=0.0, dom=W.BLUE, scale=1.0, wires=1.0, fan=False):
    """A plant (up = its axis) or a creature (fwd = its travel) placed in the world. A fan turns itself: it faces across
    its axis (PhyllotacticFlora.AcrossAxis), so no spin is its own."""
    if fwd is not None:
        F = W.frame(fwd, up)
    elif fan:
        y = W.unit(up)
        z = -W.unit(np.cross(y, [1.0, 0, 0] if abs(y[1]) > 0.95 else [0, 1.0, 0]))
        F = np.column_stack([np.cross(y, z), y, z])
    else:
        a, b = W.tangent_pair(up)
        c, s = np.cos(spin), np.sin(spin)
        x = a * c + b * s
        F = np.column_stack([x, W.unit(up), np.cross(x, W.unit(up))])
    out = rows(np.asarray(at) + life.pos * scale @ F.T, F @ life.R, life.size * scale, dom, life.kind)
    if life.wires is not None and len(life.wires[0]):
        keep = slice(None, None, max(1, int(round(1 / wires))))
        a, b = life.wires[0][keep] * scale @ F.T + at, life.wires[1][keep] * scale @ F.T + at
        d = b - a
        n = np.linalg.norm(d, axis=1)
        ok = n > 0.3
        a, b, d, n = a[ok], b[ok], d[ok], n[ok]
        z = d / n[:, None]
        ref = np.where(np.abs(z[:, 1:2]) < 0.9, [[0, 1, 0]], [[1, 0, 0]])
        x = W.unit(np.cross(ref, z))
        R = np.stack([x, np.cross(z, x), z], 2)
        out += rows((a + b) / 2, R, np.column_stack([np.full(len(n), WIRE), np.full(len(n), WIRE), n]), dom, W.PLAIN)
    return out


def planted(w, flora, seed=3):
    """Every plant of the cast at full growth, on the sites the game would give it. flora: dicts with species, element,
    count, sites (a FloraSiteKind mask), scale."""
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(w.sites))
    taken = set()
    out = []
    grown = []
    for f in flora:
        if not L.scalable(f["species"]):
            continue
        n = 0
        for i in order:
            if n >= f["count"]:
                break
            at, up, kind = w.sites[i]
            if i in taken or not (kind & f.get("sites", 31)):
                continue
            taken.add(i)
            life = L.plant(f["species"], f["element"], scale=f.get("scale", 1.0), seed=7 + n % 3)
            at = at + W.unit(up) * L.foot(f["species"], f["element"], f.get("scale", 1.0))
            out += seat(life, at, up=up, spin=rng.uniform(0, 6.28), dom=W.TEAMS[(n + len(grown)) % 3],
                        fan=L.is_fan(f["species"]))
            n += 1
        grown.append((f["species"], f["element"], n))
    return out, grown


def herd(fauna, seed=5, r=(470, 1080)):
    """The creatures of the cast, scattered through the cell and swimming round the core."""
    rng = np.random.default_rng(seed)
    out = []
    for k, f in enumerate(fauna):
        life = L.creature(f["species"], f["element"], f.get("spec"))
        for i in range(f["count"]):
            d = W.unit(rng.normal(size=3))
            at = np.array(f["at"][i]) if i < len(f.get("at", [])) else d * rng.uniform(*r)
            fwd = W.unit(np.cross(d, rng.normal(size=3)))
            out += seat(life, at, up=d, fwd=fwd, dom=W.TEAMS[(i + k) % 3], wires=0.5)
    return out


def shoot(w, shots, out_dir, name, flora=(), fauna=(), size=(960, 540), supersample=2, look=None, only=None):
    from PIL import Image
    os.makedirs(out_dir, exist_ok=True)
    layers = [{"kind": "prisms", "rows": rows(*w.arrays())}, NUCLEUS_LAYER]
    plants, grown = planted(w, flora)
    if plants:
        layers.append({"kind": "prisms", "rows": plants})
    if fauna:
        layers.append({"kind": "prisms", "rows": herd(fauna)})
    cards = []
    for key, cam in shots.items():
        if only and key not in only:
            continue
        cards.append({"name": f"{name}_{key}", "width": size[0], "height": size[1], "supersample": supersample,
                      "camera": cam, "look": {**rcb.CELL_LOOK, **(look or {})}, "layers": layers})
    paths = []
    with tempfile.TemporaryDirectory() as tmp:
        rcb.run({"palette": rcb.palette(), "cards": cards}, tmp, [])
        for c in cards:
            with open(os.path.join(tmp, c["name"] + ".rgb"), "rb") as fh:
                img = Image.frombytes("RGB", size, fh.read())
            path = os.path.join(out_dir, c["name"] + ".png")
            img.save(path)
            paths.append(path)
    return paths, grown


def sheet(paths, out, columns=2, labels=None, width=640):
    from PIL import Image, ImageDraw
    ims = [Image.open(p).convert("RGB") for p in paths]
    h = round(width * ims[0].height / ims[0].width)
    n = -(-len(ims) // columns)
    board = Image.new("RGB", (columns * width, n * h), (4, 6, 16))
    d = ImageDraw.Draw(board)
    for i, im in enumerate(ims):
        x, y = i % columns * width, i // columns * h
        board.paste(im.resize((width, h), Image.LANCZOS), (x, y))
        if labels:
            d.text((x + 12, y + 10), labels[i], fill=(225, 232, 245), font_size=20)
    board.save(out)
    return out
