"""It has to let go before it gets there.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "throwthehammer"
SEED = 2954
NAME = "It Has to Be Thrown and Not Pushed"
DESCRIPTION = "If you just push the hammer at the string then it goes thud, and it stops there, and it holds it, and there is no noise, there is only a thud. So you can not be joined on to it. When you press the key down there is a bit of wood that goes up, and it pushes another bit, and that has got a little elbow in it, and right at the end the elbow gives way. On purpose. So the hammer goes the last bit all by itself. It is thrown. And then it falls back and it gets caught, so that it does not have another go. And there is a felt thing that gets off the string to let it sing, and sits on it again. And there are eighty eight. And it took one man in Florence to think of it, and nobody wrote down his birthday right."
SUBJECT = "The piano action: key, jack, escapement, hammer thrown at the string, back check and damper, invented by Bartolomeo Cristofori in Florence about 1700"
ORIGIN = {
    "maker": "one man in Florence, and nobody got his birthday right",
    "today": "somebody is going up it from one end to the other",
    "needs": "you to let go",
}
KEYS, FELT, WOODEN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)

N = 26                                                                       # there are eighty eight really, but they would not go round


def build(w):
    for m, z in enumerate((-150.0, -90.0, -30.0, 30.0, 90.0, 150.0)):         # the strings go right round it, very tight
        r = math.sqrt(452.0 ** 2 - z * z) + 6
        n = 58
        for i in range(n):
            g = math.tau * i / n
            buzz = 11 * math.sin(9 * g) * math.exp(-((math.remainder(g - 1.9, math.tau)) / 0.7) ** 2)
            o, t = np.array([math.cos(g), math.sin(g), 0]), np.array([-math.sin(g), math.cos(g), 0])
            fill(w, o * (r + buzz) + Z * z, o, t, (11, 11, math.tau * r / n * 0.9), W.BLUE, "string", 436)
    for k in range(N):
        g = math.tau * k / N + 1.9
        phase = k / N                                                        # nought is only just pressed. They have all had a go, one after another
        o, t = np.array([math.cos(g), math.sin(g), 0]), np.array([-math.sin(g), math.cos(g), 0])
        thrown = math.exp(-(math.remainder(phase - 0.0, 1.0) / 0.075) ** 2)    # how near the hammer is
        down = 1.0 if phase < 0.16 or phase > 0.95 else max(0.0, 1 - (phase - 0.16) / 0.10)
        black = k % 7 in (1, 3, 6)
        reach = 1090.0 if not black else 1000.0
        first = 830.0
        m = round((reach - first) / 52)
        for i in range(m):                                                   # the key
            r = first + (reach - first) * (i + 0.5) / m
            wide = math.tau * r / N * (0.80 if not black else 0.46)
            z = -250 + 70 * down * (r - 700) / 390 - (34 if black else 0)
            q = max(1, round(wide / 60))
            for j in range(q):
                fill(w, o * r + t * wide * ((j + 0.5) / q - 0.5) + Z * z, -Z + o * 0.18 * down, o, (wide / q * 0.9, 34 if not black else 52, (reach - first) / m * 0.88), FELT if black else W.BLUE if i == m - 1 else KEYS, "key", 455, 1160)
        for i in range(5):                                                   # it goes on inside, where nobody looks
            r = 800 - 48.0 * i
            z = -236 - 40 * down * (i / 5 - 0.1)
            fill(w, o * r + Z * z, -Z, o, (42, 30, 43), WOODEN, "lever", 455, 1160)
        base = o * 640 + Z * (-196 - 34 * down)
        elbow = o * 676 + Z * (-90 - 26 * down) + t * 8
        for a, b, dom in ((base, elbow, WOODEN), (elbow, o * (640 - 26 * down) + Z * (-20 - 20 * down) + t * 8, KEYS)):
            d = b - a                                                        # the bit that pushes, and its elbow
            c = max(2, round(np.linalg.norm(d) / 42))
            for i in range(c):
                fill(w, a + d * (i + 0.5) / c, t, d, (24, 30, np.linalg.norm(d) / c * 0.86), dom, "elbow")
        far = 86 - 62 * thrown                                               # how far off the string
        hinge = o * 800 + Z * 40
        hit = o * (476 + far) + Z * (-10)
        d = hinge - hit
        c = round((np.linalg.norm(d) - 60) / 48)
        for i in range(c):
            fill(w, hit + d * (62 + 48 * (i + 0.5)) / np.linalg.norm(d), t, d, (15, 17, 43), WOODEN, "hammer")
        for i in range(7):                                                   # it has got a felt nose
            a = -1.45 + 2.9 * i / 6
            n_ = -o * math.cos(a) + Z * math.sin(a)
            fill(w, hit + o * 34 + n_ * 38, n_, t, (17, 11, 50), FELT, "hammer nose", 448)
        fill(w, hit + o * 40, t, o, (20, 40, 26), W.BLUE, "hammer nose", 448)
        fill(w, hinge + o * 24, t, Z, (40, 34, 62), KEYS, "hinge")
        lift = 48 * down                                                     # this one gets off the string, to let it sing
        a = o * (484 + lift) + Z * 118
        for i in range(2):
            fill(w, a + Z * 46 * i, o, t, (54, 20, 40), FELT, "damper", 448)
        for i in range(5):
            fill(w, a + o * (34 + 46.0 * i) + Z * (30 + 14.0 * i), t, o + Z * 0.3, (14, 14, 42), WOODEN, "damper wire", 448)
    for r, z, dom, n, size in ((842.0, 90.0, WOODEN, 84, (60, 44)), (770.0, 210.0, WOODEN, 78, (54, 40)), (1120.0, -120.0, KEYS, 112, (30, 70))):
        for i in range(n):
            g = math.tau * i / n
            o, t = np.array([math.cos(g), math.sin(g), 0]), np.array([-math.sin(g), math.cos(g), 0])
            fill(w, o * r + Z * z, o, t, (size[1], 20, math.tau * r / n * 0.88), dom if i % 9 else W.BLUE, "rail", 455, 1165)
    for k in range(3):                                                       # the lid is up, at the back
        for i in range(-12, 13):
            for j in range(3 + k):
                x, y = 60.0 * i, 300.0 + 60 * j + 150 * k
                z = 640.0 + 90 * k - 0.0002 * x * x
                fill(w, np.array([x, y, z]), np.array([0, 0.5, -1.0]), X, (56, 17, 56), WOODEN if (i + j) % 7 else W.BLUE, "lid")
    for i in range(16):                                                      # and this is what comes out
        a = 0.5 * i
        c = np.array([(640 + 12 * i) * math.cos(a + 2.0), (640 + 12 * i) * math.sin(a + 2.0) * 0.8, -560.0 - 6 * i])
        if not fits(c, 560, 1090):
            continue
        for q in W.fibonacci(12):
            fill(w, c + (q * np.array([34, 24, 20.0])), q, W.tangent_pair(q)[0], (20, 11, 20), FELT if i % 2 else KEYS, "note")
        for m in range(4):
            fill(w, c + X * 32 + UP * (24 + 33.0 * m), X, UP, (10, 10, 30), FELT if i % 2 else KEYS, "note")
        fill(w, c + X * 50 + UP * 128, Z, X - UP * 0.6, (22, 10, 40), FELT if i % 2 else KEYS, "note")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hammer nose", "string", "note", "damper", "elbow", "hammer", "key", "lever", "hinge", "damper wire", "rail", "lid")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1172], [0, 0, 0], 114),
    "hammers": eye([-640, 640, -660], [-300, 330, 0], 104),
    "keys": eye([420, -960, -520], [300, -300, 0], 104),
    "behind": eye([-260, -300, 1100], [60, 60, 0], 104),
}
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Score", "cytoplasm": ("Note", "even"), "sky": "Recitals"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Beetle", "Time", 3), ("Butterfly", "Time", 3), ("Glasscud", "Time", 3))]
HIVES = []
