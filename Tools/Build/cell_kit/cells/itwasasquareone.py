"""It was a box, and it had to go into a round hole, and they had only got what they had got.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasasquareone"
SEED = 2870
NAME = "Has Anybody Got a Sock"
DESCRIPTION = "There were three of them on the way to the Moon, and there was a bang. So they all got into the little boat, that was only meant for two, and only for two days. They had got air. What they had got too much of was the air that they had finished with. There are tins of stuff that eat it. The little boat had used up its tins. The big one had got plenty. But the little boat's went in a round hole, and the big one's were square. Down on the ground a man came into a room and he tipped a box out on the table. That is what they have got up there, he said. There were some plastic bags, and the cover off a book, and a hose off a suit, and a lot of sticky tape, and I think there was a sock. We have got to make that go into this. And they did, and they read out how to do it over the wireless, very slowly, with a great deal of now tear off a bit as long as your arm. It looked dreadful. It looked like something that you would bring home from school. And they breathed out, and it worked."
SUBJECT = "Apollo 13 carbon dioxide scrubber, square lithium hydroxide canister in a round hole, duct tape, lunar module lifeboat, the mailbox, improvised adapter, flight plan cover"
ORIGIN = {
    "maker": "a hose, a bag, the cover off a book, and a lot of sticky tape",
    "today": "it is up on the wall, and somebody has just breathed out",
    "needs": "a sock, I think",
}
BOX, TAPE, AIR = W.TEAMS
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
    row = [np.repeat(p[None], n, 0) for p in pts]
    while len(row) > 1:
        row = [a * (1 - t) + b * t for a, b in zip(row, row[1:])]
    return row[0]


def build(w):
    f = W.unit(np.array([0.10, 0.12, -1.0]))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    c = np.array([-560.0, -120.0, -360.0])                                   # the one that is square
    h = 190.0
    n = 7
    for k, (d, a, b) in enumerate(((f, s, u), (-f, s, u), (s, f, u), (-s, f, u), (u, s, f), (-u, s, f))):
        for i in range(n):
            for j in range(n):
                x, y = (i - 3) * 54, (j - 3) * 54
                p = c + d * h + a * x + b * y
                edge = max(abs(i - 3), abs(j - 3)) == 3
                if d is f and not edge:                                      # it has got holes in, to breathe through
                    if (i + j) % 2:
                        continue
                if fits(p, 440, 1165):
                    w.part = "box"
                    w.plate(p, d, b, (50, 16, 50), BOX if edge else W.BLUE)
    for m, r in enumerate((228.0, 228.0)):                                   # sticky tape, twice round it
        y = -80 + 160 * m
        for k in range(28):
            t = k / 28 * 4
            e = int(t)
            q = (t - e) * 2 - 1
            a, d = ((s, f), (-f, s), (-s, -f), (f, -s))[e]
            p = c + d * 212 + a * q * 205 + u * y
            if fits(p, 440, 1165):
                w.part = "tape"
                w.plate(p, d, a, (46, 12, 54), TAPE)
    g = np.array([575.0, -90.0, -330.0])                                     # and the hole that is round
    f2 = W.unit(np.array([-0.30, 0.10, -1.0]))
    s2 = W.unit(np.cross(UP, f2))
    u2 = np.cross(f2, s2)
    for i in range(30):
        a = math.tau * i / 30
        o = s2 * math.cos(a) + u2 * math.sin(a)
        for m in range(6):
            p = g + o * 190 - f2 * (46 * m - 60)
            if fits(p, 440, 1165):
                w.part = "hole"
                w.plate(p, o, f2, (math.tau * 190 / 30 * 0.92, 14, 42), BOX if m == 0 or (m + i) % 5 == 0 else W.BLUE)
        p = g + o * 222 + f2 * 78
        if fits(p, 440, 1165):
            w.plate(p, f2, o, (math.tau * 222 / 30 * 0.92, 16, 56), BOX if i % 2 else W.BLUE)
    for x in range(-6, 7):                                                   # the wall that it is a hole in
        for y in range(-7, 8):
            p = g + s2 * 62 * x + u2 * 62 * y + f2 * 46
            r = math.hypot(62 * x, 62 * y)
            if r > 268 and fits(p, 470, 1160) and p[0] > 180:
                w.part = "wall"
                w.plate(p, f2, u2, (57, 13, 57), BOX if (x % 4 == 0 and y % 4 == 0) else W.BLUE)
    a = c + f * 250 + u * 40                                                 # a hose off a suit, all the way round, because it was too long
    b = g + f2 * 96
    way = curve(np.stack([a, a + f * 190 + u * 330, np.array([-190.0, 760, -640]), np.array([330.0, 820, -560]), b + f2 * 210 + u2 * 390, b + f2 * 120, b]), 260)
    seg = np.linalg.norm(np.diff(way, axis=0), axis=1)
    s0 = np.concatenate([[0], np.cumsum(seg)])
    L = s0[-1]
    k = int(L / 34)
    for i in range(k):
        t = L * (i + 0.5) / k
        p = np.array([np.interp(t, s0, way[:, e]) for e in range(3)])
        p2 = np.array([np.interp(min(L, t + 4), s0, way[:, e]) for e in range(3)])
        d = W.unit(p2 - p) if np.linalg.norm(p2 - p) > 1e-6 else -f2
        e1, e2 = W.tangent_pair(d)
        r = 66 if i % 2 else 78
        for j in range(12):
            q = math.tau * j / 12
            o = e1 * math.cos(q) + e2 * math.sin(q)
            if fits(p + o * r, 430, 1168):
                w.part = "hose"
                w.plate(p + o * r, o, d, (math.tau * r / 12 * 0.92, 12, 30), AIR if i % 4 == 0 else (TAPE if i in (1, 3, k - 2, k - 4) else W.BLUE))
    for i in range(70):                                                      # air that they have finished with, going in
        q = i * W.GOLDEN
        t = ((i * 0.7549) % 1)
        p = c + f * (250 + 300 * t) + (s * math.cos(q) + u * math.sin(q)) * (60 + 170 * t) * ((i * 0.5698) % 1) ** 0.5
        if fits(p, 440, 1165):
            w.part = "breath"
            for e, dom in ((-1, AIR), (0, W.BLUE), (1, AIR)):                # one of those, with two of those stuck on
                w.plate(p + s * 25 * e + u * 4 * e, u, s, (19 if e else 24, 15, 19 if e else 24), dom)
    low = -800.0
    tab = np.array([0.0, low + 130, -640.0])                                 # that is what they have got up there, he said
    for x in range(-6, 7):
        for z in range(-2, 3):
            w.part = "table"
            w.plate(tab + np.array([62.0 * x, 0, 56.0 * z]), UP, X, (51, 15, 58), W.BLUE if (x + z) % 5 else TAPE)
    for x in (-340, 340):
        for z in (-90, 90):
            for m in range(3):
                w.part = "table"
                w.plate(tab + np.array([x, -28 - 36 * m, z]), Z, UP, (22, 22, 34), W.BLUE)
    for i in range(26):                                                      # a roll of it
        a1 = math.tau * i / 13
        r = 40 if i < 13 else 58
        w.part = "roll"
        w.plate(tab + np.array([-250 + r * math.cos(a1), 34, r * math.sin(a1)]), [math.cos(a1), 0, math.sin(a1)], UP, (math.tau * r / 13 * 0.9, 12, 42), TAPE)
    for x in (-1, 1):                                                        # the cover off a book
        for z in range(3):
            w.part = "book"
            w.plate(tab + np.array([-60 + 45 * x, 30, -50 + 48.0 * z]), UP + X * 0.35 * x, Z, (82, 12, 44), BOX if z != 1 else W.BLUE)
    for m in range(8):                                                       # and I think there was a sock
        t = m / 7
        p = tab + (np.array([140.0, 150 - 34 * m, 0]) if m < 4 else np.array([140.0 + 34 * (m - 3), 38, 0]))
        for j in range(8):
            q = math.tau * j / 8
            o = np.array([math.cos(q), 0, math.sin(q)]) if m < 4 else np.array([0, math.cos(q), math.sin(q)])
            w.part = "sock"
            w.plate(p + o * 31, o, UP if m < 4 else X, (22, 11, 31), AIR if m % 2 == 0 else W.BLUE)
    for i in range(7):                                                       # everybody has come to look
        a1 = 1.9 + (math.tau - 3.8) * (i + 0.5) / 7
        o = np.array([math.sin(a1), 0, -math.cos(a1)])
        man(w, o * 700 + UP * low, UP, -o, TAPE if i % 2 else AIR, 1.35, ((0.6, 0.6), (0.5, 0.1)) if i % 2 else ((0.4, 0.0), (0.3, 1.0)), part="man")
    for e in (-1, 1):
        man(w, np.array([470.0 * e, low, -690.0]), UP, np.array([-e, 0, 0.1]), TAPE if e < 0 else AIR, 1.3, ((0.9, 0.0), (0.8, 0.2)), part="man")
    for i in range(240):                                                     # the floor
        g1 = i * W.GOLDEN
        r = 800 * math.sqrt((i + 0.5) / 240)
        p = np.array([r * math.sin(g1), low - 14, -r * math.cos(g1)])
        if fits(p, 480, 1165):
            w.part = "floor"
            w.plate(p, UP, [math.cos(g1), 0, math.sin(g1)], (62, 12, 50), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tape", "box", "hole", "hose", "sock", "roll", "book", "man", "table", "wall", "breath", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, -60, 0], 120),
    "table": eye([-60, -420, -1080], [0, -660, -560], 84),
    "square": eye([-420, 180, -1080], [-520, -90, -340], 84),
    "round": eye([980, 360, -480], [260, 120, -300], 104),
}
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Washing", "cytoplasm": ("Bolt", "streams"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
