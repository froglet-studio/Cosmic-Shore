"""A castle dungeon whose prisoners stopped minding a long time ago."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, line, turned

KEY = "outofreach"
SEED = 431
NAME = "Out of Reach"
DESCRIPTION = "A castle dungeon whose prisoners stopped minding a long time ago. They have a barrel to sit round and a pack of cards, and somebody always deals. The keys are on a hook where everyone can see them. One of the windows has a rope of sheets out of it, and the others ask you not to mention that."
ORIGIN = {
    "maker": "dug under a castle by order of somebody nobody remembers, for reasons nobody kept",
    "today": "a creature here comes apart when its last prism goes; these kept the frame",
    "needs": "a creature that is only its spindles, and gets about perfectly well",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([-0.12, 0.96, -0.25]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def skeleton(w, d, face, i, S=1.0, sit=True):
    """One of the residents, sitting down, or on its feet with its arms up."""
    s = np.cross(d, face)
    hip = 78 if sit else 150
    p = lambda x, y, z=0.0: d * (FLOOR + 6 + S * y) + face * S * x + s * S * z
    bone = lambda pts, wide=15, n=None: w.rod(pts, wide * S, wide * S, 32 * S, JADE, normal=n if n is not None else face, fill=0.92)
    w.part = "skull"
    c, R = p(12, hip + 196), 44 * S
    look = [W.unit(face + s * e * 0.40 + d * 0.06) for e in (-1, 1)]
    for o in W.fibonacci(46):
        if float(o @ d) > -0.55 and all(angle(o, e) > 0.42 for e in look):
            w.plate(c + o * R, o, W.unit(np.cross(o, d) + 1e-6), (20 * S, 10, 20 * S), JADE)
    w.part = "socket"
    for e in look:
        w.ring(c + e * (R + 3), e, 13 * S, 11 * S, 9, 8, GOLD, fill=0.94)
    w.part = "bone"
    w.rod([c - d * 36 * S + face * 22 * S - s * 22 * S, c - d * (46 if i % 2 else 58) * S + face * 38 * S, c - d * 36 * S + face * 22 * S + s * 22 * S], 15 * S, 12, 19 * S, JADE, normal=face, fill=0.9)
    bone([p(-14, hip), p(-20, hip + 70), p(0, hip + 142)], 17)
    w.part = "rib"
    for k in range(4):
        y, r = hip + 58 + 22 * k, (34, 42, 44, 38)[k]
        w.rod([p(-12 + r * 0.72 * (1 - math.cos(a)), y - 7 * math.sin(a / 2), r * math.sin(a)) for a in np.linspace(0.35, math.tau - 0.35, 15)], 12 * S, 11, 17 * S, JADE, normal=d, fill=0.92)
    w.part = "bone"
    bone([p(-6, hip + 146, -52), p(-6, hip + 146, 52)], 16)
    bone([p(-10, hip, -34), p(-10, hip, 34)], 24)
    for e in (-1, 1):
        if sit:
            bone([p(-4, hip, 26 * e), p(76, hip + 6, 34 * e)], 16, d)
            bone([p(80, hip - 4, 34 * e), p(76, 12, 38 * e)], 15)
            bone([p(74, 8, 38 * e), p(114, 8, 42 * e)], 17, d)
            bone([p(-4, hip + 140, 58 * e), p(20, hip + 74, 68 * e)], 14)
            bone([p(24, hip + 72, 68 * e), p(88, hip + 86, 34 * e)], 14, d)
        else:
            bone([p(-8, hip - 6, 28 * e), p(14 * e + 8, hip - 74, 34 * e), p(-10 * e, 12, 36 * e)], 16)
            bone([p(-10 * e, 6, 36 * e), p(34 - 10 * e, 6, 42 * e)], 17, d)
            bone([p(-4, hip + 142, 58 * e), p(16, hip + 176, 96 * e), p(30, hip + 252, 82 * e)], 14)


def game(w, d, i):
    """Three of them round a barrel, with a hand of cards each."""
    w.part = "barrel"
    foot = d * (FLOOR + 6)
    turned(w, foot, d, [(0, 50), (48, 66), (98, 52)], lambda t, g: RUBY, course=34, pane=36)
    for y in (18, 80):
        w.ring(foot + d * y, d, 74, 14, 10, 15, GOLD, fill=0.95)
    for x in range(2):
        for z in range(2):
            w.plate(foot + d * 102 + line(d, i) * (x * 44 - 22) + line(d, i + math.pi / 2) * (z * 44 - 22), d, line(d, i), (40, 12, 40), RUBY)
    w.part = "card"
    for k in range(5):
        w.plate(foot + d * (113 + 2 * k) + line(d, k * 1.4) * 30, d, line(d, k * 2.0), (19, 5, 28), GOLD)
    for k in range(3):
        o = line(d, i + k * math.tau / 3)
        q = W.unit(d * FLOOR + o * 176)
        f = W.unit(-o + q * float(o @ q))
        skeleton(w, q, f, i + k)
        w.part = "card"
        s = np.cross(q, f)
        c = q * (FLOOR + 178) + f * 112
        for j in (-1, 0, 1):
            w.plate(c + s * j * 24 + q * (8 - 9 * abs(j)), f, W.unit(q + s * j * 0.3), (21, 7, 36), (GOLD, RUBY)[j == 0])
        w.part = "stool"
        w.ring(q * (FLOOR + 50) - f * 10, q, 34, 32, 14, 9, RUBY, face="axis", fill=0.94)
        for j in range(3):
            w.add(q * (FLOOR + 26) - f * 10 + line(q, j * 2.09) * 30, W.frame(q, f), (13, 13, 38), RUBY)


def shackle(w, d, i):
    """A chain from the wall with a cuff on the end, open."""
    L = 230 + 50 * (i % 3)
    w.part = "chain"
    s = line(d, i)
    w.ring(d * (WALL - 18), d, 34, 26, 16, 9, RUBY, fill=0.94)
    n = int(L / 34)
    for k in range(n):
        w.ring(d * (WALL - 46 - 34 * k), s if k % 2 else np.cross(d, s), 22, 12, 11, 8, RUBY, fill=0.94)
    c = d * (WALL - 60 - 34 * n - 26)
    w.rod([c + (s * math.cos(a) + d * math.sin(a)) * 42 for a in np.linspace(0.9, math.tau - 0.2, 12)], 34, 13, 24, RUBY, normal=lambda p: W.unit(p - c), fill=0.95)


def torch(w, d, i):
    """A torch in a bracket, leaning off the wall. The heart of the flame is a danger prism."""
    s = line(d, i * 1.7)
    b, go = d * (WALL - 34), W.unit(-d * 0.55 + s)
    w.part = "torch"
    w.rod([b, b + go * 120], 30, 30, 32, RUBY, normal=d, fill=0.94)
    w.ring(b + go * 118, go, 38, 24, 14, 10, GOLD, fill=0.94)
    f = b + go * 132
    up = W.unit(go - d * 0.5)
    w.part = "flame"
    turned(w, f, up, [(0, 26), (46, 54), (92, 44), (150, 18), (182, 5)], lambda t, g: GOLD, course=36, pane=34)
    w.part = "heart"
    w.rod([f + up * 26, f + up * 110], 16, 16, 38, GOLD, W.DANGER, normal=s, taper=lambda t: 1 - 0.5 * t)


def rat(w, d, face, i):
    side = np.cross(d, face)
    c = d * (FLOOR + 40)
    w.part = "rat"
    for x, r in ((-34, 27), (-10, 33), (16, 30), (40, 21)):
        w.ring(c + face * x, face, r, 21, 10, 8, RUBY, fill=0.94)
    w.add(c + face * 62, W.frame(face, d), (20, 20, 26), RUBY)
    w.rod([c - face * 46 - d * 12, c - face * 84 - d * 22 + side * 16, c - face * 126 - d * 18 - side * 12, c - face * 160 - d * 22], 10, 10, 26, RUBY, normal=d, fill=0.94)
    for e in (-1, 1):
        w.ring(c + face * 34 + d * 30 + side * e * 18, face, 11, 9, 8, 7, GOLD, fill=0.94)


def ball(w, d, i):
    """A ball and its chain. The other end of the chain is not fastened to anyone."""
    f = line(d, i * 2.2)
    c = d * (FLOOR + 62)
    w.part = "ball"
    for o in W.fibonacci(44):
        w.plate(c + o * 52, o, W.unit(np.cross(o, d) + 1e-6), (25, 11, 25), RUBY)
    for k in range(6):
        w.ring(d * (FLOOR + 24) + f * (76 + 32 * k) + np.cross(d, f) * 18 * math.sin(k * 1.3) - d * (0.0011 * (76 + 32 * k) ** 2), d if k % 2 else np.cross(d, f), 19, 11, 10, 8, GOLD, fill=0.93)


BARS = [at(0.05, 0.5), at(-0.42, 1.9), at(0.46, 3.1), at(-0.10, 4.3), at(-0.62, 5.5)]
ESCAPE = 3
rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def flat(d, m):
    up = W.unit(AXIS - m * float(AXIS @ m))
    z = float(d @ m)
    return (float(d @ np.cross(up, m)) / z, float(d @ up) / z) if z > 0.5 else (9.0, 9.0)


def cut(d, more=0.0):
    """Arched windows, wide and low."""
    for m in BARS:
        x, y = flat(d, m)
        if abs(x) < 0.26 + more and -0.20 - more < y < 0.02 + more + 0.24 * math.sqrt(max(0.0, 1 - (x / 0.26) ** 2)):
            return True
    return False


GAMES = choose(3, 1.7, lambda d: True, 300)
STANDING = choose(4, 1.0, lambda d: rest(d, 0.90, GAMES), 700) or choose(4, 0.8, lambda d: rest(d, 0.80, GAMES), 700)
BALLS = choose(5, 0.8, lambda d: rest(d, 0.75, GAMES) and rest(d, 0.52, STANDING), 1300)
RATS = choose(9, 0.45, lambda d: rest(d, 0.74, GAMES) and rest(d, 0.30, STANDING) and rest(d, 0.48, BALLS), 2100)
TORCHES = choose(8, 0.72, lambda d: rest(d, 0.48, BARS), 1700)
CHAINS = choose(8, 0.62, lambda d: rest(d, 0.40, BARS) and rest(d, 0.36, TORCHES), 2500)


def build(w):
    for i, d in enumerate(GAMES):
        game(w, d, i)
    for i, d in enumerate(STANDING):
        skeleton(w, d, line(d, (3.3, 4.8, 0.3, 2.0)[i % 4]), i, 1.25, sit=False)
    for i, d in enumerate(BALLS):
        ball(w, d, i)
    for i, d in enumerate(RATS):
        rat(w, d, line(d, i * 2.1), i)
    for i, d in enumerate(TORCHES):
        torch(w, d, i)
    for i, d in enumerate(CHAINS[1:]):
        shackle(w, d, i)
    k = CHAINS[0]                                              # the keys, where everybody can see them
    c = k * 850
    s, t = W.tangent_pair(k)
    w.part = "keys"
    w.rod([k * (WALL - 14), k * 930], 16, 16, 40, RUBY, normal=s)
    w.ring(c, s, 76, 17, 15, 20, GOLD, fill=0.95)
    for j in range(4):
        o = W.unit(-k * math.cos(0.5 * (j - 1.5)) + t * math.sin(0.5 * (j - 1.5)))
        q = c + o * 78
        w.ring(q + o * 26, s, 24, 14, 13, 9, GOLD, fill=0.94)
        w.rod([q + o * 54, q + o * 168], 17, 17, 36, GOLD, normal=s, fill=0.95)
        for y in (134, 160):
            w.add(q + o * y + np.cross(s, o) * 22, W.frame(np.cross(s, o), s), (15, 15, 28), GOLD)
    for i, m in enumerate(BARS):
        up = W.unit(AXIS - m * float(AXIS @ m))
        side = np.cross(up, m)
        p = lambda x, y, r=WALL - 18: W.unit(m + side * x + up * y) * r
        w.part = "arch"
        arch = [(-0.29, -0.23), (-0.29, 0.02)] + [(-0.29 * math.cos(a), 0.02 + 0.27 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 15)] + [(0.29, 0.02), (0.29, -0.23)]
        w.rod([p(x, y) for x, y in arch], 58, 46, 66, GOLD, normal=lambda q: q, closed=True, fill=0.95)
        w.part = "bar"
        for x in np.linspace(-0.2, 0.2, 5):
            top = 0.02 + 0.24 * math.sqrt(1 - (x / 0.26) ** 2)
            if i == ESCAPE and abs(x) < 0.12:                  # sawn through, and bent
                for y0, y1, e in ((-0.2, -0.13, 1), (top, top - 0.09, 1)):
                    w.rod([p(x, y0, WALL + 4), p(x, y1, WALL - 6)], 24, 24, 40, JADE, normal=m, fill=0.95)
                continue
            w.rod([p(x, y, WALL + 4) for y in np.linspace(-0.2, top, 7)], 24, 24, 48, JADE, normal=m, fill=0.95)
    m = BARS[ESCAPE]                                           # sheets, knotted
    s = np.cross(AXIS, m)
    w.part = "sheet"
    way = [m * r + W.unit(s) * (60 * math.sin((WALL - r) / 70)) - AXIS * 40 for r in np.linspace(WALL - 6, 520, 30)]
    w.rod(way, 40, 22, 44, lambda k, n: (JADE, GOLD)[(k // 3) % 2], normal=s, fill=0.95)
    for j in range(3, 29, 5):
        w.ring(way[j], W.unit(way[j] - way[j - 1]), 34, 22, 14, 8, JADE, fill=0.94)
    w.part = "stone"
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / (150 if a % 2 else 118))))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.92, 15, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.62, GAMES) and rest(d, 0.26, STANDING, RATS) and rest(d, 0.34, BALLS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.12) and rest(x, 0.2, TORCHES, CHAINS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "socket", "heart")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(STANDING[1], 5.2, 800, 520, 650, 0),
    "cards": front(GAMES[1], 2.05, 700, 330, 590, 0),
    "standing": front(STANDING[1], 4.8, 760, 420, 670, 0),
    "keys": front(CHAINS[0], 6.0, 760, 380, 840, 0),
    "escape": front(BARS[ESCAPE], 1.6, 700, 460, 930, 0),
    "torch": front(TORCHES[1], 4.8, 740, 420, 990, 0),
}
PARTS = {"nucleus": "Stairwell", "cytoplasm": ("Volley", "clumps"), "sky": "Wellshaft"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Ant", "element": "Charge", "count": 4},
    {"species": "Lemur", "element": "Space", "count": 3},
    {"species": "Harvestman", "element": "Mass", "count": 3},
]
HIVES = []
