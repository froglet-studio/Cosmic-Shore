"""Living bone being dug out and built again: a tunnel round the core, diggers at the front, builders behind, and the wall laid down in rings.

Bone is never finished. A crew of big soft cells eats a tunnel into the old bone, and behind them a second crew lines it with new, ring inside ring,
until there is only room for a blood vessel. Some of the builders let themselves be walled in, and live there, holding hands through the wall.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, hide, limb

KEY = "newbone"
SEED = 1311
NAME = "Ten Years Old at Most"
DESCRIPTION = "The inside of a bone, with the works going on. A crew of diggers eats a tunnel through the old bone at the front, and a crew of builders comes along behind and fills it in again, ring inside ring, until there is just room for a blood vessel. Then they start on the next one. They get round to all of it about every ten years, so nobody alive has an old skeleton. Some builders wall themselves in and stay, and hold hands with the rest through the bone. Come in by the open side and fly up behind the diggers."
ORIGIN = {
    "maker": "two crews that never meet, one that eats bone and one that lays it",
    "today": "a wall is built once, and is only ever broken",
    "needs": "a structure that is always being renewed: fauna that eat a tunnel at one end while others lay fresh prisms at the other",
}
LIVING, DIGGER, BONE = W.TEAMS
UP = W.unit([0.0, 1.0, 0.0])
A = W.unit([0.80, 0.42, -0.30])                                              # which way they are digging
V = np.array([0.15, 0.25, 1.0])
V = W.unit(V - A * float(V @ A))                                             # the side that has been cut away, toward the pilot
S = np.cross(A, V)
CUT = 1.02


def at(r, f, z):
    return (V * math.cos(f) + S * math.sin(f)) * r + A * z


def out(f):
    return V * math.cos(f) + S * math.sin(f)


def layer(w, r, z0, z1, part, cut=CUT, dome=False, cell=58):
    """One ring-wall of bone, open on the cut side, with a pale line at the cut. dome: the front end closes, where the digging is."""
    line = [(r, z0), (r, z1)]
    if dome:
        line = [(r, z0)] + [(r * math.cos(b), z1 + 520 * math.sin(b)) for b in np.linspace(0, 1.30, 20)]
    line = W.resample(np.array([(a, b, 0.0) for a, b in line]), cell)
    for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
        rr, z = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        n = max(4, int((math.tau - 2 * cut) * rr / cell))
        lean = (q - p) / np.linalg.norm(q - p)
        for j in range(n):
            f = cut + (math.tau - 2 * cut) * (j + 0.5) / n
            w.part = part
            w.plate(at(rr, f, z), out(f) * lean[1] - A * lean[0], out(f) * lean[0] + A * lean[1], ((math.tau - 2 * cut) * rr / n * 0.90, 5, cell * 0.90),
                    W.BLUE if j in (0, n - 1) or i % 5 == 4 or i == 0 else BONE)


def star(w, r, f, z, k):
    """A builder that let itself be walled in: a small body and long thin arms, out to the next ones along."""
    c = at(r, f, z)
    o, t = out(f), np.cross(A, out(f))
    ball(w, c, ((A, 1.5), (t, 1.1), (o, 0.7)), 25, 16, "walled", LIVING, lambda q: False, 21)
    for m in range(6):
        g = W.unit(A * math.cos(math.tau * m / 6 + 0.3 * k) + t * math.sin(math.tau * m / 6 + 0.3 * k))
        side = W.unit(np.cross(o, g))
        w.part = "hand"
        w.rod([c + g * (34 + 74 * u) + side * 12 * math.sin(4 * u + k + m) - o * 74 * 74 * u * u / (2.4 * r) for u in np.linspace(0, 1, 7)], 11, 11, 24, LIVING, normal=o, taper=lambda u: 1.2 - 0.6 * u)


def digger(w, f, r, z, R, k):
    """A digger: a great soft dome with its ruffled face pressed on the bone, and a clutch of round middles."""
    c = at(r, f, z)
    d = W.unit(out(f) * 0.55 * (r / 260) + A * 0.85)                         # the way it is eating
    x, y = W.tangent_pair(d)
    hide(w, c, ((d, 0.72), (x, 1.0), (y, 1.0)), R, 33, "digger", DIGGER, 20, lambda q, i: i % 4 == 3, skip=lambda q: q[0] > 0.45)
    for j in range(15):                                                      # the ruffle
        a = math.tau * j / 15
        o = x * math.cos(a) + y * math.sin(a)
        w.part = "ruffle"
        w.rod([c + d * R * (0.36 + 0.34 * u) + o * R * (0.92 + 0.10 * math.sin(7 * u + j)) for u in np.linspace(0, 1, 5)], 24, 8, 22, W.BLUE if j % 3 == 0 else DIGGER, normal=o)
    for m in range(5):
        a = math.tau * m / 5 + k
        ball(w, c + (x * math.cos(a) + y * math.sin(a)) * R * 0.48, ((d, 1), (x, 1), (y, 1)), R * 0.20, 12, "middle", LIVING, lambda q: False, 21)


def post(w, f, z, half, R, k):
    """A finished one: rings round rings, seen from the end, with a vessel up the middle."""
    c = at(958, f, z)
    for m, rr in enumerate((R, R * 0.62)):
        n = max(8, int(math.tau * rr / 46))
        rows = max(2, int(2 * half / 58))
        for i in range(rows):
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                o = V * math.cos(a) + S * math.sin(a)
                p = c + o * rr + A * (2 * half * ((i + 0.5) / rows - 0.5) + (m * 30))
                if np.linalg.norm(p) > 1155 or (i + 2 * j + k) % 11 == 0:
                    continue
                w.part = "post"
                w.plate(p, o, A, (math.tau * rr / n * 0.88, 6, 2 * half / rows * 0.9), BONE if i in (0, rows - 1) else W.BLUE)


def build(w):
    layer(w, 664, -900, 330, "old", dome=True, cell=62)
    layer(w, 560, -960, -60, "new", cut=1.28)
    layer(w, 456, -1000, -330, "new", cut=1.56)
    layer(w, 352, -1050, -560, "new", cut=1.90)
    for k, (f, r, z, R) in enumerate(((3.14, 330, 560, 150), (1.75, 370, 545, 138), (4.55, 370, 545, 138), (0.0, 150, 700, 132))):
        digger(w, f, r, z, R, k)
    P = [A * -1130 + V * 20, A * -900 - S * 30, A * -700 + S * 20, A * -540 + V * 10]     # the vessel, and what comes up it
    limb(w, bend(P), (104, 96, 104, 150), 12, 36, 9, "vessel", DIGGER, band=4)
    for i in range(3):                                                       # it opens in branches round the core
        f = 1.6 + 1.55 * i
        limb(w, bend([at(120, f, -500), at(330, f, -420), at(490, f, -180), at(500, f, 160), at(440, f, 330)]), (40, 34, 30, 24, 16), 6, 34, 13, "vessel", DIGGER, band=4)
    for i in range(6):                                                       # the builders, in rows, on the newest bone
        for j in range(11):
            f = CUT + 0.16 + (math.tau - 2 * CUT - 0.32) * (j + 0.5 * (i % 2)) / 10.5
            z = -20 + 66 * i
            if f > math.tau - CUT - 0.1 or min(abs(f - 1.6 - 1.55 * m) for m in range(3)) < 0.10:
                continue
            c = at(612, f, z)
            ball(w, c, ((A, 1.0), (np.cross(A, out(f)), 1.25), (out(f), 0.9)), 27, 14, "builder", LIVING, lambda q: q[2] < -0.75, 27)
    k = 0
    for cut, r, lo, hi, many in ((1.10, 612, -840, -90, 17), (1.36, 508, -900, -330, 11), (1.66, 404, -940, -600, 7)):
        for j in range(many):
            f = cut + (math.tau - 2 * cut) * ((j * 0.618 + 0.1) % 1)
            star(w, r, f, lo + (hi - lo) * (j + 0.5) / many, k)
            k += 1
    for j, (f, z, half, R) in enumerate(((1.45, -120, 420, 128), (2.35, 60, 440, 140), (3.3, -60, 470, 132), (4.2, 80, 420, 142), (4.95, -80, 440, 126))):
        post(w, f, z, half, R, j)
    e = setting.Empty(w, V, 330)
    for i, p in enumerate(e.places(26, 60, 170)):                            # crumbs of old bone, and red cells on the loose
        d = W.unit(np.array([math.sin(3 * i), math.cos(2 * i), math.sin(5 * i)]))
        x, y = W.tangent_pair(d)
        if i % 2:
            ball(w, p, ((d, 0.6), (x, 1.2), (y, 1.0)), 30, 14, "crumb", BONE, lambda q: q[0] > 0.7, 13)
        else:
            w.part = "red"
            w.ring(p, d, 30, 20, 15, 9, DIGGER)
            w.plate(p, d, x, (34, 9, 34), DIGGER)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "digger", "ruffle", "middle", "builder", "walled", "old", "new", "vessel", "hand", "post", "red", "crumb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "open": eye(V * 1140 - A * 60, A * -60, 112),
    "behind": eye(-A * 860 + V * 740, A * 80, 104),
    "diggers": eye(V * 980 + A * 300, A * 560 - V * 60, 92),
    "outside": eye(-V * 700 - A * 860 + S * 200, A * 100, 104),
}
PARTS = {"nucleus": "Anatomy", "membrane": "Danse", "cytoplasm": ("Culture", "even"), "sky": "Headstones"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "TableCoral", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BoneSnake", "Space"), ("Stag", "Time"), ("StarMole", "Charge"), ("MoleCricket", "Mass"))]
HIVES = []
