"""One stick of cinnamon, a sheet of bark that rolled itself up as it dried, with the core in the middle of the roll and two turns of corridor to get to it.

It was only lying down for a minute.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cinnamon"
SEED = 2999
NAME = "On Everything Since October"
DESCRIPTION = "It was the outside of a tree. Then somebody came along with a small curved knife and undid it, and laid it in the sun, and it felt a bit exposed. So it curled up. It curled up and it curled up until there was nothing showing, and it thought, there, that is that. It was in a jar for a while. And then one October somebody put some on a bun. Now it is on the coffee and in the candles, and it is in the soap, and there is a cushion that smells of it, and a car, and by the second week of January nobody can so much as look at it. Fly in at the loose edge and follow it round, and round again, to the core. Straight out through the end. Do not breathe in sharply."
ORIGIN = {
    "maker": "a wet hillside, a small curved knife, and an afternoon of sun",
    "today": "a prism stays where it was laid",
    "needs": "a sheet of prisms that rolls up on itself as it dries out, and makes a corridor of what was a wall",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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


def quill(w, c, k, ax, x, bark, inner, r0, r1, turns, half, big=True, start=0.0):
    """A sheet rolled up along `ax`, from r0 in the middle to r1 at the loose edge."""
    y = np.cross(ax, x)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1106 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1106)
    T_ = turns * math.tau
    rad = lambda a: r0 + (r1 - r0) * a / T_
    # even steps along the roll, not round it
    A, a = [0.0], 0.0
    step = 74 if big else 260
    while a < T_:
        a = min(T_, a + step / rad(a))
        A.append(a)
    nh = int(2 * half / (62 if big else 440)) + 1
    H = np.linspace(-half, half, nh + 1)
    f = lambda a, h, m=0.0: c + ((x * math.cos(a + start) + y * math.sin(a + start)) * (rad(a) + m) + ax * h * (1 + 0.05 * math.sin(3.1 * a + (1 if h > 0 else 4)))) * k
    part = w.part
    w.part = part + " bark"
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    n = len(A) - 1
    T.sheet(w, f, A, H, (lambda i, j: inner if i % 5 == 2 or i >= n - 1 or (i * 3 + j) % 17 == 0 else bark) if big else bark, thick=16 if big else 11,
            skip=lambda i, j: not ok(f(mid(A, i), mid(H, j))) or (big and ((j in (0, nh - 1) and (i * 5) % 7 < 3) or (i % 5 == 0 and (j + i) % 9 > 1))))   # split along the grain
    if big:
        w.part = part + " ends"                                 # the cut edge, both ends, one line all the way in
        for z in (-1, 1):
            run = []
            for a in list(np.linspace(0, T_, 260)) + [None]:
                p = None if a is None else f(a, z * (half + 22))
                if p is not None and ok(p) and np.linalg.norm(p) < 1094:
                    run.append(p)
                else:
                    if len(run) > 3:
                        w.rod(W.resample(run, 34), 30, 24, 33, inner, normal=ax)
                    run = []
    w.part = part


def build(w):
    leaf_, inner, bark = W.TEAMS
    ax = W.unit(G * 0.84 + S * 0.46 + U * 0.28)
    x = W.unit(U - ax * (U @ ax)); y = np.cross(ax, x)
    w.part = "great"
    quill(w, U * 0, 1.0, ax, x, bark, inner, 486, 850, 2.15, 610, start=2.2)
    w.part = "others"                                           # a few more, tied up with string and not
    for q, (s, u, g) in enumerate(((-690, 420, 420), (760, 380, 360), (-820, -120, -140), (860, -160, -200), (-520, 640, -480), (480, 720, -430))):
        c = P(s, u, g)
        if not clear(c, 300) or not 690 < np.linalg.norm(c) < 950:
            continue
        a2 = W.unit(S * math.sin(2.2 * q + 0.4) + G * math.cos(2.2 * q + 0.4) + 0.45 * U * math.sin(3 * q))
        quill(w, c, 0.16, a2, T.round_about(a2, q), bark, inner, 230, 480, 1.7, 900, big=False, start=q)
    w.part = "bundle"
    for q, (s, g) in enumerate(((-520, 560), (520, 560), (-760, -420), (720, -420))):
        b = P(s, land(s, g) + 60, g)
        a2 = T.round_about(U, 0.8 * q + 0.3)
        o = np.cross(U, a2)
        if not clear(b, 260):
            continue
        for m, (e, h) in enumerate(((-88, 0), (0, 0), (88, 0), (-44, 78), (44, 78))):
            quill(w, b + o * e + U * h, 0.082, a2, T.round_about(a2, m), bark, inner, 260, 460, 1.2, 1750, big=False, start=m)
        ring = [b + o * 165 * math.cos(a) + U * (40 + 118 * math.sin(a)) for a in np.linspace(0, math.tau, 25)]
        for z in (-46, 46):
            w.rod([p + a2 * z for p in ring], 12, 11, 40, inner)
    w.part = "strips"                                           # still to curl, and hanging to think about it
    for q, (s, u, g) in enumerate(((-420, 900, 260), (560, 860, 120), (-900, 420, 180), (930, 320, 120), (-60, 960, -380))):
        d = W.unit(S * math.cos(1.3 * q) + G * math.sin(1.3 * q))
        pts = [P(s, u, g)]
        a = 0.4
        for i in range(16):
            a += 0.10 + 0.045 * i
            pts.append(pts[-1] + (d * math.cos(a) - U * math.sin(a)) * 46)
        pts = [p for p in pts if 560 < np.linalg.norm(p) < 1090 and clear(p, 240)]
        if len(pts) > 6:
            w.rod(W.resample(pts, 34), 104, 13, 33, bark)
    w.part = "leaves"                                           # with three lines on every one
    for i in range(34):
        a = i * W.GOLDEN
        u = 760 - 46 * i
        r = math.sqrt(max(0.0, 985 ** 2 - u * u))
        c = P(r * math.cos(a), u, r * math.sin(a))
        if not clear(c, 300) or c @ U < land(c @ S, c @ G) + 40:
            continue
        d = W.unit(np.cross(c, U) * (1 if i % 2 else -1) - U * 330 + 0.2 * c)
        T.leaf(w, c - d * 90, d, W.unit(-c), 210, 96, leaf_, fold=0.10, thick=12)
        s_ = W.unit(np.cross(d, c))
        for z in (-0.22, 0, 0.22):
            w.rod([c - d * 70 + s_ * z * 40 - W.unit(c) * 20, c + s_ * z * 130 - W.unit(c) * 24, c + d * 96 + s_ * z * 40 - W.unit(c) * 20], 11, 10, 82, inner)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, inner, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(330, 210, 1050).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1020, 330, 330).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(480, 920, 460).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -420, 880).tolist(), "target": P(0, 70, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Meander", "membrane": "Veins", "cytoplasm": ("Spice", "layers"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Wisp", "Time"), ("Beetle", "Space"), ("Butterfly", "Charge"), ("Ant", "Charge"), ("Beetle", "Mass"))]
HIVES = []
