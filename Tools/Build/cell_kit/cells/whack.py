"""Three goes for a coin. Nobody has ever wanted fewer.
"""
import math

import numpy as np

import land
import world as W

KEY = "whack"
SEED = 2153
NAME = "Always the Other One"
DESCRIPTION = "A fairground game that goes all the way round. The moles come up through the holes, some to the whiskers and some to the waist, and six great mallets are on their way down to where a mole was. Drop through an empty hole and you are underneath, among the springs, with the ones who are waiting for their turn. They are having a much nicer time than the people with the mallets."
ORIGIN = {
    "maker": "a man in a striped booth, who has seen every one of your faces before",
    "today": "the ground here has only ever had one side",
    "needs": "a floor with holes in it, and a good reason to be under it",
}
TOP = 660.0                                                      # the board, a good way up, so that there is room beneath
G0 = 446.0
H = W.frame([0.28, 0.90, 0.32], [0.93, -0.30, 0.04])
HOLES = [np.array(d) for d in W.fibonacci(32)]
RIM = 92.0
#  how far each one is up, from the board. None is an empty hole.
UP = [(-1.0, 0.95, 0.35, None, 0.7, -1.0, 1.0, 0.15)[(i * 5 + i // 8) % 8] for i in range(32)]


def basis(k):
    d = HOLES[k]
    a, b = W.tangent_pair(d)
    t = 1.9 * k
    return d, a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)


def mole(w, k, h):
    """Round, pleased, and gone. h is where the top of the head is, from the board."""
    d, f, s = basis(k)
    R = 66.0
    top = TOP + h
    hue = W.TEAMS[1]
    P = lambda x, y, z: d * (top + z) + s * x + f * y
    w.part = "mole"
    rows = [(0.30, -9), (0.66, -28), (0.90, -58), (1.0, -92), (1.0, -128), (1.0, -164)]
    for j, (q, z) in enumerate(rows):
        n = 12 if j else 5
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = f * math.cos(e) + s * math.sin(e)
            if j == 2 and abs(math.remainder(e, math.tau)) < 0.3:
                continue
            lean = (1.35, 0.85, 0.40, 0.08, 0, 0)[j]
            m = W.unit(o * math.cos(lean) + d * math.sin(lean))
            face = abs(math.remainder(e, math.tau)) < 0.9
            w.plate(P(0, 0, z) + o * R * q, m, np.cross(m, np.cross(d, o)), (math.tau * R * q / n * (0.94 if j else 1.1), 8, 35), W.BLUE if face and j == 3 else hue)
    w.part = "face"
    for i, r in enumerate((21, 15)):                             # the snout, and a nose on it
        for j in range(6):
            e = math.tau * (j + 0.5) / 6
            o = s * math.cos(e) + d * math.sin(e)
            w.plate(P(0, R + 9 + 21 * i, -60 + 2 * i) + o * r, W.unit(o + f * 0.35), f, (r * 1.0, 6, 21), hue)
    w.plate(P(0, R + 48, -57), f, d, (26, 20, 24), W.TEAMS[2])
    for z in (-1, 1):
        w.plate(P(z * 25, R * 0.86, -34), W.unit(f + d * 0.4 + s * z * 0.3), d, (15, 10, 19), W.TEAMS[0])
        w.plate(P(z * 27, R * 0.86 + 8, -31), W.unit(f + d * 0.4 + s * z * 0.3), d, (6, 8, 8), W.BLUE)
        for q in (-1, 0, 1):
            v = W.unit(s * z + d * 0.28 * q + f * 0.35)
            w.plate(P(z * 26, R + 14, -64) + v * 29, d, v, (4, 4, 38), W.BLUE)
        w.plate(P(z * 9, R + 10, -88), f, d, (15, 7, 21), W.BLUE)             # teeth
        for q in range(4):                                       # a hand on the edge, if there is an edge near
            z0 = min(-112.0, 9.0 - h) if h > 40 else -118.0
            w.plate(P(z * 50 + (q - 1.5) * 12, R + 12, z0), d, W.unit(f - d * 0.2), (10, 9, 36), W.TEAMS[2])


def spring(w, k, h):
    d, f, s = basis(k)
    hi = TOP + h - 186
    w.part = "spring"
    if hi - G0 < 14:
        return
    n = 40
    for i in range(n):
        t = (i + 0.5) / n
        e = math.tau * 4 * t
        o = f * math.cos(e) + s * math.sin(e)
        v = W.unit(np.cross(d, o) * math.tau * 4 * 36 + d * (hi - G0))
        w.plate(d * (G0 + (hi - G0) * t) + o * 36, o, v, (9, 9, math.hypot(math.tau * 4 * 36, hi - G0) / n * 0.95), W.TEAMS[2])


def mallet(w, k, swing, hue):
    """On its way. The hole it is over is empty by now."""
    d, f, s = basis(k)
    v = W.unit(d * math.cos(swing) + f * math.sin(swing))        # from the head toward the hand is along the board, lifting
    g = W.unit(f * math.cos(swing) - d * math.sin(swing))
    pivot = d * (TOP + 60) + f * 330
    handle = -(f * math.cos(swing)) + d * math.sin(swing)
    head = pivot + handle * 300
    ax = W.unit(np.cross(s, handle))
    ax = ax if ax @ d > 0 else -ax
    w.part = "mallet"
    for j in range(5):
        for i in range(12):
            e = math.tau * (i + 0.5) / 12
            o = s * math.cos(e) + handle * math.sin(e)
            r = 58 if j in (0, 4) else 50
            w.plate(head + ax * (j - 2) * 31 + o * r, o, ax, (math.tau * r / 12 * 0.93, 8, 29), W.BLUE if j in (0, 4) else hue)
    for z in (-1, 1):
        for i in range(8):
            e = math.tau * (i + 0.5) / 8
            o = s * math.cos(e) + handle * math.sin(e)
            w.plate(head + ax * z * 76 + o * 28, ax, o, (20, 7, 44), hue)
    for i in range(6):
        w.plate(head - handle * (78 + 46 * i), s, handle, (21, 21, 43), W.TEAMS[2] if i > 3 else W.BLUE)
    w.part = "whoosh"                                            # where it has just been
    for t in (0.26, 0.44, 0.60):
        h2 = -(f * math.cos(swing + t)) + d * math.sin(swing + t)
        for q in (0.72, 0.88, 1.04):
            c = pivot + h2 * 330 * q
            w.plate(c, s, np.cross(s, h2), (7, 7, 62 * q), hue)


def board(w):
    w.part = "rim"
    for k in range(32):
        d, f, s = basis(k)
        n = 18
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = f * math.cos(e) + s * math.sin(e)
            c = W.unit(d * math.cos(RIM / TOP) + o * math.sin(RIM / TOP))
            w.plate(c * (TOP + 3), W.unit(o - d * 0.5), np.cross(d, o), (22, 9, math.tau * RIM / n * 0.92), W.TEAMS[2] if i % 2 else W.BLUE)
            if i % 2 == 0:                                       # a collar, so the hole has a depth
                w.plate(c * (TOP - 27), o, d, (math.tau * RIM / n * 1.75, 7, 34), W.BLUE)
    w.part = "board"
    m = 52
    Y = H[:, 1]
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = TOP * math.cos(lat)
        n = max(4, round(math.tau * r / 50))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (H[:, 0] * math.cos(q) + H[:, 2] * math.sin(q)) * math.cos(lat)
            c = max(float(d @ h) for h in HOLES)
            if c > math.cos((RIM + 30) / TOP):
                continue
            g = H[:, 2] * math.cos(q) - H[:, 0] * math.sin(q)
            stripe = int((q * 12 / math.tau) % 12) % 2
            w.plate(d * TOP, d, g, (math.pi * TOP / m * 0.90, 8, math.tau * r / n * 0.90), W.TEAMS[0] if stripe else W.BLUE)
            if (3 * i + 5 * j) % 15 == 0:
                w.sow(d * (TOP + 7), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "works"                                             # and the floor below, which is only planks
    m = 34
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 62))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (H[:, 0] * math.cos(q) + H[:, 2] * math.sin(q)) * math.cos(lat)
            g = H[:, 2] * math.cos(q) - H[:, 0] * math.sin(q)
            w.plate(d * (G0 - 12), d, g, (math.pi * G0 / m * 0.88, 8, math.tau * r / n * 0.92), W.BLUE)


def build(w):
    free = [k for k in range(32) if UP[k] is None]
    low = [k for k in range(32) if UP[k] is not None and UP[k] < 0]
    for k in range(32):
        if UP[k] is None:
            continue
        h = UP[k] * 165 if UP[k] > 0 else -26.0
        mole(w, k, h)
        spring(w, k, h)
    for i, k in enumerate((free + low)[:6]):
        mallet(w, k, (0.25, 0.75, 0.42, 1.0, 0.55, 0.3)[i], W.TEAMS[0] if i % 2 else W.TEAMS[2])
    board(w)
    land.first(w, "face", "mole", "mallet", "whoosh", "rim", "spring", "board", "works")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


TALL = [k for k in range(32) if UP[k] is not None and UP[k] > 0.9]
EMPTY = [k for k in range(32) if UP[k] is None]


def face(k, away=300, h=120, side=80):
    d, f, s = basis(k)
    return look(d * (TOP + h) + f * away + s * side, d * (TOP + 70), 84, d)


def swing(k):
    d, f, s = basis(k)
    return look(d * (TOP + 190) + s * 430 - f * 60, d * (TOP + 110) + f * 60, 88, d)


def under(k):
    d, f, s = basis(k)
    c = W.unit(d * 1 + f * 0.36)
    return look(c * 540, W.unit(d - f * 0.28) * 560, 100, d)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 1000, "distance": 1.0, "centreOrigin": True, "fov": 70},
    "face": face(TALL[1]),
    "swing": swing((EMPTY + [0])[0]),
    "miss": swing((EMPTY + [0, 0])[1]),
    "under": under((EMPTY + [0])[0]),
    "faces": face(TALL[3], 420, 240, -200),
}
PARTS = {"nucleus": "Druse", "membrane": "PaperChains", "cytoplasm": ("Endgame", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 4), ("Firefly", "Charge", 6), ("Silkmoth", "Time", 4), ("Swallow", "Space", 4))]
HIVES = []
