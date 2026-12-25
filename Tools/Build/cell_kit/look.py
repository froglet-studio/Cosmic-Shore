"""Pictures of a cell before Unity: its real prisms, its real plants grown on its real sites, its real creatures at
their real size, through the renderer the arcade cards use (Tools/Build/card_art_harness).

    shoot(world, cast, shots, out_dir, name)     # one PNG per shot
    sheet(paths, out, columns, labels)           # a contact sheet

It draws as the game does (card_art_harness GamePrism): faces that darken and slide apart with distance, the game's bloom and
the cell's own sky. `game=False` gives the bright outlined drawing instead, which shows FORM and hides how it will read.

What it cannot judge, and only the Unity editor can: motion, frame rate, and how a crowded cell reads at flying speed.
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
import sky_look  # noqa: E402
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


SEATS = [((1, 0, 0), (0, 1, 0)), ((0, 1, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0))]     # ShapeshifterSeats.Circle's axes, u then v
WORN = [1, 2, 4]


def bent(life, axis, start, radius):
    """A body bent along the circle it swims (ShapeshifterOrbit.Place): `axis` is the circle's, `start` where its head is."""
    n, u = W.unit(np.array(axis, float)), W.unit(np.array(start, float))
    u = W.unit(u - n * (u @ n))
    v = np.cross(n, u)

    def place(p):
        phi = p[:, 2] / radius
        o = np.cos(phi)[:, None] * u + np.sin(phi)[:, None] * v
        t = -np.sin(phi)[:, None] * u + np.cos(phi)[:, None] * v
        return (radius - p[:, 0])[:, None] * o + p[:, 1][:, None] * n, np.stack([-o, np.broadcast_to(n, o.shape), t], 2)
    pos, F = place(life.pos)
    return L.Life(pos, F @ life.R, life.size, life.kind, (place(life.wires[0])[0], place(life.wires[1])[0]))


def giants(colonies):
    """The colonies made for the cell. Seated ones are at their seats, as ShapeshifterSeats moves them (one phase, `at`
    radians). One that circles outside the membrane is bent along its circle: `head` is the direction its head is in,
    `axis` the circle's (the game leans it 10 to 35 degrees from the cell's up)."""
    out = []
    for c in colonies:
        g = L.giant(c["colony"])
        for i in range(g["count"]):
            parts = L.colony(c["colony"], g["crystals"], roll=c.get("at", 0.0) + i * 0.7 if g["seat"] else 0.0)
            wires = 1.0 / max(1.0, g["count"] / 2)
            lead = max(parts, key=lambda p: len(p[1].pos))[0]
            if g["seat"]:
                u, v = (np.array(x, float) for x in SEATS[i // 2 % 3])
                a = c.get("at", 0.0) + (np.pi if i % 2 else 0.0)
                pos, fwd = (u * np.cos(a) + v * np.sin(a)) * g["seat"], v * np.cos(a) - u * np.sin(a)
            else:
                every = np.concatenate([life.pos for _d, life in parts])
                span = np.ptp(every[:, 2])
                radius = max(1200 * 1.15 + np.abs(every[:, 0]).max(), span / (2 * np.pi * 0.85))
            for dom, life in parts:
                if g["team"] and dom in WORN:
                    dom = WORN[(WORN.index(dom) - WORN.index(lead) + i) % 3]
                if g["seat"]:
                    out += seat(life, pos, up=pos, fwd=fwd, dom=dom, wires=wires)
                else:
                    out += seat(bent(life, c["axis"], c["head"], radius), np.zeros(3), up=np.array([0, 1.0, 0]), fwd=np.array([0, 0, 1.0]), dom=dom)
    return out


def render(cards, folder):
    """Draw cards into `folder`. The renderer is built there too, so several looks may run side by side."""
    old = os.environ.get("TMPDIR")
    os.environ["TMPDIR"] = folder
    try:
        rcb.run({"palette": rcb.palette(), "cards": cards}, folder, [])
    finally:
        os.environ.pop("TMPDIR")
        if old is not None:
            os.environ["TMPDIR"] = old


def shoot(w, shots, out_dir, name, flora=(), fauna=(), size=(960, 540), supersample=2, look=None, only=None, colonies=(), parts=None, game=True):
    """parts: the cell's own nucleus, membrane and cytoplasm (cell_parts.chosen). A part it does not name is hinted at, as
    the shared one always was: a pale shell, a faint wall, dust."""
    from PIL import Image

    import cell_parts
    os.makedirs(out_dir, exist_ok=True)
    parts = parts or {}
    if game:
        look = {"Game": 1, "FogStrength": 0, **(look or {})}
    look = {**({"WallStrength": 0} if "membrane" in parts else {}), **({"Dust": 0} if "cytoplasm" in parts else {}), **(look or {})}
    layers = [{"kind": "prisms", "rows": rows(*w.arrays())}] + ([] if "nucleus" in parts else [NUCLEUS_LAYER])
    plants, grown = planted(w, flora)
    if plants:
        layers.append({"kind": "prisms", "rows": plants})
    if fauna:
        layers.append({"kind": "prisms", "rows": herd(fauna)})
    if colonies:
        layers.append({"kind": "prisms", "rows": giants(colonies)})
    cards = []
    for key, cam in shots.items():
        if only and key not in only:
            continue
        cards.append({"name": f"{name}_{key}", "width": size[0], "height": size[1], "supersample": supersample,
                      "camera": sky_look.stand(cam) if game else cam, "look": {**rcb.CELL_LOOK, **look}, "layers": layers})
    paths = []
    with tempfile.TemporaryDirectory() as tmp:
        layers += cell_parts.layers(parts, tmp)
        for c in cards if game else ():
            c["backdrop"] = os.path.join(tmp, c["name"] + ".sky")
            sky_look.backdrop(parts.get("sky"), c["camera"], size).astype("<f4").tofile(c["backdrop"])
        render(cards, tmp)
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
