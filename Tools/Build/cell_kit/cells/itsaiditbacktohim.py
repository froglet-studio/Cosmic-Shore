"""He said a nursery rhyme down it, and it said it back.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itsaiditbacktohim"
SEED = 2879
NAME = "Nobody Had Ever Said a Thing Twice Before"
DESCRIPTION = "It is a drum with a groove round it, and somebody has wrapped it up in tinfoil, like a sandwich. There is a horn, and at the little end of the horn there is a skin, and on the skin there is a pin. He gave the drawing to a man who made things, and the man did not know what it was for. He thought it was a joke. So he turned the handle, and he shouted down the horn, Mary had a little lamb. That was all that he could think of. And the skin shook, and the pin went up and down in the tinfoil. It made some little dents. He wound it back to the beginning. And he turned the handle again, and somebody in there said, Mary had a little lamb. It was very small and scratchy, and it was him. The man who had made it went quite white. Nobody had ever heard that. Everything that anybody had ever said, in the whole of the world, had been said the once, and then it was gone. You could do it about four times before the tinfoil wore out. He could hardly hear it himself, he was very nearly deaf. He used to bite the horn."
SUBJECT = "Edison's tinfoil phonograph 1877, John Kruesi, Mary had a little lamb, recording horn, diaphragm and stylus, grooved cylinder, sound recording"
ORIGIN = {
    "maker": "a horn, a pin, and a drum with tinfoil round it",
    "today": "he has wound it back to the beginning",
    "needs": "somebody to turn the handle",
}
HORN, FOIL, VOICE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def curve(pts, n):
    """One smooth line that every one of these pulls at (de Casteljau)."""
    t = np.linspace(0, 1, n)[:, None]
    row = [np.repeat(np.array(p, float)[None], n, 0) for p in pts]
    while len(row) > 1:
        row = [a * (1 - t) + b * t for a, b in zip(row, row[1:])]
    return row[0]


DRUM = np.array([0.0, -720.0, -420.0])


def build(w):
    way = curve([DRUM + np.array([0, 150, 30]), [0, -500, -40], [0, -760, 420], [0, -240, 900], [0, 60, 760], [0, 40, 470], [0, 30, 210]], 400)
    s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    L = s0[-1]
    at = lambda s: np.array([np.interp(s, s0, way[:, k]) for k in range(3)])
    s = 0.0
    row = 0
    while s < L - 4:                                                         # the horn. It opens like a flower
        t = s / L
        r = 26 + 90 * t + 735 * max(0.0, (t - 0.42) / 0.58) ** 2.7
        p, q = at(s), at(s + 4)
        d = W.unit(q - p)
        e1 = X
        e2 = W.unit(np.cross(d, e1))
        k = 8 if r < 70 else 24
        dr = 735 * 2.7 * max(0.0, (t - 0.42) / 0.58) ** 1.7 / 0.58 / L
        long = 40.0 / math.sqrt(1 + dr * dr)
        for i in range(k):
            g = math.tau * i / k
            o = e1 * math.cos(g) + e2 * math.sin(g)
            petal = 1 + (0.055 * math.cos(8 * g) if t > 0.75 else 0) * (t - 0.75) * 4
            c = p + o * r * petal
            along = W.unit(d + o * dr)
            if fits(c, 425, 1172):
                w.part = "horn"
                rim = s + long * 1.5 > L
                w.plate(c, W.unit(o - d * dr), along, (math.tau * r / k * 0.92, 18 if rim else 11, 37), HORN if rim or (i % 6 == 0 and r > 70) else W.BLUE)
        s += long
        row += 1
    for m in range(-7, 8):                                                   # the drum, with a groove round it
        k = 26
        for i in range(k):
            g = math.tau * i / k
            o = UP * math.cos(g) + Z * math.sin(g)
            p = DRUM + X * (46 * m + 46 * (i / k - 0.5)) + o * 128
            if fits(p, 425, 1172):
                w.part = "drum"
                dent = math.sin(1.7 * i + 2.3 * m) * math.sin(0.6 * i * m + 1) > 0.25 and m < 3
                w.plate(p - o * (7 if dent else 0), o, np.cross(X, o) + X * 0.05, (32, 13, math.tau * 128 / k * 0.93), FOIL if dent or m % 7 == 0 else W.BLUE)
    for x in range(-15, 16):                                                 # a long screw, so that it goes along as it goes round
        if abs(x) < 9:
            continue
        for i in range(7):
            g = math.tau * (i + 0.5 * x) / 7
            o = UP * math.cos(g) + Z * math.sin(g)
            p = DRUM + X * 38 * x + o * 25
            if fits(p, 425, 1172):
                w.part = "screw"
                w.plate(p, o, X, (21, 10, 33), FOIL if (i + x) % 7 < 2 else W.BLUE)
    c = DRUM + X * 480
    for i in range(24):                                                      # a wheel, to keep it steady
        g = math.tau * i / 24
        o = UP * math.cos(g) + Z * math.sin(g)
        for r, dom in ((150, FOIL), (122, W.BLUE)):
            if fits(c + o * r, 425, 1174):
                w.part = "wheel"
                w.plate(c + o * r, o, np.cross(X, o), (40, 16, math.tau * r / 24 * 0.92), dom)
        if i % 4 == 0:
            w.plate(c + o * 70, X, o, (15, 14, 66), W.BLUE)
    c = DRUM - X * 590
    for m in range(5):                                                       # and a handle
        w.part = "handle"
        w.plate(c + UP * (30 * m), X, UP, (21, 17, 28), FOIL)
    for m in range(4):
        w.plate(c + UP * 130 - X * (20 + 29 * m), UP, X, (31, 31, 27), VOICE if m else FOIL)
    for x in (-420, 420):                                                    # what it stands on
        for z in (-90, 90):
            for m in range(4):
                p = DRUM + np.array([x, -34 - 38 * m, z * (0.4 + 0.2 * m)])
                if fits(p, 425, 1174):
                    w.part = "stand"
                    w.plate(p, Z, UP, (31, 25, 37), FOIL if m == 3 else W.BLUE)
    for x in range(-8, 9):
        for z in range(-4, 5):
            p = DRUM + np.array([62.0 * x, -196, 56.0 * z])
            if fits(p, 425, 1174):
                w.part = "board"
                w.plate(p, UP, X, (53, 17, 59), W.BLUE if (x + 2 * z) % 9 else FOIL)
    for i in range(13):                                                      # and out it comes, very small and scratchy, and then it is not so small
        r = 470 + 46 * i
        z = -120 - 46 * i
        k = 20 + 2 * i
        for j in range(k):
            g = math.tau * (j + 0.5 * (i % 2)) / k
            shake = 24 * math.sin(3 * g + i) * math.sin(5 * g - 2 * i)
            o = np.array([math.cos(g), math.sin(g), 0])
            p = o * (r + shake) * 0.80 + Z * z
            if fits(p, 440, 1165) and i % 2 == 0 and (j * 0.7549 + i * 0.31) % 1 < 0.72 and p[1] > -480:
                w.part = "voice"
                w.plate(p, o + Z * 0.4, np.cross(Z, o), (15, 13, 28 + 26 * ((j * 0.5698) % 1)), VOICE)
    for e, k, a in ((-1, 1.65, ((0.6, 0.4), (0.5, 1.1))), (1, 1.5, ((0.4, 1.2), (0.4, 1.2)))):       # the man who had made it went quite white
        man(w, np.array([700.0 * e, -790.0, -330.0]), UP, np.array([-0.85 * e, 0, -0.35]), VOICE if e < 0 else W.BLUE, k, a, hat=VOICE, part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "handle", "wheel", "horn", "drum", "screw", "man", "voice", "stand", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -90, 0], 120),
    "drum": eye([-420, -440, -1040], [-40, -720, -400], 88),
    "side": eye([1090, 160, -320], [0, -140, 200], 108),
    "behind": eye([-420, 300, 1050], [0, -200, 200], 106),
}
PARTS = {"nucleus": "Television", "membrane": "Score", "cytoplasm": ("Nurseryfloor", "even"), "sky": "Sittinginfront"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
