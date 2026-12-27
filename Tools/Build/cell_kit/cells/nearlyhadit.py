"""Inside a claw machine at the end of a pier, with the claw on its way up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "nearlyhadit"
SEED = 467
NAME = "Nearly Had It"
DESCRIPTION = "Inside a claw machine at the end of a pier, with the claw on its way up. It has a bear by one ear. Everyone in here has seen this before. The claw lets go a hand's breadth from the chute, every time, and the bear has stopped minding. It is the only one of them who ever gets to see the view."
ORIGIN = {
    "maker": "filled on a Monday by someone who knows exactly how loose the claw is",
    "today": "a prize in the game is a crystal and it is yours once you touch it; here it can still be dropped",
    "needs": "something a cell can pick up, carry round and let go of",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.04, 1.0, 0.06]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)


def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None):
    """A ball in level courses, so that a toy looks sewn and not smashed."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            o = up * math.sin(la) + (u * math.cos(f) + v * math.sin(f)) * math.cos(la)
            if not (skip and skip(o)):
                w.plate(c + o * r, o, across, (math.pi * r / rows * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, a, b, r, colour, normal):
    """A stuffed arm or leg, with a flat end to it."""
    g = W.unit(b - a)
    L = np.linalg.norm(b - a)
    n = max(2, int(round(L / 34)))
    for k in range(n):
        w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.93, 11, max(6, int(r / 4.4)), colour, fill=0.93)
    w.ring(b - g * 2, g, r * 0.45, r * 0.7, 10, 6, colour, face="axis", fill=0.93)


def bear(w, c, d, f, S, tone, belly):
    """Sat down with its arms out, which is how they are sewn."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: c + (f * x + d * y + s * z) * S
    w.part = "plush"
    ball_of(w, p(0, 0), 62 * S, d, lambda o: belly if angle(o, f) < 0.62 else tone, 25 * S)
    ball_of(w, p(6, 108), 50 * S, d, tone, 23 * S, skip=lambda o: angle(o, -d) < 0.5)
    for e in (-1, 1):
        w.ring(p(0, 152, 42 * e), f, 19 * S, 24 * S, 14, 7, tone, fill=0.95)
        limb(w, p(26, 26, 52 * e), p(76, 40, 92 * e), 19 * S, tone, d)
        limb(w, p(36, -42, 34 * e), p(108, -46, 54 * e), 22 * S, tone, d)
        w.ring(p(116, -46, 56 * e), f, 15 * S, 14, 11, 7, belly, fill=0.94)
    w.part = "bead"
    for e in (-1, 1):
        w.ring(p(54, 120, 20 * e), f, 9 * S, 12, 9, 6, GOLD if tone != GOLD else RUBY, fill=0.94)
    w.ring(p(62, 96), f, 16 * S, 18, 12, 7, belly, fill=0.94)


def bunny(w, c, d, f, S, tone, belly):
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: c + (f * x + d * y + s * z) * S
    w.part = "plush"
    ball_of(w, p(0, 0), 54 * S, d, lambda o: belly if angle(o, f) < 0.6 else tone, 24 * S)
    ball_of(w, p(6, 92), 42 * S, d, tone, 21 * S, skip=lambda o: angle(o, -d) < 0.5)
    for e in (-1, 1):
        w.rod([p(0, 132, 18 * e), p(-6, 190, 24 * e), p(20 * (e > 0), 250 - 34 * (e > 0), 40 * e)], 30 * S, 14, 30, tone, normal=f, fill=0.94)
        limb(w, p(30, -36, 28 * e), p(98, -40, 40 * e), 18 * S, tone, d)
        limb(w, p(22, 22, 44 * e), p(52, -6, 66 * e), 14 * S, tone, d)
    w.part = "bead"
    for e in (-1, 1):
        w.ring(p(44, 102, 17 * e), f, 8 * S, 11, 9, 6, GOLD if tone != GOLD else RUBY, fill=0.94)


def squid(w, c, d, f, S, tone, belly):
    """An octopus, but the label says squid."""
    s = np.cross(d, f)
    w.part = "plush"
    ball_of(w, c + d * 44 * S, 66 * S, d, tone, 25 * S, skip=lambda o: angle(o, -d) < 0.7)
    for k in range(8):
        o = f * math.cos(math.tau * (k + 0.5) / 8) + s * math.sin(math.tau * (k + 0.5) / 8)
        w.rod([c + d * (-8 - 34 * t + 60 * max(0, t - 0.6)) * S + o * (46 + 88 * t) * S for t in np.linspace(0, 1, 6)], 28 * S, 24 * S, 30, tone if k % 2 else belly, normal=d, fill=0.94)
    w.part = "bead"
    for e in (-1, 1):
        w.ring(c + (d * 60 + f * 66 + s * 24 * e) * S, f, 14 * S, 13, 10, 8, GOLD if tone != GOLD else RUBY, fill=0.94)


def jumbo(w, c, d, f, S, tone, belly):
    """An elephant, sat down."""
    s = np.cross(d, f)
    p = lambda x, y, z=0.0: c + (f * x + d * y + s * z) * S
    w.part = "plush"
    ball_of(w, p(0, 0), 62 * S, d, tone, 25 * S)
    ball_of(w, p(20, 104), 48 * S, d, tone, 23 * S, skip=lambda o: angle(o, -d) < 0.5)
    w.rod([p(70, 100), p(104, 72), p(116, 30), p(136, 6), p(160, 16)], 30 * S, 26 * S, 27, tone, normal=s, fill=0.94)
    for e in (-1, 1):
        for r in (46, 22):
            w.ring(p(8, 112, 84 * e), W.unit(f + s * e * 0.35), r * S, 27 * S, 11, max(6, int(r / 4)), belly if r < 30 else tone, face="axis", fill=0.94)
        limb(w, p(36, -42, 34 * e), p(104, -46, 48 * e), 24 * S, tone, d)
    w.part = "bead"
    for e in (-1, 1):
        w.ring(p(64, 124, 22 * e), f, 8 * S, 11, 9, 6, GOLD if tone != GOLD else RUBY, fill=0.94)


def capsule(w, c, d, i):
    """One of the round ones, with something disappointing in it. It is not quite closed."""
    a = W.unit(d + line(d, i * 1.9) * 0.8)
    w.part = "capsule"
    tone = (JADE, RUBY, GOLD)[i % 3]
    ball_of(w, c, 62, a, lambda o: tone if o @ a > 0 else W.BLUE, 31, skip=lambda o: -0.12 < float(o @ a) < 0.20 or angle(o, W.unit(a + line(a, 0.4))) < 0.5)
    w.ring(c, a, 18, 14, 11, 8, (RUBY, GOLD, JADE)[i % 3], fill=0.93)


def claw(w, m, reach):
    """Three fingers that do not close as far as you would think."""
    c = m * reach
    w.part = "claw"
    for k, (y, r) in enumerate(((150, 40), (118, 64), (84, 78), (50, 70))):
        w.ring(c + m * y, m, r, 31, 18, max(9, int(r / 5)), GOLD if k % 2 else RUBY, fill=0.95)
    for k in range(3):
        o = line(m, math.tau * k / 3 + 0.5)
        n = np.cross(m, o)
        w.rod([c + m * 62 + o * 88, c + m * 40 + o * 190, c - m * 70 + o * 224, c - m * 170 + o * 168], 44, 24, 42, GOLD, normal=n, fill=0.95, taper=lambda t: 1 - 0.35 * t)
        w.rod([c - m * 180 + o * 158, c - m * 214 + o * 112], 40, 20, 30, RUBY, normal=n, fill=0.95)
    w.part = "cable"
    w.rod([m * y for y in np.linspace(reach + 170, 1086, 10)], 20, 20, 30, JADE, normal=line(m, 0), fill=0.90)


CLAW = at(0.98, 1.0)
CHUTE = at(0.30, 4.1)
STICK = at(-0.10, 1.0)
TOYS = choose(8, 0.88, lambda d: angle(d, CHUTE) > 0.78 and angle(d, CLAW) > 0.66, 1300)
EGGS = choose(9, 0.30, lambda d: rest(d, 0.50, TOYS) and angle(d, CHUTE) > 0.55, 1900)
GLASSES = [1.0, 1.0 + math.pi / 2, 1.0 + math.pi, 1.0 + 3 * math.pi / 2]


def cut(d, more=0.0):
    """Four sheets of glass, which from in here are mostly sky."""
    la = math.asin(float(np.clip(d @ AXIS, -1, 1)))
    lo = math.atan2(float(d @ _y), float(d @ _x))
    return -0.32 - more < la < 0.50 + more and any(abs((lo - g + math.pi) % math.tau - math.pi) * math.cos(la) < 0.50 + more for g in GLASSES)


def build(w):
    claw(w, CLAW, 790)
    f = line(CLAW, 2.2)                                        # by one ear
    lean = W.unit(CLAW + f * 0.42)
    f = W.unit(f - lean * float(f @ lean))
    bear(w, CLAW * 575 + f * 10, lean, f, 1.0, JADE, RUBY)
    kinds = (bear, squid, bunny, jumbo)
    tones = ((JADE, GOLD), (RUBY, GOLD), (GOLD, JADE), (JADE, RUBY), (RUBY, JADE))
    for i, d in enumerate(TOYS):
        tip = W.unit(d + line(d, 1.3 * i) * 0.10)
        g = line(tip, 2.6 * i)
        kinds[i % 4](w, d * (FLOOR + 84 * 1.62), tip, g, 1.62 + 0.10 * (i % 3), *tones[i % 5])
    for i, d in enumerate(EGGS):
        capsule(w, d * (FLOOR + 66), d, i)
    w.part = "rail"                                            # the track the claw runs on, right across the roof
    n = W.unit(np.cross(CLAW, line(CLAW, 0.5)))
    go = np.cross(n, CLAW)
    for e in (-1, 1):
        w.rod([W.unit(CLAW * math.cos(x) + go * math.sin(x) + n * e * 0.10) * 1070 for x in np.linspace(-0.85, 0.85, 30)], 30, 22, 58, JADE, normal=lambda q: q, fill=0.95)
    for x in np.linspace(-0.8, 0.8, 15):
        q = W.unit(CLAW * math.cos(x) + go * math.sin(x))
        w.rod([q * 1092 - n * 82, q * 1092 + n * 82], 16, 14, 52, RUBY, normal=q, fill=0.93)
    w.part = "chute"                                           # a wide pipe that nothing has ever gone down
    for k in range(9):
        w.ring(CHUTE * (FLOOR + 40 + 58 * k), CHUTE, 118 + 26 * max(0, k - 5) ** 1.3, 53, 14, 20, RUBY if k % 3 else GOLD, fill=0.94)
    w.part = "arrow"
    for k in range(4):
        q = W.unit(CHUTE + line(CHUTE, math.tau * k / 4 + 0.4) * 0.42)
        g = W.unit(CHUTE - q * float(CHUTE @ q))
        s = np.cross(q, g)
        b = q * (FLOOR + 14)
        w.rod([b - g * 74, b + g * 24], 32, 11, 44, GOLD, normal=q, fill=0.94)
        for e in (-1, 1):
            w.rod([b + g * 70 + s * e * 6, b + g * 18 + s * e * 60], 26, 11, 34, GOLD, normal=q, fill=0.94)
    w.part = "light"                                           # bulbs round every window, on and off
    for g in GLASSES:
        ed = [(-0.55, -0.36), (0.55, -0.36), (0.55, 0.54), (-0.55, 0.54), (-0.55, -0.36)]
        k = 0
        for (x0, y0), (x1, y1) in zip(ed, ed[1:]):
            many = 9 if y0 == y1 else 8
            for j in range(many):
                t = (j + 0.5) / many
                la = y0 + (y1 - y0) * t
                d = at(la, g + (x0 + (x1 - x0) * t) / math.cos(la))
                k += 1
                w.ring(d * (WALL - 26), d, 28, 30, 21, 9, GOLD if k % 2 else RUBY, fill=0.95)
    w.part = "wall"
    rows = 25
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 140)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.05):
                w.plate(d * (WALL + 6), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.94, 14, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.42, TOYS) and rest(d, 0.19, EGGS) and rest(d, 0.52, [CHUTE])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.14) and rest(x, 0.40, [CLAW])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "bead", "claw", "arrow")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(CLAW * 560 + line(CLAW, 2.2) * 760, CLAW * 640, CLAW, 96),
    "claw": eye(CLAW * 720 + line(CLAW, 2.2) * 480 + line(CLAW, 3.8) * 60, CLAW * 690, CLAW, 86),
    "toys": front(TOYS[0], 0.0, 700, 420, 640, 0),
    "more": front(TOYS[3], 2.6 * 3, 700, 420, 640, 0),
    "chute": front(CHUTE, 0.8, 660, 420, 660, 0),
    "roof": eye(-CLAW * 620 + line(CLAW, 0.6) * 640, CLAW * 700, line(CLAW, 2.0), 92),
}
PARTS = {"nucleus": "Bakes", "cytoplasm": ("Seabreeze", "clumps"), "sky": "Switchback"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Porcupine", "element": "Time", "count": 2},
    {"species": "Bear", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
