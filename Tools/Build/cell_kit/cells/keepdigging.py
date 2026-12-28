"""A cave where somebody has found a dinosaur, and the dinosaur has turned out to be sitting on something."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "keepdigging"
SEED = 1039
NAME = "Do Not Tell the Museum"
DESCRIPTION = "A cave in a cliff, in the ninth week of digging. They have found all of her. She is lying curled right round the walls with her nose on her tail, and there is not a bone missing, which does not happen. Everything has a number and a string. The core is what she was lying round. It is an egg, and it was supposed to have been a stone since before there were flowers. The youngest of them was brushing it this morning, on her own, and it was warm. She has put her coat over it. She has not told the others yet."
ORIGIN = {
    "maker": "a landslide, and seventy million years of nobody looking",
    "today": "a cell's creatures come and go; this one never left",
    "needs": "ribs to fly through, all the way round, and one thing in the middle that is not finished",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

ROUTE = [(0.10 + 0.17 * math.sin(2.0 * t + 0.4), 0.35 + 5.35 * t) for t in np.linspace(0, 1, 90)]


def spine(t):
    la, lo = (np.interp(t, np.linspace(0, 1, 90), [q[j] for q in ROUTE]) for j in (0, 1))
    return at(la, lo) * 930


def bones(w):
    """Do not move anything. Do not lean on anything."""
    n = 74
    P = [spine(k / n) for k in range(n + 1)]
    for k in range(n):
        t = (k + 0.5) / n
        c = (P[k] + P[k + 1]) / 2
        go = W.unit(P[k + 1] - P[k])
        out = W.unit(c)
        up = W.unit(np.cross(go, out))
        up = up if up[1] > 0 else -up
        big = math.sin(math.pi * min(1.0, max(0.0, (t * 1.18 - 0.02)))) ** 0.8
        r = 13 + 30 * big if t < 0.80 else 43 * (1 - t) / 0.2 * 0.6 + 7
        w.part = "spine"
        w.ring(c, go, r, float(np.linalg.norm(P[k + 1] - P[k])) * 0.70, 15, max(5, int(r / 4.6)), GOLD, fill=0.93)
        if t < 0.88:
            w.part = "spur"
            w.rod([c + up * (r + 14), c + up * (r + 34 + 64 * big)], 24, 14, 34, JADE, normal=out, fill=0.92)
        if 0.24 < t < 0.60 and k % 2 == 0:                      # and these you can fly through
            f = math.sin(math.pi * (t - 0.20) / 0.44)
            w.part = "rib"
            for e in (-1, 1):
                pts = []
                for g in np.linspace(0.25, 2.75, 14):
                    a = 92 + 148 * f
                    x = out * e * a * math.sin(g) * (0.62 if e < 0 else 0.74) + up * (a * 1.25 * math.cos(g) - a * 1.05)
                    pts.append(c + x + go * 40 * math.sin(g))
                pts = [q if np.linalg.norm(q) < 1118 else W.unit(q) * 1118 for q in pts]
                pts = [q if np.linalg.norm(q) > 520 else W.unit(q) * 520 for q in pts]
                w.rod(pts, 25, 19, 46, GOLD, normal=lambda q, c=c, go=go: W.unit(np.cross(go, q - c)), fill=0.94)


def leg(w, t, bend, long):
    c = spine(t)
    go = W.unit(spine(t + 0.01) - spine(t - 0.01))
    out = W.unit(c)
    up = W.unit(np.cross(go, out))
    up = up if up[1] > 0 else -up
    w.part = "leg"
    pts = [c - up * 90 - out * 40, c - up * (90 + long) + go * bend * 120 - out * 60, c - up * (90 + 1.75 * long) - go * bend * 40 - out * 20, c - up * (90 + 2.0 * long) + go * bend * 60 - out * 10]
    pts = [q if np.linalg.norm(q) < 1085 else W.unit(q) * 1085 for q in pts]
    for a, b in zip(pts, pts[1:]):
        g = W.unit(b - a)
        limb(w, [a + g * 24, b - g * 24], 24, GOLD, 40, lambda x: 1.25 - 0.9 * math.sin(math.pi * x) ** 0.7 * 0.5)
        ball(w, a, 34, g, JADE, 23, 13)
    for k in (-1, 0, 1):
        w.rod([pts[-1], pts[-1] + go * bend * 74 + np.cross(go, up) * 44 * k - up * 14, pts[-1] + go * bend * 124 + np.cross(go, up) * 60 * k - up * 44], 19, 17, 40, GOLD, normal=up, fill=0.94)


def skull(w):
    """Smiling, though they all do."""
    c = spine(0.0)
    go = -W.unit(spine(0.03) - spine(0.0))
    c = W.unit(c + go * 90) * 900
    p, f, u, s = loose(c, UP, go - W.unit(c) * 0.35)
    b = Big(w, c, 1.9)
    w.part = "skull"
    for k in range(9):
        t = k / 8
        half = 46 - 24 * t
        y = 34 - 20 * t
        for j in (-1, 0, 1):
            if k in (2, 3) and j:
                continue                                        # the eye
            b.plate(p(-40 + 26 * k, y + (0 if j else 5), j * half * 0.62), W.unit(u + s * j * 0.5), f, (half * 0.60, 13, 24), GOLD)
        for e in (-1, 1):
            if k in (2, 3):
                continue
            b.plate(p(-40 + 26 * k, y - 26, e * half), W.unit(s * e + u * 0.2), f, (34 - 8 * t, 12, 24), GOLD)
    for e in (-1, 1):
        b.ring(p(26, 14, e * 42), W.unit(s * e + f * 0.2), 24, 13, 11, 10, JADE, fill=0.93)
        ball(b, p(26, 12, e * 30), 12, u, RUBY, 11, 8)
        for k in range(10):                                     # every one of them
            t = k / 9
            b.plate(p(20 + 15.5 * k, -24 - 10 * t + 4 * (k % 2), e * (40 - 20 * t)), s, W.unit(u + f * 0.1), (10, 10, 24 - 6 * (k % 2)), JADE)
        w.part = "jaw"
        b.rod([p(-34, 0, e * 46), p(-18, -56, e * 44), p(80, -74, e * 32), p(166, -62, e * 14)], 21, 14, 27, GOLD, normal=s, fill=0.95)
        for k in range(7):
            b.plate(p(24 + 19 * k, -54 + 4 * (k % 2), e * (39 - 3.6 * k)), s, u, (10, 10, 20), JADE)
        w.part = "skull"


def camp(w):
    """Ninth week. They have run out of everything but string."""
    y = -640.0
    w.part = "ground"
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = i * 70.0, j * 70.0
            if math.hypot(x, z) > 880:
                continue
            lift = 26 * math.sin(i * 0.9 + 0.4) * math.sin(j * 0.7 + 1)
            w.plate(X * x + Z * z + UP * (y + lift), W.unit(UP + X * 0.12 * math.sin(i * 1.7 + j) + Z * 0.12 * math.cos(j * 1.3)), Z, (65, 15, 65), RUBY if (i // 2 + j // 2) % 5 == 0 else W.BLUE)
    w.part = "string"
    for k in range(-2, 3):
        long = math.sqrt(830.0 ** 2 - (k * 300) ** 2) if abs(k * 300) < 830 else 0
        for a, b in ((X, Z), (Z, X)):
            q0, q1 = a * k * 300 - b * long + UP * (y + 78), a * k * 300 + b * long + UP * (y + 78)
            w.rod([q0, q1], 9, 9, 92, JADE, normal=UP, fill=0.96)
            for q in (q0, q1):
                w.rod([q - UP * 50, q + UP * 34], 19, 19, 40, GOLD, normal=X, fill=0.94)
    for n, (x, z, look, coat) in enumerate(((420, 470, 2.6, JADE), (-520, 420, -0.5, RUBY), (-470, -480, 0.6, GOLD), (560, -330, 2.9, RUBY))):
        c = X * x + Z * z + UP * (y + 66)
        p, f, u, s = loose(c, UP, X * math.cos(look) + Z * math.sin(look))
        b = Big(w, c, 1.75)
        w.part = "digger"                                       # on their knees, all day
        limb(b, [p(-26, 4), p(-10, 44), p(20, 74)], 26, coat, 18, lambda t: 1.15 - 0.3 * t)
        ball(b, p(40, 100), 21, u, GOLD if coat != GOLD else JADE, 14, 10)
        turned(b, p(38, 112), u, [(0, 40), (3, 25), (18, 22), (22, 5)], lambda t, q: RUBY if coat != RUBY else JADE, course=13, pane=17, thick=8)
        for e in (-1, 1):
            limb(b, [p(-20, 4, e * 16), p(18, -18, e * 20), p(-34, -24, e * 22)], 12, W.BLUE, 17)
            limb(b, [p(18, 70, e * 24), p(56, 44, e * 28), p(86, 14 + 16 * (e > 0), e * 18)], 9, coat, 16)
        w.part = "tool"
        b.rod([p(84, 32, 18), p(108, 6, 14)], 8, 8, 17, GOLD if coat != GOLD else JADE, normal=s, fill=0.94)
        b.plate(p(116, -6, 13), s, W.unit(f - u), (24, 11, 20), JADE if coat != JADE else RUBY)
    w.part = "tag"
    F = {"1": (".X.", "XX.", ".X.", ".X.", "XXX"), "2": ("XXX", "..X", "XXX", "X..", "XXX"), "3": ("XXX", "..X", ".XX", "..X", "XXX"), "4": ("X.X", "X.X", "XXX", "..X", "..X")}
    for k, t in enumerate((0.24, 0.40, 0.56, 0.74)):
        c = spine(t)
        q = c * (760 / 930) + UP * 170
        d = W.unit(-q)
        s = np.cross(UP, W.unit(-d))
        rows = tuple("G" + r.replace("X", "R").replace(".", "G") + "G" for r in ("...",) + F[str(k + 1)] + ("...",))
        mosaic(w, on_wall(W.unit(q), float(np.linalg.norm(q)), UP), rows, 21, TEAM, thick=12, fill=0.94)
        w.rod([q - UP * 80, c - W.unit(c) * 60 + UP * 20], 6, 6, 40, JADE, normal=s, fill=0.94)


def coat_(w):
    """So that it looks like somebody's coat."""
    w.part = "coat"
    top = W.unit(UP + Z * 0.35 - X * 0.2)
    u, v = W.tangent_pair(top)
    for a in range(6):
        reach = 0.10 + 0.125 * a
        n = max(5, int(round(math.tau * math.sin(reach) * 470 / 58)))
        for k in range(n):
            g = math.tau * (k + 0.5 * (a % 2)) / n
            edge = 0.72 + 0.08 * math.sin(5 * g)
            if reach > edge:
                continue
            d = W.unit(top * math.cos(reach) + (u * math.cos(g) + v * math.sin(g)) * math.sin(reach))
            w.plate(d * (468 + 5 * math.sin(3 * g + a)), W.unit(d + np.cross(top, d) * 0.15 * math.sin(7 * g)), W.unit(np.cross(top, d)), (54, 16, math.tau * math.sin(reach) * 470 / n * 0.93), RUBY)
    for e in (-1, 1):
        d = [W.unit(top * math.cos(r) + (u * math.cos(e * 1.1 + 0.5) + v * math.sin(e * 1.1 + 0.5)) * math.sin(r)) for r in (0.55, 0.80, 1.05)]
        limb(w, [q * (500 + 6 * k) for k, q in enumerate(d)], 34, RUBY, 36)
        w.ring(d[-1] * 516, W.unit(d[-1] - d[-2]), 36, 24, 14, 9, GOLD, fill=0.94)
    w.part = "button"
    for k in range(3):
        d = W.unit(top * math.cos(0.18 + 0.19 * k) + u * math.sin(0.18 + 0.19 * k))
        w.ring(d * 492, d, 14, 16, 13, 6, GOLD, fill=0.93)


def lamps(w):
    w.part = "lamp"
    for k in range(6):
        d = at(0.62, math.tau * k / 6 + 0.3)
        c = d * 850
        w.rod([c + UP * 40, c + UP * (math.sqrt(1096.0 ** 2 - (850 * math.cos(0.62)) ** 2) - c[1])], 8, 8, 58, RUBY, normal=X, fill=0.94)
        turned(w, c - UP * 26, UP, [(0, 70), (34, 48), (62, 14)], lambda t, q: JADE, course=26, pane=30, thick=12)
        ball(w, c - UP * 40, 24, UP, GOLD, 17, 11)


def shell(d):
    """Speckled. There is a crack, but it is a very small one."""
    crack = W.unit(X * 0.5 - UP * 0.10 + Z * 0.85)
    side = np.cross(UP, crack)
    x, y = float(d @ side), float(d[1]) + 0.1
    if d @ crack > 0.5 and abs(x) < 0.52 and abs(y - 0.10 * (2 * abs(((x * 4.2) % 1) - 0.5) * 2 - 1)) < 0.075:
        return GOLD
    s = math.sin(9 * d[0] + 3) * math.sin(8 * d[1] + 1) * math.sin(9 * d[2])
    return JADE if s > 0.36 else None


def build(w):
    coat_(w)
    skull(w)
    bones(w)
    leg(w, 0.27, 1, 150)
    leg(w, 0.60, -1, 190)
    camp(w)
    lamps(w)
    wall(w, team=lambda d: RUBY if math.sin(17 * d[1] + 1.4 * math.sin(3 * d[0]) + 1.1 * math.sin(2.6 * d[2])) > 0.93 else W.BLUE, hole=lambda d: d[1] < -0.62 or d @ W.unit(X * 0.6 - Z * 0.55 + UP * 0.62) > 0.95)
    w.part = "floor"
    floor(w, UP, FLOOR, shell)
    for n, d in enumerate(W.fibonacci(60)):
        if d[1] < 0.35 and shell(d) is None:
            w.sow(d * (FLOOR - 8), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.75, -0.36)[k % 2], math.tau * k / 18)
        w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button", "coat", "skull", "jaw", "tag", "spine", "rib", "spur", "leg", "digger", "tool", "lamp", "string", "ground")
    room.open_starts(w)


SHOTS = {
    "whole": eye(at(0.42, 0.10) * 860, UP * -60, UP, 112),
    "skull": eye(at(0.12, 0.62) * 560 + UP * 60, spine(0.0) * 1.0, UP, 100),
    "ribs": eye(spine(0.20) * 0.92 - UP * 160, spine(0.45) - UP * 130, UP, 96),
    "egg": eye(at(0.40, 0.95) * 800, UP * 40, UP, 100),
    "side": eye(at(0.0, 2.6) * 500, spine(0.42) - UP * 90, UP, 116),
    "camp": eye(X * 230 + Z * 700 - UP * 330, X * 420 + Z * 380 - UP * 600, UP, 104),
    "above": eye(UP * 900 - Z * 200, -UP * 300, Z, 108),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Undersoil", "cytoplasm": ("Longago", "layers"), "sky": "Skylights"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Firefly", "Charge"), ("Harvestman", "Time"), ("Olm", "Space"))]
HIVES = []
