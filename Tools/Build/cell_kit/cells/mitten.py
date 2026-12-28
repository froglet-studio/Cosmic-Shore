"""One mitten, hung on a twig at the side of the path by whoever found it.

It is what people do in a wood in winter: they put it where it can be seen, and it stays there until spring.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "mitten"
SEED = 1319
NAME = "The Lost Mitten"
DESCRIPTION = "It was dropped on the path, and whoever found it hung it on a spruce where it would be seen. Nobody came. It is still warm, with the core inside, and so is everybody small. Fly up in at the cuff, round the core in the lamplight of the wool, and out along the thumb, where a stitch went and the rest followed."
ORIGIN = {
    "maker": "a grandmother, and then a stranger",
    "today": "a dead flora keeps nobody warm",
    "needs": "a dead flora that small fauna will share, though any two of them meeting outside it would not",
}
U = W.unit(np.array([0.16, 0.98, 0.1]))
G = W.unit(np.array([-0.42, 0.0, 0.91]) - U * (np.array([-0.42, 0.0, 0.91]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



CUFF, TIP = -700.0, 890.0


def hand(a, t, r=0.0):
    """`a` from the front (G) toward the thumb (S), t 0 at the cuff to 1 at the finger end."""
    k = float(np.interp(t, [0, 0.10, 0.17, 0.24, 0.38, 0.50, 0.70, 0.84, 0.93, 0.98, 1.0], [500, 430, 395, 450, 545, 570, 545, 440, 300, 170, 60])) + r
    lean = 70 * t * t
    return P(1.02 * k * math.sin(a) - lean, CUFF + (TIP - CUFF) * t, 0.90 * k * math.cos(a) + 40 * math.sin(math.pi * t))


ROWS, COLS = 40, 72


def pattern(i, j):
    """The chart she knitted from: bands of peaks, a row of firs, a row of stars. 0 ground, 1 dark, 2 light."""
    if j < 9:
        return 1 if j in (2, 3, 6) else 2 if j in (1, 4, 7) else 0
    if j in (11, 36):
        return 1 if i % 2 else 0
    q = (i + 6) % 12
    if 13 <= j <= 21:                                           # firs
        return 1 if abs(q - 6) <= (0, 0, 4, 3, 2, 3, 2, 1, 0)[j - 13] else 0
    if j in (22, 32):
        return 2 if i % 2 else 0
    if 23 <= j <= 31:                                           # an eight-pointed star
        x, y = abs(q - 6), abs(j - 27)
        return 2 if (x == y and x < 5) or (min(x, y) == 0 and max(x, y) < 5) or x + y < 3 else 0
    return 0


def build(w):
    wool, dark, light = W.TEAMS
    team = (dark, light, light)
    gone = lambda a, t: ((a - 4.45) / 0.30) ** 2 + ((t - 0.56) / 0.10) ** 2 < 1 + 0.3 * math.sin(6 * a + 30 * t)
    w.part = "wool"
    for j in range(ROWS):
        t0, t1 = j / ROWS, (j + 1) / ROWS
        for i in range(COLS):
            a0, a1 = i * math.tau / COLS, (i + 1) * math.tau / COLS
            a, t = (a0 + a1) / 2, (t0 + t1) / 2
            if gone(a, t) or ((a - math.pi / 2) / 0.27) ** 2 + ((t - 0.385) / 0.095) ** 2 < 1:
                continue
            c = hand(a, t)
            x, y = hand(a1, t) - hand(a0, t), hand(a, t1) - hand(a, t0)
            n = W.unit(np.cross(y, x))
            n = n if n @ (c - U * (c @ U)) >= 0 or t > 0.95 else -n
            wide = np.linalg.norm(x)
            if wide < 14:
                continue
            col = team[pattern(i, j)]
            if j < 9:                                           # the cuff is ribbed: one stave in two stands proud
                w.plate(c + n * (13 if i % 2 else -9), n, y, (wide * 0.86, 13, np.linalg.norm(y) * 0.95), col)
                continue
            # a stitch: every other column a little proud, so the wool runs in ribs of light
            w.plate(c + n * (5 if i % 2 else -5), n, y, (wide * 0.94, 13, np.linalg.norm(y) * 0.95), col)
    w.part = "thumb"
    line = lambda t: P(440 + 440 * t ** 0.8, -150 + 720 * t, 30)
    path = [line(t) for t in np.linspace(0, 1, 14)]
    T.stem(w, path, lambda t: 182 * math.sqrt(max(0.0, 1 - max(0, (t - 0.62) / 0.40) ** 2)) + 8, 16, 38, lambda k, i: wool if k % 6 == 99 else light if k % 6 == 5 and i % 2 or k % 6 == 2 else dark, thick=13, fill=0.90, skip=lambda t, a, k, i: k >= 14 or k == 13 and i % 3 == 0)
    w.part = "loose"                                            # where the stitch went: the end of the wool, still kinked
    e = line(0.97)
    f = lambda t: e + S * (60 + 90 * math.sin(3 * t)) + G * (300 * t + 24 * math.sin(60 * t)) + U * (30 - 900 * t ** 1.4 + 26 * math.cos(60 * t))
    pts = inside([f(t) for t in np.linspace(0, 1, 170)])
    w.rod(W.resample(pts, 24), 13, 13, 24, dark)
    w.part = "edge"
    for q in range(26):                                         # loops round the hole
        b = q * math.tau / 26
        c = hand(4.45 + 0.33 * math.cos(b), 0.56 + 0.115 * math.sin(b), 12)
        o = W.unit(hand(4.45, 0.56) - c)
        w.plate(c + o * 18, W.unit(c - U * (c @ U)), W.unit(o + 0.5 * math.sin(q * 2.2) * U), (12, 12, 58), light)
    # the lining: a warm glow of fleece at the cuff
    w.part = "fleece"
    for k in range(120):
        a = k * math.tau / 120
        c = hand(a, 0.012, -14 + 26 * (k % 2))
        o = W.unit(c - U * (c @ U))
        h = W.unit(-U + o * (0.7 * math.sin(k * 1.7)))
        w.plate(c + h * 34, o, h, (30, 20, 76), light)
    # the string that joined it to the other one
    w.part = "string"
    g = lambda t: hand(-0.6, 0.02, 20) + P(-220 * t - 190 * t * t, -120 * math.sin(math.pi * t) - 60 * t, 180 * math.sin(2.6 * t))
    pts = inside([g(t) for t in np.linspace(0, 1, 40)])
    for z in (0, math.pi):
        w.rod(W.resample([p + 13 * (U * math.cos(k * 0.75 + z) + G * math.sin(k * 0.75 + z)) for k, p in enumerate(W.resample(pts, 20))], 20), 12, 12, 24, wool if z else light)
    # the spruce it hangs on: a trunk behind, and the twig that goes in at the cuff
    w.part = "spruce"
    tr = [P(-210 + 60 * math.sin(v / 500), v, -770 - 40 * math.cos(v / 700)) for v in np.linspace(-830, 830, 34)]
    T.stem(w, inside(tr), lambda t: 104 - 48 * t, 10, 58, wool, thick=16, furrow=0.12, stagger=0.5)
    k = 0
    for v in np.linspace(-700, 780, 11):
        foot = P(-210 + 60 * math.sin(v / 500), v, -770 - 40 * math.cos(v / 700))
        for q in range(5):
            b = k * W.GOLDEN
            k += 1
            o = S * math.cos(b) + G * math.sin(b)
            if o @ G > 0.25:
                continue
            L = (430 - 0.20 * (v + 700)) * (1.0 if abs(o @ S) > 0.6 else 0.6)
            pts = [foot + o * (70 + L * t) + U * (50 * t - 190 * t * t) for t in np.linspace(0, 1, 10)]
            pts = [p for p in pts if np.linalg.norm(p) < 1135 and abs((p @ S)) < 1100]
            if len(pts) < 3:
                continue
            pts = W.resample(pts, 46)
            w.rod(pts, 20, 16, 46, wool)
            for m in range(1, len(pts)):
                go = W.unit(pts[m] - pts[m - 1])
                sd = W.unit(np.cross(U, go))
                for z in (-1, 1):
                    h = W.unit(go * 0.7 + sd * z - U * 0.3)
                    w.plate(pts[m] + h * 38, np.cross(h, go), h, (26, 14, 74), wool)
                if m % 2:                                       # and the snow that lies on it
                    w.plate(pts[m] + U * 21, U, go, (60, 16, 50), light)
    w.part = "twig"
    pts = inside([P(-200 + 330 * t, -590 - 210 * math.sin(math.pi * 0.62 * t) + 150 * t * t, -690 + 830 * t) for t in np.linspace(0, 1, 26)])
    w.rod(W.resample(pts, 46), 46, 46, 46, wool, taper=lambda t: 1.2 - 0.6 * t)
    # who has moved in: faces at the cuff, at the hole and one on the thumb
    w.part = "guest"
    for c, look in ((hand(0.35, 0.0, -70) - U * 40, G - U * 0.7), (hand(-0.55, 0.0, -70) - U * 34, G * 0.8 - S * 0.5 - U * 0.7), (hand(4.45, 0.52, 10), None), (hand(4.62, 0.60, 8), None)):
        look = W.unit(c - U * (c @ U)) if look is None else W.unit(look)
        up = W.unit(U - look * (U @ look))
        sd = np.cross(up, look)
        T.turned(w, c, look, lambda v: (74 * math.sin(math.pi * (0.10 + 0.86 * v)) ** 0.7 * (1 - 0.30 * v), -70 + 160 * v), 10, 6, dark, thick=11)
        for z in (-1, 1):
            T.turned(w, c + up * 62 + sd * z * 48 - look * 10, look, lambda v: (34 * math.sin(math.pi * (0.15 + 0.8 * v)), 18 * v), 8, 2, light, thick=9)
            w.plate(c + look * 52 + up * 26 + sd * z * 34, look, up, (17, 14, 17), light)
            for q in range(3):
                h = W.unit(sd * z + look * 0.25 + up * (0.3 * (q - 1)))
                w.plate(c + look * 84 + h * 58, up, h, (6, 6, 82), light)
        w.plate(c + look * 98, look, up, (20, 18, 20), wool)
    # the ground: drifts, small firs with their loads, and a line of prints going away
    w.part = "drift"
    for k in range(250):
        a = k * W.GOLDEN
        r = 640 * math.sqrt((k + 0.5) / 250)
        s, g_ = r * math.cos(a), r * math.sin(a)
        step = abs(s - 70 * math.sin(g_ / 160) - (45 if int((g_ + 700) // 90) % 2 else -45)) < 30 and g_ > -100
        w.plate(P(s, -955 + 30 * math.sin(s / 150) + 24 * math.cos(g_ / 120) - 26 * step, g_), W.unit(U - S * 0.2 * math.cos(s / 150) + G * 0.2 * math.sin(g_ / 120)), T.round_about(U, a), (62, 16, 70), wool if step else light)
    w.part = "fir"
    for k in range(17):
        a = k * W.GOLDEN + 0.5
        r = 520 + 130 * math.sin(k * 1.3)
        foot = P(r * math.cos(a), -940, r * math.sin(a))
        H = 190 + 60 * math.sin(k * 2.2)
        for j in range(4):
            R = 74 * (1 - 0.22 * j)
            for q in range(7):
                o = T.round_about(U, q * math.tau / 7 + j * 0.45)
                h = W.unit(o - U * 0.55)
                w.plate(foot + U * H * (0.20 + 0.36 * j) + h * R * 0.72, np.cross(np.cross(U, o), h), h, (R * 0.50, 11, R * 0.92), light if (q + j) % 4 == 0 else wool)
        if k % 3 == 0:
            w.sow(foot + S * 90, U, W.BED)
    for d in T.spread(14, 93, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 60, 1120).tolist(), "target": P(40, 60, 0).tolist(), "fov": 112},
    "cuff": {"pos": P(120, -850, 720).tolist(), "target": P(0, -430, 0).tolist(), "fov": 104},
    "thumb": {"pos": P(1010, 100, 560).tolist(), "target": P(480, 160, 20).tolist(), "fov": 96},
    "hole": {"pos": P(-1090, 240, 190).tolist(), "target": P(-300, 180, 0).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Antlers", "membrane": "Itisallhers", "cytoplasm": ("Snowday", "layers"), "sky": "Doyoumind"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Beetle", "Time"), ("Ant", "Mass"), ("Gecko", "Space"))]
HIVES = []
