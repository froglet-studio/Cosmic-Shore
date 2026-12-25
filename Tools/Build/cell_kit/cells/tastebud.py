"""One taste bud, the moment something sweet arrives. It stands in the wall of a groove in a tongue, shut like a bud, with one small door.

Eight tasters stand in a ring from the root to the door, hollow and bowed like the staves of a barrel, with a pale helper between every two.
Each taster puts three bristles out through the door and waits. Above them drift rings of sugar and crumbs of salt; under them the threads
that carry the news wind together into one rope, and the rope is hollow all the way round.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "tastebud"
SEED = 761
NAME = "Something Sweet"
DESCRIPTION = "One taste bud, with the core shut up inside it. Thread the rings of sugar, dive in at the door between the bristles, slip into one of the hollow tasters, and leave by the rope of nerve that carries the news away."
ORIGIN = {
    "maker": "an animal that learned to stop and ask what it was eating",
    "today": "grazers here eat whatever prism they can reach and never mind the kind",
    "needs": "a grazer with a favourite element, which it finds by taste and leaves other plants for",
}
TASTER, SKIN, SUGAR = W.TEAMS
F = W.frame([0.20, 0.32, 0.93], [0.93, -0.36, -0.08])
STAVE = [(96, -800), (190, -740), (360, -610), (500, -430), (580, -210), (600, 20), (570, 240), (490, 450), (370, 630), (240, 770), (150, 860), (112, 910)]
N = 8
WINDOWS = ((6, 11), (22, 29), (38, 45))                       # by course, counted up from the root


def go(p):
    return F @ np.asarray(p, float)


def stave(a, lean=0.30):
    """The middle line of a stave at angle a: it bows out, and winds a little round the bud as it climbs."""
    P = W.resample(np.array([(r, 0.0, z) for r, z in STAVE]), 34)
    out = []
    for r, _, z in P:
        b = a + lean * (z / 900)
        out.append(np.array([r * math.cos(b), r * math.sin(b), z]))
    return np.array(out)


def frame_at(P, i):
    t = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
    o = np.array([P[i][0], P[i][1], 0.0])
    o = W.unit(o - t * (o @ t))
    return t, o, np.cross(t, o)


def taster(w, k):
    """A hollow stave in eight strips, with long windows on its outer side, a pale nest at the widest place, and bristles at the tip."""
    P = stave(math.tau * k / N)
    n = len(P)
    fat = lambda i: 15 + 60 * math.sin(math.pi * np.clip((i / (n - 1) - 0.03) / 0.94, 0, 1)) ** 0.75
    for i in range(1, n - 1):
        t, o, s = frame_at(P, i)
        r = fat(i)
        m = 9 if r > 40 else 6
        step = np.linalg.norm(P[i + 1] - P[i - 1]) / 2
        w.part = "taster"
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            v = o * math.cos(a) + s * math.sin(a)
            if math.cos(a) > 0.42 and any(p < i < q for p, q in WINDOWS):
                continue                                         # the windows
            slope = (fat(i + 1) - fat(i - 1)) / (2 * step)
            w.plate(go(P[i] + v * r), go(v - t * slope), go(t + v * slope), (math.tau * r / m * 0.86, 5, step * 0.92), TASTER)
        if any(i in pq for pq in WINDOWS):                         # pale hoops frame every window
            w.part = "hoop"
            for j in range(11):
                a = math.tau * j / 11
                v = o * math.cos(a) + s * math.sin(a)
                w.plate(go(P[i] + v * (r + 11)), go(v), go(np.cross(t, v)), (15, 9, math.tau * (r + 6) / 11 * 0.93), W.BLUE)
        if i in (15, 34) and k % 2:
            w.sow(go(P[i] - s * (r + 9)), go(-s), W.CLIMB)
        if i == 33:
            w.sow(go(P[i] + o * (r + 9)), go(o), W.LEDGE)
    t, o, s = frame_at(P, n - 1)
    w.part = "bristle"
    for q in range(3):
        side = (q - 1) * 0.45
        tip = [P[-1] + np.array([0, 0, 16]) + (np.array([0, 0, 1.0]) * 172 * u + s * side * 46 + (o + s * side) * (10 * u + 120 * u ** 2.2)) for u in np.linspace(0.02, 1, 9)]
        w.rod([go(p) for p in tip], 13, 13, 30, TASTER if q == 1 else W.BLUE, taper=lambda u: 1.15 - 0.55 * u)


def helper(w, k):
    """What stands between two tasters: a leaf of two rows of tiles on a rib, pale at the rib and dark at the edge."""
    P = stave(math.tau * (k + 0.5) / N)
    n = len(P)
    for i in range(3, n - 3):
        t, o, s = frame_at(P, i)
        r = math.hypot(P[i][0], P[i][1])
        half = (math.pi * r / N - 15 - 60 * math.sin(math.pi * i / n) ** 0.75 - 14) * 0.98
        step = np.linalg.norm(P[i + 1] - P[i - 1]) / 2
        w.part = "rib"
        w.plate(go(P[i] - o * 26), go(o), go(t), (13, 15, step * 0.94), W.BLUE)
        if half < 22 or (k % 2 and 24 <= i <= 32):                # a gap in every other leaf: a way out
            continue
        w.part = "helper"
        for q in (-1, 1):
            c = P[i] - o * (26 + 0.18 * half) + s * q * (half / 2 + 8)
            w.plate(go(c), go(o + s * q * 0.35), go(t + s * q * 0.25), (half * 0.94, 6, step * 0.86), SKIN)
        if i == n // 2 and k % 2 == 0:
            w.sow(go(P[i] + o * -14), go(o), W.BED)


def skin(w):
    """The tongue's own skin round the door: courses of flat cells, lapped like slates, torn away on the near side so that the bud shows."""
    for lay in range(2):
        R = 1010 + 58 * lay
        for q in range(8 - lay):
            th = 0.275 + 0.078 * (q + 0.5 * lay)
            m = round(math.tau * R * math.sin(th) / 88)
            for j in range(m):
                a = math.tau * (j + 0.5 * (q % 2)) / m
                near = abs((a - math.radians(262) + math.pi) % math.tau - math.pi)
                if q > 1 and near < 0.45 + 0.10 * q + 0.10 * math.sin(9 * a):
                    continue
                v = np.array([math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)])
                e = np.array([math.cos(th) * math.cos(a), math.cos(th) * math.sin(a), -math.sin(th)])
                w.part = "skin"
                w.plate(go(v * R), go(v + e * 0.16), go(e), (78, 5, 70), SKIN)
                if lay == 0 and (j + 3 * q) % 4 == 0:            # the kernel of a cell, a small pale boss
                    w.part = "kernel"
                    w.plate(go(v * (R - 13)), go(v + e * 0.16), go(e + np.array([0.3, 0.2, 0])), (24, 9, 24), W.BLUE)
                if lay and j % 9 == 4:
                    w.sow(go(v * (R + 8)), go(v), W.WATER)
    w.part = "door"
    for j in range(17):
        a = math.tau * j / 17
        v = np.array([math.cos(a), math.sin(a), 0])
        w.plate(go(v * 262 + [0, 0, 964]), go(v * 0.5 + np.array([0, 0, 1])), go(np.array([-v[1], v[0], 0])), (30, 15, 88), W.BLUE)


def bead(w, c, r, dom, R):
    for g in range(3):
        for s in (-1, 1):
            w.plate(c + R[:, g] * s * r, R[:, g], R[:, (g + 1) % 3], (r * 1.42, 0.42 * r, r * 1.42), dom)


def sugar(w, c, axis, size, turn):
    """A ring of six with an arm at each corner, and a pucker in it like a chair: big enough to fly through."""
    x, y = W.tangent_pair(axis)
    P = [c + (x * math.cos(turn + math.tau * j / 6) + y * math.sin(turn + math.tau * j / 6)) * size + axis * (size * 0.16 * (-1) ** j) for j in range(6)]
    for j in range(6):
        o = W.unit(P[j] - c)
        R = W.frame(o, np.cross(axis, o))
        w.part = "sugar"
        bead(w, P[j], 23, W.BLUE if j == 0 else SUGAR, R)
        a, b = P[j], P[(j + 1) % 6]
        t = W.unit(b - a)
        w.plate((a + b) / 2, axis, t, (15, 15, np.linalg.norm(b - a) - 68), W.BLUE)
        arm = W.unit(o + axis * (0.55 if j % 2 else -0.55))
        w.plate(P[j] + arm * 44, np.cross(arm, axis), arm, (10, 10, 24), W.BLUE)
        bead(w, P[j] + arm * 74, 13, SUGAR, R)


def salt(w, c, R):
    """A crumb of salt: twenty-seven small blocks, one colour and the other by turns."""
    w.part = "salt"
    for i in range(27):
        q = np.array([i % 3, i // 3 % 3, i // 9]) - 1
        if not q.any():
            continue
        s = 27 if i % 2 else 21
        w.plate(c + R @ (q * 32.0), R[:, 0], R[:, 1], (s, s, s), SUGAR if i % 2 else W.BLUE)


def food(w):
    rng = np.random.default_rng(SEED)
    spots = [((250, -400, 985), 92), ((-430, -560, 760), 104), ((420, -640, 640), 98), ((-640, -560, -470), 110), ((-660, -760, 260), 92),
             ((700, -720, 60), 96), ((-180, -1010, -60), 100), ((330, -980, -260), 90), ((-880, -480, -200), 92), ((930, -330, 330), 96),
             ((-900, 180, 330), 96), ((820, 480, 100), 100), ((60, 960, 60), 100), ((-560, 800, -60), 94)]
    at = np.array([0, 0, 800.0])
    for i, (p, size) in enumerate(spots):
        p = np.array(p, float)
        axis = W.unit(W.unit(at - p) + rng.normal(size=3) * 0.28)
        sugar(w, go(p), go(axis), size, i * 1.1)
    for p in ((-200, -640, 940), (620, -300, 860), (-700, -250, 640), (560, -900, 340), (-480, -930, 60), (820, -560, -200), (-330, 960, 260), (950, 160, -160)):
        salt(w, go(p), W.frame(rng.normal(size=3), rng.normal(size=3)))


def nerve(w):
    """Every taster's thread comes away at the root; then they wind round one another in a hollow rope that rings the bud."""
    big, tube, z = 622.0, 76.0, -788.0
    end = 0.93 * math.tau
    mid = lambda a: np.array([big * math.cos(a), big * math.sin(a), z + 34 * math.sin(3 * a)])
    w.part = "nerve"
    for k in range(N):
        pts = []
        for u in np.linspace(0, 1, 150):
            a = 0.4 + end * u
            c, t = mid(a), W.unit(mid(a + 0.01) - mid(a - 0.01))
            o = W.unit(np.array([c[0], c[1], 0]))
            b = math.tau * (k / N + 2.5 * u)
            pts.append(c + (o * math.cos(b) + np.cross(t, o) * math.sin(b)) * tube)
        w.rod([go(p) for p in pts], 25, 18, 42, SUGAR if k % 2 else TASTER, normal=None)
        foot = stave(math.tau * k / N)[0]
        w.rod([go(foot * (1 - u) + pts[0] * u + np.array([0, 0, -60]) * math.sin(math.pi * u)) for u in np.linspace(0.06, 0.97, 8)], 12, 11, 36, SUGAR if k % 2 else TASTER)
    w.part = "node"                                              # pale sleeves along the rope, with bare gaps between
    for q in range(12):
        a = 0.62 + end * q / 12.4
        c, t = mid(a), W.unit(mid(a + 0.01) - mid(a - 0.01))
        o = W.unit(np.array([c[0], c[1], 0]))
        for j in range(13):
            b = math.tau * j / 13
            v = o * math.cos(b) + np.cross(t, o) * math.sin(b)
            w.plate(go(c + v * (tube + 17)), go(v), go(t), (math.tau * (tube + 12) / 13 * 0.93, 9, 52), W.BLUE)
        if q % 2:
            w.sow(go(c + np.cross(t, o) * (tube + 24)), go(np.cross(t, o)), W.BED)


def build(w):
    for k in range(N):
        taster(w, k)
        helper(w, k)
    skin(w)
    nerve(w)
    food(w)
    land.first(w, "bristle", "door", "sugar", "hoop", "node")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye((-60, -1170, 400), (0, 0, 110), 104),
    "door": eye((-330, -430, 1095), (30, 60, 820), 100),
    "inside": eye((60, 250, 520), (-60, -260, -380), 100),
    "taster": eye(stave(math.tau * 6 / N)[7], stave(math.tau * 6 / N)[16], 96),
    "rope": eye((-420, -600, -560), (330, -560, -810), 96),
}
PARTS = {"nucleus": "Bud", "membrane": "Veins", "cytoplasm": ("Spore", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.3},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Time"), ("Spore", "Mass"), ("Wisp", "Space"), ("Isopod", "Charge"), ("Plume", "Time"))]
HIVES = []
