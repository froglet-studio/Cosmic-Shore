"""The gap between two nerves, in the instant a message crosses it, with the core for the message.

The wire does not join. At the end of it is a swelling, and then a gap, and then somebody else. What has come down the wire as a spark is packed in
the swelling in little bags. The bags burst against the wall, what was in them drifts over, and on the far side it fits a lock, and a gate opens.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "synapse"
SEED = 1184
NAME = "Tell the Next One"
DESCRIPTION = "This is what a thought is like from inside. The wire stops. There is a gap, and on the other side of it is somebody else. So the message is packed into bags, the bags are pushed against the wall until they burst, and the letters are left to find their own way over to the gates on the far shore. The core is the news. Come down the wire, through the crowd of bags, and cross with the rest."
ORIGIN = {
    "maker": "two lives that never touch and still tell each other everything",
    "today": "a creature's feeling passes to its neighbour at once and by nothing at all (murmuration field)",
    "needs": "a mood that is carried: petals of one element let go by one creature and taken up by the next",
}
LETTER, WALL, GATE = W.TEAMS
UP = W.unit([0.24, 0.92, 0.30])
X = W.unit(np.cross([0.3, 0.1, 1.0], UP))
Y = np.cross(UP, X)
FLOOR, SHORE = -470.0, -735.0                                                # the wall the bags burst through, and the far side


def at(r, f, h):
    return (X * math.cos(f) + Y * math.sin(f)) * r + UP * h


# the swelling, from the wire down to its flat floor: how wide it is at every height
OUT = np.array([(118, 1130), (112, 1010), (118, 900), (170, 800), (330, 700), (540, 560), (660, 380), (715, 180), (715, -40), (672, -230), (560, -380), (400, -452)], float)


def outline():
    L = W.resample(np.array([[r, h, 0.0] for r, h in OUT]), 47)
    return L[:, 0], L[:, 1]


MOUTHS = [(150, 0.4), (330, 1.35), (300, 2.75), (190, 3.7), (345, 4.55), (320, 5.75), (30, 2.2)]


def skin(w):
    """The wall of the swelling. It is open down one side, as if the page of a book had been cut away, and slit here and there besides."""
    R, H = outline()
    for i in range(len(R) - 1):
        r, h = (R[i] + R[i + 1]) / 2, (H[i] + H[i + 1]) / 2
        dr, dh = R[i + 1] - R[i], H[i + 1] - H[i]
        n = max(9, int(math.tau * r / 52))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            if r > 230 and math.cos(f - 0.95) > 0.52 + 0.20 * math.sin(h / 170):
                continue
            if r > 300 and math.sin(3 * f + h / 150) > 0.86:
                continue
            o = X * math.cos(f) + Y * math.sin(f)
            g = W.unit(o * dr + UP * dh)
            w.part = "wall" if i % 5 else "seam"
            w.plate(at(r, f, h), np.cross(np.cross(UP, o), g), np.cross(UP, o), (43, 13, math.tau * r / n * 0.88), WALL if i % 5 else W.BLUE)


def mouth(w, c, R, open_, dom=LETTER):
    """A bag that has joined the wall: a cup with its lip turned into the floor, and what was in it on the way out."""
    rows = 6
    for i in range(rows):
        t = open_ + (math.pi - open_) * (i + 0.4) / rows
        n = max(6, int(math.tau * R * math.sin(t) / 26))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            o = X * math.cos(f) + Y * math.sin(f)
            d = o * math.sin(t) - UP * math.cos(t)
            w.part = "bag at the wall"
            w.plate(c + d * R, d, np.cross(UP, o), (math.pi * R / rows * 0.82, 9, math.tau * R * math.sin(t) / n * 0.86), dom)


def floor(w):
    """The wall it all goes through: heads outward and heads inward, two sheets of them, with a hole wherever a bag has burst."""
    P = [at(r, f, 0) for r, f in MOUTHS]
    for lay, (h, dom) in enumerate(((FLOOR, WALL), (FLOOR + 40, W.BLUE))):
        for i in range(1, 12):
            r = 37 * i
            n = max(6, int(math.tau * r / 44))
            for j in range(n):
                f = math.tau * (j + 0.5 * (i % 2)) / n
                p = at(r, f, 0)
                if min(np.linalg.norm(p - q) for q in P) < 66 + 6 * lay:
                    continue
                w.part = "floor"
                w.plate(p + UP * (h - 10 * math.cos(r / 60)), UP, X * math.cos(f) + Y * math.sin(f), (35, 11, 36), dom)
    for k, (r, f) in enumerate(MOUTHS):
        c = at(r, f, FLOOR)
        w.part = "lip"
        w.ring(c + UP * 6, UP, 57, 30, 12, 12, GATE, face="axis")
        if np.linalg.norm(c + UP * 92) > 440:
            mouth(w, c + UP * 74, 70, 0.95)


def bags(w):
    """The crowd waiting its turn, thickest at the floor, each with its letters showing through the side."""
    rm = setting.Empty(w, None, 0)
    laid = []
    R, H = outline()
    golden = 2.39996
    for k in range(900):
        h = -330 + 1090 * ((k * 0.7548) % 1) ** 1.5
        lim = np.interp(-h, -H, R) - 78
        if lim < 30:
            continue
        p = at(lim * math.sqrt((k * 0.5698) % 1), golden * k, h)
        if not 520 < np.linalg.norm(p) < 1090 or any(np.linalg.norm(p - q) < 142 for q in laid):
            continue
        laid.append(p)
        size = 52 + 8 * (k % 3)
        d0 = W.unit(np.array([math.sin(k), math.cos(2 * k), math.sin(3 * k)]))
        for q, d in enumerate(W.fibonacci(30)):
            if d @ d0 > 0.62:                                                # a gap to see the letters by
                continue
            w.part = "bag"
            w.plate(p + d * size, d, W.tangent_pair(d)[0], (24, 9, 25), LETTER if q % 4 else W.BLUE)
        w.part = "letter"
        for d in W.fibonacci(6):
            w.plate(p + d * 21, d, W.tangent_pair(d)[1], (15, 13, 15), LETTER)
    return laid


def crossing(w):
    """The letters let go: a plume below every mouth, spreading, and the first of them already at the gates."""
    rng = np.random.default_rng(SEED)
    w.part = "letter"
    for k, (r, f) in enumerate(MOUTHS):
        c = at(r, f, FLOOR)
        for q in range(34):
            t = (q + 0.5) / 34
            a = 2.39996 * q + k
            s = 16 + 92 * t ** 0.8 * math.sqrt((q * 0.618) % 1)
            p = c - UP * (18 + 205 * t) + (X * math.cos(a) + Y * math.sin(a)) * s
            n = W.unit(rng.normal(size=3))
            w.plate(p, n, W.tangent_pair(n)[0], (21, 17, 21), LETTER)
            w.plate(p + n * 17, W.tangent_pair(n)[0], n, (9, 9, 14), W.BLUE)


def gate(w, c, z, open_, k):
    """Five posts in a ring, leaning together at the foot when it is shut and apart when somebody has the key."""
    x, y = W.tangent_pair(z)
    w.part = "gate"
    for j in range(5):
        f = math.tau * j / 5 + k
        o = x * math.cos(f) + y * math.sin(f)
        s = np.cross(z, o)
        lean = 0.10 if open_ else -0.24
        for q in range(4):
            h = 62 - 42 * q
            r = 40 + (h * lean if q < 3 else h * lean * 0.6)
            for m in (-1, 1):
                w.plate(c + z * h + o * r + s * m * 12, W.unit(o - z * lean), W.unit(z + o * lean), (18, 13, 36), GATE if q != 1 else W.BLUE)
        w.plate(c + z * 90 + o * 52, W.unit(o + z * 0.6), z, (30, 10, 32), GATE)


def shore(w):
    """The far side: a rounded cushion of wall on a short thick neck, dished to the gap, planted with gates."""
    gates = [(0, 0.0)] + [(175, math.tau * k / 6 + 0.3) for k in range(6)] + [(345, math.tau * k / 9) for k in range(9)] + [(505, math.tau * k / 11 + 0.2) for k in range(11)]
    top = lambda r: SHORE - 60 * (r / 560) ** 2 - (max(0, r - 520) / 90) ** 2 * 60
    G = [at(r, f, top(r)) for r, f in gates]
    for i in range(16):
        r = 41 * (i + 0.5)
        n = max(5, int(math.tau * r / 47))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            p = at(r, f, top(r))
            if min(np.linalg.norm(p - q) for q in G) < 64:
                continue
            o = X * math.cos(f) + Y * math.sin(f)
            slope = (top(r + 5) - top(r - 5)) / 10
            w.part = "shore"
            w.plate(p, W.unit(UP - o * slope), np.cross(UP, o), (39, 13, 40), WALL if i % 4 else W.BLUE)
    for k, ((r, f), c) in enumerate(zip(gates, G)):
        z = W.unit(UP + 0.0004 * r * (X * math.cos(f) + Y * math.sin(f)))
        gate(w, c, z, r < 340 or k % 3 == 0, k)
    w.part = "news"                                                          # what the open gates let in runs away down the next wire
    for k, ((r, f), c) in enumerate(zip(gates, G)):
        if r < 340 or k % 3 == 0:
            P = [c - UP * 60, c * 0.86 - UP * 210, at(90, f, -1000), at(70, f + 0.6, -1150)]
            t = np.linspace(0, 1, 30)[:, None]
            Q = (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]
            w.rod(Q, 17, 14, 30, LETTER, normal=W.unit, fill=0.8)
    for i in range(6):
        h = -930 - 42 * i
        w.part = "neck"
        w.ring(UP * h, UP, 285 - 120 * math.sin(min(1, i / 5) * 1.57), 38, 13, 30 - 3 * i, WALL if i % 3 else W.BLUE, face="out")


def ropes(w):
    """Down the middle of the wire, the rails the bags came in on, spreading into the swelling."""
    w.part = "rail"
    for k in range(6):
        f = math.tau * k / 6
        P = [at(62, f, 1130), at(66, f, 860), at(230, f + 0.4, 680), at(600, f + 0.9, 330), at(630, f + 1.2, 60)]
        t = np.linspace(0, 1, 60)
        P = np.array(P)
        Q = np.array([sum(P[q] * math.comb(4, q) * u ** q * (1 - u) ** (4 - q) for q in range(5)) for u in t])
        w.rod(Q, 20, 16, 34, W.BLUE, normal=W.unit, fill=0.88)


def others(w):
    """Everybody else's wires, going by on business of their own, each with a swelling or two of its own."""
    e = setting.Empty(w, X, 380)
    way = lambda p: np.cross(UP, p) + 330 * UP * math.sin(p @ X / 230) + 60 * Y
    for k, L in enumerate(e.lines(10, way, 760, 105, 330)):
        n = len(L)
        for i in range(1, n - 1):
            g = W.unit(L[i + 1] - L[i - 1])
            x, y = W.tangent_pair(g)
            r = 21 + 40 * max(0.0, math.sin(math.tau * i / 26 + k)) ** 4
            m = 5 if r < 30 else 8
            w.part = "other wire"
            for j in range(m):
                f = math.tau * (j + 0.5 * (i % 2)) / m
                o = x * math.cos(f) + y * math.sin(f)
                w.plate(L[i] + o * r, o, g, (math.tau * r / m * 0.88, 8, 17.5), GATE if r < 34 else W.BLUE)
    e.see()
    w.part = "letter astray"
    for k, p in enumerate(e.places(40, 60, 170)):
        n = W.unit(np.array([math.sin(k), math.cos(2 * k), math.sin(5 * k)]))
        x = W.tangent_pair(n)[0]
        for d in (x, W.unit(-0.5 * x + 0.87 * np.cross(n, x)), W.unit(-0.5 * x - 0.87 * np.cross(n, x))):
            w.plate(p + d * 21, n, d, (24, 20, 32), LETTER)


def build(w):
    floor(w)
    crossing(w)
    shore(w)
    bags(w)
    ropes(w)
    skin(w)
    others(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "gate", "letter", "lip", "bag at the wall", "bag", "news", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(1120, 0.95, 40), UP * -90, 108),
    "gap": eye(at(930, 1.25, -600), at(0, 0, -600), 92),
    "crowd": eye(at(560, 1.35, 250), at(330, 3.5, 60), 100),
    "gates": eye(at(640, 5.2, -585), at(60, 2.2, -640), 96),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Veins", "cytoplasm": ("Drop", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Tadpole", "Space"), ("Wisp", "Mass"), ("Firefly", "Charge"))]
HIVES = []
