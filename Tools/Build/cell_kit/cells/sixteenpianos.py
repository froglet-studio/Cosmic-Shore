"""It jumps about, and they both know where it is going to jump.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sixteenpianos"
SEED = 2920
NAME = "They Jump at the Same Time"
DESCRIPTION = "She was a film star, and everybody said that she was the most beautiful lady in the world, and she thought that was very boring. She had a table at home with a lamp and a lot of pencils, and she thought of things. And there was a war on. There was a sort of a fish that you could steer, with a wireless, and it would go and sink a ship. But if you are talking to it on the wireless then anybody can hear you, and they can shout, and then it goes round and round. And she met a man at a party who wrote music. He had written some for sixteen pianos, all at once, with nobody at them, and an aeroplane propeller. And they sat on the floor with a box of matches. And she said, what if we keep on changing the note. And he said, like when you play and I join in. So there is a roll of paper with holes in, like there is in a piano that plays by itself. And there is one in the ship, and there is one in the fish. And they both start at the same time. And whenever it comes to a hole they both jump, and there are eighty eight places to jump to, because that is how many there are on a piano. They sent it to the navy. And the navy said, you want to put a piano in a torpedo. And they put it in a drawer. It is in your telephone now."
SUBJECT = "Hedy Lamarr and George Antheil 1942 secret communication system patent, frequency hopping spread spectrum, player piano roll, torpedo guidance, 88 frequencies"
ORIGIN = {
    "maker": "a film star, a man with sixteen pianos, and a box of matches",
    "today": "it has been in a drawer since the war",
    "needs": "somebody to invent the telephone in your pocket",
}
KEYS, FISH, NOTE = W.TEAMS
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

TILT = W.unit(np.array([0.10, 1.0, -0.40]))
A = W.unit(np.cross(TILT, Z))
B = np.cross(A, TILT)
WHITE = 52


def ring(i, r, h=0.0):
    """A place over key number i. They go all the way round, and the low ones have met the high ones."""
    g = math.tau * i / WHITE
    return (A * math.sin(g) + B * math.cos(g)) * r + TILT * h


def jump(w, seq, h0, part, dom):
    """From one note to another one. Both of them do it."""
    for a, b in zip(seq, seq[1:]):
        p, q = ring(a, 905, h0), ring(b, 905, h0)
        n = max(4, round(np.linalg.norm(q - p) / 34) + 4)
        for m in range(n):
            t = (m + 0.5) / n
            g = a + (b - a) * t
            c = ring(g, 905, h0 + 150 * math.sin(math.pi * t) * (0.6 + abs(b - a) / 14))
            d = ring(a + (b - a) * (t + 0.02), 905, h0 + 150 * math.sin(math.pi * (t + 0.02)) * (0.6 + abs(b - a) / 14)) - c
            if fits(c, 460, 1165):
                w.part = part
                w.plate(c, W.unit(c), d, (15, 13, 30), dom)
        for e in range(3):
            w.part = part
            c = ring(a, 905, h0 - 6 - 12 * e)
            if fits(c, 460, 1165):
                w.plate(c, TILT, ring(a + 0.5, 905) - ring(a, 905), (52 - 13 * e, 8, 52 - 13 * e), dom)


def build(w):
    seq = [0, 5, 2, 9, 6, 13, 17, 12, 20, 24, 19, 27, 31, 26, 33, 38, 34, 42, 39, 46, 43, 50, 47, 52]
    down = set(k % WHITE for k in seq)
    for i in range(WHITE):                                                   # there are eighty eight of them, because that is how many there are
        out = W.unit(ring(i, 1.0))
        side = np.cross(TILT, out)
        dip = -16 if i in down else 0
        for m in range(5):
            r = 668 + 74.0 * m
            p = ring(i, r, -70 + dip * m / 4)
            if fits(p, 480, 1168):
                w.part = "white"
                w.plate(p, TILT, out, (math.tau * r / WHITE * 0.90, 24, 70), NOTE if i in down and m == 4 else W.BLUE)
        if i % 7 not in (2, 6):
            for m in range(3):
                p = ring(i + 0.5, 668 + 72.0 * m, -36)
                w.part = "black"
                w.plate(p, TILT, out, (52, 36, 68), KEYS)
        p = ring(i, 612, -48)
        w.part = "board"
        w.plate(p, out, side, (92, 17, math.tau * 612 / WHITE * 0.93), KEYS if i % 2 else W.BLUE)
    jump(w, seq, 118, "note", NOTE)
    for m in range(66):                                                      # there is a roll of paper, with holes in
        g = math.tau * m / 66
        o = np.array([math.sin(g), 0, -math.cos(g)])
        for k in range(7):
            v = -1 + k / 3.0
            c = (o * math.cos(0.36 * v) + UP * math.sin(0.36 * v)) * 1010
            c = c @ np.array([[1, 0, 0], [0, math.cos(0.95), math.sin(0.95)], [0, -math.sin(0.95), math.cos(0.95)]])
            if (m * 5 + k * 3) % 11 < 3 and 0 < k < 6:
                continue
            nn = W.unit(c)
            t = np.cross(nn, W.unit(np.array([0, math.cos(0.95), math.sin(0.95)])))
            if c[2] < 60:
                continue
            if fits(c, 700, 1165):
                w.part = "paper"
                w.plate(c, nn, t, (107, 7, 86), FISH if k in (0, 6) else W.BLUE)
    c = np.array([40.0, -640.0, -560.0])                                     # there was a sort of a fish that you could steer
    f = W.unit(np.array([-1.0, 0.05, -0.10]))
    a, b = W.tangent_pair(f)
    for m in range(17):
        x = 330 - 41.0 * m
        r = 74 * (1 if 3 < m < 13 else math.sqrt(max(0.05, 1 - ((3.5 - m) / 4.0) ** 2)) if m < 4 else 1 - 0.19 * (m - 12))
        n = max(6, round(math.tau * r / 34))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = a * math.cos(g) + b * math.sin(g)
            p = c + f * x + o * r
            if fits(p, 440, 1168):
                w.part = "fish"
                w.plate(p, o + f * (0.6 if m < 3 else -0.25 if m > 12 else 0), f, (math.tau * r / n * 0.9, 11, 37), FISH if m < 4 or m in (8, 13) else W.BLUE)
    for i in range(4):
        g = math.tau * i / 4 + 0.5
        o = a * math.cos(g) + b * math.sin(g)
        for m in range(3):
            w.part = "fin"
            w.plate(c - f * (250 + 16 * m) + o * (52 + 30 * m), np.cross(f, o), f, (28, 10, 72 - 12 * m), FISH)
            w.plate(c - f * 352 + o * (18 + 30 * m), f + np.cross(f, o) * 0.6, o, (30, 9, 28), NOTE)
    man(w, np.array([-420.0, 565.0, -330.0]), W.unit(np.array([-0.2, 1, 0])), np.array([0.8, 0, -0.5]), FISH, 1.4, ((0.9, 0.3), (0.4, 0.1)), part="her")
    man(w, np.array([420.0, 565.0, -330.0]), W.unit(np.array([0.2, 1, 0])), np.array([-0.8, 0, -0.5]), KEYS, 1.4, ((0.8, -0.1), (0.8, -0.1)), part="him")
    for i in range(44):                                                      # and they sat on the floor with a box of matches
        x = -240 + 480 * ((i * 0.618) % 1)
        z = -420 + 260 * ((i * 0.7549) % 1)
        p = np.array([x, 566 + 8.0 * (i % 3), z])
        g = 2.4 * i
        if fits(p, 500, 1165):
            w.part = "match"
            w.plate(p, UP, np.array([math.cos(g), 0, math.sin(g)]), (8, 8, 52), W.BLUE)
            w.plate(p + np.array([math.cos(g), 0, math.sin(g)]) * 32, UP, np.array([math.cos(g), 0, math.sin(g)]), (14, 13, 13), NOTE)
    for i in range(-9, 10):
        for j in range(5):
            p = np.array([62.0 * i, 545.0, -470 + 78.0 * j])
            if fits(p, 520, 1160):
                w.part = "rug"
                w.plate(p, UP, X, (70, 13, 56), KEYS if i % 4 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her", "him", "match", "note", "fish", "fin", "black", "white", "board", "rug", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 100, -1175], [0, -20, 0], 122),
    "fish": eye([-420, -480, -1060], [20, -620, -540], 88),
    "keys": eye([700, 620, -800], [100, -20, -200], 100),
    "floor": eye([0, 860, -790], [0, 600, -320], 92),
}
PARTS = {"nucleus": "Lovelyday", "membrane": "Hurdles", "cytoplasm": ("Confetti", "even"), "sky": "Recitals"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
