"""The armoury of a castle on its night off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, local, rim, tube, turned

KEY = "atease"
SEED = 349
NAME = "At Ease"
DESCRIPTION = "The armoury of a castle on its night off. The suits are standing where they were stood, and there is nobody in any of them. Go in at a neck and out at a sleeve, fly through the crosses the archers used, and try the swords, which are all quite firmly in their stones."
ORIGIN = {
    "maker": "beaten out by smiths who measured everybody twice",
    "today": "a shell in a cell always had an owner; these have had several",
    "needs": "empty shells that a creature without one can move into",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.60, 0.77, 0.21]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def suit(w, d, face, team, plume):
    """A suit of armour, empty, with its visor up and a spear in its hand."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z
    w.part = "suit"
    for e in (-1, 1):
        w.add(p(e * 50, 16, 26), W.frame(face, d), (52, 28, 104), team)
        tube(w, [p(e * 50, 36), p(e * 52, 110), p(e * 46, 196)], lambda t: 34 + 10 * t, lambda t: 34 + 12 * t, side, lambda t, f: GOLD if 0.42 < t < 0.56 else team)
    for h, r in ((206, 100), (228, 88)):                       # the skirt, in two hoops
        w.ring(p(0, h), d, r, 19, 14, 14, W.BLUE, fill=0.95)
    tube(w, [p(0, 242), p(0, 300), p(0, 366)], lambda t: 74 + 26 * t, lambda t: 56 + 16 * t, side, lambda t, f: GOLD if abs(f - 1.57) < 0.32 or abs(f + 4.71) < 0.32 else team, course=42)
    w.part = "arm"
    for e in (-1, 1):
        hull(w, p(e * 118, 350), side * e, d, [(-28, 46, 46, 0), (0, 56, 52, 0), (30, 34, 34, 0)], GOLD, 34, 9)
        elbow = p(e * 154, 262, 6)
        hand = p(e * 176, 216, 82) if e > 0 else p(e * 128, 188, 50)
        tube(w, [p(e * 142, 318), elbow], lambda t: 31, lambda t: 31, face, lambda t, f: team, course=34, pane=36)
        tube(w, [elbow, hand], lambda t: 30, lambda t: 30, side, lambda t, f: team, course=36, pane=36)
        w.add(hand + W.unit(hand - elbow) * 26, W.frame(d, face), (38, 40, 44), GOLD)
    w.part = "helm"
    c = p(0, 436)
    hull(w, c, d, -face, [(-58, 40, 42, 0), (-26, 52, 58, 0), (10, 54, 60, 0), (44, 40, 44, 0), (62, 14, 16, 0)], team, 34, 10,
         lambda q: float((q - c) @ face) > 24 and -18 < float((q - c) @ d) < 30)
    for j, (y, z) in enumerate(((38, 70), (58, 62))):          # the visor, pushed up
        w.plate(c + d * y + face * z, W.unit(face + d * (0.5 + j)), side, (22, 11, 84 - 24 * j), GOLD)
    w.rod([c + d * 70 - face * 6, c + d * 112 - face * 30, c + d * 118 - face * 80, c + d * 74 - face * 122, c + d * 16 - face * 134], 34, 24, 32, plume, normal=side, fill=0.95)
    w.part = "spear"
    q = p(176, 0, 118)
    w.rod([q + d * 8, q + d * 500], 18, 18, 50, RUBY, normal=face, fill=0.96)
    w.part = "point"
    w.rod([q + d * 504, q + d * 586], 34, 13, 40, GOLD, W.DANGER, normal=face, taper=lambda t: 1 - 0.75 * t)


CRESTS = (                                                     # C cyan, V violet, G orange
    ("VVVGVVV", "VVVGVVV", "GGGGGGG", "VVVGVVV", "VVVGVVV", ".VVGVV.", "..VGV..", "...G..."),
    ("CCCGGGG", "CCCGGGG", "CCCGGGG", "GGGGCCC", "GGGCCCC", ".GGCCC.", "..GCC..", "...C..."),
    ("GGGGGGG", "GVVGVVG", "GVVVVVG", "GVVVVVG", "GGVVVGG", ".GGVGG.", "..GGG..", "...G..."),
    ("CCCCCCC", "CGCCCGC", "CCCCCCC", "CCCGCCC", "CCGGGCC", ".CCGCC.", "..CCC..", "...C..."))
INK = {"C": JADE, "V": RUBY, "G": GOLD}


def shield(w, c, n, up, k):
    """A shield, painted, bent a little to turn a blow."""
    side = np.cross(up, n)
    w.part = "shield"
    for b, row in enumerate(CRESTS[k % len(CRESTS)]):
        for a, ink in enumerate(row):
            if ink != ".":
                x = a - 3
                w.plate(c + side * x * 41 + up * (3.4 - b) * 41 - n * 4.6 * x * x, W.unit(n + side * x * 0.22), up, (39, 13, 39), INK[ink])


def stone(w, d, i):
    """A sword in a stone."""
    a = W.unit(d + 0.16 * line(d, i * 1.9))
    f = W.tangent_pair(a)[0]
    s = np.cross(a, f)
    base = d * (FLOOR + 4)
    w.part = "stone"
    turned(w, base, d, [(0, 118), (34, 126), (84, 96), (112, 48), (118, 22)], lambda t, g: RUBY, course=36, pane=52, thick=16)
    w.part = "sword"
    w.rod([base + a * 124, base + a * 372], 46, 12, 48, JADE, normal=f, fill=0.96)
    w.rod([base + a * 386 - s * 92, base + a * 386 + s * 92], 26, 24, 44, GOLD, normal=a, fill=0.95)
    w.rod([base + a * 402, base + a * 470], 22, 22, 32, RUBY, normal=f, fill=0.95)
    w.ring(base + a * 494, f, 18, 24, 14, 7, GOLD, fill=0.95)


def candles(w, d, i):
    """An iron ring of candles on four chains."""
    u, v = W.tangent_pair(d)
    c = d * 880
    w.part = "candle"
    for r, n, drop in ((158, 24, 0), (92, 14, 52)):
        w.ring(c + d * drop, d, r, 20, 22, n, RUBY, fill=0.95)
        for k in range(n // 2):
            a = math.tau * k / (n // 2)
            o = (u * math.cos(a) + v * math.sin(a)) * r
            w.rod([c + d * (drop + 14) + o, c + d * (drop + 56) + o], 17, 17, 42, W.BLUE, normal=u)
            w.add(c + d * (drop + 76) + o, W.frame(d), (16, 16, 28), GOLD)
    for k in range(4):
        a = math.tau * k / 4 + 0.13
        o = u * math.cos(a) + v * math.sin(a)
        w.rod([c + o * 158 + d * 14, d * (WALL - 40) + o * 14], 10, 10, 48, W.BLUE, normal=o, fill=0.90)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
OPENINGS = [(d, line(d, 1.1 * i)) for i, d in enumerate(choose(6, 0.98, lambda d: True, 300))]


def hole(x, y, more=0.0):
    """The cross an archer shoots through, with a round end to each arm."""
    arm = 0.062 + more
    return (abs(x) < arm and abs(y) < 0.27) or (abs(y) < arm and abs(x) < 0.21) or min(math.hypot(x, abs(y) - 0.25), math.hypot(abs(x) - 0.19, y)) < 0.085 + more


def cut(d, more=0.0):
    """Is a direction in one of the openings, or within `more` of one?"""
    return any((q := local(d, m, go)) and hole(*q, more) for m, go in OPENINGS)


SUITS = choose(7, 0.86, lambda d: True, 700)
STONES = choose(6, 0.70, lambda d: rest(d, 0.62, SUITS), 1400)
LIGHTS = choose(5, 0.90, lambda d: rest(d, 0.44, SUITS) and rest(d, 0.30, STONES) and rest(d, 0.36, [m for m, _ in OPENINGS]), 2000)
SHIELDS = choose(13, 0.44, lambda d: rest(d, 0.48, [m for m, _ in OPENINGS]) and rest(d, 0.38, LIGHTS), 2700)


def build(w):
    for i, d in enumerate(SUITS):
        suit(w, d, line(d, i * 1.5), (JADE, JADE, RUBY)[i % 3], (RUBY, GOLD, JADE)[i % 3])
    for i, d in enumerate(STONES):
        stone(w, d, i)
    for i, d in enumerate(LIGHTS):
        candles(w, d, i)
    for i, d in enumerate(SHIELDS):
        shield(w, d * (WALL - 60), -d, line(d, i * 0.9), i)
    w.part = "slit"
    for m, go in OPENINGS:
        w.rod(np.array(rim(m, go, hole, count=240)) * (WALL - 26), 25, 32, 38, GOLD, normal=lambda p: p, closed=True, fill=0.94)
    w.part = "wall"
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
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, SUITS) and rest(d, 0.34, STONES)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.10) and rest(x, 0.24, SHIELDS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


O = max(OPENINGS, key=lambda o: min(angle(o[0], x) for x in SUITS + LIGHTS))
SHOTS = {
    "whole": front(SUITS[0], 6.02, 780, 580, 720, 0),
    "suit": front(SUITS[1], 1.05, 760, 460, 730, 0),
    "sword": front(STONES[0], 0.4, 760, 430, 700, 0),
    "shield": eye(SHIELDS[0] * 600, SHIELDS[0] * 1050, line(SHIELDS[0], 0.0), 84),
    "candles": front(LIGHTS[0], 0.4, 760, 440, 900, 0),
    "slit": eye(O[0] * 560, O[0] * 1100, O[1], 84),
}
PARTS = {"nucleus": "Shields", "cytoplasm": ("Laundry", "clumps"), "sky": "Nave"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "LanternCap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("WhipSpider", "Charge"), ("Firefly", "Time"), ("Silkmoth", "Space"), ("Beetle", "Space"))]
HIVES = []
