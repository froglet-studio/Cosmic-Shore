"""Four living fans stand round the core, each a tail of eyed feathers, over a floor of the feathers they have shed.

Nothing here draws a fan. The fans are plants (Peacock, Tools/Build/author_drawn_flora_assets.py): a tall one, a middle
one and a short stinging one share each seat, one behind the other, and the game grows them feather by feather from
their crystals. The world laid here is what lies under them: six shed feathers, long enough to skim, scrolls that rise like the
crest of the bird, a floor of teardrops such as weavers make of the same feather, and down on the air.
"""
import math

import numpy as np

import detail as D
import setting
import world as W

KEY = "peacock"
SEED = 24
NAME = "Peacock"
DESCRIPTION = "Four living fans open their eyes round the core. Slalom the stalks, thread the gaps between the eyes, and skim the great feathers they have shed. The shortest fan stings."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): each feather is a shoot that grows out from the crystal and flowers as an eye",
    "today": "the Peacock species grows exactly this, at this cell's PlantScale; the shed feathers are laid by the world",
    "needs": "a plant that sheds: a feather grazed through at its stalk would drop whole and lie where it falls",
}
SEATS = [W.unit(v) for v in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
RISE = 452.0


def feather(w, a, b, dom, eye):
    """One shed feather on the great circle between two seats: a neutral quill, barbs curling up on both sides, an eye."""
    side = W.unit(np.cross(a, b))
    span = math.acos(float(np.dot(a, b)))
    lift = lambda y: RISE + 0.0034 * y * y

    def at(t, y):
        """t along the feather in 0..1, y units across it."""
        g = span * (0.20 + 0.60 * t)
        d = (a * math.sin(span - g) + b * math.sin(g)) / math.sin(span)
        return W.unit(d + side * y / RISE) * lift(y), W.unit(d)

    w.part = "quill"
    w.rod([at(t, 0)[0] for t in np.linspace(-0.10, 1.0, 40)], 7, 7, 15, W.BLUE, taper=lambda t: 1.25 - 0.8 * t)
    centre = 0.74
    w.part = "eye"
    along = 0.60 * span * RISE
    for r, n, d in ((14, 7, W.BLUE), (31, 14, eye), (49, 22, W.BLUE)):
        for k in range(n):
            q = (k + 0.5) * math.tau / n
            p, up = at(centre + r * 1.25 * math.cos(q) / along, r * math.sin(q))
            nxt, _ = at(centre + r * 1.25 * math.cos(q + 0.1) / along, r * math.sin(q + 0.1))
            if abs(r * math.sin(q)) > 7:
                w.plate(p, up, nxt - p, (9, 3, math.tau * r * 1.1 / n * 0.8), d)
    w.part = "barb"
    steps = 46
    for k in range(steps):
        t = 0.05 + 0.95 * k / (steps - 1)
        reach = 118 * math.sin(math.pi * min(1, 0.12 + 0.88 * t) ** 0.8) ** 0.7 if t < 0.999 else 26
        for s in (-1, 1):
            line = []
            for y in np.linspace(9, max(24, reach), 8):
                line.append(at(t + y * 0.62 / along, s * y))
            inside = [((((t + y * 0.62 / along) - centre) * along / 1.25) ** 2 + y * y) ** 0.5 for y in np.linspace(9, max(24, reach), 8)]
            pts = [p for (p, _u), q in zip(line, inside) if q > 58]
            if len(pts) > 1 and np.linalg.norm(pts[-1] - pts[0]) > 14:
                w.rod(pts, 7.5, 3, 17, dom, normal=line[0][1], taper=lambda u: 1.0 - 0.45 * u)
            if k % 9 == 4 and len(pts) > 2:
                w.sow(pts[-1] + line[0][1] * 8, line[0][1], W.LEDGE)
        if k % 5 == 2 and abs(t - centre) * along > 70:
            p, up = at(t, 0)
            w.sow(p + up * 9, up, W.BED)


def scroll(w, d, H, dom, n):
    """A crest: one stalk that rises and curls in on itself, with small curls thrown off its back and a bead at every end."""
    u, v = W.tangent_pair(d)
    a = n * 2.4
    x = u * math.cos(a) + v * math.sin(a)
    y = np.cross(d, x)
    foot = d * 428
    w.part = "scroll"

    def curl(root, up, fwd, L, turns, wide, colour):
        """Up a stem, then round into a spiral of `turns`."""
        pts, p, g = [root], root, 0.0
        n_ = int(16 + 13 * turns)
        for i in range(n_):
            s = i / n_
            g += (0.03 + 0.52 * s ** 1.5)
            if g > turns * math.tau:
                break
            p = p + (up * math.cos(g) + fwd * math.sin(g)) * L * 0.105 * (1.12 - s)
            pts.append(p)
        w.rod(pts, wide, wide * 0.55, 13, colour, normal=y, taper=lambda t: 1.2 - 0.7 * t)
        w.add(pts[-1] + W.unit(pts[-1] - pts[-2]) * 9, W.frame(up, y), (wide, wide * 0.7, wide), W.BLUE)
        return pts
    main = curl(foot, d, x, H, 1.35, 11, dom)
    for k, i in enumerate((3, 6, 9)):
        if i + 1 < len(main):
            go = W.unit(main[i + 1] - main[i])
            back = W.unit(-x + go * 0.2) if k != 1 else W.unit(x * 0.9 - d * 0.1)
            curl(main[i] + back * 11, W.unit(go + back * 0.9), W.unit(back - go * 0.6), H * (0.36 - 0.05 * k), 1.0, 6.5, W.TEAMS[(n + 1 + k) % 3] if k else W.BLUE)


def floor(w, rng):
    """The floor: teardrops with a bent tip, one in another, laid close and turned every way."""
    room = D.Room(w)
    n = 0
    for d in D.scatter(rng, 40, 0.30):
        H = rng.uniform(130, 260)
        if n < 21 and all(room.free(d * (430 + H * t), 40) for t in (0.1, 0.5, 0.9, 1.3)):
            scroll(w, d, H, W.TEAMS[n % 3], n)
            n += 1
    room.see()
    for n, d in enumerate(D.scatter(rng, 150, 0.165)):
        r = rng.uniform(25, 46)
        if not room.free(d * 430, r * 0.7, r * 0.8):
            continue
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        x, y = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        w.part = "teardrop"
        for g, (k, m) in enumerate(((1.0, 19), (0.62, 12), (0.28, 6))):
            def at(q):
                s = q % 1
                body = math.sin(math.pi * s) ** 0.75
                px, py = k * r * body * math.cos(math.tau * s + math.pi / 2) * 0.80, k * r * math.sin(math.tau * s + math.pi / 2) * (1.0 if 0.25 < s < 0.75 else 1.55)
                px += k * 0.42 * r * max(0, py / (1.55 * k * r)) ** 2          # the bent tip
                return W.unit(d * 426 + x * px + y * py) * 426
            for i in range(m):
                p, q = at(i / m), at((i + 1) / m)
                L = np.linalg.norm(q - p)
                if L > 2.5:
                    w.plate((p + q) / 2, d, q - p, (5.5 - g, 2.4, L * 0.82), (W.BLUE, W.TEAMS[n % 3], W.TEAMS[(n + 1) % 3])[g])


def down(w, rng):
    """Down on the air: a tuft is a short curl with soft barbs both sides."""
    room = D.Room(w)
    w.part = "down"
    n = 0
    for _ in range(600):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(520, 1120)
        g = 15 + 24 * rng.random() ** 1.6
        if not room.free(p, g + 30):
            continue
        z, y = W.unit(rng.normal(size=3)), rng.normal(size=3)
        F = W.frame(z, y)
        for k in range(6):
            s = k / 5
            c = p + z * g * 1.7 * (s - 0.5) + F[:, 1] * g * 0.55 * (s - 0.5) ** 2 * 4
            for m in (-1, 1):
                L = g * (0.35 + 0.65 * math.sin(math.pi * (0.15 + 0.7 * s)))
                w.plate(c + F[:, 0] * m * (L * 0.5 + 1.5) + z * L * 0.22, F[:, 1], W.unit(F[:, 0] * m + z * 0.45), (g * 0.13 + 0.6, 1.3, L * 0.9), W.TEAMS[n % 3] if s > 0.7 else W.BLUE)
        n += 1
        if n == 130:
            break


def around(w):
    """The ladies of the palace have been watching, and it has come on to blow."""
    e = setting.Empty(w)
    for k, p in enumerate(e.places(20, 125, 320)):
        up = W.unit(W.unit(p) + 0.9 * np.array([math.sin(2.1 * k), math.cos(1.3 * k), math.sin(0.7 * k + 1)]))
        t = k % 3
        setting.parasol(w, p, up, 96 + 26 * ((k * 0.618) % 1), W.TEAMS[t], W.BLUE, seed=k)


def build(w):
    k = 0
    for i in range(4):
        for j in range(i + 1, 4):
            team = (0, 1, 2, 2, 1, 0)[k]           # facing pairs of feathers wear one colour
            a, b = (SEATS[i], SEATS[j]) if k % 2 else (SEATS[j], SEATS[i])
            feather(w, a, b, W.TEAMS[team], W.TEAMS[(team + 1) % 3])
            k += 1
    for d in SEATS:
        faces = W.unit(np.cross(d, [0, 1, 0]))      # the way a fan turns itself (PhyllotacticFlora.AcrossAxis)
        for off, kind in ((-34, W.WATER), (0, W.BASKET), (34, W.CLIMB)):
            w.sow(d * RISE + faces * off, d, kind)
    rng = np.random.default_rng(SEED)
    floor(w, rng)
    down(w, rng)
    around(w)


SHOTS = {
    "whole": {"azimuth": 24, "elevation": 14, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "fan": {"pos": [1010, 330, -420], "target": [330, 420, 330], "fov": 66},
    "eyes": {"pos": [640, 900, 260], "target": [330, 420, 420], "fov": 74},
    "skim": {"pos": [560, 330, -220], "target": [330, -260, -330], "fov": 84},
}
PARTS = {"nucleus": "Peacock", "membrane": "Firebird", "cytoplasm": ("Teahouse", "streams"), "sky": "Couldifitried"}
FLORA = [
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 4, "sites": W.WATER, "scale": 6.6, "pace": 0.5},
    {"species": "Peacock", "element": "Time", "count": 4, "cap": 4, "sites": W.BASKET, "scale": 6.4},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 4, "sites": W.CLIMB, "scale": 4.4},
    {"species": "Rosette", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.3},
    {"species": "RockJasmine", "element": "Space", "count": 10, "cap": 16, "sites": W.BED, "scale": 3.0},
    {"species": "StarMoss", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.1},
    {"species": "PixieCup", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Plume", "Space"), ("Ray", "Time"), ("Wisp", "Space"), ("Glasscud", "Time"), ("Weaver", "Mass"))]
HIVES = []
