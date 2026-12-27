"""A secretary bird between a snake and the egg, which is the core, with one foot already in the air.

It can kick five times its own weight, and it wears its eyelashes for the occasion.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "secretary"
SEED = 577
NAME = "Not That One"
DESCRIPTION = "A snake has come for the core, and a secretary bird is standing over it with one foot up. That foot comes down with five times the weight of the bird behind it. Fly between the legs, along the snake to where it has started to have doubts, and up the back of the neck through the quills."
PARTS = {"nucleus": "Clutch", "membrane": "Snakesladders", "cytoplasm": ("Hatchery", "streams"), "sky": "Savanna"}
ORIGIN = {
    "maker": "a living secretary bird, a living snake, and one egg",
    "today": "a hunter kills by touching with its danger prism",
    "needs": "a stamp: a creature with nothing sharp on it, which lifts a foot where everybody can see it and brings it down on whatever is still there",
}
Y = W.unit(np.array([-0.10, 0.99, 0.06]))
Z = W.unit(np.array([0.94, 0.0, -0.34]) - Y * (np.array([0.94, 0.0, -0.34]) @ Y))
X = np.cross(Y, Z)
COAT, SNAKE, SOCK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def quill(w, part, root, d, L, wide, dom, normal, bend=0.0):
    d = W.unit(d)
    b = np.cross(normal, d)
    P = [hold(root + d * e + b * bend * e * e / L, 480, 1130) for e in np.linspace(6, L, max(3, int(L / 46)))]
    w.part = part
    w.rod(P, wide, 13, 46, dom, normal=normal, taper=lambda u: 0.75 + 0.6 * math.sin(math.pi * min(1, 0.15 + 0.75 * u)))


def bird(w):
    trunk = B.Body(B.path(B.bezier([at(-430, 520, -40), at(-230, 610, -30), at(60, 660, -10), at(250, 700, 10)], 40), 40), [(0, 64), (0.4, 140), (0.75, 150), (1, 92)], [(0, 60), (0.4, 122), (0.75, 132), (1, 90)], back=Y)
    neck = B.Body(B.path(B.bezier([at(200, 700, 10), at(330, 760, 20), at(330, 860, 40), at(410, 930, 60)], 30), 30), [(0, 92), (0.5, 58), (1, 52)])
    c = at(470, 930, 90)
    look = W.unit(X * 0.80 - Y * 0.55 + Z * 0.20)
    up = W.unit(Y - look * (Y @ look))
    s_ = np.cross(up, look)
    for m in (-1, 1):
        o = W.unit(s_ * m + look * 0.25 + up * 0.15)
        w.part = "face"                                                    # bare skin, orange, with the eye in it
        for r in (26, 50):
            w.ring(c + o * (76 - 0.35 * (r - 26)) + look * 14, o, r, 22, 13, 8 if r < 30 else 13, SOCK, face="axis")
        w.part = "eye"
        w.plate(c + o * 86 + look * 14, o, up, (20, 13, 20), W.BLUE)
        w.part = "lash"
        for j in range(6):
            f = (j - 2.2) * 0.28
            e = W.unit(up * math.cos(f) + look * math.sin(f) + o * 0.5)
            w.rod([c + o * 84 + look * 14 + e * 44, c + o * 84 + look * 14 + e * 84], 8, 9, 40, W.BLUE, normal=o)
    w.part = "bill"
    for j, (f, d, wd) in enumerate(((92, -4, 46), (120, -10, 40), (146, -22, 30), (162, -44, 20))):
        for m in (-1, 1):
            w.plate(c + look * f + up * d + s_ * m * wd * 0.30, W.unit(s_ * m + up * 0.7), W.unit(look - up * (0.1 + 0.2 * j)), (wd, 13, 30), W.BLUE)
    w.part = "head"
    for d in W.fibonacci(70):
        if d @ look < 0.78 and not (abs(d @ s_) > 0.55 and d @ look > -0.35):
            w.plate(c + s_ * (d @ s_) * 66 + up * (d @ up) * 66 + look * (d @ look) * 78, d, W.unit(look - d * (d @ look) + up * 1e-3), (30, 13, 30), COAT)
    for j in range(11):                                                    # the quills behind its ears
        f = (j - 5) / 5
        quill(w, "crest", c - look * 62 + up * (44 - 20 * abs(f)) + s_ * f * 34, -look * 0.9 + up * (0.75 - 0.25 * (j % 3)) + s_ * f * 0.9, 210 - 26 * (j % 3), 24, SOCK if j % 2 else W.BLUE, up)
    fur = lambda s, f, i, q: W.BLUE if (3 * i + q) % 17 == 0 else COAT
    w.part = "neck"
    B.tufts(w, neck, 9, 30, fur, along=-1, out=0.10, long=1.5, thick=14, seed=2)
    w.part = "trunk"
    B.tufts(w, trunk, 18, 37, fur, along=-1, out=0.10, long=1.5, thick=15, seed=3)
    for m in (-1, 1):                                                      # wings half up, for balance
        s0, wr = at(150, 760, m * 110), at(-40, 900, m * 330)
        w.part = "arm"
        w.rod([s0 + (wr - s0) * t for t in np.linspace(0, 1, 7)], 56, 26, 46, COAT, normal=Y)
        for j in range(13):
            t = j / 12
            root = s0 + (wr - s0) * min(1, 0.1 + 1.1 * t)
            d = W.unit(-X * (1.0 - 0.25 * t) + Y * (0.10 + 0.05 * t) + Z * m * (0.10 + 1.0 * t))
            quill(w, "flight", root - X * 20 + Y * 17 * (j % 2), d, 330 + 190 * t, 46, SOCK if j % 4 == 3 else W.BLUE if j % 4 == 1 else COAT, Y)
            if j % 2 == 0:
                quill(w, "covert", root + Y * 46, d, 170, 46, COAT, Y)
    for j in range(7):                                                     # the tail, two feathers of it far too long
        f = (j - 3) / 3
        quill(w, "tail", at(-430, 540, -40) + Z * f * 40, -X - Y * 0.12 + Z * f * 0.45, 300 if abs(f) > 0.2 else 640, 44, SOCK if j in (0, 6) else COAT if j != 3 else W.BLUE, Y, 0.18 if j == 3 else 0.0)
    def leg(P, dom, r0, r1, part, step=40):
        P = W.resample(np.array([hold(p, 480, 1125) for p in P]), step)
        for i in range(1, len(P) - 1):
            r = r0 + (r1 - r0) * i / len(P)
            w.part = part
            w.ring(P[i], W.unit(P[i + 1] - P[i - 1]), r, step * 0.88, 15, max(5, int(2 * math.pi * r / 36)), W.BLUE if i % 5 == 0 else dom)
    def foot(c, d, fan, spread, L):
        w.part = "toe"
        for j in range(3):
            g = W.unit(d + fan * (j - 1) * spread)
            nn = W.unit(np.cross(g, fan) + g * 1e-3)
            w.rod([c + g * e for e in np.linspace(10, L, 5)], 32, 28, 36, SOCK, normal=nn, taper=lambda u: 1.15 - 0.35 * u)
            w.part = "claw"
            w.rod([c + g * e for e in (L + 26, L + 62)], 18, 18, 34, W.BLUE, normal=nn)
            w.part = "toe"
    # the leg it stands on goes down behind the core; black breeches to the knee, then bare
    leg(B.bezier([at(-120, 560, -90), at(-300, 380, -330), at(-400, 160, -420)], 30), COAT, 104, 56, "thigh")
    leg(B.bezier([at(-400, 160, -420), at(-470, -200, -330), at(-400, -760, -120)], 40), SOCK, 38, 30, "shin")
    foot(at(-398, -782, -110), W.unit(X * 0.9 + Z * 0.5), Z - X * 0.5, 0.65, 180)
    # and the one that is up
    leg(B.bezier([at(60, 580, 90), at(330, 560, 210), at(560, 470, 250)], 30), COAT, 104, 56, "thigh")
    leg(B.bezier([at(560, 470, 250), at(660, 300, 250), at(700, 70, 230)], 40), SOCK, 38, 30, "shin")
    foot(at(704, 50, 232), W.unit(X * 0.85 - Y * 0.75), Z, 0.65, 170)


def snake(w):
    """It came a long way round, and it has just looked up."""
    P = []
    for t in np.linspace(0, 1, 260):
        a = -2.6 + 5.9 * t
        r = 690 + 80 * math.sin(9 * a)
        P.append(at(r * math.sin(a) * 1.0, -640 - 40 * math.cos(2 * a), r * math.cos(a)))
    P = P[:226]
    e = P[-1]
    g = P[-1] - P[-4]
    tip = at(820, -300, 330)
    P = P + B.bezier([e, e + W.unit(g) * 170, at(820, -640, 330), tip], 60)[1:].tolist()
    P = W.resample(np.array([hold(np.array(p), 520, 1120) for p in P]), 37)
    n = len(P)
    for i in range(1, n - 1):
        t = i / n
        r = 58 * min(1, 0.22 + 3.2 * t) * (1 if t < 0.9 else 1.0 - 1.6 * (t - 0.9))
        g = W.unit(P[i + 1] - P[i - 1])
        w.part = "snake"
        m = max(5, int(2 * math.pi * r / 38))
        x = W.unit(np.cross(Y if abs(g @ Y) < 0.9 else Z, g))
        y = np.cross(g, x)
        for q in range(m):
            f = 2 * math.pi * (q + 0.5) / m
            d = x * math.cos(f) + y * math.sin(f)
            w.plate(P[i] + d * r, d, g, (2 * math.pi * r / m * 0.9, 15, 33), SOCK if i % 9 in (0, 1) and math.sin(f) > -0.2 else W.BLUE if i % 9 == 5 else SNAKE)
    c = P[-1]
    look = W.unit(Y * 0.55 - X * 0.40 + Z * 0.35)
    up = W.unit(Y - look * (Y @ look))
    s_ = np.cross(up, look)
    w.part = "snake eye"
    for m in (-1, 1):
        o = W.unit(s_ * m * 0.9 + up * 0.6)
        w.plate(c + look * 50 + o * 66, o, look, (24, 13, 24), W.BLUE)
        w.ring(c + look * 50 + o * 58, o, 32, 19, 13, 9, SOCK, face="axis")
    w.part = "snake head"
    for d in W.fibonacci(70):
        p = c + look * (34 + (d @ look) * 104) + s_ * (d @ s_) * 66 + up * (d @ up) * 46
        w.plate(p, W.unit(s_ * (d @ s_) / 66 + up * (d @ up) / 46 + look * (d @ look) / 104), W.unit(look - d * (d @ look) + up * 1e-3), (31, 13, 33), SNAKE)
    w.part = "tongue"
    w.rod([c + look * e for e in (150, 186, 222)], 13, 11, 34, SOCK, normal=up)
    for m in (-1, 1):
        w.rod([c + look * 230 + (look + s_ * m * 0.6) * e for e in (4, 40)], 10, 10, 34, SOCK, normal=up)


def grass(w):
    """Short dry grass, all lying one way, with the path the snake made through it."""
    rm = D.Room(w)
    n = 0
    for i in range(1900):
        a = i * W.GOLDEN
        r = 960 * math.sqrt((i + 0.5) / 1900)
        p = at(r * math.cos(a), -790 + 0.00012 * r * r, r * math.sin(a))
        if not 640 < np.linalg.norm(p) < 1110 or not rm.free(p + Y * 40, 48, 3):
            continue
        lean = 0.45 + 0.30 * math.sin(p @ X / 210 + p @ Z / 330)
        w.part = "grass"
        for j in (-1, 0, 1):
            d = W.unit(Y + X * lean + Z * 0.35 * j)
            w.rod([p + Z * j * 15 + d * e + X * 0.0016 * e * e for e in np.linspace(0, 104 - 14 * abs(j), 4)], 15, 10, 32, W.BLUE if n % 3 else SNAKE if n % 2 else COAT, normal=Z, taper=lambda u: 1.2 - 0.7 * u)
        rm.see()
        n += 1
        if n >= 230:
            break


def build(w):
    bird(w)
    snake(w)
    grass(w)
    B.first(w, "eye", "lash", "face", "bill", "head", "snake eye", "tongue", "claw", "toe", "crest", "shin", "snake head", "snake", "neck", "thigh", "arm", "flight", "covert", "tail", "trunk", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(120, 60, 1140).tolist(), "target": at(20, 90, 0).tolist(), "fov": 110},
    "doubts": {"pos": at(330, -200, 1010).tolist(), "target": at(760, -60, 250).tolist(), "fov": 96},
    "legs": {"pos": at(-820, -430, 640).tolist(), "target": at(100, 100, 0).tolist(), "fov": 106},
    "quills": {"pos": at(-330, 960, 420).tolist(), "target": at(430, 860, 60).tolist(), "fov": 96},
}
FLORA = [
    {"species": "PampasGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Acacia", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cobra", "Mass"), ("DesertLocust", "Time"), ("Gazelle", "Space"), ("Mouse", "Charge"))]
HIVES = []
