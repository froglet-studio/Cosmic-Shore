"""One duck, on still water, and what still water does about it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "calmontop"
SEED = 3181
NAME = "You Should See the Feet"
DESCRIPTION = "It is a very still evening and there was not a mark on the water until she came across it. Everything that swims makes this same shape, a duck or a battleship, and it is always exactly this wide, and nobody could say why for about two hundred years. The waves lean out on both sides like feathers and there are others that go straight across in between. She is not in any hurry and she has not noticed. Seven small ones are coming along behind and finding it rather bumpy. Now go down through the water, and look up."
ORIGIN = {
    "maker": "one duck, going home",
    "today": "every wave she ever made, still leaving",
    "needs": "water with nothing else to do",
}
G0 = 456.0
POND = 660.0
H = W.frame([0.30, 0.55, 0.78], [-0.26, 0.86, -0.44])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

LAM = 300.0                       # the length of the waves that go straight across
_th = np.linspace(-1.36, 1.36, 260)
_k = (math.tau / LAM) / np.cos(_th) ** 2


def height(s, y):
    """Lord Kelvin's sum: s behind her, y to one side."""
    if s < 8:
        return 0.0
    f = np.cos(_k * (s * np.cos(_th) + y * np.sin(_th))) * np.exp(-(_k * 26) ** 2 * 0.35)
    return float(f.sum() * (_th[1] - _th[0]))


def on(s, y, r=POND):
    """s back along her road, which is the waist of the pond, and y across it."""
    q, lat = -s / POND, y / POND
    return ((X * math.cos(q) + Z * math.sin(q)) * math.cos(lat) + Y * math.sin(lat)) * r


ROUND = math.tau * POND


def water(w):
    w.part = "water"
    rows = 43
    pitch = math.pi * POND / rows
    for j in range(rows):
        y = (j + 0.5 - rows / 2) * pitch
        n = max(5, round(ROUND * math.cos(y / POND) / 46))
        for i in range(n):
            s = ROUND * (i + 0.5 * (j % 2)) / n
            flat = s * math.cos(y / POND) if abs(y) < POND else s
            wedge = abs(y) < 0.40 * s + 40 and s < ROUND * 0.80
            fade = min(1, (ROUND * 0.80 - s) / 500) if wedge else 0
            h = height(s, y) * 62 * fade * min(1, (900 / max(s, 60)) ** 0.25) if wedge else 0.0
            if not wedge and (i + j) % 3 == 0:                    # still water, and you can see down through it
                continue
            if wedge and abs(h) < 5 and (i + j) % 2:
                continue
            h = max(-52, min(62, h))
            p = on(s, y)
            u = W.unit(p)
            back = W.unit(on(s + 4, y) - on(s - 4, y))
            over = np.cross(u, back)
            sl = (height(s + 12, y) - height(s - 12, y)) * 62 * fade / 24 if wedge else 0
            sy = (height(s, y + 12) - height(s, y - 12)) * 62 * fade / 24 if wedge else 0
            if np.dot(over, on(s, y + 5) - p) < 0:
                over = -over
            tilt = max(-0.8, min(0.8, sl)), max(-0.8, min(0.8, sy))
            hue = A if h > 11 else (B if h < -11 else W.BLUE)
            w.plate(u * (POND + h), u - back * tilt[0] - over * tilt[1], back + u * tilt[0], (pitch * 0.93, 9, ROUND * math.cos(y / POND) / n * 0.94), hue)


def duck(w, s, y, K, hue, bill, h0=0.0, feet=True):
    p = on(s, y)
    u = W.unit(p)
    f = W.unit(on(s - 5, y) - on(s + 5, y))
    x = np.cross(u, f)
    P = lambda a, b, c: u * (POND + h0) + (x * a + f * b + u * c) * K
    prof = ((-62, 11, 25), (-46, 21, 17), (-28, 29, 13), (-8, 33, 11), (12, 33, 11), (32, 28, 14), (48, 19, 20))
    for i, (b, r, c) in enumerate(prof):
        n = 11 if K > 1.5 else 6
        for j in range(n):
            a = math.tau * (j + 0.5) / n
            o = x * math.cos(a) + u * math.sin(a) * 0.82
            w.plate(P(0, b, c) + o * r * K, o, f, (math.tau * r / n * 0.98 * K, 5 * K, 19 * K), hue if i % 3 else W.BLUE)
    for g in range(3):                                            # the tail, up
        w.plate(P(0, -72 - 8 * g, 30 + 10 * g), u + f * 0.8, -f + u, ((19 - 5 * g) * K, 4 * K, 17 * K), hue)
    for z in (-1, 1):                                             # a wing on each side, folded
        for g in range(3):
            w.plate(P(z * 35, 10 - 21 * g, 20 + 3 * g), x * z + u * 0.4, -f + u * 0.18, ((25 - 5 * g) * K, 4 * K, 24 * K), bill if g == 1 else W.BLUE)
    for g in range(4):                                            # neck
        n = 7 if K > 1.5 else 4
        for j in range(n):
            a = math.tau * j / n
            o = x * math.cos(a) + f * math.sin(a)
            r = 13 - 0.5 * g
            w.plate(P(0, 46 + 4 * g, 32 + 15 * g) + o * r * K, o, u, (math.tau * r / n * K, 4 * K, 14 * K), W.BLUE if g == 1 else hue)
    for d in W.fibonacci(22 if K > 1.5 else 10):
        d = np.asarray(d, float)
        w.plate(P(0, 62, 100) + d * 18 * K, d, W.tangent_pair(d)[0], (15 * K, 5 * K, 15 * K), hue)
    w.plate(P(0, 86, 96), u, f, (17 * K, 6 * K, 26 * K), bill)
    w.plate(P(0, 88, 90), u, f, (14 * K, 4 * K, 22 * K), bill)
    for z in (-1, 1):
        w.plate(P(z * 16, 71, 106), x * z, u, (7 * K, 5 * K, 7 * K), bill)
    if not feet:
        return
    for z in (-1, 1):                                             # going like anything
        t = 0.95 * z
        a = P(z * 13, -8, -12)
        v = W.unit(-u + f * t)
        w.plate(a + v * 14 * K, x, v, (6 * K, 6 * K, 28 * K), bill)
        c = a + v * 30 * K
        b = W.unit(f * 0.8 + u * 0.5 * z)
        for g in (-1, 0, 1):
            e = W.unit(b + x * 0.55 * g)
            w.plate(c + e * 14 * K, np.cross(x, b), e, (9 * K, 3 * K, 27 * K), bill)
        for g in range(7):                                        # and the water going round behind each one
            q = 0.7 * g
            e = -f * math.cos(q) - u * math.sin(q)
            w.plate(c - f * 34 * K + e * (12 + 2.6 * g) * K, e, np.cross(x, e), (15 * K, 4 * K, 13 * K), A)


def family(w):
    w.part = "duck"
    duck(w, 0.0, 0.0, 2.5, C, B)
    w.part = "small"
    for k in range(7):
        s = 330 + 118 * k
        y = 26 * math.sin(2.2 * k)
        duck(w, s, y, 0.95, C if k != 4 else B, B if k != 4 else C, height(s, y) * 45 + 4)


def edge(w):
    """Lilies and reeds in front, where the water is still flat, and one frog who saw it coming."""
    w.part = "lily"
    for k in range(17):
        s = ROUND * (0.86 + 0.10 * ((k * 0.618) % 1)) if k % 2 else ROUND * (0.2 + 0.6 * ((k * 0.382) % 1))
        y = (170 + 60 * (k % 7)) * (1 if k % 4 < 2 else -1) if k % 2 else (0.52 * s + 60) * (1 if k % 4 == 0 else -1)
        if abs(y) > 900:
            continue
        p = on(s, y)
        u = W.unit(p)
        a, b = W.tangent_pair(u)
        r = 40 + 9 * (k % 3)
        for j in range(9):
            q = math.tau * j / 10 + k
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(u * (POND + 17) + o * r * 0.80, u, o, (0.35 * r, 8, r * 0.46), C)
        w.plate(u * (POND + 17), u, a, (0.72 * r, 8, 0.72 * r), B if k % 3 else C)
        if k % 3 == 0:
            for j in range(7):
                q = math.tau * j / 7
                o = a * math.cos(q) + b * math.sin(q)
                w.plate(u * (POND + 44) + o * 22, o - u * 0.4, u + o * 0.7, (13, 5, 32), A)
    w.part = "reed"
    for k in range(46):
        q = 2.39996 * k
        z = 1 if k % 2 else -1
        d = W.unit(Y * z + (X * math.cos(q) + Z * math.sin(q)) * 0.09 * math.sqrt(k + 2))
        s, f = W.tangent_pair(d)
        tall = 350 + 60 * ((k * 0.618) % 1)
        lean = W.unit(d + s * 0.10 * math.sin(k) + f * 0.10 * math.cos(2 * k))
        for g in range(6):
            w.plate(d * (G0 + 4) + lean * tall * (g + 0.5) / 6, s, lean, (11 - g, 7, tall / 6 * 0.96), W.BLUE if g < 2 else C)
        if k % 3 == 0:
            w.plate(d * (G0 + 4) + lean * (tall + 34), s, lean, (21, 21, 62), B)


def below(w):
    """Those who only ever see the feet."""
    w.part = "fish"
    for k in range(16):
        s = 150 + 210 * k
        y = 230 * math.sin(1.9 * k)
        c = on(s, y, 545 + 18 * math.sin(3 * k))
        u = W.unit(c)
        f = W.unit(on(s - 5, y) - on(s + 5, y))
        f = W.unit(f + u * 0.25)
        x = np.cross(u, f)
        for g in range(5):
            r = (8, 15, 18, 14, 7)[g]
            for z in (-1, 1):
                w.plate(c + f * (2 - g) * 19 + x * z * r * 0.5, x * z + f * 0.1, f, (r * 2, 6, 18), (C if k % 2 else A) if g % 2 else W.BLUE)
        for z in (-1, 1):
            w.plate(c - f * 62 + u * 11 * z, x, -f + u * 0.8 * z, (12, 5, 27), A)




def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """The bottom: ribs of light that have come through the waves above."""
    def hue(lat, q):
        s = (-q % math.tau) * POND
        if abs(lat) < 1.2 and height(s, lat * POND) > 0.35 and s < ROUND * 0.75:
            return A, 3
        return W.BLUE, 0
    ball(w, 40, 12, hue)


def build(w):
    family(w)
    edge(w)
    below(w)
    water(w)
    core(w)
    land.first(w, "duck", "small", "lily", "reed", "fish", "water", "core")
    beds(w, G0 - 4)
    room.open_starts(w)




def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def see(s, y, r, s2, y2, r2, fov):
    p = on(s, y, r)
    return look(p, on(s2, y2, r2), fov, p)


SHOTS = {
    "whole": see(820, 190, 1100, 420, 0, 560, 108),
    "duck": see(-330, 190, 800, 0, 0, 730, 84),
    "behind": see(1180, 0, 850, 380, 0, 690, 100),
    "feet": see(250, 120, 545, -10, 0, 640, 100),
    "feathers": see(1500, 330, 800, 900, 120, 660, 104),
    "still": see(-900, 60, 760, -100, 0, 690, 100),
}
PARTS = {"nucleus": "Splash", "membrane": "Contours", "cytoplasm": ("Rain", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
