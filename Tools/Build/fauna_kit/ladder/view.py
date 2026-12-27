#!/usr/bin/env python3
"""Draw a spec as the wire it is: grown limbs' edges, membranes, prisms and the crystal, from four sides.

    python3 Tools/Build/fauna_kit/ladder/view.py <name> <out.png> [--form Charge] [--in-game [distance]]

(`fauna.py sheet` draws only filled triangles, so a grown limb, which is edges, does not show on it.) The four views
are: from the side (travel to the right), from above, from ahead, and three-quarter. <name> is a spec in specs/, a
shipped body, or a spec in specs/ (the larvae included).

The plain picture draws every limb as a full bright line, far bolder than the game does. --in-game draws each strand as
wide as it is on a 1080-line screen from `distance` units (200 when left out), so a limb thinner than a pixel is as
faint here as it is there. What has fallen apart on that picture falls apart in the game: web it, or thicken its `wire`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import body as BODY  # noqa: E402
import fbx_model as fm  # noqa: E402
import ladder as L  # noqa: E402
import spindle as SP  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

SCREEN_LINES, SCREEN_FOV = 1080, 60.0      # the screen --in-game measures a strand on: its height in pixels, its vertical angle
SMOOTH = 3                                  # --in-game draws this many times larger and shrinks, so a thin strand dims instead of vanishing


def _tri_edges(tris):
    seen = set()
    for t in tris:
        for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            seen.add((min(e), max(e)))
    return seen


def draw_in_game(spec, out, distance=200.0, body_scale=1.0):
    """The four views with every strand at the width it has on screen from `distance` units (the picture's own scale
    changes the body's size only, never a strand's width). body_scale is the element's own: the game grows a Space
    body, strands and all."""
    b = BODY.from_spec(spec)
    size = 560 * SMOOTH
    pts = [v for w in b["wires"] for v in w["verts"]] + [p["at"] for p in b["prisms"]] + [[0, 0, 0]]
    lo = [min(v[i] for v in pts) for i in range(3)]
    hi = [max(v[i] for v in pts) for i in range(3)]
    mid = [(lo[i] + hi[i]) / 2 for i in range(3)]
    k = (size - 50 * SMOOTH) / (max(hi[i] - lo[i] for i in range(3)) or 1.0)
    on_screen = SCREEN_LINES / (2 * distance * math.tan(math.radians(SCREEN_FOV / 2))) * SMOOTH * body_scale
    ca, sa, ce, se = math.cos(0.65), math.sin(0.65), math.cos(0.42), math.sin(0.42)
    views = [lambda x, y, z: (z, y), lambda x, y, z: (z, x), lambda x, y, z: (x, y),
             lambda x, y, z: (-x * sa + z * ca, y * ce - (x * ca + z * sa) * se)]
    parts = []
    for w in b["wires"]:
        if w.get("membrane") or w.get("source") != "grown":        # a web and a shipped mesh are drawn as they are
            parts.append((w["verts"], w.get("tris") or [], (120, 125, 255, 150) if w.get("membrane") else (190, 195, 255)))
        else:
            wide = [q * on_screen / k for q in w.get("wire", [0.09, 0.04])]
            V, T = SP.mesh(dict(w, wire=wide))
            parts.append((V, T, (190, 195, 255)))
    parts.sort(key=lambda part: len(part[2]), reverse=True)        # webs first (they glow through each other), strands over them
    for p in b["prisms"]:
        m = fm.trs(p["at"], p["q"], [s / 2 for s in p["size"]])
        cs = [fm.mpoint(m, [sx, sy, sz]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        faces = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
        parts.append((cs, faces, (235, 70, 90) if p["kind"] == "danger" else (40, 120, 220)))
    img = Image.new("RGB", (size * 4, size), (8, 9, 40))
    d = ImageDraw.Draw(img, "RGBA")
    for vi, proj in enumerate(views):
        def P(p, proj=proj, ox=vi * size + size / 2):
            q = proj(*(p[i] - mid[i] for i in range(3)))
            return ox + q[0] * k, size / 2 - q[1] * k
        for V, T, colour in parts:
            at = [P(v) for v in V]
            for t in T:
                d.polygon([at[i] for i in t], fill=colour)
        x, y = P([0, 0, 0])
        r = 0.5 * k * 3.55 / max(b.get("root_scale", 1.0), 1e-6)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(90, 230, 255), width=2 * SMOOTH)
    img.resize((img.width // SMOOTH, img.height // SMOOTH), Image.BOX).save(out)
    return out


def draw(spec, out, title="", blind=False):
    """blind: no name, no count, no span on the picture (the naming test, blind.py)."""
    b = BODY.from_spec(spec)
    size = 560
    pts = [v for w in b["wires"] for v in w["verts"]] + [p["at"] for p in b["prisms"]] + [[0, 0, 0]]
    lo = [min(v[i] for v in pts) for i in range(3)]
    hi = [max(v[i] for v in pts) for i in range(3)]
    span = max(hi[i] - lo[i] for i in range(3)) or 1.0
    mid = [(lo[i] + hi[i]) / 2 for i in range(3)]
    k = (size - 50) / span
    ca, sa, ce, se = math.cos(0.65), math.sin(0.65), math.cos(0.42), math.sin(0.42)

    def three(p):
        x, y, z = p[0] - mid[0], p[1] - mid[1], p[2] - mid[2]
        x1, z1 = x * ca + z * sa, -x * sa + z * ca
        return (z1 + mid[2], y * ce - x1 * se + mid[1])
    views = [("side", lambda p: (p[2], p[1])), ("above", lambda p: (p[2], p[0])), ("ahead", lambda p: (p[0], p[1])),
             ("three-quarter", three)]
    img = Image.new("RGB", (size * 4, size + 26), (10, 13, 24))
    d = ImageDraw.Draw(img, "RGBA")
    for vi, (label, proj) in enumerate(views):
        ox, oy = vi * size + size / 2, 26 + size / 2
        cx, cy = proj(mid)

        def P(p, proj=proj, ox=ox, oy=oy, cx=cx, cy=cy):
            q = proj(p)
            return (ox + (q[0] - cx) * k, oy - (q[1] - cy) * k)
        for w in b["wires"]:
            vs = w["verts"]
            if w.get("membrane"):
                for t in w.get("tris") or []:
                    d.polygon([P(vs[t[0]]), P(vs[t[1]]), P(vs[t[2]])], fill=(70, 110, 190, 26))
            col = (80, 110, 170, 200) if w.get("membrane") else (150, 190, 245, 255)
            for a, c in w.get("edges") or _tri_edges(w.get("tris") or []):     # a shipped body is triangles, a grown limb edges
                d.line([P(vs[a]), P(vs[c])], fill=col)
        for p in b["prisms"]:
            m = fm.trs(p["at"], p["q"], [s / 2 for s in p["size"]])
            cs = [fm.mpoint(m, [sx, sy, sz]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            col = (255, 80, 100, 255) if p["kind"] == "danger" else (240, 244, 252, 255)
            for i in range(8):
                for j in range(i + 1, 8):
                    if bin(i ^ j).count("1") == 1:
                        d.line([P(cs[i]), P(cs[j])], fill=col, width=2)
        x, y = P([0, 0, 0])
        r = 0.5 * k * 3.55 / max(b.get("root_scale", 1.0), 1e-6)       # a shipped body is measured at its prefab's root scale
        d.ellipse([x - r, y - r, x + r, y + r], outline=(90, 230, 255, 255), width=2)
        d.text((vi * size + 10, 6), label, fill=(150, 160, 185, 255))
    if not blind:
        n = len(b["prisms"])
        d.text((size * 4 - 330, 6), f"{title}  {n} prisms  span {span:.0f} u", fill=(200, 210, 230, 255))
    img.save(out)
    return out


if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    spec, why = L.load(name)
    if spec is None:
        sys.exit(f"{name}: {why}")
    title, body_scale = name, 1.0
    if "--form" in sys.argv:
        import elements as E
        form = sys.argv[sys.argv.index("--form") + 1]
        body_scale = spec["elements"][form]["body_scale"]
        spec = E.form(spec, form)
        title += " " + form
    if "--in-game" in sys.argv:
        after = sys.argv[sys.argv.index("--in-game") + 1:]
        print(draw_in_game(spec, out, float(after[0]) if after and not after[0].startswith("-") else 200.0, body_scale))
    else:
        print(draw(spec, out, title))
