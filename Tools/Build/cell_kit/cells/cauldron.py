"""An iron pot on a fire in a clearing, coming nicely to the boil.

There were three of them round it a moment ago. They have gone to see who is at the edge of the wood.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "cauldron"
SEED = 1619
NAME = "Stir Until It Looks Back"
DESCRIPTION = "Eye of this and toe of that, and it was meant to be soup. It has set around the core and gone a very odd colour. Go in over the rim between the bubbles, dive round the core under the surface, and leave by the crack in the iron, which nobody has mentioned to anybody. Then go through the fire, between the legs, and up in the steam."
ORIGIN = {
    "maker": "three sisters who have never once agreed about salt",
    "today": "what falls into a cell stays what it was",
    "needs": "a dead flora that holds a living one while it cooks, and lets it out as something else",
}
U = W.unit(np.array([0.05, 0.99, -0.07]))
G = W.unit(np.array([0.8, 0.0, 0.6]) - U * (np.array([0.8, 0.0, 0.6]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


BREW = 214.0


def pot(t, r=0.0):
    """The side of the pot from its foot (0) to its lip (1): how wide, and how high."""
    a = -math.pi / 2 + 2.42 * t
    q, v = 640 * math.cos(a), -20 + 610 * math.sin(a)
    if t > 0.86:                                                # the neck, and the lip turned out over it
        x = (t - 0.86) / 0.14
        q += 150 * x * x
        v += 26 * x
    return q + r, v


def build(w):
    iron, brew, fire = W.TEAMS
    ray = lambda a: P(math.cos(a), 0, math.sin(a))
    crack = lambda a, v: abs(((a - 1.10 + math.pi) % math.tau - math.pi) - 0.13 * math.sin(v / 70) - 0.05 * math.sin(v / 23)) < 0.19 * (1 - ((v + 110) / 420) ** 2) if abs(v + 110) < 420 else False
    w.part = "pot"
    m = 24
    for i in range(m):
        t = (i + 0.5) / m
        q, v = pot(t)
        q0, v0 = pot(i / m)
        q1, v1 = pot((i + 1) / m)
        k_ = max(6, round(54 * q / 640))
        for k in range(k_):
            a = math.tau * (k + 0.5 * (i % 2)) / k_
            if crack(a, v) or math.hypot(((a - 4.3 + math.pi) % math.tau - math.pi) * q, v + 330) < 120:
                continue
            o = ray(a)
            al = W.unit(o * (q1 - q0) + U * (v1 - v0))
            w.plate(o * q + U * v, W.unit(np.cross(np.cross(U, o), al)), al, (math.tau * q / k_ * 0.94, 11, math.hypot(q1 - q0, v1 - v0) * 0.94), iron)
    w.part = "bands"
    for t, wd in ((0.985, 40), (0.52, 26), (0.47, 14)):
        q, v = pot(t, 24)
        for k in range(56):
            a = math.tau * (k + 0.5) / 56
            if t > 0.9 or not crack(a, v):
                w.plate(ray(a) * q + U * v, ray(a), np.cross(U, ray(a)), (wd, 22, math.tau * q / 56 * 0.94), fire if t < 0.9 else iron)
    for z in (-1, 1):                                           # a ring to lift it by, each side
        c = S * z * (pot(0.70)[0] + 40) + U * (pot(0.70)[1])
        w.rod([c + S * z * (34 + 96 * math.sin(a)) + G * 110 * math.cos(a) - U * 60 * math.sin(a) for a in np.linspace(-0.3, math.pi + 0.3, 15)], 32, 30, 34, fire)
        w.plate(c, S, G, (74, 40, 74), iron)
    w.part = "legs"
    for q in range(3):
        o = ray(0.5 + math.tau * q / 3)
        path = [o * (370 + 150 * t) + U * (-490 - 330 * t) for t in np.linspace(0, 1, 6)]
        T.stem(w, path, lambda t: 62 - 26 * t + 26 * max(0, t - 0.8) * 5, 8, 62, iron, thick=11)
    # the brew, with a skin on it, and what is coming up through that
    w.part = "brew"
    for j in range(3):
        r = 452 + 50 * j
        k_ = round(math.tau * r / 58)
        for k in range(k_):
            a = math.tau * (k + 0.5 * (j % 2)) / k_
            w.plate(ray(a) * r + U * (BREW + 12 * math.sin(5 * a + j)), W.unit(U + ray(a) * 0.1 * math.sin(4 * a)), np.cross(U, ray(a)), (47, 30, 54), brew if (k + j) % 7 else fire)
    w.part = "bubbles"
    for k in range(20):
        a = 2.4 * k
        t = k / 19
        r = 505 - 170 * t + 60 * math.sin(3 * k)
        c = ray(a) * r + U * (BREW + 60 + 640 * t)
        R = 34 + 40 * abs(math.sin(1.7 * k)) * (1 - 0.4 * t)
        if np.linalg.norm(c) < 480 + R or np.linalg.norm(c) > 1110 or not clear(c, 240):
            continue
        T.turned(w, c, W.unit(c), lambda q: (R * math.sin(math.pi * (0.06 + 0.80 * q)), -R * math.cos(math.pi * (0.06 + 0.80 * q))), 9, 5, brew if k % 3 else iron, thick=14)
    w.part = "over"                                             # and what has boiled over
    for k in range(9):
        a = 0.35 + math.tau * k / 9
        L = 150 + 150 * abs(math.sin(2.7 * k))
        q, v = pot(0.985, 44)
        for i in range(int(L / 40)):
            t = 0.96 - i * 0.030
            q, v = pot(t, 40)
            w.plate(ray(a + 0.02 * math.sin(i + k)) * q + U * v, W.unit(ray(a) + U * (0.35 - 0.1 * i)), U, (66 - 4 * i + (22 if i == int(L / 40) - 1 else 0), 20, 40), brew)
    # the spoon, and the steam
    w.part = "spoon"
    a, b = P(-470, BREW + 40, 160), P(-900, 660, 100)
    T.stem(w, [a + (b - a) * t for t in np.linspace(0, 1, 9)], lambda t: 34, 8, 62, fire, thick=20)
    T.turned(w, b, W.unit(b - a), lambda t: (44 * math.sin(math.pi * (0.1 + 0.85 * t)), 80 * (t - 0.3)), 8, 4, fire, thick=13)
    w.part = "steam"
    for q in range(3):
        f = lambda t, y: P(150 * math.cos(2.1 * q + 5.2 * t) * (1 + t), 520 + 560 * t, 150 * math.sin(2.1 * q + 5.2 * t) * (1 + t)) + ray(2.1 * q + 5.2 * t + 1.2) * (y - 0.5) * 90 * (1 - 0.5 * t)
        T.sheet(w, f, np.linspace(0, 1, 13), np.linspace(0, 1, 3), iron, thick=12)
    # the fire
    w.part = "logs"
    for k in range(7):
        a = math.tau * k / 7
        p, q = ray(a) * 150 + U * -800, ray(a + 0.25) * 560 + U * -858
        T.stem(w, [p + (q - p) * t for t in np.linspace(0, 1, 7)], lambda t: 44, 7, 66, fire, thick=18)
        w.plate(q, W.unit(q - p), U, (60, 14, 60), fire)
    w.part = "flames"
    for k in range(34):
        a = math.tau * k / 34 * 2 + 0.13 * k
        r = 250 + 290 * ((k * 0.618) % 1)
        H = 170 + 130 * abs(math.sin(1.9 * k)) + 0.35 * (r - 250)
        c = ray(a) * r + U * -800
        for i in range(5):
            t = i / 5
            p = c + U * H * t + ray(a + 1.3) * 30 * math.sin(4 * t + k) + ray(a) * 40 * t
            if (p @ U) > pot(0.2)[1] and math.hypot(p @ S, p @ G) < 400:
                break
            w.plate(p + U * H / 10, ray(a + 0.7 * (k % 3)), W.unit(U + ray(a + 1.3) * 0.4 * math.cos(4 * t + k)), (74 * (1 - t) ** 0.8 + 12, 24, H / 5 * 0.96), fire if (k + i) % 4 else brew)
    # the clearing: a ring of toadstools, a broom against a tree, crooked trees with nothing on them
    w.part = "ground"
    floor(w, iron, 520, 0.9)
    w.part = "toadstools"
    for k in range(22):
        a = math.tau * k / 22
        s, g = 800 * math.cos(a), 800 * math.sin(a)
        f = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) / 3400)
        H, R = 84 + 60 * abs(math.sin(2.1 * k)), 56 + 30 * abs(math.sin(2.1 * k))
        if not clear(f + up * H, 270):
            continue
        w.rod([f + up * H * t for t in (0, 0.33, 0.66, 1)], R * 0.4, R * 0.4, H / 3, fire)
        T.turned(w, f + up * H, up, lambda t: (R * math.cos(t * 1.46), R * 0.72 * math.sin(t * 1.46)), 10, 4, lambda i, j: fire if (i * 3 + j * 5) % 11 == 0 else brew, thick=20)
    w.part = "crooked"
    rng = np.random.default_rng(SEED)
    for k, a in enumerate((3.55, 4.15, 4.8, 5.45, 2.95, 6.15)):
        r = 985
        s, g = r * math.cos(a), r * math.sin(a)
        f = P(s, land(s, g), g)
        lead = [f + U * 420 * t + T.round_about(U, k * 2 + 3 * t) * 60 * t for t in np.linspace(0, 1, 7)]
        goals = [p for p in (lead[-1] + W.unit(rng.normal(size=3) + U * 0.7) * (150 + 330 * rng.random()) for _ in range(46)) if 700 < np.linalg.norm(p) < 1125 and clear(p, 330)]
        if len(goals) < 5:
            continue
        tree_ = T.reach(rng, lead, goals, 46, kill=1.0, hold=0.15, turns=30, shy=0.6)
        T.limbs(w, tree_, lambda q: min(76, 15 * q ** 0.5), iron, flat=0.7, fill=0.9, least=11)
    w.part = "broom"
    a, b = P(610, -760, 500), P(800, 150, 420)
    h = W.unit(b - a)
    w.rod([a + (b - a) * t for t in np.linspace(0.25, 1, 11)], 28, 28, 76, fire)
    for k in range(26):
        o = T.round_about(h, 2.4 * k) * (20 + 46 * math.sqrt((k + 0.5) / 26))
        w.rod([a + (b - a) * 0.30 + o * 0.5, a + (b - a) * 0.18 + o * 1.3, a + (b - a) * 0.02 + o * 1.25], 14, 13, 110, fire)
    w.ring(a + (b - a) * 0.27, h, 50, 24, 18, 9, brew)
    for d in T.spread(14, 263, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(420, 330, 980).tolist(), "target": P(0, -30, 0).tolist(), "fov": 112},
    "over": {"pos": P(-500, 840, 520).tolist(), "target": P(0, 60, 0).tolist(), "fov": 108},
    "fire": {"pos": P(330, -640, 840).tolist(), "target": P(0, -330, 0).tolist(), "fov": 108},
    "wood": {"pos": P(-960, 60, 460).tolist(), "target": P(0, -60, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Anvil", "membrane": "Flames", "cytoplasm": ("Wreck", "layers"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("TreeFrog", "Mass"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("TreeFrog", "Charge"))]
HIVES = []
