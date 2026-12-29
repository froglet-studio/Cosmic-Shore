"""A wild strawberry hanging over the moss with one bite out of it, and the core in the white of the middle.

It wears its seeds on the outside. It did not see why it should not.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "strawberry"
SEED = 2467
NAME = "The Slug Was Right"
DESCRIPTION = "Everybody was waiting for it to be ready. The bird looked at it on Monday and said not yet. The girl looked at it on Tuesday and said tomorrow. The hedgehog could not reach. The slug does not hold with waiting. It came in the night, very slowly, and had one bite, exactly on the right day, and went away, and it has told nobody what it was like because nobody has asked. Fly in through the bite, round the core in the white part, up under the green collar, and out again past all the little seeds."
ORIGIN = {
    "maker": "a warm bank, three dry days and then one wet one",
    "today": "the seeds of a flora are kept inside it",
    "needs": "a flora that wears its seeds on its skin, and is only sweet for a day",
}
U = W.unit(np.array([-0.02, 0.99, -0.06]))
G = W.unit(np.array([-0.71, -0.03, 0.7]) - U * (np.array([-0.71, -0.03, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


FACE = W.unit(G * 0.93 + U * 0.22 + S * 0.26)
CX = W.unit(U + 0.10 * G - 0.10 * S)


def berry(w, c, k, up, red, white, seed, leaf_, bite=None, na=48, nt=26, seeds=170, turn=0.0, thick=11):
    """A strawberry about c, hung by its top; `bite` is the way the missing piece faced."""
    x = W.unit(np.cross(up, G + 0.02 * S))
    y = np.cross(up, x)
    x, y = x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    def f(a, t, s=1.0):
        r = np.interp(t, [0, 0.03, 0.10, 0.25, 0.45, 0.65, 0.82, 0.94, 1], [90, 330, 590, 715, 700, 580, 390, 200, 50])
        r *= 1 + 0.028 * math.cos(3 * a + 0.5) * math.sin(math.pi * t)
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + up * (610 - 1400 * t + 40)) * k * s
    def gone(p, grow=0.0):
        if bite is None:
            return False
        q = p - c - bite * 700 * k
        a = math.atan2(q @ y, q @ up)
        return np.linalg.norm(q) < (560 + 34 * math.cos(9 * a) + grow) * k
    part = w.part
    mid = lambda i, j, n, m, s=1.0: f(math.tau * (i + 0.5) / n, (j + 0.5) / (m - 1), s)
    w.part = part + " skin"
    T.sheet(w, f, [math.tau * i / na for i in range(na + 1)], np.linspace(0, 1, nt), red, thick=thick,
            skip=lambda i, j: gone(mid(i, j, na, nt)) or not ok(mid(i, j, na, nt)))
    if bite is not None:
        w.part = part + " white"                                # paler inside, with a red line in it
        g_ = lambda a, t: f(a, 0.05 + 0.86 * t, 0.86)
        n2, m2 = na - 6, nt - 5
        T.sheet(w, g_, [math.tau * i / n2 for i in range(n2 + 1)], np.linspace(0, 1, m2), white, thick=12,
                skip=lambda i, j: gone(g_(math.tau * (i + 0.5) / n2, (j + 0.5) / (m2 - 1)), 14) or not ok(g_(math.tau * (i + 0.5) / n2, (j + 0.5) / (m2 - 1))))
        w.part = part + " bite"
        for i in range(na * 2):                                 # the wet edge, between skin and white
            for j in range(nt * 2):
                a, t = math.tau * i / (na * 2), 0.04 + 0.92 * j / (nt * 2)
                p = f(a, t, 0.93)
                if (i + j) % 2 == 0 and gone(p, 34) and not gone(p, -6) and ok(p):
                    d = W.unit(p - c)
                    w.plate(p, W.unit(bite * 0.4 - W.unit(p - c - bite * 700 * k)), d, (58, 14, 78), white)
    w.part = part + " seeds"
    for i in range(seeds):
        t = 0.09 + 0.86 * (i + 0.5) / seeds
        a = W.GOLDEN * i
        p = f(a, t)
        if gone(p, 60):
            continue
        dn = W.unit(f(a, min(1, t + 0.02)) - f(a, t - 0.02))
        n = W.unit(np.cross(dn, f(a + 0.03, t) - p))
        n = n if n @ (p - c) > 0 else -n
        if ok(p + n * 40 * k) and clear(p, 150):
            z = max(k, 0.42)
            w.plate(p + n * (12 + 16 * z), n, dn, (28 * z, 13, 56 * z), seed)
    w.part = part + " collar"                                   # ten green points, turned up
    for q in range(10):
        a = math.tau * q / 10 + 0.2
        o = x * math.cos(a) + y * math.sin(a)
        L = (430 if q % 2 else 330) * k
        T.leaf(w, c + (up * 672 + o * 110) * k, W.unit(o + (0.10 if q % 2 else 0.42) * up), W.unit(up - 0.2 * o), L, L * 0.34, leaf_, fold=0.15, thick=12)
    w.part = part


def flower(w, c, d, r, petal, eye, turn=0.0):
    x = T.round_about(d, turn)
    y = np.cross(d, x)
    for q in range(5):
        a = math.tau * q / 5
        o = x * math.cos(a) + y * math.sin(a)
        T.leaf(w, c + o * r * 0.25, W.unit(o + 0.15 * d), d, r * 0.85, r * 0.80, petal, fold=0.08, thick=11)
    for q in range(12):
        a = W.GOLDEN * q
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + d * 20 + o * r * 0.22 * math.sqrt(q / 12), d, o, (18, 20, 18), eye)


def build(w):
    leaf_, white, red = W.TEAMS
    w.part = "berry"
    berry(w, U * 60, 1.0, CX, red, white, leaf_, leaf_, bite=FACE)
    w.part = "stalk"
    top = U * 60 + CX * 660
    line = [p for p in W.resample([top, top + CX * 90, P(-150, 950, -330), P(-240, 660, -700), P(-250, 0, -900), P(-230, land(-230, -760), -760)], 36) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 34 + 12 * t, 7, 36, leaf_, thick=12)
    w.part = "small ones"
    for q, (s, g, u, k, r) in enumerate(((-640, -380, 470, 0.23, 0), (640, -470, 420, 0.21, 0), (330, -760, 610, 0.17, 1), (-800, -330, 160, 0.18, 0), (830, 30, 230, 0.17, 1))):
        c = P(s, u, g)
        up = W.unit(U + 0.2 * S * math.sin(q))
        berry(w, c, k, up, white if r else red, white, leaf_, leaf_, na=13, nt=11, seeds=44, turn=q)
        t0 = c + up * 660 * k
        b = P(s * 0.92 + 60, land(s * 0.92, g * 0.95), g * 0.95 - 40)
        pts = [t0 + up * 10, t0 + up * 50 - G * 30, t0 - G * 105 - U * 20, b]
        w.rod([p for p in W.resample(pts, 36) if 440 < np.linalg.norm(p) < 1112], 22, 20, 35, leaf_)
    w.part = "leaves"                                           # in threes, with teeth
    for q in range(15):
        a = 2.39996 * q + 0.9
        r = 400 + 420 * math.sqrt((q + 0.5) / 15)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g) + 10, g)
        e = b + U * (150 + 40 * (q % 3)) + P(math.cos(a), 0, math.sin(a)) * 40
        if np.linalg.norm(e) < 560 or not clear(e, 330) or np.linalg.norm(e - U * 60) < 700 and e @ U > -560:
            continue
        w.rod([b, (b + e) / 2 + S * 10, e], 17, 16, 38, leaf_)
        d0 = P(math.cos(a), 0, math.sin(a))
        for m in (-1, 0, 1):
            d = W.unit(d0 * math.cos(1.45 * m) + np.cross(U, d0) * math.sin(1.45 * m) + 0.12 * U)
            sd = np.cross(U, d)
            def lf(v, t, d=d, sd=sd, e=e):
                wd = 74 * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.7
                return e + d * (14 + 170 * t) + sd * wd * v * (1 + 0.10 * math.cos(6 * math.pi * t)) + U * (16 * abs(v) - 60 * t * t + 7 * math.cos(8 * math.pi * t) * abs(v))
            T.sheet(w, lf, np.linspace(-1, 1, 7), np.linspace(0, 1, 8), leaf_, thick=11)
    w.part = "flowers"
    for q, (s, g, u) in enumerate(((-420, 520, -560), (520, 460, -580), (-760, 260, -300), (760, 330, -340), (-560, -640, 330), (90, -830, 420), (560, -640, 100))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 1040 or not clear(c, 260):
            continue
        d = W.unit(U * 0.8 + G * 0.6)
        flower(w, c, d, 96, white, red, turn=q)
        b = P(s, land(s, g - 40), g - 40)
        w.rod([p for p in W.resample([c - d * 14, (c + b) / 2 - G * 14, b], 36) if 440 < np.linalg.norm(p) < 1112], 15, 14, 35, leaf_)
    w.part = "runners"                                          # to see what it is like over there
    for q in range(4):
        a = 0.5 + 0.7 * q
        A0, B0 = P(200 * math.cos(a), 0, 200 * math.sin(a)), P(650 * math.cos(a + 0.4), 0, 650 * math.sin(a + 0.4))
        for m in range(3):
            p0, p1 = A0 + (B0 - A0) * m / 3, A0 + (B0 - A0) * (m + 1) / 3
            pts = []
            for t in np.linspace(0, 1, 8):
                p = p0 + (p1 - p0) * t
                pts.append(P(p @ S, land(p @ S, p @ G) + 14 + 58 * math.sin(math.pi * t), p @ G))
            w.rod([p for p in W.resample(pts, 32) if clear(p, 200)], 14, 13, 31, red)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, white, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(230, 200, 1110).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "above": {"pos": P(-330, 900, 640).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "side": {"pos": P(-1110, 60, 270).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "below": {"pos": P(480, -420, 930).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Husk", "membrane": "Slices", "cytoplasm": ("Strawberries", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
