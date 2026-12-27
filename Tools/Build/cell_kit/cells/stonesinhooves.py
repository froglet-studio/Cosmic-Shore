"""A pocket knife with everything out at once, and the core for the pin that it all turns on.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "stonesinhooves"
SEED = 1867
NAME = "That One Is for Hooves"
DESCRIPTION = "It was a present, and it does eleven things. You have never needed more than two of them. The core is the pin in the middle, and everything is out at once, which you are told not to do. There is the big blade, and the saw, which will cut a branch as thick as a thumb in under an hour. There is the tin opener. There are the scissors, very small, very proud. The one with the hook is for getting stones out of the feet of horses. Nobody has had a horse in this family since the war. Go between them, one blade after the next. Mind your fingers when it shuts."
ORIGIN = {
    "maker": "an uncle",
    "today": "somebody has asked if anybody has a bottle opener",
    "needs": "a road that has a different edge on every turn",
}
STEEL, HANDLE, BRASS = W.TEAMS
AX = W.unit([0.30, 0.20, 0.93])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
CELL = 47.0
WIDE = 1.8


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def shape(w, a, h, long, width, colour, edge=None, hole=None, part="tool", start=455, lean=0.0, thick=16):
    """A flat tool standing out from the pin at the angle `a`, on its own level `h`: `width(t)` gives its two sides at t = 0..1."""
    o = S * math.cos(a) + T * math.sin(a)
    o = W.unit(o + AX * lean)
    g = W.unit(np.cross(AX, o))
    n = W.unit(np.cross(o, g))
    rows = int(long / CELL)
    for i in range(rows):
        t = (i + 0.5) / rows
        lo, hi = (WIDE * x for x in width(t))
        m = max(1, int(round((hi - lo) / 50)))
        for j in range(m):
            y = lo + (hi - lo) * (j + 0.5) / m
            if hole and hole(t, y / WIDE):
                continue
            p = o * (start + t * long) + g * y + AX * h
            if ok(p, 446):
                sharp = edge and j == (0 if edge < 0 else m - 1)
                w.part = part
                w.plate(p, n, o, ((hi - lo) / m * 0.93, thick * (0.55 if sharp else 1), long / rows * 0.93), W.BLUE if sharp else colour)


def tools(w):
    out = lambda k: math.radians(k)
    lift = lambda k: 230 - 62 * k
    shape(w, out(98), lift(0), 660, lambda t: (-70 + 40 * t ** 4, 95 - 120 * t ** 3.2), STEEL, edge=-1)                        # the big blade
    shape(w, out(70), lift(1), 600, lambda t: (-62, 62 - 10 * t), STEEL, hole=lambda t, y: False)                               # the saw
    o = S * math.cos(out(70)) + T * math.sin(out(70))
    g = np.cross(AX, o)
    for i in range(16):                                                                                                        # its teeth
        p = o * (480 + 36 * i) + g * -140 + AX * lift(1)
        if ok(p):
            w.part = "teeth"
            w.plate(p, AX, W.unit(o * (0.5 if i % 2 else -0.5) - g), (40, 14, 66), BRASS)
    shape(w, out(42), lift(2), 470, lambda t: (-58 - 60 * (t > 0.72), 58 - 70 * (0.42 < t < 0.62)), STEEL)                      # the tin opener
    for s in (-1, 1):                                                                                                          # the scissors
        shape(w, out(14 + 7 * s), lift(3) + 14 * s, 560, lambda t, s=s: ((-10, 62 - 52 * t) if s > 0 else (-62 + 52 * t, 10)), STEEL, edge=-s, part="scissors")
    o = S * math.cos(out(-14)) + T * math.sin(out(-14))
    u = np.cross(AX, o)
    last = None
    for i in range(110):                                                                                                       # the corkscrew
        t = i / 109
        f = math.tau * 4.6 * t
        q = o * (470 + 610 * t) + (u * math.cos(f) + AX * math.sin(f)) * 104 * min(1, 5 * t, 9 * (1 - t)) + AX * lift(4)
        if last is not None:
            d = q - last
            c = (q + last) / 2
            r = W.unit(u * math.cos(f) + AX * math.sin(f))
            gg = W.unit(d)
            if ok(c):
                w.part = "worm"
                w.plate(c, W.unit(r - gg * float(r @ gg)), gg, (52, 30, np.linalg.norm(d) * 0.95), BRASS)
        last = q
    shape(w, out(130), lift(1), 520, lambda t: (-46 + 20 * t, 46 - 20 * t), STEEL)                                              # the file
    shape(w, out(160), lift(2), 540, lambda t: (-34 - 70 * math.sin(math.pi * max(0, t - 0.3) / 0.7), 34 + 70 * math.sin(math.pi * max(0, t - 0.3) / 0.7)),
          STEEL, hole=lambda t, y: (t - 0.66) ** 2 * 12 + (y / 100) ** 2 < 0.42)                                                # the reading glass
    o = S * math.cos(out(192)) + T * math.sin(out(192))
    g = np.cross(AX, o)
    for i in range(15):                                                                                                        # the one for hooves
        t = i / 14
        b = 2.3 * max(0.0, t - 0.35)
        c = o * (470 + 540 * t - 90 * b * b) + g * (150 * b * b) + AX * lift(3)
        d = W.unit(o * math.cos(b * 0.8) + g * math.sin(b * 0.8))
        if ok(c):
            w.part = "hook"
            for e in (-1, 1):
                w.plate(c + np.cross(AX, d) * e * 40 * (1.1 - 0.7 * t), AX, d, (76 * (1.1 - 0.7 * t), 24, 46), BRASS if e > 0 else W.BLUE)


def handle(w):
    """The two sides of the handle below, curved like a bar of soap, with a spring and brass between them."""
    o = W.unit(-T * 0.95 + S * 0.16)
    g = np.cross(AX, o)
    for s in (-1, 1):
        for i in range(-6, 13):
            for j in range(-6, 7):
                x, y = i * 62.0, j * 60.0
                if (max(0, abs(x - 190) - 390) / 240) ** 2 + (y / 375) ** 2 > 1:
                    continue
                p = o * (300 + x) + g * y + AX * s * (470 - 0.0008 * y * y - 0.00045 * (x - 190) ** 2)
                if ok(p, 470):
                    n = W.unit(AX * s + g * 0.0016 * y + o * 0.0009 * (x - 190))
                    cross = ((x - 124) / 130) ** 2 + (y / 62) ** 2 < 1                  # a small oval plate with a name on it
                    w.part = "handle"
                    w.plate(p, n, o, (56, 18, 58), W.BLUE if cross else HANDLE)
    for h in (-300, -150, 0, 150, 300):
        for i in range(9):
            for j in range(-3, 4):
                p = o * (490 + 68 * i) + g * j * 74 + AX * h
                if ok(p) and abs(j) + (i > 6) + (i > 7) < 4:
                    w.part = "liner"
                    w.plate(p, AX, o, (69, 9, 63), BRASS if h % 300 == 0 else W.BLUE)


def fluff(w):
    """What comes out of a pocket with it."""
    rng = np.random.default_rng(SEED)
    for k in range(150):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(700, 1090)
        if float(d @ AX) > 0.35:
            continue
        n = W.unit(rng.normal(size=3))
        z = rng.uniform(16, 34)
        w.part = "fluff"
        w.plate(p, n, W.tangent_pair(n)[0], (z * 0.4, 8, z * 2), HANDLE if k % 3 else W.BLUE)


def build(w):
    tools(w)
    handle(w)
    fluff(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "worm", "teeth", "hook", "scissors", "tool", "handle", "liner", "fluff")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 1100 - S * 300 + UP * 120, UP * 40, 108),
    "between": eye(S * 780 + T * 700 + AX * 420, T * 380, 104),
    "side": eye(-S * 1080 + AX * 300 + T * 200, T * 120, 110),
    "under": eye(-AX * 1080 + T * 300, UP * 60, 112),
}
PARTS = {"nucleus": "Falseteeth", "membrane": "Lostproperty", "cytoplasm": ("Splinter", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 2), ("Zebra", "Mass", 2), ("Moth", "Space", 4), ("Scarab", "Charge", 3))]
HIVES = []
