"""A body's thickness: which webs of a flat body bulge, and by how much.

Most creatures are drawn in one plane, because that is what gets an animal recognised. From its edge such a body is a
sheet of paper, and nothing in the world looks flat (a locked rule). So body.from_spec rounds the webs of a flat body to
both sides, inside the one mesh each web already has. No limb and no prism moves, and nothing new is drawn.

    a trunk, a head, a leg     round: ROUND of its own half width to each side, never more than MOST units
    a wing, a fin, a feather   a thin wedge: THIN of its half width, never more than THIN_MOST
    a marking                  left as it is: a web smaller than SMALL of the body's biggest

A body that already has depth (`K.domed`, a keel, three or more sides) is left alone. A web that states its own "puff"
is given exactly that: 0 keeps it flat, for a body with a skill or a look that needs a sheet. A spec whose animal is flat
by nature says so: "thin": True (a ray, a flatfish), or the limbs that make its wings, "thin": ["Fore", "Hind"].
"""
import math
import re

ROUND, MOST = 0.6, 8.0
ASKED_MOST = 16.0    # the same limit for a web that states its own puff
THIN, THIN_MOST = 0.16, 1.6
SMALL = 0.04
FLAT = 0.25        # the webs facing the body's thin side, over those facing its broad side: under this it is a sheet
EVERY = 2.6        # a rounded web's rows stand at least this far apart, so that its second side costs little

THIN_PARTS = re.compile(r"(Sail|Hem|Pinion|Strake|Fan|Fluke|Vane|Fin|Blade|Wake|Flap|Oar|Plume|Barb|Quill|Ray|Leaf|Caudal|"
                        r"Edge|Vein|Ear|Lead|Spar|Cover|Bow|Rear|Rib|Span|Second|Third|Finger|Flute|Pleat|Low|Lap|Inwing|Kite|Patagium|"
                        r"Flag|Paddle|Rudder|Crest|Fringe|Tuft|Cape|Rachis|Train|Notch|Wisp|Palm)(?![a-z])")


def _area(verts, tris):
    """The web's faces as area vectors: each as long as the face is big, square to it."""
    out = []
    for i, j, k in tris:
        a, b, c = verts[i], verts[j], verts[k]
        u, v = [b[n] - a[n] for n in range(3)], [c[n] - a[n] for n in range(3)]
        out.append(((u[1] * v[2] - u[2] * v[1]) / 2, (u[2] * v[0] - u[0] * v[2]) / 2, (u[0] * v[1] - u[1] * v[0]) / 2))
    return out


def flatness(webs):
    """0 for a sheet of paper, 1 for a body as broad from every side. `webs`: [(verts, tris)]"""
    faces = [f for verts, tris in webs for f in _area(verts, tris)]
    turns = [(math.cos(q), math.sin(q)) for q in (math.pi * n / 24 for n in range(24))]
    seen = [sum([abs(x * c + y * s) for x, y, _ in faces]) for c, s in turns]
    return min(seen) / max(seen) if max(seen, default=0.0) > 1e-6 else 1.0


def _is_thin(m, thin):
    """`thin` is the spec's own word on it: True, or the names (without their numbers) of the limbs whose webs are thin."""
    if thin is True or THIN_PARTS.search(m["name"].removeprefix("Web")):
        return True
    return any(re.fullmatch(rf"{part}[\d_]*", m[end]) for part in thin or () for end in ("a", "b"))


def plan(membranes, webs, thin=None):
    """[(puff, most) or None] for each membrane, from its spec and its flat web (verts, tris)."""
    sizes = [sum(math.sqrt(sum(v * v for v in f)) for f in _area(*w)) for w in webs]
    flat = flatness(webs) < FLAT if webs else False
    out = []
    for m, size in zip(membranes, sizes):
        if "puff" in m:
            out.append((m["puff"], ASKED_MOST) if m["puff"] else None)
        elif not flat or size < SMALL * max(sizes):
            out.append(None)
        elif _is_thin(m, thin):
            out.append((THIN, THIN_MOST))
        else:
            out.append((ROUND, MOST))
    return out


def self_test():
    """A sheet is rounded and keeps its rim; a leaf is only thickened; a marking and a body with depth are left alone."""
    import organic
    a = {"path": [[1, 0, 0], [10, 0, -20], [1, 0, -40]], "sway": None, "glow": None}
    b = {"path": [[-1, 0, 0], [-10, 0, -20], [-1, 0, -40]], "sway": None, "glow": None}
    m = {"name": "WebSide0Side1", "a": "Side0", "b": "Side1"}
    sheet = organic.sheet(a, b, 5, every=2.6)
    web = [(sheet[0], sheet[4])]
    keel = [[v[1], v[0], v[2]] for v in sheet[0]]
    dot = organic.sheet(dict(a, path=[[0.5, 0, -9], [1, 0, -10], [0.5, 0, -11]]), dict(b, path=[[0, 0, -9], [0, 0, -10], [0, 0, -11]]), 3, every=2.6)
    round_ = organic.sheet(a, b, 5, every=2.6, puff=ROUND, most=MOST)[0]
    deep = max(abs(v[1]) for v in round_)
    checks = [
        ("a flat trunk is rounded", plan([m], web) == [(ROUND, MOST)]),
        ("a wing is only thickened", plan([dict(m, name="WebPinion0Strake0")], web) == [(THIN, THIN_MOST)]),
        ("a ray is thin all over", plan([m], web, True) == [(THIN, THIN_MOST)]),
        ("a butterfly names its wings", plan([m, dict(m, name="WebCap0Cap1", a="Cap0", b="Cap1")], web * 2, ["Side"]) == [(THIN, THIN_MOST), (ROUND, MOST)]),
        ("a spec's own word wins", plan([dict(m, puff=0), dict(m, puff=0.9)], web * 2) == [None, (0.9, ASKED_MOST)]),
        ("a marking stays flat", plan([m, m], web + [(dot[0], dot[4])])[1] is None),
        ("a body with depth is left alone", plan([m, m], web + [(keel, sheet[4])]) == [None, None]),
        ("no rim moves", all(abs(p[c] - q[c]) < 1e-6 for i, (p, q) in enumerate(zip(sheet[0], round_)) if i % 5 in (0, 4) for c in range(3))),
        ("the bulge keeps its limit", 1.0 < deep <= MOST + 1e-6),
    ]
    return [name for name, ok in checks if not ok]


if __name__ == "__main__":
    failed = self_test()
    print("rounding self-test:", "ok" if not failed else "FAIL " + "; ".join(failed))
    raise SystemExit(1 if failed else 0)
