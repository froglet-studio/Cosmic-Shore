"""A tattoo from under the skin: a heart and a scroll, every dot of it a cell that swallowed some ink forty years ago and has not let go.

The ink never stained anything. It was eaten. When one of these cells dies it drops its ink, and the next one along picks it up.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, limb

KEY = "saidmum"
SEED = 1579
NAME = "It Still Says Mum"
DESCRIPTION = "The ink was not supposed to be there, so somebody ate it. That was their job. But it was ink, and there was nothing to be done with it, so they just stood there, full, holding it. That was forty years ago. Every so often one of them gets old and lets go, and the next one along bends down and picks it up and stands in the same place. So it has gone a bit soft at the edges, and it still says Mum. Fly round the heart from one to the next, and come up under the needle."
ORIGIN = {
    "maker": "a needle, a dare, and forty years of somebody standing still",
    "today": "every one of them is holding on",
    "needs": "a wall whose picture is kept by creatures that take it over from each other",
}
SCROLL, HEART, NEEDLE = W.TEAMS
Z = W.unit([0.10, 0.12, 1.0])                                                # out through the skin
UP = W.unit(np.array([0.0, 1.0, 0.0]) - Z * float(Z[1]))
X = -np.cross(UP, Z)                                                         # so that the word reads from outside
X = -X
FONT = {"M": ("10001", "11011", "10101", "10001", "10001"), "U": ("10001", "10001", "10001", "10001", "01110")}


def at(x, y, z):
    return X * x + UP * y + Z * z


def heart(t):
    """The outline of a heart, t from 0 to 1, big enough to have the core in it."""
    a = math.tau * t
    x = 16 * math.sin(a) ** 3
    y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
    return 47 * x, 47 * y + 110


def holder(w, c, R, dom, part, rng, full=True):
    """One of them: a soft bag of plates, open towards the light, packed with grains, with a foot or two put out."""
    ball(w, c, ((Z, 0.8), (X, 1.0), (UP, 1.0)), R, 15, part, dom, lambda q: False, 10, cut=lambda q: q[0] > 0.72)
    if full:
        for q in range(3):
            d = W.unit(rng.normal(size=3))
            w.part = "ink"
            w.plate(c + d * R * 0.42, d, W.tangent_pair(d)[0], (R * 0.52, R * 0.40, R * 0.52), dom)


def picture(w):
    rng = np.random.default_rng(SEED)
    out = [np.array(heart(t)) for t in np.linspace(0, 1, 400)]
    s = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(out, out[1:])])])
    n = int(s[-1] / 104)
    for k in range(n):
        x, y = (np.interp(s[-1] * k / n, s, [p[i] for p in out]) for i in (0, 1))
        for row in range(2):
            g = 1 + 0.135 * row
            wob = rng.normal(size=2) * 9
            c = at(x * g + wob[0], (y - 60) * g + 60 + wob[1], 30 * math.sin(k * 1.7 + row) + 40)
            if 470 < np.linalg.norm(c) < 1080 and not (y * g < -330 and abs(x) < 620):
                holder(w, c, 45, HEART, "heart", rng)
    for k in range(34):                                                      # shading, down one side, thinner as it goes in
        f = rng.uniform(0.60, 0.92)
        x, y = heart(f)
        g = rng.uniform(1.24, 1.42)
        c = at(x * g, (y - 60) * g + 60, rng.uniform(-60, 90))
        if 480 < np.linalg.norm(c) < 1080:
            holder(w, c, 26 + 8 * rng.random(), HEART, "shade", rng, full=False)
    # the scroll across the point of it
    for i in range(27):
        u = (i - 13) / 13
        for j in range(5):
            y = -640 + 74 * (j - 2) + 70 * math.cos(u * 2.4) - 40
            p = at(660 * u, y, 165 - 60 * abs(u))
            if np.linalg.norm(p) < 1110:
                w.part = "scroll"
                w.plate(p, W.unit(Z + X * 0.10 * math.sin(u * 5)), UP, (45, 10, 68), W.BLUE if j in (0, 4) else SCROLL)
    for s_ in (-1, 1):                                                       # its two tails, folded behind
        for i in range(6):
            for j in range(4):
                p = at(s_ * (560 + 56 * i), -500 + 66 * (j - 1.5) + 24 * i, 40 - 8 * i)
                if np.linalg.norm(p) < 1110:
                    w.part = "scroll"
                    w.plate(p, W.unit(Z - X * s_ * 0.4), UP, (50, 10, 60), W.BLUE if i == 5 else SCROLL)
    for q, ch in enumerate("MUM"):
        for r, line in enumerate(FONT[ch]):
            for c_, bit in enumerate(line):
                if bit == "1":
                    x = (q - 1) * 310 + (c_ - 2) * 48
                    y = -640 - 40 + (2 - r) * 50 + 70 * math.cos(x / 660 * 2.4)
                    p = at(x, y, 205 - 60 * abs(x / 660))
                    w.part = "word"
                    w.plate(p, Z, UP, (42, 34, 43), NEEDLE)


def skin(w):
    """The skin the light comes through: flat cells at the back, and over the picture one ring of them left round the edge."""
    for i in range(-14, 15):
        for j in range(-15, 16):
            x, y = (i + 0.5 * (j % 2)) * 78, j * 68
            d2 = 1120 ** 2 - x * x - y * y
            if d2 < 500 ** 2:
                continue
            p = at(x, y, -math.sqrt(d2))
            w.part = "skin"
            w.plate(p, -W.unit(p), UP, (68, 9, 60), W.BLUE if (i * 3 + j) % 11 else SCROLL)
    for r in range(3):
        b = 0.80 + 0.075 * r
        n = 58
        for j in range(n):
            f = math.tau * (j + 0.5 * (r % 2)) / n
            d = Z * math.cos(b) + (X * math.cos(f) + UP * math.sin(f)) * math.sin(b)
            w.part = "skin"
            w.plate(d * (1090 - 14 * r), d, np.cross(d, X * math.cos(f) + UP * math.sin(f)), (74, 14, math.tau * 1090 * math.sin(b) / n * 0.9), W.BLUE)


def needle(w):
    """The needle, coming in from the top corner: a bundle of seven, with a bead of ink running down between them."""
    tip = at(330, 560, 130)
    d = W.unit(at(0.34, 0.62, 0.62))
    u, v = W.tangent_pair(d)
    for q in range(7):
        o = (u * math.cos(math.tau * q / 6) + v * math.sin(math.tau * q / 6)) * (46 if q else 0)
        P = [tip + o * min(1.0, 0.35 + h / 200) + d * h for h in np.arange(0, 560, 34)]
        P = [p for p in P if np.linalg.norm(p) < 1120]
        w.part = "needle"
        w.rod(P, 28, 28, 62, NEEDLE, normal=u)
    for k in range(4):
        w.part = "needle"
        c = tip + d * (250 + 56 * k)
        if np.linalg.norm(c) < 1080:
            w.ring(c, d, 92, 11, 20, 22, W.BLUE if k % 2 else NEEDLE)
    ball(w, tip - d * 10, ((d, 1.3), (u, 1.0), (v, 1.0)), 44, 14, "bead", HEART, lambda q: False, 14)


def build(w):
    needle(w)
    picture(w)
    skin(w)
    rng = np.random.default_rng(SEED + 1)
    for k in range(9):                                                       # threads of the stuff that skin is made of, running across behind
        f = math.tau * k / 9
        P = [at(900 * math.cos(f + 0.9 * t), 900 * math.sin(f + 0.9 * t), -330 + 150 * math.sin(3 * t + k)) for t in np.linspace(-1, 1, 40)]
        limb(w, [p for p in P if np.linalg.norm(p) < 1060], (15, 19, 15), 5, 50, 9, "thread", SCROLL, band=2)
    e = setting.Empty(w, Z, 320)
    for k, p in enumerate(e.places(40, 34, 100, low=480)):                   # ink somebody has just let go of
        n = W.unit(rng.normal(size=3))
        w.part = "grain"
        w.plate(p, n, W.tangent_pair(n)[0], (26, 26, 26), HEART if k % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "word", "ink", "heart", "needle", "bead", "scroll", "shade", "thread", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1150, -UP * 40, 112),
    "word": eye(at(-420, -420, 880), at(80, -560, 60), 96),
    "needle": eye(at(-260, 560, 640), at(330, 460, 160), 100),
    "back": eye(at(120, 200, -960), at(0, -60, 0), 108),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Swords", "cytoplasm": ("Bloodstream", "layers"), "sky": "Letter"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swallow", "Time", 5), ("Leopard", "Mass", 1), ("Cobra", "Charge", 2), ("Koi", "Space", 3))]
HIVES = []
