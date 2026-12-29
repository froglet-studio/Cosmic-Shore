"""Halt! Who was that? Both of you? Again, then.
"""
import math

import numpy as np

import land
import world as W

KEY = "fencing"
SEED = 1933
NAME = "On Your Guard"
DESCRIPTION = "Six fencing bouts at once, on long strips hung round a mask as big as a world. Somebody lunges, somebody parries, two have hit each other and two are still being polite about it, and every blade has left a fan in the air where it has just been. Fly down a strip between the points, then in through the mesh of the great mask's face."
ORIGIN = {
    "maker": "two people who agreed on the rules first, and then on the time and the place",
    "today": "quarrels here are settled with horns and claws (Both Horns, Stag Beetles)",
    "needs": "a sting that is only pretending",
}
G0 = 456.0
R = 650.0
TALL = 285.0
H = W.frame([0.30, 0.84, 0.45], [0.88, -0.38, 0.12])
FRONT = H[:, 2]
#         forward, up, in hundredths of a person: hip, chest, head, front knee and foot, back knee and foot, elbow and hand, other elbow and hand, which way the blade points, and how far it has swept
POSES = {
    "lunge": ((0, 36), (10, 60), (17, 79), (34, 30), (48, 2), (-24, 20), (-50, 2), (28, 66), (47, 69), (-14, 58), (-34, 44), 0.02, 0.75),
    "parry": ((0, 44), (-4, 70), (-5, 91), (20, 24), (20, 2), (-16, 22), (-28, 2), (15, 63), (26, 58), (-20, 80), (-24, 99), 1.05, -1.2),
    "leap": ((2, 52), (20, 68), (31, 83), (-12, 34), (-30, 20), (-26, 44), (-58, 40), (41, 78), (62, 84), (0, 62), (-22, 58), -0.12, 1.0),
    "salute": ((0, 47), (0, 74), (0, 95), (5, 24), (7, 2), (-5, 24), (-8, 2), (15, 62), (13, 82), (-6, 58), (-13, 40), 1.50, 1.3),
    "hit": ((0, 40), (-10, 63), (-20, 80), (18, 22), (22, 2), (-20, 24), (-30, 2), (8, 72), (24, 88), (-24, 70), (-42, 82), 0.75, -0.8),
}
BOUTS = (("lunge", "parry"), ("parry", "leap"), ("lunge", "hit"), ("salute", "salute"), ("lunge", "lunge"), ("hit", "leap"))
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.12, 0.25), (-1, 0.12, 0.25), (0.05, 1, 0.1), (0.05, -1, 0.1), (0.62, 0.35, -0.95), (-0.6, -0.45, -0.95))]


def strip(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = (0.4, 1.3, 0.2, 1.0, 0.7, 2.2)[k]
    return d, a * math.cos(t) + b * math.sin(t)


def at(k, x, z=0.0, h=0.0):
    """(point, up, along the strip, across it)"""
    d, f = strip(k)
    t = x / R
    u = d * math.cos(t) + f * math.sin(t)
    g = f * math.cos(t) - d * math.sin(t)
    s = np.cross(u, g)
    return u * (R + h) + s * z, u, g, s


def limb(w, a, b, wide, hue, side):
    v = b - a
    n = np.linalg.norm(v)
    w.plate((a + b) / 2, W.unit(np.cross(v, side)), v, (wide, wide, n * 0.93), hue)


def fencer(w, p, u, f, pose, hue, trim):
    s = np.cross(u, f)
    q = TALL / 100.0
    hip, chest, head, knee, foot, knee2, foot2, elbow, hand, elbow2, hand2, aim, swept = POSES[pose]
    P = lambda c, z=0.0: p + (f * c[0] + u * c[1] + s * z) * q
    w.part = "fencer"
    for (a, b, wide, side, tone) in ((hip, knee, 11, 5, W.BLUE), (knee, foot, 9, 5, trim), (hip, knee2, 11, -5, W.BLUE), (knee2, foot2, 9, -5, trim),
                                     (chest, elbow, 9, 17, hue), (elbow, hand, 8, 17, hue), (chest, elbow2, 9, -17, hue), (elbow2, hand2, 8, -17, hue)):
        limb(w, P((a[0], a[1] + (6 if a is chest else 0)), side), P(b, side * 0.8 if a is hip else side), wide * q, tone, s)
    for c in (foot, foot2):
        w.plate(P((c[0] + 4, c[1]), 5 if c is foot else -5), u, f, (8 * q, 4 * q, 16 * q), hue)
    v = W.unit(P(chest) - P(hip))
    g = np.cross(s, v)
    w.part = "body"
    w.plate(P(chest) + v * 3 * q, g, v, (25 * q, 15 * q, 25 * q), hue)
    w.plate((P(chest) + P(hip)) / 2 - v * 6 * q, g, v, (20 * q, 13 * q, 13 * q), W.BLUE)
    w.plate(P(chest) + v * 2 * q + g * 9 * q, g, v, (9 * q, 3 * q, 20 * q), trim)
    c = P(head)                                                  # the mask: mesh in front, bib below
    w.part = "mask"
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        for h, r in ((-4, 7.6), (3.5, 7.4)):
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(c + (o * r + u * h) * q, o, u, (3.7 * q, 1.6 * q, 7 * q), W.TEAMS[1] if math.cos(a) > 0.3 else W.BLUE)
    w.plate(c + u * 9.5 * q, u, f, (12 * q, 4 * q, 12 * q), W.TEAMS[1])
    w.plate(c - u * 11 * q + f * 5 * q, W.unit(f - u * 0.3), u, (13 * q, 3 * q, 8 * q), trim)
    h0 = P(hand, 17)
    w.part = "blade"                                             # guard, grip, blade, and where it was a moment ago
    d = f * math.cos(aim) + u * math.sin(aim)
    n = np.cross(s, d)
    for i in range(8):
        a = math.tau * i / 8
        o = s * math.cos(a) + n * math.sin(a)
        w.plate(h0 + (d * 5 + o * 5) * q, W.unit(d + o * 0.8), np.cross(d, o), (5 * q, 1.4 * q, 3.9 * q), W.TEAMS[2])
    long = 88
    for i in range(6):
        t = 2.6 - 0.27 * i
        w.plate(h0 + d * (8 + long * (i + 0.5) / 6) * q, s, d, (t * q, t * q, long / 6 * q * 0.96), W.TEAMS[2])
    w.plate(h0 + d * (long + 10) * q, s, d, (4 * q, 4 * q, 4 * q), W.BLUE)
    w.part = "sweep"
    for j in range(1, 10):
        b = aim + swept * j / 9
        e = f * math.cos(b) + u * math.sin(b)
        for i in range(5):
            if i >= 5 - j // 3 and j > 5 and i < 2:
                continue
            m = 28 + 15 * i
            w.plate(h0 + e * m * q, np.cross(s, e), e, (1.5 * q, 5.4 * q * (1 - j / 14) * (0.5 + 0.12 * i), 12 * q), hue if (i + j) % 2 else W.BLUE)


def bouts(w):
    for k, (left, right) in enumerate(BOUTS):
        gap = 215 if (left, right) != ("lunge", "lunge") else 232
        for z, pose in ((-1, left), (1, right)):
            p, u, g, s = at(k, gap * z * 0.98, 0, 9)
            fencer(w, p, u, -g * z, pose, W.TEAMS[0] if z < 0 else W.TEAMS[2], W.TEAMS[1])
        w.part = "strip"                                         # the strip they do it on
        m = 26
        for i in range(m):
            x = (i - (m - 1) / 2) * 34
            line = i in (0, 8, 12, 13, 17, 25)
            for j in range(3):
                p, u, g, s = at(k, x, (j - 1) * 45, 0)
                w.plate(p, u, g, (42, 9, 31), W.TEAMS[1] if line else W.BLUE)
            for z in (-1, 1):
                p, u, g, s = at(k, x, 72 * z, 3)
                w.plate(p, s, g, (18, 6, 31), W.TEAMS[0] if x < 0 else W.TEAMS[2])
        for z in (-1, 1):
            for i in range(5):
                p, u, g, s = at(k, (i - 2) * 180, 40 * z, -12)
                w.sow(p, -u, (W.LEDGE, W.CLIMB, W.BED)[(i + k) % 3])
            w.part = "box"                                       # whoever's lamp comes on
            p, u, g, s = at(k, 330 * z, 118, 0)
            w.plate(p + u * 45, g, u, (9, 9, 90), W.BLUE)
            lit = POSES[(right, left)[z > 0]] is POSES["hit"] or (left, right) == ("lunge", "lunge")
            w.plate(p + u * 112, s, g, (40, 14, 70), W.TEAMS[1])
            for e in range(9 if lit else 0):
                a = math.tau * e / 9
                o = g * math.cos(a) + u * math.sin(a)
                w.plate(p + u * 172 + o * 44, s, o, (8, 8, 32), W.TEAMS[2])
            w.plate(p + u * 172, s, u, (40, 26, 40), W.TEAMS[2] if lit else W.BLUE)
            q, uu, gg, ss = at(k, 415 * z, 0, 22)                # the reel their wire runs back to
            w.part = "wire"
            w.plate(q, ss, gg, (34, 40, 34), W.TEAMS[1])
            b = at(k, 215 * z * 1.10, 0, 9 + TALL * 0.44)[0]
            for e in range(6):
                t = (e + 0.5) / 6
                c = q + (b - q) * t - uu * 60 * t * (1 - t)
                w.plate(c, ss, b - q - uu * 60 * (1 - 2 * t), (3.5, 3.5, np.linalg.norm(b - q) / 6 * 0.95), W.BLUE)
        referee(w, k)


def referee(w, k):
    p, u, g, s = at(k, 0, -150, 0)
    q = 1.9
    P = lambda x, y, z: p + (g * x + s * y + u * z) * q
    w.part = "strip"
    w.plate(p - u * 4, u, g, (70, 8, 70), W.TEAMS[1])
    w.part = "fencer"
    hue = W.TEAMS[1]
    for x in (-7, 7):
        w.plate(P(x, 0, 24), s, u, (10 * q, 10 * q, 44 * q), W.BLUE)
    w.plate(P(0, 0, 62), s, u, (25 * q, 14 * q, 30 * q), hue)
    w.plate(P(0, 2, 88), s, u, (13 * q, 13 * q, 15 * q), W.BLUE)
    for x, a in ((17, 0.9 if k % 2 else -1.0), (-17, -1.2 if k % 2 else 0.8)):
        v = W.unit(g * np.sign(x) * math.cos(a) + u * math.sin(a))
        w.plate(P(x, 0, 73) + v * 17 * q, s, v, (8 * q, 8 * q, 33 * q), hue)


def mask(w):
    """The world is a mask, and there is a way in through the mesh."""
    m = 44
    up, side = H[:, 1], H[:, 0]
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, 4 * round(math.tau * r / 34 / 4))
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            o = side * math.sin(e) + FRONT * math.cos(e)
            d = up * math.sin(lat) + o * math.cos(lat)
            g = side * math.cos(e) - FRONT * math.sin(e)
            t = up * math.cos(lat) - o * math.sin(lat)
            b = (e + math.pi) % math.tau - math.pi
            v = (b / 1.05) ** 2 + ((lat - 0.12) / 0.80) ** 2
            long = math.tau * r / n
            if v < 1:
                w.part = "mesh"
                w.plate(d * (G0 + 2), d, g, (5, 6, long * 0.97), W.TEAMS[0])
                w.plate(d * (G0 - 6), d, t, (5, 6, math.pi * G0 / m * 0.97), W.TEAMS[0])
                continue
            w.part = "rim" if v < 1.28 else "pad"
            strap = abs(b) > 2.95 or abs(lat - 0.1) < 0.09
            bib = lat < -0.82
            hue = W.TEAMS[1] if v < 1.28 or (strap and i % 2) else W.TEAMS[2] if bib and (j + i) % 2 == 0 else W.BLUE
            w.plate(d * (G0 + (8 if v < 1.28 else -14)), d, g, (30, 9 if v < 1.28 else 7, long * 0.94), hue)
            if v > 1.6 and (3 * i + 7 * j) % 23 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    bouts(w)
    mask(w)
    land.first(w, "blade", "mask", "body", "fencer", "box", "strip", "sweep", "wire", "mesh", "rim", "pad")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def side(k, x, z, h, tx=0.0, tz=0.0, th=150, fov=80):
    return look(at(k, x, z, h)[0], at(k, tx, tz, th)[0], fov, at(k, x)[1])


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "lunge": side(0, -40, 460, 210),
    "leap": side(1, 60, 460, 230),
    "between": side(4, -70, 120, 330, 90, 0, 120, 92),
    "mask": look(FRONT * 1040 + H[:, 1] * 120 + H[:, 0] * 140, H[:, 1] * 20, 74, H[:, 1]),
    "polite": side(3, 0, 470, 180),
}
PARTS = {"nucleus": "Knot", "membrane": "Colosseum", "cytoplasm": ("Splinter", "streams"), "sky": "Tube"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Hummingbird", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
