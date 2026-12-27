"""One old man cactus, a column buried in its own white hair to the ground, parted a little in front, where the core looks out.

He can see perfectly well.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "oldmancactus"
SEED = 3313
NAME = "He Can See Perfectly Well"
DESCRIPTION = "He is about twenty feet high and he is in the hills in Mexico, in the full sun, and he is entirely covered in hair. It is long, it is white, it starts at the top and it goes all the way down. It keeps the sun off. It keeps the frost off, too. People come up the hill and they look at him and they always say the same thing. They say, how does he see. And they walk round the back, and it is just the same round there, and they come round to the front again, supposing that it was the front. He can see perfectly well. There is a place where it parts, about half way up, and there is something bright in there, and it has been following you since you got out of the car. He has got one red flower that he wears on the one side. He is two hundred years old. He had a haircut booked. Fly in where it parts, round the light, up behind the fringe, and out under the flower. Do not offer him a comb."
ORIGIN = {
    "maker": "a hot hill, a cold night, and two hundred years without a mirror",
    "today": "a flora lets its spines grow to a point, and keeps off whatever comes near",
    "needs": "a flora whose spines go soft and long and never stop, so that it may live inside them",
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


def build(w):
    leaf_, flower_, hair = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def r_at(y):                                                # the column inside
        return 500 if y < 420 else 500 * math.sqrt(max(0.0, 1 - ((y - 420) / 470) ** 2))
    w.part = "great column"                                     # ribbed, and only seen through the hair
    n, m = 40, 22
    A = np.linspace(0, math.tau, n + 1); Y = np.linspace(-760, 870, m + 1)
    f = lambda a, y: P((r_at(y) + 22 * math.cos(10 * a)) * math.cos(a), y, (r_at(y) + 22 * math.cos(10 * a)) * math.sin(a))
    front = lambda a, h: abs((a - math.pi / 2 + math.pi) % math.tau - math.pi) < h
    T.sheet(w, f, A, Y, leaf_, thick=11, skip=lambda i, j: (front(mid(A, i), 0.95) and -330 < mid(Y, j) < 400) or i % 4 == 0 or not ok(f(mid(A, i), mid(Y, j))))
    w.part = "great hair"
    for tier, (y0, L, out, k) in enumerate(((880, 760, 70, 40), (640, 900, 120, 46), (300, 900, 170, 48), (-60, 820, 210, 50))):
        for i in range(k):
            a = math.tau * (i + 0.5 * (tier % 2)) / k
            dv = (a - math.pi / 2 + math.pi) % math.tau - math.pi
            fr = abs(dv) < 0.62
            if fr and tier in (1, 2):                           # where it parts, held back on both sides
                a = math.pi / 2 + math.copysign(0.60 + 0.35 * abs(dv), dv if dv else 1)
            o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
            l_ = L * (0.86 + 0.14 * math.sin(3.7 * i + tier)) * (0.36 if tier == 0 and fr else 1)
            run = []
            for t in np.linspace(0, 1, 14):
                y = y0 - l_ * t
                rr = max(r_at(y), 60 if y > 860 else 0) + 26 + out * math.sin(math.pi / 2 * min(1, 1.6 * t)) + 40 * t * t
                run.append(o * rr + U * y + sd * (26 * math.sin(4.2 * t + i * 0.9) + (90 * math.sin(math.pi * t) * math.copysign(1, dv) * (-1) if fr and tier in (1, 2) else 0)))
            run = [p for p in W.resample(run, 54) if ok(p) and p @ U > land(p @ S, p @ G) + 26]
            if len(run) > 2:
                w.rod(run, 40, 13, 51, hair, normal=o)
    w.part = "great eyebrows"                                   # well, tufts
    for z in (-1, 1):
        for q in range(7):
            b = P(z * (90 + 46 * q), 470 + 34 * math.sin(math.pi * q / 6), math.sqrt(max(0, 640 ** 2 - (90 + 46 * q) ** 2)))
            d = W.unit(U * 0.9 + S * z * (0.2 + 0.13 * q) + G * 0.5)
            if ok(b + d * 150):
                w.rod([b, b + d * 80, b + d * 150 + G * 26], 26, 15, 50, hair, normal=G)
    w.part = "great flower"                                     # worn on the one side
    c = P(330, 860, 230); ax = W.unit(c + G * 260 + S * 100)
    for r_, el, L, k in ((36, 0.35, 230, 11), (30, 0.95, 190, 9)):
        for j in range(k):
            o = T.round_about(ax, math.tau * j / k + el)
            d = W.unit(o + el * ax)
            if ok(c + o * r_ + d * L):
                T.leaf(w, c + o * r_, d, ax, L, 66, flower_, fold=0.15, thick=12)
    T.turned(w, c + ax * 20, ax, lambda v: (40 * math.sin(math.pi * (0.2 + 0.7 * v)), 120 * v), 8, 4, leaf_, thick=12)
    # younger ones, on the hill, who have only got as far as a fringe
    for q, (s, g, h) in enumerate(((-820, 180, 520), (840, 140, 460), (-800, -330, 700), (790, -400, 640), (-430, -800, 760), (400, -830, 700), (0, -940, 620), (-640, 620, 260), (660, 600, 230))):
        lo = land(s, g); c = P(s, lo, g) * 0.965; R = 58 + 0.06 * h
        if not clear(c + U * h * 0.6, 340):
            continue
        w.part = "younger"
        ax = W.unit(U - 0.10 * W.unit(P(s, 0, g)))
        lean = lambda y: c + ax * y
        T.turned(w, c + ax * 40, ax, lambda v, R=R, h=h: (R * math.sqrt(max(0.02, 1 - max(0, (v - 0.82) / 0.18) ** 2)), h * v), 9, max(5, int(h / 80)), leaf_, thick=11)
        w.part = "younger hair"
        for t0 in (0.99, 0.72, 0.46):
            for j in range(11):
                o = T.round_about(ax, math.tau * j / 11 + 3 * t0)
                run = [lean(40 + h * t0 - 0.38 * h * t) + o * (R * (0.6 if t == 0 and t0 > 0.9 else 1) + 26 + 26 * t) for t in (0, 0.33, 0.66, 1)]
                run = [p for p in run if ok(p)]
                if len(run) > 2:
                    w.rod(W.resample(run, 48), 26, 11, 45, hair, normal=o)
        if q % 2 == 0:
            w.part = "younger flowers"
            tp = c + ax * (h + 70)
            for j in range(6):
                o = T.round_about(ax, math.tau * j / 6)
                if ok(tp + o * 80):
                    T.leaf(w, tp + o * 14, W.unit(o + 0.5 * ax), ax, 100, 36, flower_, fold=0.1, thick=11)
    w.part = "stones"
    for i in range(130):
        a, r = i * W.GOLDEN + 0.5, 1000 * math.sqrt((i + 0.5) / 130)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 52, g)
        if np.linalg.norm(p) < 1105 and clear(p, 210):
            w.plate(p, U, T.round_about(U, 2 * i), (50 + 20 * (i % 3), 34, 60), flower_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great flower", "great eyebrows", "great hair")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 60, 1114).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 220, 680).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 830, 500).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -470, 940).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Tuft", "membrane": "Cactusrow", "cytoplasm": ("Drought", "layers"), "sky": "Glasshouse"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Echidna", "Time"), ("Ant", "Charge"), ("Beetle", "Mass"), ("Wisp", "Time"), ("Nightjar", "Space"), ("Wisp", "Mass"))]
HIVES = []
