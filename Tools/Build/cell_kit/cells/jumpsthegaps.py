"""A nerve in its wrapping, with the core in one of the gaps: rolled sleeves on either side, cut back in steps, and the cell that wraps them overhead.

A bare nerve is slow. A wrapped one is fast, because the message cannot get out except at the gaps, so it goes from gap to gap in jumps. The wrapping is
one flat arm of one cell, wound round and round until it is all arm.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, hide, limb

KEY = "jumpsthegaps"
SEED = 1327
NAME = "It Jumps the Gaps"
DESCRIPTION = "You have just had a thought about your left foot, and this is it going past. A nerve is wrapped in sleeves, and between one sleeve and the next there is a gap, and the core is sitting in it. A message on bare nerve walks. On this one it cannot get out through the sleeve, so it jumps from gap to gap, faster than a racing car. Each sleeve is one arm of the cell overhead, wrapped round and round and round like a bandage. She does fifty at once. Follow the nerve in under the wrapping, and jump the gap yourself."
ORIGIN = {
    "maker": "a cell that wraps other people's nerves in its own arms",
    "today": "a trail or a tube is as quick at one place as at any other",
    "needs": "a road with gaps: speed that is stored under a sleeve and let go all at once where the sleeve stops",
}
WRAP, NERVE, SPARK = W.TEAMS
UP = W.unit([0.0, 1.0, 0.0])
A = W.unit([0.94, 0.20, -0.28])                                              # along the nerve
V = np.array([0.10, 0.30, 1.0])
V = W.unit(V - A * float(V @ A))                                             # the side cut away, toward the pilot
S = np.cross(A, V)


def out(f):
    return V * math.cos(f) + S * math.sin(f)


def roll(w, s, turns=5, r0=206, gap=52):
    """A sleeve: one sheet wound round the nerve, each turn cut back a step further from the gap and from the open side than the one inside it."""
    for k in range(turns):
        lo, cut = 452 + 82 * k, 0.42 + 0.27 * k
        n = max(8, int((math.tau - 2 * cut) * (r0 + gap * k) / 50))
        for j in range(n):
            f = cut + (math.tau - 2 * cut) * (j + 0.5) / n
            r = r0 + gap * (k + f / math.tau)                                # it never closes: it climbs one step in every turn
            hi = math.sqrt(1150 ** 2 - (r + 20) ** 2)
            m = int((hi - lo) / 58)
            for i in range(m):
                o = out(f)
                w.part = "sleeve"
                w.plate(o * r + A * s * (lo + (hi - lo) * (i + 0.5) / m), W.unit(o - np.cross(A, o) * 0.16), A, ((math.tau - 2 * cut) * r / n * 0.90, 10, (hi - lo) / m * 0.90),
                        W.BLUE if j in (0, n - 1) and k % 2 == 0 else WRAP)
    for k in range(turns):                                                   # the thick lip at the end of each turn
        r, lo, cut = r0 + gap * (k + 0.5), 440 + 82 * k, 0.42 + 0.27 * k
        w.part = "lip"
        w.rod([out(f) * r + A * s * lo for f in np.linspace(cut, math.tau - cut, 60)], 26, 15, 34, W.BLUE, normal=lambda p: W.unit(p - A * float(p @ A)))


def little(w, c, k):
    """Another nerve alongside, with its own sleeves and its own gaps."""
    half = math.sqrt(max(0, 1120 ** 2 - float(c @ c)))
    if half < 200:
        return
    limb(w, [c - A * half, c + A * half], (40, 40), 6, 44, 10, "nerve", NERVE, band=0)
    z = -half + 40 + 170 * ((k * 0.618) % 1)
    while z < half - 90:
        end = min(half - 20, z + 330)
        limb(w, [c + A * z, c + A * end], (74, 92, 92, 74), 9, 40, 9, "sleeve", WRAP, band=4)
        if end + 45 < half:
            for q in range(10):
                o = out(math.tau * q / 10)
                w.part = "spark"
                w.rod([c + A * (end + 45) + o * 66, c + A * (end + 45) + o * 116], 13, 13, 24, SPARK, taper=lambda t: 1.3 - 0.7 * t)
        z = end + 90


def build(w):
    for s in (-1, 1):
        limb(w, [A * s * 432, A * s * 1150], (150, 138, 138), 14, 40, 13, "nerve", NERVE, band=5)
        roll(w, s)
    for r, z in ((470, -120), (500, -40), (500, 40), (470, 120)):            # the gates in the gap, all open at once
        n = 44
        for i in range(n):
            o = out(math.tau * (i + 0.5 * (z > 0)) / n)
            if o @ V > 0.86:                                                 # one side open, to see in
                continue
            w.part = "gate"
            w.plate(o * r + A * z, o, A, (math.tau * r / n * 0.66, 34, 54), SPARK)
    for m in range(9):                                                       # the jump: long bright arcs from this gap toward the next on each side
        f = 0.30 + math.tau * m / 9
        for s in (-1, 1):
            P = [out(f) * (560 + 210 * math.sin(math.pi * min(1, t * 0.62))) + A * s * (30 + 790 * t) for t in np.linspace(0, 1, 26)]
            P = [p for p in P if np.linalg.norm(p) < 1140]
            w.part = "spark"
            w.rod(P, 26, 14, 40, SPARK, normal=out(f), taper=lambda t: 1.35 - 1.0 * t)
    up = W.unit(-V * 0.35 - S * 0.95 if (S @ UP) < 0 else -V * 0.35 + S * 0.95)   # the cell that does the wrapping
    c = up * 905
    hide(w, c, ((up, 0.82), (A, 1.15), (np.cross(up, A), 1.0)), 150, 32, "wrapper", WRAP, 13, lambda q, i: i % 4 == 3)
    posts = [out(f) * r for f, r in ((0.95, 930), (2.0, 900), (3.0, 880), (4.1, 930), (5.35, 940))]
    posts = [p for p in posts if np.linalg.norm(W.unit(p) - up) > 0.45]
    for k, p in enumerate(posts):
        little(w, p, k)
        z = (-1) ** k * 260
        limb(w, bend([c + W.unit(p - c) * 130, (c + p) * 0.5 * (1.0 + 0.25 * (np.linalg.norm(c + p) < 1100)) + A * z * 0.6, p + W.unit(c - p) * 100 + A * z]), (34, 22, 18, 26), 5, 34, 9, "arm", WRAP, band=0)
    for s in (-1, 1):
        limb(w, bend([c + A * s * 150, up * 780 + A * s * 420, up * 500 + A * s * 700]), (46, 32, 30, 44), 7, 34, 9, "arm", WRAP, band=0)
    e = setting.Empty(w, V, 300)
    for k, p in enumerate(e.places(36, 40, 120)):                            # what the gates let in
        d = W.unit(np.array([math.sin(3 * k), math.cos(2 * k), math.sin(5 * k)]))
        x, y = W.tangent_pair(d)
        ball(w, p, ((d, 1.0), (x, 1.0), (y, 1.0)), 19, 12, "salt", SPARK if k % 3 else NERVE, lambda q: False, 11)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "gate", "lip", "sleeve", "nerve", "wrapper", "arm", "spark", "salt")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "gap": eye(V * 1140, A * 0, 112),
    "along": eye(A * 700 + V * 860, A * -60, 104),
    "sleeve": eye(-A * 160 + V * 900, -A * 640, 96),
    "over": eye(-V * 1000 + A * 420, A * 40, 104),
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Neurons", "cytoplasm": ("Solution", "streams"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bamboo", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Mass"), ("Kangaroo", "Space"), ("Squirrel", "Time"), ("Eel", "Charge"))]
HIVES = []
