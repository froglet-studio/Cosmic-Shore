"""It is only three clicks, and they had come two thousand miles.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlythreeclicks"
SEED = 2888
NAME = "He Had It on the End of a Kite"
DESCRIPTION = "The world is round. So if you are in Cornwall and you want to shout to somebody in America then it is no good, there is a great hill of sea in the way. They all told him so. It will go off into space, they said, in a straight line, like a lamp. But he thought that he would try. He had a great big wheel of masts put up, and the wind blew it over. He put up another one the other side, and the wind blew that one over as well. So he went there with some kites. It was December. He was in a room on the top of a hill, by a tower, and it was blowing a gale. The first kite broke off and went out to sea. And he had a cup of cocoa, and he put on the thing for his ear. And every day at the same time there was somebody in Cornwall, going click, click, click. It was only the letter S. He listened, and he passed it to the other man. Can you hear anything? he said. They could not know why it had worked. There is a sort of a ceiling up there, and nobody had ever seen it, and it had bounced. Some people say that he only thought he heard it. But he was right, all the same. It does."
SUBJECT = "Marconi's first transatlantic wireless signal 1901, Signal Hill Newfoundland, Poldhu Cornwall, kite aerial, Morse letter S, ionosphere reflection, spark transmitter"
ORIGIN = {
    "maker": "a kite, a gale, and somebody in Cornwall going click",
    "today": "he is passing it to the other man, can you hear anything",
    "needs": "a sort of a ceiling, that nobody has ever seen",
}
MAST, KITE, SEA = W.TEAMS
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

MID = np.array([0.0, -1500.0, 0.0])              # the world is round, and this is the top of it
BIG = 930.0


def hill(x, z, up=0.0):
    r2 = x * x + z * z
    return np.array([x, MID[1] + math.sqrt(max(0.0, BIG * BIG * 1.6 - r2 * 0.62)) - 190 + up, z])


def line(w, a, b, dom, part, wide=11, step=44, every=0):
    d = b - a
    L = np.linalg.norm(d)
    n = max(1, round(L / step))
    for m in range(n):
        p = a + d * (m + 0.5) / n
        if fits(p, 425, 1172):
            w.part = part
            w.plate(p, W.tangent_pair(d / L)[0], d, (wide, wide, L / n * 0.92), dom if not every or m % every else W.BLUE)


def build(w):
    for i in range(900):                                                     # a great hill of sea in the way
        g = i * W.GOLDEN
        r = 1020 * math.sqrt((i + 0.5) / 900)
        x, z = r * math.sin(g), -r * math.cos(g)
        h = 17 * math.sin(x / 46.0 + 1.6 * math.sin(z / 150.0))
        p = hill(x, z, h)
        if abs(x) > 700 or not fits(p, 440, 1165):
            continue
        n = W.unit(np.array([x * 0.0006 - 0.36 * math.cos(x / 46.0 + 1.6 * math.sin(z / 150.0)), 1, z * 0.0006]))
        w.part = "sea"
        w.plate(p, n, Z, (31, 12, 66), SEA if h > 9 else W.BLUE)
    base = hill(-790.0, -170.0, 10)                                          # a great big ring of masts, in Cornwall
    for x in range(-4, 5):
        for z in range(-6, 7):
            for e in (-1, 1):
                p = np.array([e * 830.0 + 58 * x, hill(e * 760, 0)[1] + 16 + (36 if e > 0 else 0) * math.exp(-(x * x + (z + 2) ** 2) / 9.0) * 1.6, 58.0 * z - 140])
                if fits(p, 440, 1165):
                    w.part = "land"
                    w.plate(p, UP + 0.2 * np.array([math.sin(x * 2 + z), 0, math.cos(z * 3)]), X, (55, 24, 55), MAST if (x * 3 + z) % 7 == 0 else W.BLUE)
    tops = []
    for i in range(9):
        g = math.tau * i / 9 + 0.2
        b = base + np.array([128 * math.cos(g), 20, 128 * math.sin(g)])
        t = b + UP * 330 + np.array([30 * math.cos(g), 0, 30 * math.sin(g)])
        line(w, b, t, MAST, "mast", 16, 40, 4)
        tops.append(t)
    for i in range(9):
        line(w, tops[i], tops[(i + 1) % 9], MAST, "wire", 9, 40)
        line(w, tops[i], base + UP * 60, W.BLUE, "wire", 7, 44)
    for q in W.fibonacci(30):                                                # with a spark in it as long as your arm
        w.part = "spark"
        w.plate(base + UP * 60 + q * 34, W.tangent_pair(q)[0], q, (15, 9, 44), KITE)
    way = lambda t: np.array([-790 + 1620 * t, -330 + 4 * t * (1 - t) * 1180 if t < 0.5 else -330 + 4 * t * (1 - t) * 1180, -170 - 260 * math.sin(math.pi * t)])
    for k, t0 in enumerate((0.10, 0.18, 0.26, 0.40, 0.48, 0.56, 0.70, 0.78, 0.86)):      # click, click, click
        p, d = way(t0), W.unit(way(t0 + 0.01) - way(t0))
        e1, e2 = W.tangent_pair(d)
        for r in (62, 96):
            n = round(math.tau * r / 34)
            for i in range(n):
                g = math.tau * i / n
                o = e1 * math.cos(g) + e2 * math.sin(g)
                if fits(p + o * r, 430, 1165):
                    w.part = "click"
                    w.plate(p + o * r, o, np.cross(d, o), (26 if r < 90 else 13, 15, math.tau * r / n * 0.9), KITE if r < 90 else W.BLUE)
    for x in range(-13, 14):                                                 # there is a sort of a ceiling up there
        for z in range(-7, 6):
            px, pz = 70.0 * (x + 0.5 * (z % 2)), 74.0 * z - 40
            y = math.sqrt(max(0.0, 1120.0 ** 2 - px * px * 0.93 - pz * pz)) - 14 + 13 * math.sin(px / 90.0 + z)
            p = np.array([px, y, pz])
            if fits(p, 700, 1165) and y > 480 and (x * 5 + z * 3) % 4:
                w.part = "ceiling"
                w.plate(p, -p, X, (62, 11, 58), SEA if (x + 2 * z) % 5 == 0 else W.BLUE)
    h = np.array([800.0, hill(760, 0)[1] + 66, -250.0])                      # he was in a room on the top of a hill, by a tower
    for m in range(6):
        for i in range(12):
            g = math.tau * i / 12
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = h + np.array([60.0, 24 + 36 * m, 190.0]) + o * 58
            if fits(p, 440, 1168):
                w.part = "tower"
                w.plate(p, o, UP, (27, 18, 33), MAST if m in (0, 5) and i % 2 else W.BLUE)
    man(w, h + np.array([-90.0, 0, -80.0]), UP, np.array([-0.9, 0, -0.3]), KITE, 1.35, ((0.5, 0.9), (0.4, 0.6)), part="man")
    man(w, h + np.array([-200.0, -30, -30.0]), UP, np.array([0.9, 0, -0.5]), MAST, 1.3, ((0.7, 0.4), (0.2, 0.9)), hat=MAST, part="man")
    k0 = np.array([570.0, 610.0, -470.0])                                    # with it on the end of a kite
    n = W.unit(np.array([-0.35, 0.25, -1.0]))
    u = W.unit(np.array([0.22, 1.0, 0.18]) - n * (np.array([0.22, 1.0, 0.18]) @ n))
    s = np.cross(n, u)
    for layer in (0, 1):                                                     # it was a box, with six sides
        for i in range(6):
            a0, a1 = math.tau * i / 6, math.tau * (i + 1) / 6
            q0, q1 = n * math.cos(a0) + s * math.sin(a0), n * math.cos(a1) + s * math.sin(a1)
            for m in range(3):
                for y in range(2):
                    v = (q0 * (1 - (m + 0.5) / 3) + q1 * (m + 0.5) / 3) * 108
                    p = k0 + v + u * ((layer * 2 - 1) * 82 + 38 * (y - 0.5))
                    if fits(p, 440, 1172):
                        w.part = "kite"
                        w.plate(p, q0 + q1, q1 - q0, (35, 10, 33), KITE if y == 0 or i % 2 else W.BLUE)
            for y in range(7):
                p = k0 + q0 * 112 + u * (38 * (y - 3))
                if fits(p, 440, 1172):
                    w.part = "stick"
                    w.plate(p, q0, u, (11, 11, 35), MAST)
    last = None
    for i in range(33):                                                      # it was six hundred feet of wire, and it would not keep still
        t = i / 32
        p = (k0 - u * 130) * (1 - t) + (h + np.array([-60.0, 230, -60.0])) * t + np.array([70 * math.sin(math.pi * t), -60 * math.sin(math.pi * t), -50 * math.sin(math.pi * t)])
        if last is not None:
            line(w, last, p, KITE, "string", 9, 40)
        last = p
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "stick", "kite", "click", "spark", "mast", "wire", "string", "tower", "land", "sea", "ceiling")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1175], [0, -20, 0], 122),
    "kite": eye([180, 220, -1130], [640, 260, -360], 92),
    "masts": eye([-420, -120, -1060], [-760, -240, -170], 88),
    "behind": eye([-300, 260, 1110], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Shoptill", "membrane": "Twisters", "cytoplasm": ("Seafront", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
