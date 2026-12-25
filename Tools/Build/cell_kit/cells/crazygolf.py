"""Nine holes of crazy golf on one small ball, so the last hole ends where the first begins: loops, mills, castles, a volcano that swallows the ball.

Each hole is a strip of carpet with a kerb, something silly in the middle, and a flag. The dotted lines overhead are shots that were hit too hard.
"""
import math

import numpy as np

import land
import world as W

KEY = "crazygolf"
SEED = 941
NAME = "Nine Holes"
DESCRIPTION = "Crazy golf right round the world. Loop the loop, slip between the sails of the mill, storm the castle gate, drop into the volcano, and look out for a ball as big as you are."
ORIGIN = {
    "maker": "players who made the way to a crystal harder on purpose, because it was more fun",
    "today": "a crystal is taken by the shortest road (ECOSYSTEM 12)",
    "needs": "a creature that hides crystals behind puzzles",
}
H = W.frame([0.33, -0.48, 0.81], [0.85, 0.5, 0.1])
G0 = 460.0
HOLES = [W.unit(H @ d) for d in W.fibonacci(9)]
KIND = ["loop", "mill", "volcano", "castle", "tunnel", "loop", "castle", "mill", "volcano"]
LONG = 0.40                                                      # half a fairway, in radians
SEG = {1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}


def axes(k):
    d = HOLES[k]
    a, b = W.tangent_pair(d)
    e = 0.9 * k
    return d, a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)


def on(k, s, t, h=0.0):
    """A place on hole k: s along the fairway from -1 (tee) to 1 (cup), t across it in units, h above the carpet."""
    d, a, b = axes(k)
    x = s * LONG
    return W.unit(d * math.cos(x) + a * math.sin(x) + b * t / G0) * (G0 + 14 + h)


def frame_at(k, s):
    up = W.unit(on(k, s, 0))
    go = W.unit(on(k, s + 0.01, 0) - on(k, s - 0.01, 0))
    return up, go, np.cross(up, go)


def grow(w, start, pivot, f):
    """Everything laid since `start`, made f times as large about a point on the ground."""
    for i in range(start, len(w.c)):
        w.c[i] = pivot + (np.asarray(w.c[i]) - pivot) * f
        t = np.asarray(w.s[i], float)
        w.s[i] = tuple(t * f) if isinstance(w.s[i], tuple) else t * f


def fairway(w, k):
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    n = 11
    for i in range(n):
        s = -1 + 2 * (i + 0.5) / n
        up, go, side = frame_at(k, s)
        L = 2 * LONG * G0 / n
        for t in (-37, 0, 37):
            w.part = "carpet"
            if abs(s) > 0.80 and t == 0 and s > 0:
                continue
            w.plate(on(k, s, t), up, go, (33, 7, L * 0.95), team if i % 2 else W.BLUE)
        for g in (-1, 1):
            w.part = "kerb"
            w.plate(on(k, s, g * 65, 8), up, go, (13, 24, L * 0.95), trim)
    for s in (-1.045, 1.045):
        up, go, side = frame_at(k, s)
        w.part = "kerb"
        for t in (-34, 34):
            w.plate(on(k, s, t, 8), up, side, (13, 24, 62), trim)
    up, go, side = frame_at(k, 0.88)                             # the cup, its flag, and the number on the flag
    c = on(k, 0.88, 0)
    w.part = "cup"
    w.rod([c + (go * math.cos(e) + side * math.sin(e)) * 21 + up * 3 for e in np.linspace(0, math.tau, 13)], 8, 8, 11, W.BLUE, normal=lambda _c: up, fill=0.9)
    w.part = "flag"
    start = len(w.c)
    w.rod([c, c + up * 236], 8, 8, 58, W.BLUE, normal=lambda _c: side, fill=0.98)
    m = c + up * 188 + go * 58
    for i in range(3):
        for j in range(3):
            w.plate(m + go * (i - 1) * 34 + up * (j - 1) * 30, side, go, (28, 5, 32), team)
    for face in (-1, 1):
        for ch in SEG[k + 1]:
            px, py, tall = {"a": (0, 30, 0), "g": (0, 0, 0), "d": (0, -30, 0), "f": (-1, 15, 1), "b": (1, 15, 1), "e": (-1, -15, 1), "c": (1, -15, 1)}[ch]
            w.plate(m + side * face * 9 + go * px * 17 * face + up * py, side, up if tall else go, (8, 6, 24 if tall else 26), trim)
    grow(w, start, c, 1.35)


def loop(w, k):
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    up, go, side = frame_at(k, -0.05)
    R, n = 118.0, 24
    c0 = on(k, -0.05, 0, R + 6)
    for i in range(n + 1):
        e = math.tau * i / n
        shift = side * (i / n - 0.5) * 74
        o = -up * math.cos(e) + go * math.sin(e)
        t = go * math.cos(e) + up * math.sin(e)
        w.part = "loop"
        w.plate(c0 + o * R + shift, o, t, (62, 7, math.tau * R / n * 0.93), trim if i % 2 else team)
        for g in (-1, 1):
            w.plate(c0 + o * (R - 9) + shift + side * g * 36, side, t, (18, 7, math.tau * (R - 9) / n * 0.93), W.BLUE)
    w.part = "prop"
    for g in (-1, 1):
        for h in (-1, 1):
            w.rod([on(k, -0.05 + h * 0.30, g * 96), c0 + side * g * 84 + go * h * 20], 11, 11, 52, W.BLUE, normal=lambda _c: side, fill=0.97)
        w.rod([c0 + side * g * 84 - go * 34, c0 + side * g * 84 + go * 34], 14, 14, 60, trim, normal=lambda _c: up)


def mill(w, k):
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    up, go, side = frame_at(k, 0.0)
    c = on(k, 0, 0)
    w.part = "tower"
    n = 12
    for j in range(6):
        r0, h = 84 - 7 * j, 38 * j
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = go * math.cos(e) + side * math.sin(e)
            if j < 2 and abs(o @ side) < 0.55:
                continue                                         # the ball's way through
            w.plate(c + o * r0 + up * (h + 20), o + up * 0.18, up, (math.tau * r0 / n * 0.9, 8, 35), team if (j + (i % 2)) % 3 == 0 else W.BLUE)
    w.part = "cap"
    for j, (r, h) in enumerate(((52, 236), (32, 262), (12, 280))):
        for i in range(8 if j < 2 else 4):
            e = math.tau * (i + 0.5) / (8 if j < 2 else 4)
            o = go * math.cos(e) + side * math.sin(e)
            w.plate(c + o * r + up * h, o * 0.8 + up, np.cross(up, o), (30, 8, math.tau * r / (8 if j < 2 else 4) * 0.86), trim)
    hub = c - go * 86 + up * 214
    w.part = "sail"
    w.rod([hub + go * 40, hub - go * 14], 13, 13, 40, W.BLUE, normal=lambda _c: up)
    for i in range(4):
        e = math.tau * i / 4 + 0.35 + k
        o = up * math.cos(e) + side * math.sin(e)
        t = np.cross(go, o)
        w.rod([hub - go * 12 + o * 12, hub - go * 12 + o * 176], 9, 9, 54, W.BLUE, normal=lambda _c: go, fill=0.97)
        for s in range(5):
            for g in range(2):
                w.plate(hub - go * 12 + o * (52 + 27 * s) + t * (15 + 21 * g), go + t * 0.25, o, (18, 5, 24), team if (s + g) % 2 else trim)


def volcano(w, k):
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    up, go, side = frame_at(k, 0.05)
    c = on(k, 0.05, 0)
    w.part = "cone"
    for j in range(7):
        q = (j + 0.5) / 7
        r = 128 - 86 * q ** 0.75
        n = max(8, round(math.tau * r / 40))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = go * math.cos(e) + side * math.sin(e)
            if j < 3 and abs(o @ side) < 0.34:
                continue
            lava = (int(e / math.tau * 7) % 2 == 0 and j > 2) or j == 6
            w.plate(c + o * r + up * 176 * q, o + up * 0.62, up - o * 0.45, (math.tau * r / n * 0.88, 8, 29), trim if lava else W.BLUE if (i + j) % 3 else team)
    w.part = "burst"                                             # what it throws up: ropes that fork and fall
    top = c + up * 186
    for i in range(9):
        e = math.tau * i / 9 + 0.4 * k
        o = go * math.cos(e) + side * math.sin(e)
        reach, high = 62 + 34 * (i % 3), 150 - 34 * (i % 3)
        w.rod([top + o * (10 + reach * q) + up * (high * 4 * q * (1 - q) * 0.9 + 6) for q in np.linspace(0, 0.86, 12)], 11, 9, 30, trim if i % 3 else team, normal=lambda _c, o=o: np.cross(o, up), fill=0.85)
        w.plate(top + o * (12 + reach * 0.98) + up * 12, o + up, o - up, (20, 14, 20), team)


def castle(w, k):
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    up, go, side = frame_at(k, 0.0)
    for g in (-1, 1):
        c = on(k, 0, g * 104)
        w.part = "tower"
        for j in range(6):
            for i in range(10):
                e = math.tau * (i + 0.5 * (j % 2)) / 10
                o = go * math.cos(e) + side * math.sin(e)
                if j == 5 and i % 2:
                    continue
                r = 40 if j < 4 else 47
                w.plate(c + o * r + up * (16 + 34 * j), o, up, (math.tau * r / 10 * 0.9, 8, 31), team if j == 4 or (i % 5 == 0 and j % 2) else W.BLUE)
        w.part = "cap"
        for j, (r, h) in enumerate(((46, 226), (30, 258), (13, 290))):
            n = (10, 7, 4)[j]
            for i in range(n):
                e = math.tau * (i + 0.5) / n
                o = go * math.cos(e) + side * math.sin(e)
                w.plate(c + o * r + up * h, o + up * 0.5, np.cross(up, o), (33, 7, math.tau * r / n * 0.88), trim)
        w.part = "flag"
        w.rod([c + up * 300, c + up * 356], 7, 7, 30, W.BLUE, normal=lambda _c: side)
        w.plate(c + up * 342 + go * 26, side, go, (24, 6, 44), team)
    w.part = "gate"
    b = on(k, 0, 0)
    for i in range(9):                                           # an arch between the towers, and a portcullis half up
        e = math.pi * (i + 0.5) / 9
        w.plate(b + side * math.cos(e) * 57 + up * (62 + 57 * math.sin(e)), side * math.cos(e) + up * math.sin(e), side * -math.sin(e) + up * math.cos(e), (30, 13, 18.5), trim)
    for i in range(-2, 3):
        w.plate(b + side * i * 20 + up * (84 + 0 * i), go, up, (7, 7, 46 - 4 * abs(i)), W.BLUE)
    for i in range(-2, 3):
        w.plate(b + side * i * 25 + up * 142, go, up, (18, 14, 22 if i % 2 else 34), team)


def tunnel(w, k):
    """A pipe that lifts the ball off the carpet, ties one knot in the air and sets it down again."""
    team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    up, go, side = frame_at(k, 0.0)
    pts = []
    for q in np.linspace(0, 1, 70):
        s = -0.72 + 1.36 * q
        e = math.tau * 1.0 * q
        pts.append(on(k, s, 118 * math.sin(e) * math.sin(math.pi * q), 34 + 236 * math.sin(math.pi * q) ** 1.5))
    w.part = "pipe"
    land.tube(w, pts, lambda f: 40 + 13 * abs(2 * f - 1) ** 4, 10, 36, lambda j, i, n: None if (i + j) % 7 == 3 else team if j % 3 == 0 else trim if j % 3 == 1 and i % 2 else W.BLUE, 7, 0.93, 0.93)


def ball(w, c, R, team, k):
    spin = W.frame(W.fibonacci(12)[k % 12])
    w.part = "ball"
    for i, o in enumerate(W.fibonacci(46)):
        n = spin @ o
        w.plate(c + n * R * (0.94 if i % 3 == 0 else 1.0), n, W.tangent_pair(n)[0], (R * 0.42, 7, R * 0.42), team if i % 3 == 0 else W.BLUE)


def shots(w):
    """Shots hit too hard: a dotted arc from each tee clean over the next hole, with the ball still on its way."""
    for k in range(9):
        p, q = W.unit(on(k, -0.9, 0)), W.unit(on((k + 4) % 9, 0.2, 0))
        far = math.acos(max(-1, min(1, float(p @ q))))
        P = []
        for x in np.linspace(0, 1, 90):
            d = (p * math.sin((1 - x) * far) + q * math.sin(x * far)) / math.sin(far)
            P.append(W.unit(d) * (G0 + 60 + 560 * (4 * x * (1 - x)) ** 0.75))
        P = W.resample(np.array(P), 44)
        stop = int(len(P) * (0.42 + 0.35 * ((k * 0.618) % 1)))
        w.part = "dots"
        for i in range(3, stop - 2, 2):
            go = P[i + 1] - P[i]
            w.plate(P[i], P[i], go, (20, 12, 32), W.TEAMS[k % 3])
        ball(w, P[stop], 64 + 8 * (k % 3), W.TEAMS[k % 3], k)


def clubs(w):
    """Somebody very large has just putted out, and left the clubs in the air."""
    for k, v in enumerate(([0.6, 0.7, 0.35], [-0.75, 0.1, 0.65], [0.1, -0.6, -0.8], [-0.2, 0.85, -0.5])):
        d = W.unit(H @ np.array(v))
        a, b = W.tangent_pair(d)
        go = W.unit(a * math.cos(2 * k) + b * math.sin(2 * k))
        lean = W.unit(d * 0.34 + go)
        side = np.cross(lean, W.unit(d - lean * (d @ lean)))
        foot = d * 800 - go * 300
        team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "club"
        w.rod([foot + lean * 40, foot + lean * 470], 17, 17, 58, W.BLUE, normal=lambda _c: side, fill=0.98)
        for s in range(5):                                       # the grip, bound round
            w.rod([foot + lean * (480 + 34 * s), foot + lean * (510 + 34 * s)], 27, 27, 30, trim if s % 2 else team, normal=lambda _c: side)
        f = np.cross(side, lean)
        for x in range(-2, 3):                                   # the head: a blade as long as a house, with a sole and a face
            for y in range(2):
                w.plate(foot + side * x * 36 + lean * (4 - 30 * y) + f * 16, f, side, (27, 9, 33), team)
            w.plate(foot + side * x * 36 - lean * 44 + f * 2, lean, side, (34, 9, 33), trim)
            w.plate(foot + side * x * 36 + lean * 22 - f * 4, lean, side, (30, 9, 33), trim if x == 0 else W.BLUE)


def rough(w):
    """The grass between: mown in rings round each hole, with bunkers of raked sand."""
    S = np.array(HOLES)
    B = np.array([W.unit(HOLES[k] + HOLES[(k + 2) % 9] * 0.9) for k in range(9)])
    for i, p in enumerate(W.fibonacci(1100)):
        t = [math.acos(max(-1, min(1, x))) for x in S @ p]
        k = int(np.argmin(t))
        d, a, b = axes(k)
        if abs(math.atan2(p @ a, p @ d)) < LONG * 1.12 and abs(p @ b) * G0 < 74:
            continue
        g = W.unit(np.cross(S[k], p) + 1e-6)
        w.part = "grass"
        sand = float((B @ p).max()) > math.cos(0.13)
        w.plate(p * (G0 - (12 if sand else 6)), p, g, (32, 6, 37), W.TEAMS[(k + 2) % 3] if sand else W.TEAMS[k % 3] if int(t[k] * 11) % 4 == 0 else W.BLUE)
        if i % 24 == 7 and not sand:
            w.sow(p * G0, p, (W.BED, W.CLIMB, W.WATER)[i // 24 % 3])


def build(w):
    make = {"loop": loop, "mill": mill, "volcano": volcano, "castle": castle, "tunnel": tunnel}
    for k in range(9):
        fairway(w, k)
        start = len(w.c)
        make[KIND[k]](w, k)
        grow(w, start, on(k, 0, 0), 1.0 if KIND[k] == "tunnel" else 1.38)
    clubs(w)
    shots(w)
    rough(w)
    land.first(w, "cup", "flag", "sail", "loop", "gate", "pipe", "cap", "burst", "cone", "tower", "prop", "carpet", "kerb", "club", "ball", "dots")


def by(k, s, t, h, h2, fov=86):
    up, _, _ = frame_at(k, 0)
    return {"pos": on(k, s, t, h).tolist(), "target": on(k, 0, 0, h2).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "loop": by(0, -0.9, 280, 260, 150),
    "mill": by(1, -1.5, 200, 270, 190),
    "volcano": by(2, -0.8, 320, 310, 190),
    "castle": by(3, -1.6, 110, 240, 160),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Veins", "cytoplasm": ("Pappus", "streams"), "sky": "River"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 6), ("Swallow", "Space", 6), ("Beetle", "Mass", 5), ("Jerboa", "Charge", 5), ("Hummingbird", "Space", 4))]
HIVES = []
