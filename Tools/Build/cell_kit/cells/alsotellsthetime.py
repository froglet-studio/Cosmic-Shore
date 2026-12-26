"""The sky, in brass, with holes in it so that you can see the ground.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "alsotellsthetime"
SEED = 3183
NAME = "It Also Tells the Time"
DESCRIPTION = "This is all of the sky, made so that you can turn it. The brass net has a flame on it for every star worth knowing, with the name written up the side, and the big leaning ring is the road that the sun goes along. Underneath is the ground, which stays where it is. Hold it up by the thumb, look along the ruler at a star, turn the net until it matches, and you have the hour, the day, the way home and whether it is a good week to buy a camel. Fly in under the net and go round between the sky and the ground. The boy who polishes it has done one side."
ORIGIN = {
    "maker": "a brass-worker who had counted the stars twice",
    "today": "two balls, one inside the other, and one of them lace",
    "needs": "a sky with a front and a back",
}
G0 = 456.0
H = W.frame([0.30, 0.34, 0.89], [-0.22, 0.92, -0.32])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

NET = 745.0
POLE = W.unit(Y * 0.92 + X * 0.30 + Z * 0.25)
SUN = W.unit(POLE * math.cos(0.41) + W.unit(np.cross(POLE, Z)) * math.sin(0.41))


def hoop(w, n, r, cut, wide, thick, parts, hue, tall=False):
    """A ring round n, cut of the way up it, with marks."""
    s, f = W.tangent_pair(n)
    rr, h = r * math.sqrt(1 - cut * cut), r * cut
    for j in range(parts):
        q = math.tau * (j + 0.5) / parts
        o = s * math.cos(q) + f * math.sin(q)
        p = o * rr + n * h
        u = W.unit(p)
        w.plate(p, n if tall else u, np.cross(n, o), (wide, thick, math.tau * rr / parts * 0.97), hue(j))


def frame(w):
    """What holds the sky up, and the ring for your thumb."""
    w.part = "frame"
    side = W.unit(np.cross(POLE, Z))
    front = np.cross(side, POLE)
    hoop(w, side, 1030, 0.0, 74, 17, 84, lambda j: B if j % 7 else C)
    hoop(w, side, 1056, 0.0, 26, 13, 120, lambda j: W.BLUE if j % 2 else A)
    hoop(w, POLE, 1030, 0.0, 74, 17, 84, lambda j: A if j % 7 else C)
    hoop(w, POLE, 1056, 0.0, 26, 13, 120, lambda j: W.BLUE if j % 2 else C)
    w.part = "pin"                                                # the axle, through everything
    for z in (-1, 1):
        for g in range(9):
            for j in range(3):
                a = math.tau * j / 3 + g
                o = side * math.cos(a) + front * math.sin(a)
                w.plate(POLE * z * (500 + 62 * g) + o * 10, o, POLE, (22, 13, 58), C if g % 3 else B)


def net(w):
    s, f = W.tangent_pair(SUN)
    w.part = "road"                                               # the sun's, in twelve
    hoop(w, SUN, NET, 0.0, 66, 13, 96, lambda j: (B if j // 8 % 2 else A) if j % 8 else W.BLUE)
    hoop(w, SUN, NET + 12, 0.055, 15, 13, 96, lambda j: C)
    hoop(w, SUN, NET + 12, -0.055, 15, 13, 96, lambda j: C)
    q = 2.3                                                       # and where it has got to
    c = (s * math.cos(q) + f * math.sin(q)) * (NET + 30)
    for d in W.fibonacci(26):
        d = np.asarray(d, float)
        w.plate(c + d * 34, d, W.tangent_pair(d)[0], (25, 9, 25), C)
    for j in range(12):
        a = math.tau * j / 12
        e = s * -math.sin(q) + f * math.cos(q)
        o = e * math.cos(a) + SUN * math.sin(a)
        w.plate(c + o * 66, c, o, (17 if j % 2 else 11, 9, 46 if j % 2 else 30), C)
    w.part = "net"
    for cut in (0.80, -0.80):
        hoop(w, POLE, NET, cut, 36, 13, 46, lambda j: C)
    hoop(w, POLE, NET, 0.0, 30, 13, 88, lambda j: C if j % 4 else W.BLUE)
    a, b = W.tangent_pair(POLE)
    for k in range(8):                                            # vines between the rings
        q0 = math.tau * k / 8
        last = None
        for g in range(33):
            t = g / 32
            lat = -0.93 + 1.86 * t
            q = q0 + 0.30 * math.sin(math.tau * t * 1.5 + k)
            p = ((a * math.cos(q) + b * math.sin(q)) * math.cos(lat) + POLE * math.sin(lat)) * NET
            if last is not None:
                w.part = "vine"
                w.plate((p + last) / 2, p, p - last, (23, 12, np.linalg.norm(p - last) * 0.98), C)
            last = p


def stars(w):
    """Flames, each with its point on a star, the bright ones large."""
    w.part = "star"
    a, b = W.tangent_pair(POLE)
    for k, d in enumerate(W.fibonacci(38)):
        d = np.asarray(d, float)
        if abs(d @ POLE) > 0.93 or abs(d @ SUN) < 0.13:
            continue
        s, f = W.tangent_pair(d)
        big = 1.5 if k % 5 == 0 else 1.0
        q = 2.1 * k
        v = s * math.cos(q) + f * math.sin(q)
        side = np.cross(d, v)
        p = d * (NET + 3) - v * 78 * big
        hue = A if k % 5 == 0 else B
        for g in range(8):                                        # a curl that comes to a point
            t = g / 7
            bend = 0.75 * math.sin(math.pi * 1.6 * t) * (1 if k % 2 else -1)
            e = W.unit(v + side * bend)
            u = W.unit(p)
            e = W.unit(e - u * (e @ u))
            p = p + e * 20 * big
            w.plate(p, u, e, ((40 * (1 - t) ** 0.8 + 7) * big, 12, 21 * big), hue if g else C)
        for j in range(6):                                        # and the star itself
            t = math.tau * j / 6
            u = W.unit(p)
            o = side * math.cos(t) + v * math.sin(t)
            w.plate(p + v * 30 * big + o * 13 * big, u, o, (9, 9, 20 * big), W.BLUE if j % 2 else hue)


def ruler(w):
    """To look along: a bar over the outside with a sight at each end."""
    w.part = "ruler"
    n = W.unit(POLE * 0.55 + Z * 0.83)
    d0 = W.unit(np.cross(n, X))
    e0 = np.cross(n, d0)
    for j in range(52):
        q = -1.5 + 3.0 * (j + 0.5) / 52
        o = d0 * math.cos(q) + e0 * math.sin(q)
        w.plate(o * 905, o, np.cross(n, o), (44 - 14 * abs(q) / 1.5, 12, 905 * 3.0 / 52 * 0.97), A if j % 4 else W.BLUE)
    for q in (-1.42, 1.42):
        o = d0 * math.cos(q) + e0 * math.sin(q)
        t = np.cross(n, o)
        for j in range(10):
            a = math.tau * j / 10
            e = o * math.cos(a) + n * math.sin(a)
            w.plate(o * 965 + e * 40, e, np.cross(t, e), (15, 10, 26), B)


def cast(w):
    w.part = "people"
    for k, d in enumerate(W.fibonacci(12)):
        d = np.asarray(d, float)
        s, f = W.tangent_pair(d)
        aim = s * math.cos(1.7 * k) + f * math.sin(1.7 * k)
        person(w, d * (G0 + 5), d, aim, (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.6, 0.4), (0.5, 2.8), (1.4, 1.4))[k % 3], 1.15)
    a, b = W.tangent_pair(POLE)                                   # the boy, up on the equator with a rag
    for q in (0.9,):
        o = a * math.cos(q) + b * math.sin(q)
        person(w, o * 1072, o, POLE, B, A, (1.6, 2.6), 1.2) if 1072 + 118 < 1000 else person(w, o * (NET + 9), o, POLE, B, A, (1.6, 2.6), 1.5)
        w.plate(o * (NET + 100) + POLE * 58, POLE, o, (42, 7, 34), A)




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
    """The ground, with circles for how high things are and lines for which way."""
    a, b = W.tangent_pair(Y)
    def hue(lat, q):
        if int((lat + 3) / 0.26) % 2 and abs(lat) < 1.35 and abs(((lat + 3) / 0.26) % 1 - 0.5) < 0.17:
            return B, 4
        if int(q / (math.tau / 48)) % 6 == 0 and abs(lat) < 1.2:
            return C, 4
        return W.BLUE, 0
    ball(w, 42, 12, hue)


def build(w):
    cast(w)
    stars(w)
    net(w)
    ruler(w)
    frame(w)
    core(w)
    land.first(w, "people", "road", "star", "net", "vine", "ruler", "frame", "pin", "core")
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




_s, _f = W.tangent_pair(SUN)
_r = lambda q, r: (_s * math.cos(q) + _f * math.sin(q)) * r
SHOTS = {
    "whole": look(Z * 1120 + X * 330 + Y * 60, X * 60, 112, POLE),
    "under": look(_r(0.4, 610), _r(1.4, 660), 106, _r(0.4, 1)),
    "sun": look(_r(1.75, 980) + SUN * 190, _r(2.3, 760), 90, _r(2, 1)),
    "road": look(_r(4.0, 900) + SUN * 90, _r(4.8, 760), 104, _r(4.0, 1)),
    "ruler": look(Z * 700 + X * 640 + Y * 480, Z * 760 - X * 200 + Y * 260, 102, Y),
    "pole": look(POLE * 930 + _s * 210, POLE * 420, 108, X),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Grain", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
