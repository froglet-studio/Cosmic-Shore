"""The bottom drawer of a desk, pushed not quite shut, and everything that ends up there."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "bottomdrawer"
SEED = 307
NAME = "The Bottom Drawer"
DESCRIPTION = "Everything that had nowhere else to go. Fly along the inside of a pencil, through the glass of a magnifier, and in at one ocean of a globe and out at another. Swing round the paperclips, and do not land on the drawing pins, because they are all the right way up."
ORIGIN = {
    "maker": "filled a pocketful at a time by somebody who meant to sort it out",
    "today": "what a pilot drops is gone; here it all rolls to the back and stays",
    "needs": "a corner of a cell where lost things gather, so that a pilot learns to look there first",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.12, 0.90, -0.42]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def globe(w, d, face):
    """A globe on its stand: hoops for the map's lines, and the land laid over them. The seas are open."""
    side = np.cross(d, face)
    R = 148
    c = d * (FLOOR + 214)
    a = W.unit(d * math.cos(0.41) + side * math.sin(0.41))
    u, v = W.tangent_pair(a)
    w.part = "globe"
    for o in W.fibonacci(190):
        s = math.sin(3.1 * (o @ u) + 1.3 + d[0] * 9) + math.sin(3.7 * (o @ v) + 2.2 * (o @ a)) + math.sin(4.3 * (o @ a) - 1.7 * (o @ u) + d[1] * 7)
        if s > 0.35:
            w.plate(c + o * (R + 9), o, W.tangent_pair(o)[0], (36, 10, 36), JADE)
    for k in range(4):
        n = u * math.cos(math.pi * k / 4) + v * math.sin(math.pi * k / 4)
        w.ring(c, n, R - 10 - 0.5 * k, 9, 8, 22, W.BLUE, fill=0.94)
    for h in (-0.5, 0.0, 0.5):
        w.ring(c + a * R * h, a, (R - 22) * math.sqrt(1 - h * h), 9, 8, 20, W.BLUE, fill=0.94)
    w.part = "stand"                                           # an arm from pole to pole, a stem and a foot
    arm = [c + (a * math.cos(t) - W.unit(np.cross(face, a)) * math.sin(t)) * (R + 40) for t in np.linspace(0, math.pi, 22)]
    w.rod(arm, 24, 17, 36, RUBY, normal=face, fill=0.95)
    for e in (-1, 1):
        w.rod([c + a * e * (R + 6), c + a * e * (R + 36)], 15, 15, 28, RUBY, normal=face)
    turned(w, d * (FLOOR + 4), d, [(0, 94), (14, 90), (22, 24)], lambda t, f: RUBY, course=30, pane=38)


def magnifier(w, d, face, team):
    """A magnifying glass standing on its handle, with no glass in it."""
    side = np.cross(d, face)
    c = d * (FLOOR + 372)
    w.part = "magnifier"
    w.ring(c, face, 128, 40, 23, 24, team, fill=0.95)
    w.ring(c, face, 110, 15, 9, 24, W.BLUE, fill=0.94)
    turned(w, c - d * 148, -d, [(0, 17), (34, 17), (44, 30), (130, 36), (206, 27), (214, 10)], lambda t, f: W.BLUE if t < 0.17 else RUBY, course=41, pane=36)


def pencil(w, c, go, team):
    """A pencil, six-sided and hollow, sharpened at one end and open at the other, where the rubber has come off."""
    go = W.unit(go)
    u, v = W.tangent_pair(go)
    L, R, n = 440, 48, 9
    w.part = "pencil"
    for k in range(6):
        o = u * math.cos(math.tau * k / 6) + v * math.sin(math.tau * k / 6)
        for j in range(n):
            w.plate(c + go * (L * ((j + 0.5) / n - 0.5)) + o * R, o, go, (50, 12, L / n * 0.94), team)
        for j, (h, r, wide) in enumerate(((26, 38, 40), (72, 22, 23))):
            w.plate(c + go * (L / 2 + h) + o * r, W.unit(o + go * 0.36), W.unit(go - o * 0.36), (wide, 10, 46), W.BLUE)
    w.rod([c + go * (L / 2 + 98), c + go * (L / 2 + 134)], 21, 21, 36, team, normal=u, taper=lambda t: 1 - 0.6 * t)
    w.ring(c - go * (L / 2 + 18), go, 50, 25, 12, 12, W.BLUE, fill=0.95)


def clip(w, c, up, face, team, S=1.0):
    """A paperclip: one wire, bent round three times."""
    side = np.cross(up, face)
    pts = []

    def bend(y, r, a0, a1, x):
        for t in np.linspace(a0, a1, 14):
            pts.append((x + r * math.cos(t), y + r * math.sin(t)))
    pts.append((-34, -46))
    bend(92, 34, math.pi, 0, 0)
    bend(-100, 44, 0, -math.pi, -10)
    bend(112, 54, math.pi, 0, 0)
    pts.append((54, -66))
    q = [c + side * x * S + up * y * S + face * 5 * math.sin(i / 9) for i, (x, y) in enumerate(pts)]
    w.part = "paperclip"
    w.rod(np.array(q), 14 * S, 14 * S, 34, team, normal=face, fill=0.95)


def tack(w, d, team):
    """A drawing pin, point up. The point is a danger prism."""
    w.part = "drawing pin"
    turned(w, d * (FLOOR + 6), d, [(0, 20), (2, 92), (20, 84), (34, 30)], lambda t, f: team, course=34, pane=40)
    w.rod([d * (FLOOR + 40), d * (FLOOR + 118)], 24, 24, 38, W.BLUE, normal=W.tangent_pair(d)[0])
    w.part = "point"
    w.rod([d * (FLOOR + 120), d * (FLOOR + 196)], 18, 18, 38, team, W.DANGER, normal=W.tangent_pair(d)[0], taper=lambda t: 1 - 0.7 * t)


def band(w, c, up, f, team, R=128):
    """A rubber band, which never lies flat."""
    u, v = W.tangent_pair(up)
    pts = [c + (u * math.cos(t) * 1.25 + v * math.sin(t) * 0.86) * R + up * 40 * math.sin(2 * t + f) for t in np.linspace(0, math.tau, 81)[:-1]]
    w.part = "rubber band"
    w.rod(np.array(pts), 23, 13, 36, team, normal=lambda p: W.unit(p - c), closed=True, fill=0.95)


def ink(w, d, face, team):
    """A bottle of ink with the pen left standing in it."""
    side = np.cross(d, face)
    w.part = "ink"
    turned(w, d * (FLOOR + 6), d, [(0, 60), (4, 124), (104, 124), (134, 62), (164, 58), (176, 72)], lambda t, f: W.BLUE if t > 0.84 else team, course=43, pane=46)
    a = W.unit(d + side * 0.30)
    w.part = "pen"
    foot = d * (FLOOR + 60) - side * 34
    hull(w, foot, a, face, [(120, 15, 15, 0), (170, 24, 24, 0), (330, 27, 27, 0), (440, 22, 22, 0), (470, 8, 8, 0)], GOLD, 38, 10)
    w.rod([foot + a * 296 + face * 38, foot + a * 440 + face * 34], 15, 9, 48, W.BLUE, normal=face, fill=0.95)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
GLOBES = choose(4, 1.2, lambda d: True, 300)
LENSES = choose(4, 0.95, lambda d: rest(d, 0.66, GLOBES), 1400)
INKS = choose(5, 0.80, lambda d: rest(d, 0.62, GLOBES) and rest(d, 0.52, LENSES), 2100)
TACKS = choose(11, 0.34, lambda d: rest(d, 0.52, GLOBES) and rest(d, 0.36, LENSES) and rest(d, 0.44, INKS), 2700)
PENCILS = choose(8, 0.72, lambda d: rest(d, 0.38, GLOBES, LENSES, INKS), 1500)
CLIPS = choose(12, 0.40, lambda d: rest(d, 0.46, PENCILS) and rest(d, 0.25, LENSES), 1900)
BANDS = choose(6, 0.42, lambda d: rest(d, 0.50, PENCILS) and rest(d, 0.38, CLIPS, LENSES), 2500)


def ajar(d, more=0.0):
    """Is this in the long gap over the front of the drawer?"""
    la, lo = math.asin(float(np.clip(d @ AXIS, -1, 1))), math.atan2(float(d @ _y), float(d @ _x))
    return abs(lo) < 1.55 + more and abs(la - 0.55) < 0.17 * math.sqrt(max(0.0, 1 - (lo / 1.6) ** 2)) + more


def build(w):
    for i, d in enumerate(GLOBES):
        globe(w, d, line(d, i * 1.8))
    for i, d in enumerate(LENSES):
        magnifier(w, d, line(d, (0.0, 1.4, 2.8, 5.1)[i]), GOLD)
    for i, d in enumerate(INKS):
        ink(w, d, line(d, i * 2.1), (JADE, RUBY)[i % 2])
    for i, d in enumerate(TACKS):
        tack(w, d, (RUBY, GOLD, JADE)[i % 3])
    for i, d in enumerate(PENCILS):
        pencil(w, d * (800 + 70 * (i % 3)), line(d, i * 1.9) + d * 0.25 * (i % 3 - 1), (GOLD, GOLD, RUBY)[i % 3])
    for i, d in enumerate(CLIPS):
        clip(w, d * (890 - 60 * (i % 2)), line(d, i * 1.3), W.unit(d + 0.5 * line(d, i * 1.3 + 1.57)), JADE, 1.15)
    for i, d in enumerate(BANDS):
        band(w, d * 900, d, i * 1.0, (RUBY, GOLD)[i % 2])
    w.part = "lip"
    for e in (-1, 1):
        w.rod([at(0.55 + e * 0.17 * math.sqrt(max(0.0, 1 - (lo / 1.6) ** 2)), lo) * (WALL - 14) for lo in np.linspace(-1.55, 1.55, 90)], 30, 44, 58, GOLD, normal=lambda p: p, fill=0.95)
    w.part = "board"                                           # planed boards, and the dovetails where two of them meet
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not ajar(d, 0.045):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.36, GLOBES, INKS) and rest(d, 0.26, LENSES, TACKS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not ajar(x, 0.12)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(GLOBES[0], 0.79, 740, 520, 660, 0),
    "globe": front(GLOBES[3], 5.24, 700, 400, 660, 0),
    "magnifier": front(LENSES[3], 5.24, 790, 420, 760, 0),
    "ink": front(INKS[4], 5.76, 720, 430, 680, 0),
    "clip": eye(CLIPS[0] * 560, CLIPS[0] * 890, line(CLIPS[0], 0.0), 84),
    "pencil": eye(PENCILS[0] * 520, PENCILS[0] * 800, line(PENCILS[0], 1.0), 94),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Pockets", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "GhostBells", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "StarMoss", "element": "Space", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "LanternCap", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Space"), ("Beetle", "Charge"), ("Firefly", "Mass"), ("WhipSpider", "Time"), ("Silkmoth", "Charge"))]
HIVES = []
