"""A ship's capstan with the core for its drum: eight long bars with sixteen sailors leaning on them, a fiddler sitting on top, three turns of cable round the drum, and the anchor just coming out of the sand far below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onenotpushing"
SEED = 2381
NAME = "One of You Is Not Pushing"
DESCRIPTION = "The anchor weighs three tons and it likes it down there. So there are sixteen of them on the bars, walking round and round the core, and a seventeenth on the top with a fiddle, because it was found out a long time ago that a tune is worth five men. Come in along a bar and go round with them. Everybody leans. Everybody grunts at the right places. The cable comes in a hand at a time, wet and green, and goes three times round and off down the hole. And the one with the fiddle, who can see all of them from up there, has noticed something. All the backs are at the same slant, all except one. He is holding on very nicely. He is making the face. He is being taken for a walk. She does not say who. She just plays it a bit faster."
ORIGIN = {
    "maker": "a crew that had to leave on the tide and did not have an engine",
    "today": "ten to six in the morning, with the anchor just clear of the sand",
    "needs": "a drum, long bars, a tune, and very nearly everybody pushing",
}
WOOD, CREW, WET = (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])
DECK, BAR = -390, 20
SLACKER = 11
OUT = W.unit([0.55, 0, 0.83])                                                # the way that the cable comes in


def ok(p, lo=446, hi=1160):
    return lo < np.linalg.norm(p) < hi


def ring(f):
    return np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])


def ball(w, part, c, r, col, top, n=12):
    for d in W.fibonacci(n):
        if ok(c + d * r):
            w.part = part
            w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.92, 11, r * 0.92), top if d[1] > 0.25 else col)


def drum(w):
    """The ribs that the cable grips, the cable, and the head with its square holes."""
    for i in range(16):
        e, g = ring(math.tau * i / 16)
        for y in (-60, 110, 205):
            p = e * 476 + UP * y
            w.part = "rib"
            w.plate(p, g, UP, (62, 26, 88), WOOD)
    for i in range(32):
        e, g = ring(math.tau * i / 32)
        for r, y in ((470, 285), (395, 330), (310, 372)):
            p = e * r + UP * y
            if ok(p) and (r > 400 or i % 2 == 0):
                w.part = "head"
                w.plate(p, UP + e * 0.7, g, (76, 18, math.tau * r / (32 if r > 400 else 16) * 0.92), W.BLUE if r == 470 else WOOD)
    f0 = math.atan2(OUT[2], OUT[0]) + math.pi / 2
    for s in range(3):                                                       # three strands to the cable
        pts = []
        for t in np.linspace(0, 1, 60):                                      # in over the deck, dripping
            c = OUT * (1130 * (1 - t)) + ring(f0)[0] * 512 + UP * (-300 + 10 * t)
            pts.append(c)
        for t in np.linspace(0, 3 * math.tau, 190)[1:]:
            pts.append(ring(f0 + t)[0] * 512 + UP * (-290 + 60 * t / math.tau))
        P = np.array(pts)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        Q = []
        for i in range(len(P)):
            g = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
            o = W.unit(np.cross(g, UP))
            a = L[i] / 60 + s * math.tau / 3
            Q.append(P[i] + (o * math.cos(a) + UP * math.sin(a)) * 15)
        w.part = "cable"
        w.rod([q for q in Q if ok(q, 470)], 22, 22, 44, W.BLUE if s == 0 else WET)


def sailor(w, c, e, g, lean, n):
    """One of them, with the feet on the deck at c, facing along g, with the bar across the chest."""
    fwd = W.unit(UP + g * lean)
    hip = c + UP * 165 + g * (165 * lean * 0.8)
    neck = hip + fwd * 170
    for s in (-1, 1):
        foot = c + e * 26 * s + (g * (-95 * s - 40) if lean > 0.2 else UP * 0)
        w.part = "leg"
        w.rod([foot + UP * 14, (foot + hip) / 2 + g * 22 + e * 12 * s, hip + e * 20 * s], 34, 30, 60, CREW)
        w.part = "foot"
        w.plate(foot + g * 16, UP, g, (30, 15, 58), WET)
        hand = np.array([0, BAR + 24, 0]) + (neck - UP * neck[1]) * 1.0 + g * 66 + e * 52 * s
        w.part = "arm"
        w.rod([neck + e * 52 * s - fwd * 16, (neck + hand) / 2 + e * 64 * s - UP * 16, hand], 25, 22, 46, W.BLUE)
    for i in range(4):
        p = hip + fwd * (20 + 42 * i)
        wide = (76, 84, 96, 104)[i]
        for s in (-1, 1):
            w.part = "shirt"
            w.plate(p + W.unit(np.cross(e, fwd)) * 25 * s, np.cross(e, fwd), fwd, (wide, 17, 38), (WET, W.BLUE)[n % 2] if i % 2 else CREW)
    ball(w, "face", neck + fwd * 66 + g * 10, 45, CREW, W.BLUE if n % 3 else WET)


def crew(w):
    for i in range(8):
        f = math.tau * (i + 0.3) / 8
        e, g = ring(f)
        w.part = "bar"
        w.rod([e * r + UP * BAR for r in np.linspace(520, 1110, 9)], 42, 42, 70, WOOD)
        w.part = "tip"
        w.plate(e * 1128 + UP * BAR, e, UP, (58, 20, 58), W.BLUE)
        for k, r in enumerate((690, 930)):
            n = 2 * i + k
            lazy = n == SLACKER
            lean = 0.02 if lazy else 0.66 + 0.06 * math.sin(n * 2.3)
            back = 60 if lazy else 268
            sailor(w, e * r - g * back + UP * (DECK + 12), e, g, lean, n)


def fiddler(w):
    """The one on the top, cross legged, with the fiddle under the chin and the bow half way."""
    e, g = ring(0.9)
    c = UP * 452
    for s in (-1, 1):
        w.part = "fiddler"
        w.rod([c + g * 60 * s + UP * 12, c + g * 150 * s + e * 110 + UP * 26, c + e * 190 - g * 40 * s + UP * 14], 44, 36, 56, WET)
    for i in range(5):
        for s in (-1, 1):
            w.part = "fiddler"
            w.plate(c + UP * (48 + 46 * i) + e * 28 * s, e, UP, (92 + 8 * i, 18, 42), W.BLUE if i % 2 else CREW)
    ball(w, "face", c + UP * 345 + g * 12, 50, CREW, WOOD, 16)
    neck = c + UP * 262
    w.part = "fiddle"
    a = W.unit(g * 0.9 + e * 0.5 + UP * 0.12)
    n = W.unit(np.cross(a, np.cross(UP, a)))
    b = np.cross(n, a)
    for i, (x, wd) in enumerate(((60, 84), (92, 96), (124, 66), (156, 88), (186, 70))):
        w.plate(neck + a * x + UP * 18, n, a, (wd, 28, 30), WOOD)
    w.rod([neck + a * x + UP * 24 for x in (210, 260, 310, 350)], 18, 16, 44, W.BLUE)
    w.part = "arm"
    w.rod([neck + g * 55 - UP * 14, neck + g * 150 + e * 120 - UP * 62, neck + a * 318 - UP * 4], 28, 24, 48, CREW)
    bow = neck + a * 136 + UP * 52
    w.part = "bow"
    w.rod([bow + b * x + UP * 0.12 * x for x in np.linspace(-190, 250, 9)], 12, 12, 48, W.BLUE)
    w.part = "arm"
    h = bow + b * 230 + UP * 26
    w.rod([neck - g * 55 - UP * 10, (neck + h) / 2 - UP * 70 - g * 40, h], 28, 24, 48, CREW)


def deck(w):
    """The planks, worn pale in a ring where the feet go, with a square hatch for the cable to go down."""
    x, z = OUT, np.cross(UP, OUT)
    for j in range(-13, 14):
        for i in range(-7, 8):
            p = x * (i * 158 + (j % 3) * 50) + z * j * 82 + UP * DECK
            r = math.hypot(p[0], p[2])
            if ok(p, 520, 1150) and not (420 < float(p @ z) < 640 and abs(float(p @ x)) < 150):
                w.part = "deck"
                w.plate(p, UP, x, (75, 15, 150), WOOD if (i * 2 + j) % 5 == 0 else W.BLUE)


def below(w):
    """Under the deck: the water, and the anchor with the sand still running off it."""
    a = W.unit(OUT * 0.5 + UP * 0.86)
    b = np.cross(a, W.unit(np.cross(a, UP)))
    s = W.unit(np.cross(a, UP))
    top = np.array([0, -560, 0]) + a * 0
    foot = top - a * 500
    for k in range(3):
        w.part = "anchor"
        w.rod([foot + (top - foot) * t for t in np.linspace(0, 1, 9)], 54 - 8 * k, 54, 62, CREW) if k == 0 else None
    for q in (-1, 1):
        arm = [foot + s * q * 330 * math.sin(t) + a * 250 * (1 - math.cos(t)) for t in np.linspace(0, 1.35, 9)]
        w.part = "anchor"
        w.rod([p for p in arm if ok(p)], 58, 48, 54, CREW)
        w.plate(arm[-1] + a * 10, s * q - a * 0.4, a, (120, 20, 110), W.BLUE)
        w.rod([top - a * 70 + b * q * t for t in np.linspace(30, 250, 5)], 40, 40, 56, WOOD)
    rng = np.random.default_rng(SEED)
    for k in range(70):
        p = foot + s * rng.uniform(-330, 330) + b * rng.uniform(-60, 60) - UP * rng.uniform(20, 260)
        if ok(p):
            z = rng.uniform(13, 26)
            w.part = "sand"
            w.plate(p, rng.normal(size=3), UP, (z, z, z * 1.4), WET if k % 3 else W.BLUE)
    for i in range(-7, 8):
        for j in range(-7, 8):
            if abs(i) < 2 and abs(j) < 2 or (i + j) % 2:
                continue
            p = np.array([i * 95.0, -620 + 26 * math.sin(i * 0.9 + j * 0.5), j * 95.0])
            if ok(p):
                w.part = "water"
                w.plate(p, [-0.3 * math.cos(i * 0.9 + j * 0.5), 1, 0], [1, 0, 0.2], (52, 10, 132), WET)


def build(w):
    crew(w)
    fiddler(w)
    drum(w)
    deck(w)
    below(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bar", "face", "fiddle", "bow", "cable", "shirt", "arm", "leg", "fiddler", "foot", "tip", "rib", "head", "anchor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([560, 420, 800], [0, -20, 0], 110),
    "round": eye([880, 200, 640], [-100, -160, 200], 100),
    "above": eye([330, 960, 560], [0, -60, 0], 100),
    "below": eye([640, -760, 560], [0, -420, 0], 108),
}
PARTS = {"nucleus": "Lightship", "membrane": "Seabed", "cytoplasm": ("Boat", "hourglass"), "sky": "Portholes"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Crab", "Mass", 3), ("Starling", "Time", 4), ("Koi", "Charge", 3))]
HIVES = []
