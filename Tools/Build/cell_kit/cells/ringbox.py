"""A ring in an open velvet box, on a carpet of bluebells, with the core for its stone.

He is still on one knee, somewhere. She said that she would think about it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "ringbox"
SEED = 1913
NAME = "She Is Thinking About It"
DESCRIPTION = "He had it all planned, down to the bluebells. She said that it was very sudden, and could she think about it, and he said to take all the time she liked. That was in April, some April. Fly in between two of the claws, round the core, which is the stone, and down through the band, and mind the velvet. He has every confidence. So has the box, which has not shut since."
ORIGIN = {
    "maker": "a jeweller who gave a very fair price, considering",
    "today": "a core belongs to whoever holds most of the cell",
    "needs": "a dead flora of claws, that will not let the core change hands until it has been asked properly",
}
U = W.unit(np.array([0.06, 0.99, -0.1]))
G = W.unit(np.array([0.69, 0.03, 0.72]) - U * (np.array([0.69, 0.03, 0.72]) @ U))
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



def box(w, c, a, b, h, dom, tile=80, thick=10, skip=()):
    """A hollow box about `c`: half extents a (along S), b (along U), h (along G), tiled; `skip` names faces left off."""
    ax = {"s": (S, a), "u": (U, b), "g": (G, h)}
    for k, (n, d) in ax.items():
        (p, dp), (q, dq) = [ax[j] for j in "sug" if j != k]
        for z in (-1, 1):
            if (k, z) in skip:
                continue
            i, j = max(1, round(2 * dp / tile)), max(1, round(2 * dq / tile))
            for x in range(i):
                for y in range(j):
                    w.plate(c + n * d * z + p * dp * (2 * (x + 0.5) / i - 1) + q * dq * (2 * (y + 0.5) / j - 1), n, q,
                            (2 * dp / i * 0.95, thick, 2 * dq / j * 0.95), dom(k, x, y) if callable(dom) else dom)



def build(w):
    leaf_, velvet, gold = W.TEAMS
    w.part = "band"                                             # standing in its slot, the stone at the top
    c, R = P(0, -760, 0), 0
    n = 40
    RB = 330
    centre = P(0, -770, 0)
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        o = S * math.sin(a) + U * math.cos(a)
        p = centre + o * RB
        wd = 96 + 50 * max(0, math.cos(a))
        if p @ U < -870 or np.linalg.norm(p) < 430:
            continue
        for g in (-1, 0, 1):
            w.plate(p + G * g * wd / 3 - o * 7 * abs(g), W.unit(o + G * g * 0.45), np.cross(G, o), (wd / 3 * 0.93, 20, math.tau * RB / n * 0.95), gold)
        w.plate(p - o * 26, -o, np.cross(G, o), (wd * 0.72, 14, math.tau * (RB - 26) / n * 0.93), gold)
    w.part = "claws"                                            # six, and the basket under them
    for k in range(6):
        a = math.tau * (k + 0.5) / 6
        o = S * math.cos(a) + G * math.sin(a)
        pts = [o * 60 - U * 505, o * 210 - U * 452, o * 385 - U * 330, o * 500 - U * 110, o * 516 + U * 90, o * 455 + U * 262, o * 385 + U * 330]
        T.stem(w, W.resample(pts, 42), lambda t: 41 - 12 * t, 9, 42, gold, thick=14)
        T.turned(w, pts[-1] - o * 6 - U * 8, W.unit(U * 0.9 - o * 0.5), lambda t: (38 * math.cos(1.4 * t), 32 * math.sin(1.4 * t)), 10, 3, gold, thick=14)
    for u, r in ((-330, 398), (-120, 512)):
        for k in range(44):
            o = T.round_about(U, math.tau * (k + 0.5) / 44)
            w.plate(o * r + U * u, o, np.cross(U, o), (28, 17, math.tau * r / 44 * 0.95), gold)
    w.part = "sparkle"                                          # small stones down the shoulders
    for z in (-1, 1):
        for k in range(5):
            a = z * (0.62 + 0.19 * k)
            o = S * math.sin(a) + U * math.cos(a)
            p = centre + o * (RB + 34)
            if np.linalg.norm(p) > 440:
                x = np.cross(G, o)
                for q in range(6):
                    v = x * math.cos(math.tau * q / 6) + G * math.sin(math.tau * q / 6)
                    w.plate(p + v * 17, W.unit(o + v), np.cross(o, v), (22, 13, 19), leaf_)
    # the box: a padded cushion, four walls, and the lid thrown back
    w.part = "cushion"
    B, LO, HI = 620, -905, -640
    m = 18
    for i in range(m):
        for j in range(m):
            s, g = (B - 40) * (2 * (i + 0.5) / m - 1), (B - 40) * (2 * (j + 0.5) / m - 1)
            if abs(g) < 84 and abs(s) < 380:                    # the slot
                continue
            roll = abs(g) - 84
            h = -720 + 62 * math.sin(math.pi * min(1, roll / 300)) - 46 * max(0, (roll - 300) / 260)
            p = P(s, h, g)
            if np.linalg.norm(p) < 1150:
                sl = 62 * math.pi / 300 * math.cos(math.pi * min(1, roll / 300)) if roll < 300 else -0.2
                w.plate(p, W.unit(U - G * np.sign(g) * sl), S, (2 * (B - 40) / m * 0.95, 14, 2 * (B - 40) / m * 0.95), velvet)
    w.part = "walls"
    for o, x in ((G, S), (-G, S), (S, G), (-S, G)):
        for i in range(16):
            for j in range(4):
                s, u = B * (2 * (i + 0.5) / 16 - 1), LO + (HI - LO) * (j + 0.5) / 4
                p = o * B + x * s + U * u
                if np.linalg.norm(p) < 1150:
                    w.plate(p, o, U, (2 * B / 16 * 0.95, 15, (HI - LO) / 4 * 0.95), velvet)
            p = o * (B + 4) + x * B * (2 * (i + 0.5) / 16 - 1) + U * (HI + 14)
            w.plate(p, U, x, (36, 20, 2 * B / 16 * 0.95), gold)
    w.part = "lid"
    hinge = P(0, HI + 30, -B - 16)
    d = W.unit(U * 0.985 - G * 0.17)
    nn = W.unit(np.cross(S, d))
    nn = nn if nn @ G > 0 else -nn
    dome = lambda s, v: hinge + S * s + d * v - nn * 150 * (max(0, math.cos(math.pi / 2 * s / 640)) * max(0, math.sin(math.pi * v / 1130))) ** 0.5
    ss, vv = np.linspace(-B, B, 19), np.linspace(10, 1120, 18)
    T.sheet(w, lambda v, s: dome(s, v), vv, ss, velvet, skip=lambda i, j: np.linalg.norm(dome((ss[j] + ss[j + 1]) / 2, (vv[i] + vv[i + 1]) / 2)) > 1145, thick=13)
    for k in range(34):                                         # its brass edge, as far as the sky lets it
        for z in (-1, 1):
            p = hinge + S * z * (B + 14) + d * (20 + 34 * k)
            if np.linalg.norm(p) < 1150:
                w.plate(p, nn, d, (30, 24, 32), gold)
    for i in range(9):                                          # the shop's name, in the satin, too worn to read
        s = 34 * (i - 4)
        w.plate(dome(s, 430) + nn * 22, nn, W.unit(d + S * 0.4 * (-1) ** i), (9, 12, 44 if i % 3 else 60), gold)
    w.part = "hinges"
    for z in (-1, 1):
        T.stem(w, [hinge + S * (z * 330 + v) for v in np.linspace(-80, 80, 5)], lambda t: 24, 8, 38, gold, thick=13)
    # bluebells, a whole hillside
    w.part = "bluebells"
    for k in range(64):
        a, r = 2.4 * k + 0.3, 930 + 60 * math.sin(2.7 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) / 1900)
        if max(abs(s), abs(g)) < B + 60 or np.linalg.norm(p) > 1150 or not clear(p + up * 150, 260):
            continue
        o = W.unit(W.tangent_pair(up)[0] * math.cos(k) + W.tangent_pair(up)[1] * math.sin(k))
        h = 210 + 60 * math.sin(4 * k)
        f = lambda t: p + up * h * (t - 0.18 * t ** 4) + o * 90 * t ** 3
        w.rod([f(t) for t in np.linspace(0.03, 1, 8)], 14, 14, h * 0.13, leaf_)
        for i in range(5):                                      # bells hung along the one side
            q = f(0.58 + 0.105 * i) + o * 26 - up * 6
            T.turned(w, q, W.unit(-up + o * 0.35), lambda t: (11 + 9 * t + 13 * t ** 5, 48 * t), 6, 2, velvet, thick=11)
        for z in (-1, 1):
            e = W.unit(np.cross(up, o) * z + up * 1.1)
            w.rod([p + e * v - up * v * v / 420 for v in (12, 60, 110, 160)], 24, 10, 46, leaf_, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "trees"
    for q in range(11):
        a = math.tau * q / 11 + 0.28
        foot = P(1000 * math.cos(a), 0, 1000 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and foot @ G > -500:
            tree(w, foot, 1080, 44, gold, leaf_, q, low=0.6, n=14, L=180)
    w.part = "ground"
    floor(w, leaf_, 460, 0.4, 700)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 260, 1050).tolist(), "target": P(0, -40, 0).tolist(), "fov": 114},
    "claw": {"pos": P(-960, 160, 520).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "low": {"pos": P(120, -430, 1000).tolist(), "target": P(0, -40, 0).tolist(), "fov": 112},
    "above": {"pos": P(480, 880, 470).tolist(), "target": P(0, -60, 0).tolist(), "fov": 110},
}
PARTS = {"nucleus": "Genie", "membrane": "Postroom", "cytoplasm": ("Boxingmatch", "disc"), "sky": "Twilight"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Wisp", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Charge"))]
HIVES = []
