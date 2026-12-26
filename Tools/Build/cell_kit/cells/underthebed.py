"""Under a bed, after the light has gone out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, line

KEY = "underthebed"
SEED = 383
NAME = "Under the Bed"
DESCRIPTION = "Under a bed, after the light has gone out. The springs of the mattress come down all round, there is one slipper from each of several pairs, and there are things here with more eyes than they need. They are not looking for anybody. They came in to get away from the noise."
ORIGIN = {
    "maker": "let go of over years by somebody who would not reach under for any of it",
    "today": "a creature here is hungry or it is not; these are only shy",
    "needs": "a creature that hides from pilots, and comes out when the cell is quiet",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.19, 0.96, -0.21]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def spring(w, d, i):
    """A mattress spring, wide at the ends and narrow at the waist."""
    u, v = W.tangent_pair(d)
    H = 200 + 46 * (i % 3)
    w.part = "spring"
    n = 4.5
    pts = [d * (WALL - 40 - H * t) + (u * math.cos(math.tau * n * t) + v * math.sin(math.tau * n * t)) * (52 + 40 * abs(2 * t - 1) ** 1.5) for t in np.linspace(0, 1, 130)]
    w.rod(pts, 17, 17, 34, GOLD, normal=lambda p: d, fill=0.95)


def monster(w, d, face, i):
    """Something round and shaggy that would rather not be looked at."""
    side = np.cross(d, face)
    team = (RUBY, JADE, RUBY)[i % 3]
    R = 104 + 18 * (i % 2)
    c = d * (FLOOR + 34 + R)
    w.part = "monster"
    n = int(150 * (R / 104) ** 2)
    eyes = [(0.0, 0.42, 34)] if i % 4 == 0 else [(-0.34, 0.40, 25), (0.34, 0.40, 25)] if i % 4 == 1 else [(-0.46, 0.30, 20), (0.0, 0.58, 24), (0.46, 0.30, 20)] if i % 4 == 2 else [(-0.52, 0.46, 17), (-0.18, 0.24, 17), (0.18, 0.52, 17), (0.52, 0.22, 17)]
    look = [W.unit(face + side * x + d * y) for x, y, _ in eyes]
    grin = [W.unit(face + side * x - d * (0.34 - 0.30 * x * x)) for x in np.linspace(-0.62, 0.62, 12)]
    for o in W.fibonacci(n):                                   # the shag hangs down and lifts a little at the tips
        if any(angle(o, e) < (r + 20) / R for e, (_, _, r) in zip(look, eyes)) or min(angle(o, g) for g in grin) < 0.17:
            continue
        hang = W.unit(-d - o * float(-d @ o) + 1e-6 * side) if abs(o @ d) < 0.98 else side
        w.plate(c + o * (R + 5), W.unit(o + hang * 0.30), hang, (24, 10, 34), team)
    for e, (_, _, r) in zip(look, eyes):
        w.part = "eye"
        w.ring(c + e * (R + 6), e, r, 18, 11, 9, GOLD, fill=0.95)
        w.add(c + e * (R + 6), W.frame(e, d), (r * 0.8, r * 0.8, 14), W.BLUE)
    w.part = "grin"
    w.rod([c + g * (R + 2) for g in grin], 15, 14, 26, GOLD, normal=lambda p: W.unit(p - c), fill=0.94)
    w.part = "horn"
    for e in (-1, 1):
        q = c + W.unit(d + side * e * 0.72) * (R + 10)
        if i % 2:
            w.rod([q, q + d * 34 + side * e * 30, q + d * 84 + side * e * 26], 26, 24, 28, GOLD, normal=face, taper=lambda t: 1 - 0.65 * t)
        else:
            w.rod([q, q + d * 74 + side * e * 12], 11, 11, 34, JADE if team == RUBY else RUBY, normal=face)
            w.add(q + d * 92 + side * e * 14, W.frame(d), (26, 26, 26), GOLD)
        f = c - d * (R + 12) + side * e * 48 + face * 26
        w.add(f, W.frame(face, d), (46, 22, 74), GOLD)


def slipper(w, d, face, team):
    """One slipper. The other is somewhere else."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + face * x + side * z
    wide = lambda x: 56 + 14 * math.sin((x + 150) / 95)
    w.part = "slipper"
    for x in range(-3, 5):
        for z in (-1, 0, 1):
            w.plate(p(x * 40, 12, z * wide(x * 40) * 0.66), d, face, (wide(x * 40) * 0.62, 14, 37), W.BLUE)
    for x in range(0, 5):                                      # the toe, which is a tunnel with one end
        X = x * 38 + 10
        h = 88 - 12 * x
        for a in np.linspace(0.12, math.pi - 0.12, 7):
            n = W.unit(side * math.cos(a) / wide(X) + d * math.sin(a) / h)
            w.plate(p(X, 26 + h * math.sin(a), wide(X) * math.cos(a)), n, face, (32, 11, 35), team)
    w.part = "pompom"
    c = p(26, 142)
    for o in W.fibonacci(16):
        w.add(c + o * 26, W.frame(o), (13, 13, 26), GOLD)


def marble(w, c, i):
    """A marble with a twist of colour in it."""
    a = line(W.unit(c), i * 1.1)
    u, v = W.tangent_pair(a)
    w.part = "marble"
    for k in range(3):
        n = u * math.cos(math.pi * k / 3) + v * math.sin(math.pi * k / 3)
        w.ring(c, n, 56 - 0.5 * k, 10, 9, 13, W.BLUE, fill=0.94)
    for e in (0, math.pi):
        w.rod([c + a * s + (u * math.cos(s / 20 + e) + v * math.sin(s / 20 + e)) * 21 for s in np.linspace(-38, 38, 16)], 17, 12, 24, (JADE, GOLD, RUBY)[i % 3], normal=lambda p: a, fill=0.95)


def dust(w, c, up, i):
    """A dust bunny. That is what they are called."""
    f = line(W.unit(up), i * 2.1)
    s = np.cross(up, f)
    w.part = "bunny"
    for o in W.fibonacci(38):
        w.plate(c + o * 46, o, W.unit(np.cross(o, up) + 0.4 * o), (17, 9, 27), JADE)
    for o in W.fibonacci(20):
        w.plate(c + f * 54 + up * 34 + o * 28, o, W.unit(np.cross(o, up) + 0.3 * o), (15, 9, 21), JADE)
    for e in (-1, 1):
        q = c + f * 50 + up * 66 + s * e * 13
        w.rod([q, q + up * 40 + s * e * 10, q + up * 78 + s * e * 6 - f * 12], 19, 11, 26, JADE, normal=f, fill=0.94)
        w.add(c + f * 80 + up * 42 + s * e * 14, W.frame(f, up), (8, 8, 10), GOLD)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
GAP = 0.36                                                     # the light comes in under the edge of the cover, right round


def valance(d):
    """How far below the cover's edge a direction lies: between nothing and GAP is open."""
    la, lo = math.asin(float(np.clip(d @ AXIS, -1, 1))), math.atan2(float(d @ _y), float(d @ _x))
    return -0.20 + 0.045 * math.sin(9 * lo) - la


def cut(d, more=0.0):
    return -more < valance(d) < GAP + more and abs(math.sin(2.5 * math.atan2(float(d @ _y), float(d @ _x)))) > 0.30 - more


MONSTERS = choose(7, 0.86, lambda d: True, 300)
SLIPPERS = choose(6, 0.75, lambda d: rest(d, 0.60, MONSTERS), 900)
SPRINGS = choose(26, 0.30, lambda d: valance(d) < -0.12, 1500)
MARBLES = choose(8, 0.55, lambda d: rest(d, 0.36, SPRINGS), 2100)
BUNNIES = choose(6, 0.60, lambda d: rest(d, 0.44, MONSTERS, SLIPPERS), 2700)


def build(w):
    for i, d in enumerate(MONSTERS):
        monster(w, d, line(d, (0.0, 3.93, 5.24, 4.6, 2.75, 4.3, 3.3)[i]), i)
    for i, d in enumerate(SLIPPERS):
        slipper(w, d, line(d, i * 1.1), (JADE, RUBY)[i % 2])
    for i, d in enumerate(SPRINGS):
        spring(w, d, i)
    for i, d in enumerate(MARBLES):
        marble(w, d * (760 + 60 * (i % 3)), i)
    for i, d in enumerate(BUNNIES):
        dust(w, d * (FLOOR + 62), d, i)
    w.part = "hem"                                             # the scalloped edge of the cover
    for lo0 in np.arange(5) * math.tau / 5 + math.pi / 5:
        for e in (0.0, GAP):
            w.rod([at(-0.20 + 0.045 * math.sin(9 * lo) - e, lo) * (WALL - 26) for lo in np.linspace(lo0 - 0.52, lo0 + 0.52, 34)], 30, 32, 46, RUBY if e == 0 else GOLD, normal=lambda p: p, fill=0.95)
    w.part = "cloth"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 124)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.045):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.34, MONSTERS, SLIPPERS) and rest(d, 0.24, BUNNIES)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.14, SPRINGS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(MONSTERS[3], 4.6, 740, 520, 680, 0),
    "monster": front(MONSTERS[4], 2.75, 700, 420, 640, 0),
    "three": front(MONSTERS[2], 5.24, 700, 420, 640, 0),
    "slipper": front(SLIPPERS[0], 0.8, 690, 400, 560, 0),
    "springs": front(SPRINGS[0], 0.4, 700, 420, 930, 0),
    "bunny": front(BUNNIES[3], 5.24, 640, 320, 540, 0),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Mouse", "clumps"), "sky": "Overhang"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "WeaverBird", "element": "Mass", "count": 4},
    {"species": "Waxwing", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Weaver", "element": "Mass", "count": 3},
]
HIVES = []
