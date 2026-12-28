"""It goes up before it goes down, and nobody is pushing it, and he has got a mouthful of pond.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "mouthfulofpond"
SEED = 2775
NAME = "You Always Get a Mouthful"
DESCRIPTION = "It is his turn to clean the goldfish. You can't tip it out, so you put one end of a tube in the tank, and the other end in a bucket on the floor, and you suck. You are supposed to stop in time. After that it does it all by itself. The water climbs up the tube and over the edge, which is not a thing that water does, and down it goes into the bucket. There is more of it going down than there is going up, that is all, and it is all holding hands. Nobody told the fish. They have seen the ceiling come down as far as the castle, and one of them has gone to look at the hole. If he lifts the bucket up as high as the tank then it will stop and think about it."
SUBJECT = "A siphon, water climbing up a tube over the edge of a fish tank and down into a lower bucket, suction, gravity."
ORIGIN = {
    "maker": "a boy who was told to stop in time",
    "today": "the ceiling has come down as far as the castle",
    "needs": "a clean towel",
}
WATER, BOY, FISH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X0, X1, Y0, Y1, Z = -900.0, -470.0, -80.0, 600.0, 270.0                        # the tank
TOP = 400.0                                                                  # how far down the water has got


def tank(w):
    for (a, b, n) in (((X0, X1), (-Z, Z), "y"), ((X0, X1), (Y0, Y1), "b"), ((-Z, Z), (Y0, Y1), "l"), ((-Z, Z), (Y0, Y1), "r"), ((X0, X1), (Y0, Y1), "f")):
        na, nb = round((a[1] - a[0]) / 62), round((b[1] - b[0]) / 62)
        da, db = (a[1] - a[0]) / na, (b[1] - b[0]) / nb
        for i in range(na):
            for j in range(nb):
                u, v = a[0] + (i + 0.5) * da, b[0] + (j + 0.5) * db
                p, m = {"y": ((u, Y0, v), (0, -1, 0)), "b": ((u, v, Z), (0, 0, 1)), "f": ((u, v, -Z), (0, 0, -1)), "l": ((X0, v, u), (-1, 0, 0)), "r": ((X1, v, u), (1, 0, 0))}[n]
                rim = j in (0, nb - 1) or i in (0, na - 1)
                if n == "f" and not rim:
                    continue                                                 # the front is only a frame, so that you can see in
                if n in "br" and not rim and (i + j) % 2:
                    continue
                if fits(np.array(p), 430, 1168):
                    w.part = "glass"
                    w.plate(p, m, (0, 1, 0) if n != "y" else (0, 0, 1), (da - 4, 10, db - 4), W.BLUE)
    for i in range(7):                                                       # the top of the water
        for j in range(8):
            p = np.array([X0 + 34 + 60 * i, TOP + 9 * math.sin(1.3 * i + j), -Z + 38 + 66 * j])
            if fits(p, 440, 1160) and p[0] < X1 - 26:
                w.part = "water"
                w.plate(p, UP + 0.16 * math.cos(1.3 * i + j) * np.array([1.0, 0, 0]), [0, 0, 1], (54, 13, 60), WATER)
    rng = np.random.default_rng(6)
    for i in range(70):                                                      # gravel
        p = np.array([rng.uniform(X0 + 30, X1 - 30), Y0 + 24 + rng.uniform(0, 16), rng.uniform(-Z + 30, Z - 30)])
        d = W.unit(rng.normal(size=3) + 1.4 * UP)
        w.part = "gravel"
        w.plate(p, d, W.tangent_pair(d)[0], (30, 20, 34), W.BLUE if i % 3 else BOY)
    c = np.array([-690.0, Y0 + 40, 130.0])                                   # the castle
    for x, z, r, h in ((-85, 0, 42, 5), (85, 0, 42, 5), (0, 30, 56, 7)):
        for m in range(h):
            for k in range(10):
                g = math.tau * (k + 0.5 * (m % 2)) / 10
                o = np.array([math.cos(g), 0, math.sin(g)])
                if m == h - 1 and k % 2:
                    continue
                w.part = "castle"
                w.plate(c + np.array([x, 38 * m, z]) + o * r, o, UP, (math.tau * r / 10 - 2, 12, 35), BOY if m < h - 1 else W.BLUE)
    for i, (x, z) in enumerate(((-850, -90), (-820, 20), (-535, 190), (-560, -170), (-840, 170))):
        for e in range(9):
            y = Y0 + 50 + 36 * e
            s = math.sin(0.9 * e + i)
            w.part = "weed"
            w.plate((x + 15 * s, y, z), (math.cos(e + i), 0.2, math.sin(e + i)), (0.4 * math.cos(0.9 * e + i), 1, 0), (24 - 1.5 * e, 9, 38), WATER if i % 2 else W.BLUE)


def fish(w, c, f, z=1.0):
    f = W.unit(f)
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    for q in W.fibonacci(38):
        w.part = "fish"
        w.plate(c + z * (f * q[0] * 62 + u * q[1] * 42 + s * q[2] * 30), W.unit(f * q[0] / 62 + u * q[1] / 42 + s * q[2] / 30), W.tangent_pair(q)[0] @ np.array([f, u, s]), (24 * z, 11, 24 * z), FISH if q[1] > -0.55 else W.BLUE)
    for e in (-1, 1):
        w.part = "fish"
        w.plate(c + z * (-f * 92 + u * 27 * e), s, W.unit(-f + 0.75 * u * e), (34 * z, 10, 66 * z), FISH)
        w.plate(c + z * (f * 6 + s * 38 * e - u * 20), W.unit(u + 0.4 * s * e), W.unit(-f + s * e), (20 * z, 9, 38 * z), FISH)
        w.part = "eye"
        w.plate(c + z * (f * 40 + s * 31 * e + u * 11), s * e, f, (19 * z, 10, 19 * z), W.BLUE)
        w.plate(c + z * (f * 40 + s * 39 * e + u * 11), s * e, f, (9 * z, 9, 9 * z), BOY)
    w.part = "fish"
    w.plate(c + z * (u * 52 - f * 8), s, W.unit(-f + 0.3 * u), (30 * z, 10, 62 * z), FISH)


def tube(w):
    """The tube: up out of the tank, over the edge, over the top of everything, and down."""
    way = [np.array(p, float) for p in ((-620, 60, -120), (-620, 330, -130), (-560, 690, -140), (-250, 850, -130), (170, 830, -100), (520, 610, -110), (690, 210, -150), (680, -210, -190), (590, -560, -200))]
    P = [2 * way[0] - way[1]] + way + [2 * way[-1] - way[-2]]
    pts = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(12):
            t = k / 12
            pts.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    pts.append(way[-1])
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        u = W.unit(b - a)
        s = W.unit(np.cross(u, [0.1, 0.0, 1.0]))
        t = np.cross(u, s)
        long = np.linalg.norm(b - a)
        for i in range(12):                                                  # hoops, with gaps between
            g = math.tau * i / 12
            o = s * math.cos(g) + t * math.sin(g)
            w.part = "tube"
            w.plate(a + o * 78, o, np.cross(u, o), (15, 11, 38), W.BLUE)
            if i % 4 == 0:
                w.plate((a + b) / 2 + o * 78, o, u, (13, 9, long - 18), W.BLUE)
        for q in W.fibonacci(12):                                            # and the water in it, holding hands
            w.part = "water"
            w.plate((a + b) / 2 + (q - u * (q @ u)) * 36 + u * (q @ u) * 21, q, W.tangent_pair(q)[0], (24, 13, 24), WATER)
        for e in (-1, 1):
            w.part = "water"
            w.plate(a + s * 10 * e, s, u, (15, 11, 26), WATER)
    return way[-1], W.unit(way[-1] - way[-2])


def bucket(w, end):
    c = np.array([540.0, -840.0, -190.0])
    for m in range(6):
        r = 172 + 13 * m
        n = 26
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = c + o * r + UP * 42 * m
            if fits(p, 450, 1172):
                w.part = "bucket"
                w.plate(p, W.unit(o - 0.3 * UP), UP, (math.tau * r / n - 3, 13, 40), W.BLUE if m in (1, 5) else FISH)
    for m in range(5):
        r = 18 + 36 * m
        n = max(4, int(math.tau * r / 38))
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "water"
            w.plate(c + o * r + UP * (150 + 14 * math.cos(1.5 * m)), W.unit(UP + 0.4 * math.sin(1.5 * m) * o), np.cross(UP, o), (33, 13, math.tau * r / n - 3), WATER)
    for i in range(16):
        g = 2.399 * i
        o = np.array([math.cos(g), 0, math.sin(g)])
        for k in range(4):
            p = c + UP * (185 + 130 * (k / 3) - 90 * (k / 3) ** 2 * (1 + i % 3)) + o * (50 + (40 + 11 * (i % 4)) * k)
            if fits(p, 450, 1165):
                w.part = "water"
                w.plate(p, o, UP + o, (17 - 2 * k, 10, 24), WATER)


def boy(w):
    """Him. His cheeks are full, and he is not pleased."""
    c = np.array([-90.0, -1010.0, -330.0])
    f = W.unit([0.25, 0, -1.0])
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + s * x + UP * y + f * z
    w.part = "boy"
    for e in (-1, 1):
        T.limb(w, [h(56 * e, 180), h(66 * e, 100, 30), h(64 * e, 34)], 34, BOY, 30)
        T.limb(w, [h(100 * e, 390), h(172 * e, 330, 60), h(118 * e, 420, 120)], 27, BOY, 27)
    T.limb(w, [h(0, 190), h(0, 300), h(0, 412)], 104, BOY, 40, lambda t: 1 - 0.16 * t)
    H = h(0, 520, 18)
    up = UP
    w.part = "head"
    T.ball(w, H, 112, up, lambda o: BOY if o[1] > 0.42 or o @ f < -0.05 else W.BLUE, 34, 13)
    for e in (-1, 1):
        w.part = "cheek"
        T.ball(w, H + s * 62 * e - UP * 34 + f * 84, 47, up, lambda o: FISH, 24, 12)
        w.part = "eye"
        w.plate(H + s * 40 * e + UP * 34 + f * 111, W.unit(f + 0.35 * s * e), s, (17, 13, 30), BOY)
        w.plate(H + s * 42 * e + UP * 62 + f * 104, W.unit(f + 0.35 * s * e + 0.3 * UP), W.unit(s * e + 0.45 * UP), (11, 13, 42), BOY)
    w.part = "eye"
    w.plate(H - UP * 40 + f * 132, f, s, (15, 14, 26), WATER)
    for k in range(9):
        p = H - UP * (46 + 13 * k + 1.8 * k * k) + f * (150 + 12 * k)
        if fits(p, 440, 1165):
            w.part = "water"
            w.plate(p, f, UP - 0.4 * f, (15, 12, 21), WATER)


def build(w):
    end, _u = tube(w)
    tank(w)
    fish(w, np.array([-760.0, 270.0, -120.0]), [0.6, 0.1, -1.0], 1.25)
    fish(w, np.array([-700.0, 60.0, -190.0]), [1.0, -0.06, -0.2], 1.0)
    fish(w, np.array([-790.0, 130.0, 60.0]), [-0.8, 0.0, -0.9], 1.0)
    bucket(w, end)
    boy(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "cheek", "head", "boy", "fish", "tube", "water", "bucket", "castle", "weed", "gravel", "glass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 100, -1175], [0, -60, 0], 116),
    "tank": eye([-660, 340, -1050], [-690, 210, 0], 84),
    "boy": eye([-20, -420, -1130], [-70, -600, -330], 84),
    "over": eye([760, 720, -640], [0, 160, 0], 106),
}
PARTS = {"nucleus": "Onlyawasher", "membrane": "Kingofthepond", "cytoplasm": ("Croaking", "layers"), "sky": "Rushes"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
