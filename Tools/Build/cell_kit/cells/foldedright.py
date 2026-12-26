"""It is one long word, and somebody is folding it, and it will not work until it is folded right.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "foldedright"
SEED = 2743
NAME = "It Is a String Until It Is Folded and Then It Is a Key"
DESCRIPTION = "It comes out as a string, like beads, and there are twenty sorts of bead. Some of them cannot stand the wet and want to be in the middle. Some of them cannot stand each other. So it shakes, and it all falls into place, in less time than it takes to say so, and it comes out the same every time, and nobody shows it how. If it had to try all the ways there are it would take longer than there has been. A machine that was good at board games can now say how they will go. It still cannot say why. If it is a bit flustered there is a barrel that it can go and sit in."
ORIGIN = {
    "maker": "a long word, and a bit of shaking",
    "today": "nearly right",
    "needs": "somewhere quiet to sit",
}
COIL, SHEET, BARREL = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def path(w, pts, dom, r=15, step=33, part="string"):
    """The string itself, a bead at a time."""
    p = W.resample(pts, step)
    for i, (a, b) in enumerate(zip(p, p[1:])):
        c, d = (a + b) / 2, W.unit(b - a)
        if fits(c, 445, 1140):
            n, s = W.tangent_pair(d)
            w.part = part
            w.plate(c, n, d, (r * 2, r * 1.7, np.linalg.norm(b - a) * 0.74), dom if i % 5 else W.BLUE)


def coil(w, a, b, r=98):
    """Where it winds itself up into a spring."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = W.unit(b - a)
    u, v = W.tangent_pair(d)
    long = np.linalg.norm(b - a)
    n = int(long / 8.2)
    for i in range(n):
        f = math.tau * i / 17.0
        o = u * math.cos(f) + v * math.sin(f)
        p = a + d * long * (i + 0.5) / n + o * r
        if fits(p, 440, 1140):
            t = np.cross(d, o) * r * math.tau / 17 + d * 8.2
            w.part = "coil"
            w.plate(p, o, W.unit(t), (66, 14, math.tau * r / 17 - 3), COIL if i % 17 else W.BLUE)
    return a, b


def arrow(w, a, b, n):
    """Where it lies flat, side by side with itself: a broad strip with an arrow on the end."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = W.unit(b - a)
    long = np.linalg.norm(b - a)
    k = int(long / 42)
    for i in range(k):
        t = (i + 0.5) / k
        turn = 0.34 * (t - 0.5)
        m = W.unit(n * math.cos(turn) + np.cross(d, n) * math.sin(turn))
        wide = 84 if t < 0.74 else 150 * (1 - t) / 0.26 + 16
        p = a + (b - a) * t
        if fits(p, 440, 1140):
            w.part = "sheet"
            w.plate(p, m, d, (wide, 22, 38), SHEET if i % 4 else W.BLUE)


def fold(w):
    """The thing that it is turning into: six coils round the outside, and five strips behind, and the bits of string that join them."""
    coils = [([-720, 440, -160], [-640, -330, -300]), ([680, 380, -300], [740, -330, -160]), ([-330, 690, -200], [350, 730, -160]),
             ([-840, 130, 330], [-430, -720, 260]), ([850, 200, 280], [400, -720, 330]), ([-520, 640, 420], [200, 820, 330]), ([-380, -640, -300], [330, -690, -240])]
    for a, b in coils:
        coil(w, a, b)
    n = np.array([0, 0, -1.0])
    ends = []
    for i in range(7):
        x = -480.0 + 160 * i
        a, b = np.array([x - 60, -540.0, 650.0 - 0.0005 * x * x]), np.array([x + 60, 560.0, 650.0 - 0.0005 * x * x])
        if i % 2:
            a, b = b, a
        arrow(w, a, b, n)
        ends.append((a, b))
    for (a, b), (c, d) in zip(ends, ends[1:]):
        s = np.sign(b[1])
        path(w, [b, b + np.array([20.0, 90 * s, 10]), c + np.array([-20.0, 90 * s, 10]), c], W.BLUE, 11)
    path(w, [np.array([-640.0, -330, -300]), np.array([-700.0, -440, -60]), np.array([-900.0, -120, 200]), np.array([-840.0, 130, 330])], W.BLUE, 12)
    path(w, [np.array([350.0, 730, -160]), np.array([520.0, 680, -300]), np.array([680.0, 380, -300])], W.BLUE, 12)
    path(w, [np.array([740.0, -330, -160]), np.array([900.0, -160, 60]), np.array([850.0, 200, 280])], W.BLUE, 12)
    path(w, [np.array([-330.0, 690, -200]), np.array([-500.0, 800, -60]), np.array([-520.0, 640, 420])], W.BLUE, 12)


def spool(w):
    """It is still coming out, up there, and it does not know yet."""
    c = np.array([-520.0, 760.0, -520.0])
    for i, q in enumerate(W.fibonacci(130)):
        if fits(c + q * 104, far=1150):
            w.part = "maker"
            w.plate(c + q * 104, q, W.tangent_pair(q)[0], (32, 17, 32), BARREL if i % 4 else W.BLUE)
    pts = [c + np.array([90.0, -80, -20])]
    for i in range(18):
        t = i / 17
        pts.append(np.array([-400.0 + 790 * t, 560 - 100 * t + 74 * math.sin(2.6 * i), -660.0 + 50 * math.cos(1.9 * i) + 90 * t]))
    pts.append(np.array([680.0, 400, -330]))
    path(w, pts, SHEET, 16, 34)


def barrel(w):
    """The barrel, for one that is a bit flustered. It has a lid, and the lid is just being put on."""
    c = np.array([-60.0, -990.0, -470.0])
    for m in range(6):
        r = 190 + 16 * math.sin(math.pi * (m + 0.5) / 6)
        for i in range(21):
            f = math.tau * i / 21
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = c + o * r + UP * (40 + 52 * m)
            if fits(p, 440, 1138):
                w.part = "barrel"
                w.plate(p, o, UP, (math.tau * r / 21 - (4 if i % 3 else 11), 30, 48), W.BLUE if m in (0, 3) else BARREL)
    d = c + np.array([150.0, 430, -40])
    tip = W.unit([0.45, 0.88, -0.12])
    u, v = W.tangent_pair(tip)
    for m in range(4):
        r = 40 + 46 * m
        n = int(math.tau * r / 44)
        for i in range(n):
            f = math.tau * i / n
            o = u * math.cos(f) + v * math.sin(f)
            p = d + o * r - tip * 0.0022 * r * r
            if fits(p, 440, 1140):
                w.part = "lid"
                w.plate(p, W.unit(tip + o * 0.0044 * r), o, (math.tau * r / n - 4, 15, 42), BARREL if (m + i) % 3 else W.BLUE)


def build(w):
    spool(w)
    barrel(w)
    fold(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "maker", "lid", "barrel", "coil", "sheet", "string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 120, -1150], [0, 0, 0], 112),
    "string": eye([240, 640, -1040], [-100, 560, -560], 98),
    "barrel": eye([-260, -480, -1060], [20, -760, -420], 92),
    "back": eye([-640, 300, -560], [100, 0, 560], 108),
}
PARTS = {"nucleus": "Knot", "membrane": "Orbits", "cytoplasm": ("Bubbles", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
