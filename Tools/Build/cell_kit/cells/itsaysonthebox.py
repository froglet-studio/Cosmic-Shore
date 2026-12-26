"""There is nothing whatever in it, and it works, and it works better if it is red.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itsaysonthebox"
SEED = 2757
NAME = "There Is Nothing in It and I Feel Much Better"
DESCRIPTION = "They gave half of them the medicine, and the other half got one that looked just like it and had sugar in. That was only so as to be fair. But a good many of the sugar ones got better. They were not making it up. Tell somebody that it will stop hurting, and there is a cupboard in the head with something in it for that, and the door opens. Two work better than one. Big ones work better than small ones, and it helps if whoever gives it to you has a white coat. It even works if they tell you. This one has come open, and as you see, it is all sugar."
SUBJECT = "A placebo, a capsule pulled open with sugar beads falling out of it, a pill."
ORIGIN = {
    "maker": "a kind person in a white coat",
    "today": "it has come open and nobody feels any worse",
    "needs": "somebody to say that it will help",
}
RED, SUGAR, WHITE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AX = W.unit([0.80, 0.56, -0.20])
A = W.unit(np.cross(AX, [0, 0, 1.0]))
B = np.cross(AX, A)
R = 560.0


def half(w, side, gap, dom, tip):
    """One half of it: a short tube with a round end, turned a little so that it has come off crooked."""
    ax = W.unit(AX * side + A * tip)
    a = W.unit(A - ax * (A @ ax))
    b = np.cross(ax, a)
    off = ax * gap
    n = 60
    for m in range(4):
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + b * math.sin(g)
            p = off + ax * (30 + 56 * m) + o * R
            if fits(p, 455, 1160):
                w.part = "lip" if m == 0 else "shell"
                w.plate(p + o * (9 if m == 0 else 0), o, ax, (math.tau * R / n - 4, 20 if m == 0 else 13, 52), W.BLUE if m == 0 or (i % 15 in (3, 4) and m < 4) else dom)
    c = off + ax * 235
    rows = 11
    for m in range(rows):
        t = math.pi / 2 * (m + 0.3) / rows
        q = R * math.cos(t)
        k = max(5, int(math.tau * q / 60))
        for i in range(k):
            g = math.tau * i / k
            o = a * math.cos(g) + b * math.sin(g)
            d = o * math.cos(t) + ax * math.sin(t)
            p = c + d * R
            if fits(p, 455, 1165):
                shine = -0.9 < g - 4.2 < 0.0 and 2 < m < 7
                w.part = "shell"
                w.plate(p, d, W.unit(ax * math.cos(t) - o * math.sin(t)), (math.tau * q / k - 4, 13, R * math.pi / 2 / rows - 4), W.BLUE if shine else dom)


def beads(w):
    """The sugar, coming out of the gap, and going all ways."""
    rng = np.random.default_rng(30)
    put = []
    for k in range(20000):
        if len(put) > 165:
            break
        g = rng.uniform(0, math.tau)
        o = A * math.cos(g) + B * math.sin(g)
        s = rng.uniform(0, 1)
        p = o * (480 + 650 * s) + AX * rng.normal(0, 60 + 230 * s) - UP * 90 * s * s
        r = rng.uniform(27, 47)
        if not fits(p, 445 + r, 1150 - r) or any(np.linalg.norm(p - q) < r + z + 7 for q, z in put):
            continue
        h = abs(p @ AX)
        away = np.linalg.norm(p - AX * (p @ AX))
        if h > 40 and abs(away - R) < 75:
            continue
        put.append((p, r))
        n = 14 if r < 36 else 20
        dom = SUGAR if len(put) % 2 else WHITE
        for q in W.fibonacci(n):
            w.part = "bead"
            w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), 12, r * 3.0 / math.sqrt(n)), dom)


def tray(w):
    """The glass of water, the saucer, and the box that it says so on."""
    c = np.array([-420.0, -930.0, -300.0])
    for m in range(6):
        r = 108 + 7 * m
        for i in range(18):
            g = math.tau * i / 18
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = c + o * r + UP * 52 * m
            if fits(p, 470, 1165):
                w.part = "glass"
                w.plate(p, o, UP, (math.tau * r / 18 - 4, 10, 48), W.BLUE if m > 3 or i % 6 == 0 else WHITE)
    b = np.array([330.0, -860.0, -420.0])
    f = W.unit([0.25, 0.25, -1.0])
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    for i in range(-4, 5):
        for j in range(-3, 4):
            p = b + s * 47 * i + u * 47 * j
            if fits(p, 470, 1165):
                cross = (i == 0 and abs(j) < 3) or (j == 0 and abs(i) < 3)
                w.part = "box"
                w.plate(p, f, u, (43, 14, 43), RED if cross else W.BLUE)
                if fits(p - f * 80, 470, 1165) and (abs(i) == 4 or abs(j) == 3):
                    w.plate(p - f * 52 + (s * 23 * np.sign(i) if abs(i) == 4 else u * 23 * np.sign(j)), s * np.sign(i) if abs(i) == 4 else u * np.sign(j), f, (43, 12, 72), SUGAR)


def build(w):
    beads(w)
    tray(w)
    half(w, 1, 85, RED, 0.16)
    half(w, -1, 85, WHITE, 0.22)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bead", "box", "glass", "lip", "shell")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 160, -1165], [0, 0, 0], 114),
    "gap": eye([-620, 700, -640], [0, 0, 0], 104),
    "box": eye([160, -560, -1130], [60, -800, -350], 92),
    "end": eye([1080, 330, 120], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Suds", "membrane": "Drizzle", "cytoplasm": ("Snowflake", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
