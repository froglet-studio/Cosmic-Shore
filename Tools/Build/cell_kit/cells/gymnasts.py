"""Point your toes. Not at the judges.
"""
import math

import numpy as np

import land
import world as W

KEY = "gymnasts"
SEED = 1993
NAME = "And Smile"
DESCRIPTION = "Six gymnasts are up on their toes round a great striped ball, each with a ribbon on a stick, and the ribbons have been round and round in the air until they stand there by themselves. Spirals, snakes and figures of eight, and hoops and clubs still coming down. Go down the inside of a spiral all the way to the hand that is making it."
ORIGIN = {
    "maker": "somebody who found out that a ribbon remembers where the hand has been",
    "today": "trails here are left by whatever flies, and fade",
    "needs": "a line that keeps the shape of the wave that made it",
}
G0 = 456.0
TALL = 300.0
H = W.frame([0.26, 0.88, 0.40], [0.93, -0.27, 0.0])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.1, 0.15), (-1, 0.15, 0.1), (0.1, 1, 0.1), (-0.1, -1, 0.15), (0.12, 0.05, 1), (-0.1, 0.1, -1))]
CORNERS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1), (1, 1, -1), (-1, 1, -1), (1, -1, -1), (-1, -1, -1))]
#        forward, up, in hundredths of a person: hip, chest, head, one knee and foot, the other knee and foot, the arm with the ribbon, the other arm
POSES = {
    "leap": ((0, 56), (1, 80), (2, 101), (24, 60), (50, 61), (-24, 58), (-50, 63), (15, 100), (30, 116), (-19, 84), (-39, 92)),
    "arabesque": ((0, 47), (10, 68), (20, 86), (1, 24), (0, 3), (-23, 57), (-48, 68), (30, 78), (50, 89), (-7, 82), (-26, 95)),
    "ring": ((0, 47), (-6, 70), (-13, 89), (1, 24), (0, 3), (-26, 65), (-16, 106), (14, 80), (34, 89), (-22, 78), (-20, 98)),
    "lunge": ((0, 27), (2, 52), (0, 73), (23, 27), (24, 3), (-24, 8), (-49, 4), (13, 74), (24, 93), (-15, 68), (-34, 78)),
}
ACTS = (("leap", "spiral"), ("arabesque", "snake"), ("ring", "loops"), ("lunge", "spiral"), ("leap", "eight"), ("arabesque", "loops"))


def place(k):
    u = SPOTS[k]
    a, b = W.tangent_pair(u)
    t = (0.5, 1.4, 2.6, 0.2, 1.9, 3.3)[k]
    return u, a * math.cos(t) + b * math.sin(t)


def limb(w, a, b, wide, hue, side):
    v = b - a
    w.plate((a + b) / 2, W.unit(np.cross(v, side)), v, (wide, wide, np.linalg.norm(v) * 0.94), hue)


def gymnast(w, p, u, f, pose, hue, trim):
    """Returns the hand that has the ribbon."""
    s = np.cross(u, f)
    q = TALL / 100.0
    hip, chest, head, knee, foot, knee2, foot2, elbow, hand, elbow2, hand2 = POSES[pose]
    P = lambda c, z=0.0: p + (f * c[0] + u * c[1] + s * z) * q
    v = W.unit(P(chest) - P(hip))
    g = np.cross(s, v)
    w.part = "body"
    w.plate(P(chest) + v * 2 * q, g, v, (21 * q, 12 * q, 21 * q), hue)
    w.plate((P(chest) + P(hip)) / 2 - v * 4 * q, g, v, (15 * q, 11 * q, 12 * q), trim)
    w.plate(P(head), g, v, (12 * q, 13 * q, 14 * q), W.BLUE)
    w.plate(P(head) + v * 9 * q - g * 4 * q, v, g, (7 * q, 6 * q, 7 * q), trim)
    for i in range(12):                                          # a skirt, flaring
        a = math.tau * (i + 0.5) / 12
        o = g * math.cos(a) + s * math.sin(a)
        w.plate(P(hip) + v * 1 * q + o * 13 * q, W.unit(v + o * 0.45), np.cross(v, o), (12 * q, 2 * q, 6.4 * q), hue if i % 2 else trim)
    w.part = "limb"
    for a, b, wide, side, tone in ((hip, knee, 9, 5, W.BLUE), (knee, foot, 7, 5, W.BLUE), (hip, knee2, 9, -5, W.BLUE), (knee2, foot2, 7, -5, W.BLUE),
                                   (chest, elbow, 7, 14, hue), (elbow, hand, 6, 14, W.BLUE), (chest, elbow2, 7, -14, hue), (elbow2, hand2, 6, -14, W.BLUE)):
        limb(w, P((a[0], a[1] + (7 if a is chest else 0)), side), P(b, side), wide * q, tone, s)
    for a, b, z in ((knee, foot, 5), (knee2, foot2, -5)):        # toes pointed, all of them
        d = W.unit(P(b) - P(a))
        w.plate(P(b, z) + d * 5 * q, s, d, (6 * q, 6 * q, 9 * q), trim)
    return P(hand, 14)


def tape(w, pts, side, hue, trim, wide=30):
    """A ribbon through the points, lying flat against the way it curls."""
    L = W.resample(np.array(pts), 27)
    m = len(L) - 1
    w.part = "ribbon"
    for i in range(m):
        if not 440 < np.linalg.norm(L[i]) < 1135:
            continue
        v = L[i + 1] - L[i]
        n = side(i / m)
        n = n - v * (n @ v) / (v @ v)
        if np.linalg.norm(n) < 1e-6:
            n = np.cross(v, L[i])
        w.plate((L[i] + L[i + 1]) / 2, W.unit(n), v, (wide * (1 - 0.35 * (i / m) ** 3), 5, np.linalg.norm(v) * 0.94), trim if i % 6 == 5 else hue)


def ribbon(w, kind, h, u, f, hue, trim, k):
    s = np.cross(u, f)
    go = W.unit(f * 0.85 + u * 0.60)
    if kind == "spiral" and k == 3:
        go = W.unit(f * 0.55 + u * 0.85)
    w.part = "stick"
    for i in range(3):
        w.plate(h + go * (14 + 27 * i), s, go, (7, 7, 25), W.TEAMS[1])
    tip = h + go * 90
    y = np.cross(go, s)
    if kind == "spiral":
        turns, long = 6.5, 470
        at = lambda t: tip + go * long * t * (1 - 0.15 * t) - u * 80 * t * t + (s * math.sin(math.tau * turns * t) + y * math.cos(math.tau * turns * t)) * (14 + 78 * t ** 0.7)
        out = lambda t: s * math.sin(math.tau * turns * t) + y * math.cos(math.tau * turns * t)
    elif kind == "snake":
        long = 620
        at = lambda t: tip + f * long * t * 0.75 + u * (165 * t - 260 * t * t) + u * 72 * math.sin(math.tau * 5.5 * t) * (0.35 + 0.65 * t) + s * 40 * math.sin(5 * t)
        out = lambda t: f * math.cos(math.tau * 5.5 * t) - u * 0.4
    elif kind == "eight":
        at = lambda t: tip + f * 60 * t + (s * 190 * math.sin(math.tau * 2 * t) + u * (110 * math.sin(math.tau * 4 * t) + 40)) * min(1, 6 * t) + f * 170 * t
        out = lambda t: f * 0.15 + s * math.sin(math.tau * 2 * t) + u * math.sin(math.tau * 4 * t)
    else:
        turns = 3.4
        at = lambda t: h + u * (150 + 90 * t) + (f * math.cos(math.tau * turns * t) + s * math.sin(math.tau * turns * t)) * (90 + 150 * t) - (h + u * 150 + f * 90 - tip) * max(0, 1 - 8 * t)
        out = lambda t: f * math.cos(math.tau * turns * t) + s * math.sin(math.tau * turns * t)
    tape(w, [at(t) for t in np.linspace(0, 1, 420)], out, hue, trim)


def hoop(w, c, n, R, hue, trim):
    x, _ = W.tangent_pair(n)
    y = np.cross(n, x)
    m = 26
    for i in range(m):
        a = math.tau * (i + 0.5) / m
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(c + o * R, o, np.cross(n, o), (13, 13, math.tau * R / m * 0.95), trim if i % 4 == 3 else hue)


def props(w):
    """Everything they have thrown up, and have not caught yet."""
    for k, d in enumerate(CORNERS):
        a, b = W.tangent_pair(d)
        f = a * math.cos(1.3 * k) + b * math.sin(1.3 * k)
        s = np.cross(d, f)
        A, B = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        if k % 3 == 0:                                           # a hoop, five times on its way over
            w.part = "hoop"
            for i in range(5):
                t = i / 4
                c = d * (G0 + 130 + 1500 * t * (1 - t)) + f * 480 * (t - 0.5)
                e = 0.7 * i
                hoop(w, c, W.unit(f * math.cos(e) + d * math.sin(e) + s * 0.25), 88, A, B if i == 2 else W.BLUE)
        elif k % 3 == 1:                                         # a ball, along a bounce
            w.part = "ball"
            for i in range(9):
                t = i / 4 % 1.0 if i < 8 else 0.0
                x = i / 8 - 0.5
                c = W.unit(d + f * x * 1.1) * (G0 + 48 + 900 * t * (1 - t) * (1.0 if i < 4 else 0.7))
                R = 44 if i in (2, 6) else 30
                for q in W.fibonacci(14):
                    w.plate(c + q * R, q, W.tangent_pair(q)[0], (R * 0.78, 6, R * 0.78), B if abs(q[1]) < 0.3 else A)
        else:                                                    # a pair of clubs, end over end
            w.part = "club"
            for z in (-1, 1):
                for i in range(6):
                    t = (i + 0.5) / 6
                    c = W.unit(d + f * (t - 0.5) * 0.95 + s * 0.16 * z) * (G0 + 90 + 1350 * t * (1 - t))
                    e = 1.15 * i * z + k
                    v = f * math.cos(e) + d * math.sin(e)
                    for h, (r, long) in enumerate(((10, 34), (15, 27), (24, 30), (30, 26), (20, 14))):
                        c2 = c + v * (-62 + (17, 49, 79, 108, 129)[h])
                        w.plate(c2, s, v, (r, r, long), (W.TEAMS[1], W.BLUE, A, A, B)[h] if z > 0 else (W.TEAMS[1], W.BLUE, B, B, A)[h])


def judges(w):
    """They have the cards ready. One of them has never given a ten."""
    for k in range(4):
        d = CORNERS[(0, 3, 5, 6)[k]]
        a, b = W.tangent_pair(d)
        f = a * math.cos(k) + b * math.sin(k)
        s = np.cross(d, f)
        root = d * (G0 - 6)
        w.part = "table"
        for i in range(5):
            w.plate(root + s * (i - 2) * 46 + f * 26 + d * 55, d, s, (52, 8, 44), W.TEAMS[1])
            w.plate(root + s * (i - 2) * 46 + f * 50 + d * 26, f, s, (50, 6, 44), W.TEAMS[(i + k) % 3])
        for i in range(3):
            w.part = "body"
            c = root + s * (i - 1) * 78 - f * 18
            hue = W.TEAMS[(i + k) % 3]
            w.plate(c + d * 72, f, d, (38, 22, 48), hue)
            w.plate(c + d * 110, f, d, (22, 22, 24), W.BLUE)
            w.plate(c + d * 126, d, f, (24, 7, 24), W.TEAMS[(i + k + 1) % 3])
            up = 0 if i == 1 else 22
            w.plate(c + d * (150 + up) + s * 30, s, d, (8, 8, 36 + up), hue)
            w.part = "card"
            q = c + d * (196 + 1.5 * up) + s * 30
            w.plate(q, f, d, (44, 5, 54), W.BLUE)
            for x in ((0,) if i == 1 else (-9, 9)):              # one stroke for a one, and two for an eleven, which is not allowed
                w.plate(q + f * 6 + s * x, f, d, (6, 5, 36), W.TEAMS[2])


def ground(w):
    """The biggest ball in the hall, in gores like a beach ball, with a round mat wherever somebody is landing."""
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = 12 * max(1, round(math.tau * r / 40 / 12)) if r > 80 else 6
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            c = max(q @ d for q in SPOTS)
            gore = int(e / math.tau * 12)
            if c > math.cos(0.30):
                continue
            w.part = "ground"
            w.plate(d * (G0 - 18), d, g, (33, 7, math.tau * r / n * 0.95), W.TEAMS[gore // 2 % 3] if gore % 2 == 0 and (i + j) % 2 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 23 == 0:
                w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    for k in range(6):
        u, f = place(k)
        s = np.cross(u, f)
        w.part = "mat"
        w.plate(u * (G0 - 10), u, f, (30, 8, 30), W.TEAMS[(k + 1) % 3])
        for ring in range(1, 5):
            ang = 0.067 * ring
            n = 6 * ring + 1
            for i in range(n):
                a = math.tau * i / n
                o = f * math.cos(a) + s * math.sin(a)
                d = u * math.cos(ang) + o * math.sin(ang)
                w.plate(d * (G0 - 10), d, np.cross(d, o), (28, 8, math.tau * G0 * math.sin(ang) / n * 0.94), W.TEAMS[(k + 1) % 3] if ring % 2 == 0 else W.BLUE)


def build(w):
    for k, (pose, kind) in enumerate(ACTS):
        u, f = place(k)
        A, B = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        hand = gymnast(w, u * (G0 + (38 if pose == "leap" else -4)), u, f, pose, A, B)
        ribbon(w, kind, hand, u, f, W.TEAMS[(k + 2) % 3], W.BLUE, k)
    judges(w)
    props(w)
    ground(w)
    land.first(w, "body", "card", "limb", "stick", "ribbon", "hoop", "ball", "club", "table", "mat", "ground")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def by(k, ahead, side, h, to=80, th=300, fov=82):
    u, f = place(k)
    return look(u * (G0 + h) + f * ahead + np.cross(u, f) * side, u * (G0 + th) + f * to, fov, u)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 24, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "spiral": by(0, 170, 560, 330, 190, 330),
    "snake": by(1, 200, 580, 260, 220, 260),
    "loops": by(2, 120, 520, 260, 0, 330, 86),
    "eight": by(4, 560, 170, 330, 60, 330, 84),
    "judges": look(CORNERS[3] * (G0 + 250) + W.tangent_pair(CORNERS[3])[0] * 330, CORNERS[3] * (G0 + 90), 80),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Courthouse", "cytoplasm": ("Pirouette", "streams"), "sky": "Bigtop"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Orchid", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Crane", "Space", 3), ("Swallow", "Time", 6), ("Firefly", "Charge", 5), ("Hare", "Mass", 3))]
HIVES = []
