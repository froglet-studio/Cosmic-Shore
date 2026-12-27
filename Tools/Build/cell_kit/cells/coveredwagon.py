"""A wagon that stopped for the night on the way to somewhere, by a stream, under some trees.

In the morning they had a look round and decided that this was it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "coveredwagon"
SEED = 1493
NAME = "This Will Do"
DESCRIPTION = "They were going all the way to the coast, and then somebody said this will do. The wheels have not turned since, and the grass is up to the axles. The core rides under the canvas where the beds were. Fly in at the back between the flaps, under the hoops and round it, out over the driver's board, and home through the spokes."
ORIGIN = {
    "maker": "a family of seven and two oxen",
    "today": "whatever drifts in the HyperSea goes on drifting",
    "needs": "a living flora that waits for a traveller to stop, and then sees to it that they stay",
}
U = W.unit(np.array([0.06, 0.99, 0.05]))
G = W.unit(np.array([0.84, 0.0, 0.54]) - U * (np.array([0.84, 0.0, 0.54]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


SIDE = 500.0


def canvas(s, a, r=0.0):
    """The bonnet: `a` over from the near side (0) to the far (pi); it flares and leans out at both ends."""
    e = abs(s / 800) ** 3
    sag = 15 * math.cos(s / 800 * math.pi * 4)
    rise = 760 + 50 * e + r + sag
    return P(s * (1 + 0.10 * math.sin(a) * e), -130 + rise * math.sin(a) ** 0.80, (SIDE + 40 * math.sin(a) + r + 20 * e) * math.copysign(abs(math.cos(a)) ** 0.80, math.cos(a)))


def build(w):
    grass, wood, cloth = W.TEAMS
    ss, aa = np.linspace(-800, 800, 31), np.linspace(0, math.pi, 27)
    tears = [(330, 1.15, 105), (-420, 2.05, 120), (120, 2.55, 80)]
    w.part = "canvas"
    patch = lambda i, j: 6 <= i <= 8 and 5 <= j <= 7 or 20 <= i <= 22 and 17 <= j <= 18 or 15 <= i <= 16 and 9 <= j <= 11
    T.sheet(w, lambda a, s: canvas(s, a), aa, ss, lambda j, i: grass if patch(i, j) else cloth, thick=13, fill=0.95,
            skip=lambda j, i: any(math.hypot((ss[i] + ss[i + 1]) / 2 - s, (aa[j] - a) * 600) < q for s, a, q in tears))
    w.part = "hoop"
    for s in np.linspace(-800, 800, 6):
        w.rod(W.resample([canvas(s, a, 26 if abs(s) > 700 else -26) for a in np.linspace(0, math.pi, 90)], 52), 40, 24, 52, wood)
    w.part = "flap"                                             # tied back at the tail
    for z in (-1, 1):
        f = lambda t, x: P(-815 - 30 * math.sin(x * 9), 520 - 640 * t, z * (30 + 400 * t ** 0.6 + (90 - 60 * math.sin(math.pi * t)) * x))
        T.sheet(w, f, np.linspace(0, 1, 11), np.linspace(0, 1, 4), cloth, thick=12)
        w.plate(P(-842, -10, z * 430), S, G, (30, 16, 130), wood)
    # the bed: planks, a tail board let down on its chains, a board to sit on
    w.part = "bed"
    for z in (-1, 1):
        T.sheet(w, lambda v, s: P(s, v, z * (SIDE + 24 + 0.10 * (v + 480))), np.linspace(-500, -150, 6), np.linspace(-800, 800, 21), lambda i, j: cloth if i == 2 and 5 < j < 14 else wood, thick=19, fill=0.93, skip=lambda i, j: i == 1 and j in (3, 16))
        for s in np.linspace(-740, 740, 6):
            w.plate(P(s, -320, z * (SIDE + 58)), G, U, (40, 26, 350), wood)
    T.sheet(w, lambda s, g: P(s, -515, g), np.linspace(-800, 800, 17), np.linspace(-490, 490, 11), wood, thick=19, fill=0.92, skip=lambda i, j: (i, j) in {(3, 4), (4, 4), (9, 7), (10, 7), (12, 2), (7, 1)})
    T.sheet(w, lambda t, g: P(815 + 40 * t, -500 + 300 * t, g), np.linspace(0, 1, 5), np.linspace(-490, 490, 11), wood, thick=19)
    T.sheet(w, lambda t, g: P(-825 - 160 * t, -510 - 190 * t, g), np.linspace(0, 1, 5), np.linspace(-450, 450, 10), wood, thick=19)
    T.sheet(w, lambda t, g: P(800 + 130 * t, -90, g), np.linspace(0, 1, 3), np.linspace(-430, 430, 10), cloth, thick=22)
    for z in (-1, 1):
        w.rod(W.resample([P(-830, -200, z * 470), P(-965, -650, z * 440)], 34), 12, 12, 34, cloth)
    # wheels, two large and two larger, sunk to the axle
    w.part = "wheel"
    for s, r in ((-430, 238), (440, 206)):
        for z in (-1, 1):
            c = P(s, -565, z * 612)
            w.ring(c, G, r, 40, 46, int(r / 8.4), wood, face="out")
            w.ring(c, G, r + 28, 12, 50, int(r / 8), cloth, face="out")
            w.ring(c, G, 40, 34, 86, 9, cloth, face="out")
            for q in range(10):
                o = T.round_about(G, q * math.tau / 10 + s)
                w.rod([c + o * x for x in np.linspace(64, r - 30, 5)], 24, 24, (r - 94) / 4.4, wood)
        w.rod([P(s, -565, g) for g in np.linspace(-590, 590, 22)], 44, 44, 52, wood)
    w.part = "tongue"
    w.rod(W.resample([P(480, -590, 0), P(800, -640, 0), P(960, -590, 0)], 50), 48, 40, 50, wood)
    w.rod([P(900, -600, g) for g in np.linspace(-250, 250, 11)], 40, 34, 48, wood)
    # what hangs on the outside: a water barrel, a lantern, a pan
    w.part = "barrel"
    T.turned(w, P(60, -330, 640), U, lambda v: (92 + 26 * math.sin(math.pi * v), 260 * (v - 0.5)), 13, 7, lambda i, j: cloth if j in (1, 5) else wood, thick=14)
    w.ring(P(60, -200, 640), U, 44, 74, 14, 7, wood, face="axis")
    w.part = "lantern"
    c = canvas(800, 0.9, 60) + S * 40 - U * 110
    w.rod([c + U * (60 + 30 * x) for x in range(4)], 9, 9, 28, wood)
    T.turned(w, c, U, lambda v: (float(np.interp(v, [0, .12, .85, 1], [26, 46, 46, 12])), 116 * (v - 0.5)), 8, 6, lambda i, j: wood if j in (0, 5) else cloth, thick=10, skip=lambda i, j: 1 <= j <= 4 and i % 2)
    # morning glory over the hoops, from the near front wheel
    w.part = "vine"
    for k, (a0, s0, s1) in enumerate(((0.0, 520, -260), (math.pi, -500, 200), (0.0, -640, -760))):
        z = 1 if a0 == 0 else -1
        pts = [P(s0, -600 + 90 * q, z * 578) for q in range(5)] + [canvas(s0 + (s1 - s0) * t, a0 + z * 1.9 * t, 40 + 10 * math.sin(9 * t)) for t in np.linspace(0, 1, 30)]
        path = W.resample([p for p in pts if np.linalg.norm(p) < 1130], 38)
        w.rod(path, 17, 17, 38, grass)
        for i in range(1, len(path) - 1):
            t = W.unit(path[i + 1] - path[i])
            o = W.unit(P(0, max(0, path[i] @ U + 130), path[i] @ G * 1.4))
            h = W.unit(np.cross(o, t) * (-1) ** i + o * 0.45)
            T.leaf(w, path[i] + h * 14 + o * 8, h, W.unit(o - h * 0.3), 66, 54, grass, fold=0.25, thick=9)
            if i % 5 == 3:
                e = W.unit(o + U * 0.2)
                T.turned(w, path[i] + e * 70, e, lambda v: (12 + 50 * v ** 1.6, 80 * (v - 0.4)), 7, 3, wood, thick=9)
    # the trees that were saplings then, and the prairie
    w.part = "tree"
    rng = np.random.default_rng(SEED)
    placed = []
    k = m = 0
    while m < 13 and k < 500:
        a = k * W.GOLDEN
        r = 930 + 90 * ((k * 0.7549) % 1)
        k += 1
        p = P(r * math.cos(a), 0, r * math.sin(a))
        if any(np.linalg.norm(p - q) < 300 for q in placed) or not all(np.linalg.norm(p - np.array(z["pos"]) + U * (np.array(z["pos"]) @ U)) > 560 for z in SHOTS.values()) or abs(p @ G) < 380:
            continue
        placed.append(p)
        m += 1
        half = math.sqrt(1125 ** 2 - (r + 40) ** 2)
        pts = [p + U * v - W.unit(p) * 130 * ((v + half) / (2 * half)) ** 2 + T.round_about(U, m) * 40 * math.sin(3 * v / half) for v in np.linspace(-half, half, 14)]
        path = W.resample(pts, 54)
        w.rod(path, 44, 36, 54, wood, taper=lambda t: 1.2 - 0.8 * t)
        for i in range(len(path) // 3, len(path)):
            for q in range(4):
                h = W.unit(T.round_about(U, q * 1.57 + i * 0.9) + U * 0.25)
                L = 150 * math.sin(math.pi * (0.2 + 0.7 * i / len(path)))
                c = path[i] + h * L
                if np.linalg.norm(c) < 1130 and clear(c, 400):
                    T.leaf(w, path[i] + h * 26, h, W.unit(U - h * 0.3), L, L * 0.55, grass, fold=0.3, thick=11)
    w.part = "grass"
    for k in range(430):
        a, r = k * W.GOLDEN, 150 + 800 * math.sqrt((k + 0.5) / 430)
        s, g = r * math.cos(a), r * math.sin(a)
        lo = -min(860 + 20 * math.sin(s / 120), math.sqrt(1135 ** 2 - r * r))
        H = 150 + 130 * abs(math.sin(k * 1.9)) + 60 * (r > 640)
        if abs(g) < 470 and abs(s) < 790:
            H = min(H, 190)
        o = S * 0.32 + T.round_about(U, k) * 0.14
        pts = [P(s, lo, g) + U * H * t + o * H * t * t for t in np.linspace(0, 1, 4)]
        if not clear(pts[-1], 230):
            continue
        w.rod(pts, 22, 9, H / 3.4, grass, taper=lambda t: 1.3 - 0.8 * t)
        if k % 6 == 0:
            w.plate(pts[-1] + U * 26, o, W.unit(U + o), (20, 20, 62), cloth)
        if k % 60 == 0 and r > 500:
            w.sow(P(s, lo + 10, g), U, W.BED)
    w.part = "bird"
    for s, z in ((-180, 1), (-90, -1), (260, 1)):
        bird(w, canvas(s, math.pi / 2, 74), G * z, U, 104, wood, grass, -0.6)
    for d in T.spread(14, 157, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(1000, 130, 470).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "tail": {"pos": P(-1110, 90, 210).tolist(), "target": P(0, 0, 0).tolist(), "fov": 104},
    "inside": {"pos": P(690, 250, -230).tolist(), "target": P(-200, 0, 40).tolist(), "fov": 108},
    "above": {"pos": P(-420, 960, 430).tolist(), "target": P(0, 60, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Wagontrain", "membrane": "Rails", "cytoplasm": ("Reared", "layers"), "sky": "Hadathought"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "FallFern", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Mass"), ("Hummingbird", "Charge"), ("Beetle", "Mass"), ("Wisp", "Space"), ("LeafInsect", "Mass"))]
HIVES = []
