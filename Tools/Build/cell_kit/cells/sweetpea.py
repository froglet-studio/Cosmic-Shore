"""One sweet pea, a sail at the back and two wings in front, with the core held between the wings.

It has not got a leg to stand on, so it stands on everybody else's.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "sweetpea"
SEED = 2473
NAME = "The More You Pick"
DESCRIPTION = "You have to take them. That is the arrangement. If you leave them they think that they have finished, and they make pods, and stop. But if somebody comes every morning with the scissors and carries them all away, it says, oh, did you want more, and makes more, and it goes on like that until October. It is the only thing in the garden that is better off for being robbed. Fly in between the two wings, round the core, over the little boat underneath, up the great sail behind it and off the top. Take some."
ORIGIN = {
    "maker": "somebody with scissors, every morning",
    "today": "a flora in a cell gets smaller when its prisms are taken",
    "needs": "a flora that makes two flowers for each one a pilot takes, and goes to seed if everybody leaves it alone",
}
U = W.unit(np.array([0.05, 0.99, -0.04]))
G = W.unit(np.array([0.69, 0.02, 0.72]) - U * (np.array([0.69, 0.02, 0.72]) @ U))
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



def pea(w, c, k, s, u, g, sail, wing, leaf_, nu=33, nt=21, thick=10, big=True):
    """One flower about c, k its size: s sideways, u up, g the way it looks."""
    ok = lambda p: 424 < np.linalg.norm(p) < 1120
    part = w.part
    w.part = part + " sail"
    def f(v, t):
        wd = np.interp(t, [0, 0.12, 0.35, 0.60, 0.82, 1], [150, 420, 860, 1000, 900, 540])
        up_ = -420 + 1370 * t - 150 * math.exp(-(v / 0.24) ** 2) * t ** 5 - 150 * v * v * t
        back = -500 + 270 * t ** 1.6 - 150 * abs(v) ** 2.2 * (0.3 + 0.7 * t) + 30 * (1 - abs(v)) ** 3
        frill = 34 * t * abs(v) * math.sin(15 * t + 5 * v) + 24 * t * t * math.sin(14 * v)
        p = (s * v * wd + u * up_ + g * (back + frill))
        n = np.linalg.norm(p)
        return c + p * min(1.0, 1085 / n) * k
    T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), sail, thick=thick,
            skip=lambda i, j: not ok(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1)), 170))
    w.part = part + " wings"
    m1, m2 = (17, 15) if big else (6, 6)
    for e in (-1, 1):                                           # two hands, not quite together
        def h(a, b, e=e):
            lon = math.radians(128 - 100 * a)
            lat = math.radians(-50 + 66 * b * math.sin(math.pi * (0.16 + 0.74 * a)) ** 0.6)
            r = 530 + 120 * b ** 2.4 * (0.4 + 0.6 * a) + 16 * math.sin(9 * a + 4 * b)
            return c + (s * e * math.sin(lon) * math.cos(lat) + g * math.cos(lon) * math.cos(lat) + u * math.sin(lat)) * r * k
        T.sheet(w, h, np.linspace(0, 1, m1), np.linspace(0, 1, m2), wing, thick=thick + 2,
                skip=lambda i, j, h=h: not ok(h((i + 0.5) / (m1 - 1), (j + 0.5) / (m2 - 1))) or not clear(h((i + 0.5) / (m1 - 1), (j + 0.5) / (m2 - 1)), 150))
    w.part = part + " boat"
    n1, n2 = (15, 13) if big else (6, 5)
    def b_(a, v):
        lon = math.radians(170 - 158 * a)
        r = (478 + 44 * math.sin(math.pi * a))
        low = -560 + 360 * a ** 2.6
        wd = 190 * math.sin(math.pi * (0.08 + 0.80 * a)) ** 0.8
        q = g * (-430 + 1040 * a) + u * (low - 60 * math.sin(math.pi * a) + 150 * abs(v) ** 1.7) + s * v * wd
        n = np.linalg.norm(q)
        return c + q * max(1.0, 462 / n) * k
    T.sheet(w, b_, np.linspace(0, 1, n1), np.linspace(-1, 1, n2), sail, thick=thick,
            skip=lambda i, j: not ok(b_((i + 0.5) / (n1 - 1), -1 + 2 * (j + 0.5) / (n2 - 1))) or not clear(b_((i + 0.5) / (n1 - 1), 0), 150))
    w.part = part + " cap"
    for q in range(5):
        a = math.tau * q / 5 + 0.3
        o = s * math.cos(a) + u * math.sin(a)
        T.leaf(w, c + (-g * 640 - u * 330 + o * 60) * k, W.unit(o + 0.5 * g), W.unit(-g + 0.4 * o), 290 * k, 130 * k, leaf_, fold=0.12, thick=12)
    w.part = part


def tendril(w, p, d, dom, coil=46, turns=4.5, reach=330, wide=13):
    """A spring with nothing to hold yet, from p along d."""
    x = T.round_about(d, 0.7)
    y = np.cross(d, x)
    pts = []
    for t in np.linspace(0, 1, int(18 * turns)):
        a = math.tau * turns * t
        r = coil * min(1, 3 * t) * (1 - 0.45 * t)
        pts.append(p + d * reach * t + (x * math.cos(a) + y * math.sin(a)) * r)
    pts = [q for q in W.resample(pts, 27) if 440 < np.linalg.norm(q) < 1112 and clear(q, 200)]
    if len(pts) > 4:
        w.rod(pts, wide, wide - 1, 27, dom)


def build(w):
    leaf_, wing, sail = W.TEAMS
    w.part = "flower"
    pea(w, U * 0, 1.0, S, W.unit(U * 0.97 + G * -0.10), W.unit(G * 0.97 + U * 0.10), sail, wing, leaf_)
    w.part = "stalk"
    line = [p for p in W.resample([-G * 690 - U * 330, -G * 790 - U * 430, P(30, -700, -700), P(40, land(40, -660), -660)], 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 40, 8, 38, leaf_, thick=12)
    w.part = "canes"                                            # somebody else's legs
    for q, (s, g, lean) in enumerate(((-820, -250, 0.16), (820, -250, -0.16), (-560, -640, 0.10), (560, -640, -0.10))):
        b = P(s, land(s, g), g)
        t0 = P(s * 0.80, 700, g * 0.8)
        t0 = t0 * min(1, 1040 / np.linalg.norm(t0))
        w.rod([p for p in W.resample([b, t0], 44) if 440 < np.linalg.norm(p) < 1112 and clear(p, 210)], 24, 22, 43, wing)
        ax = W.unit(t0 - b)
        x = T.round_about(ax, q)
        y = np.cross(ax, x)
        L = np.linalg.norm(t0 - b)
        vine = [b + ax * L * t + (x * math.cos(17 * t + q) + y * math.sin(17 * t + q)) * 46 for t in np.linspace(0.02, 0.96, 70)]
        vine = [p for p in W.resample(vine, 34) if 440 < np.linalg.norm(p) < 1100 and clear(p, 210)]
        w.rod(vine, 26, 14, 33, leaf_)
        for i in range(4, len(vine) - 2, 7):
            out = W.unit(vine[i] - (b + ax * ((vine[i] - b) @ ax)))
            if not clear(vine[i], 320) or np.linalg.norm(vine[i] + out * 180) > 1100:
                continue
            v = np.cross(ax, out)
            stalk = vine[i] + out * 60
            w.rod([vine[i] + out * 14, stalk], 13, 12, 44, leaf_)
            for e in (-1, 1):
                T.leaf(w, stalk + v * e * 14, W.unit(v * e + 0.5 * out), ax, 118, 56, leaf_, fold=0.12, thick=11)
            if i % 2 == 0:
                tendril(w, stalk + out * 12, W.unit(out + 0.6 * ax), leaf_, coil=26, turns=3, reach=150, wide=11)
        if q < 4 or True:
            for m, t in enumerate((0.62, 0.92)):
                c = b + ax * L * t + W.unit(-(b + ax * L * t) * 0.3 / 900 + G * 0.6) * 130
                if 640 < np.linalg.norm(c) < 960 and clear(c, 340):
                    gg = W.unit(G + 0.3 * U - S * 0.5 * np.sign(s))
                    ss = W.unit(np.cross(U, gg))
                    pea(w, c, 0.15, ss, np.cross(gg, ss), gg, sail if (q + m) % 2 else wing, wing if (q + m) % 2 else sail, leaf_, nu=8, nt=8, thick=11, big=False)
                    w.rod([c - gg * 100 - U * 46, b + ax * L * (t - 0.05)], 14, 13, 40, leaf_)
    w.part = "springs"
    for q, (s, u, g, d) in enumerate(((-620, 830, -190, (0.4, 0.5, 0.7)), (640, 820, -200, (-0.4, 0.5, 0.7)), (-330, -640, 420, (-0.2, 0.3, 1)), (420, -620, 420, (0.3, 0.3, 1)), (-200, -560, -620, (0.8, 0.3, 0.2)))):
        p = P(s, u, g)
        if np.linalg.norm(p) < 1060:
            tendril(w, p, W.unit(P(*d)), leaf_)
    w.part = "string"                                           # it is always green string
    for u in (-330, 130, 520):
        pts = [P(-860 + 1720 * t, u - 26 * math.sin(math.pi * t), -300 - 420 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)]
        pts = [p for p in W.resample([p * min(1, 1060 / np.linalg.norm(p)) for p in pts], 42) if np.linalg.norm(p) > 720]
        w.rod(pts, 11, 11, 41, wing)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, wing, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-190, 330, 1080).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "above": {"pos": P(380, 930, 560).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "side": {"pos": P(1100, 120, 330).tolist(), "target": P(0, 60, -60).tolist(), "fov": 120},
    "below": {"pos": P(-430, -470, 930).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sails", "membrane": "Hivehall", "cytoplasm": ("Butterfly", "layers"), "sky": "Settled"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Time"))]
HIVES = []
