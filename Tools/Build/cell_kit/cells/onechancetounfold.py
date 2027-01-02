"""A telescope with a mirror of eighteen six-sided pieces and a five-layer sunshade, not quite unfolded.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onechancetounfold"
SEED = 3780
NAME = "It Has Only One Chance to Unfold"
DESCRIPTION = "It was too big for the rocket, so they folded it up. The mirror is in eighteen pieces, and each of them has six sides, so that they fit together with no gaps. The shade is five sheets, one on top of another, each as thin as a hair and as wide as a tennis court, and it had to be pulled out flat by little motors with string. There are a hundred and seven pins, and every one of them has to let go. It is a million miles from anybody with a screwdriver. So here it is, in the dark, doing it, very slowly, by itself. Fifteen of the pieces are where they should be. Three are still coming round. Everybody at home is watching a number on a screen, and not one of them has breathed out since Tuesday."
ORIGIN = {
    "maker": "a thing that is too big for the rocket",
    "today": "six sides, so that there are no gaps",
    "needs": "a hundred and seven pins",
}
G0 = 456.0
H = W.frame([0.16, 0.95, 0.28], [0.95, -0.08, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


S = 178.0                                                        # from the middle of a piece to the flat of its side
BACK = -640.0


def bowl(y, z):
    """The mirror, which is a very little hollow."""
    return X * (BACK + (y * y + z * z) / 2300) + Y * (y + 90) + Z * z


def piece(w, cy, cz, move=None, hue=C):
    """One of the eighteen, in rows, with a rim. `move` turns the ones that have not arrived."""
    move = move or (lambda p: p)
    rows = 6
    side = 2 * S / math.sqrt(3)
    w.part = "mirror"
    for h in range(rows):
        y = -S + 2 * S * (h + 0.5) / rows
        half = (side - abs(y) / math.sqrt(3)) * 0.95
        m = 5
        for i in range(m):
            z = -half + 2 * half * (i + 0.5) / m
            p, a, b = (move(bowl(cy + y + dy, cz + z + dz)) for dy, dz in ((0, 0), (6, 0), (0, 6)))
            up, al = W.unit(a - p), W.unit(b - p)
            w.plate(p, W.unit(np.cross(up, al)), al, (2 * S / rows * 0.94, 12, 2 * half / m * 0.95), hue)
    w.part = "back"
    for j in range(6):                                            # what holds it, behind
        a = math.tau * (j + 0.5) / 6
        y, z = math.sin(a) * S * 0.55, math.cos(a) * S * 0.55
        p, q = move(bowl(cy + y, cz + z) - X * 30), move(bowl(cy, cz) - X * 30)
        d = W.unit(p - q)
        w.plate((p + q) / 2, W.unit(np.cross(d, W.tangent_pair(d)[0])), d, (14, 14, np.linalg.norm(p - q) * 0.9), B)
    p = move(bowl(cy, cz) - X * 44)
    w.plate(p, W.unit(move(bowl(cy, cz)) - p), W.tangent_pair(W.unit(move(bowl(cy, cz)) - p))[0], (54, 16, 54), B)


def spots():
    """The eighteen: every place within two steps of the middle, and not the middle."""
    for a in range(-2, 3):
        for b in range(-2, 3):
            if abs(a + b) <= 2 and (a, b) != (0, 0):
                yield a, b, 2 * S * (b + a / 2), a * S * math.sqrt(3)


def mirror(w):
    hinge = 1.5 * S * math.sqrt(3)
    for a, b, y, z in spots():
        if abs(z) < hinge:
            piece(w, y, z)
        elif z < 0:
            piece(w, y, z)
        else:                                                     # the wing that is still coming round
            root = X * (BACK + hinge * hinge / 2300) + Z * hinge
            t = 1.02

            def turn(p):
                v = p - root
                x, zz = v @ X, v @ Z
                return root + Y * (p @ Y) + X * (x * math.cos(t) - zz * math.sin(t)) + Z * (x * math.sin(t) + zz * math.cos(t))
            piece(w, y, z, turn)


def arm(w, a, b, r, hue, part="arm"):
    w.part = part
    d = W.unit(b - a)
    n = W.tangent_pair(d)[0]
    L = np.linalg.norm(b - a)
    m = max(1, round(L / 60))
    for i in range(m):
        c = a + d * L * (i + 0.5) / m
        if np.linalg.norm(c) < 450:
            continue
        w.plate(c, n, d, (r, r, L / m * 0.97), hue)


def small(w):
    """The little mirror, out in front on three long legs that go round the ball."""
    c = X * 830 + Y * 90
    for y, z in ((620, 0.0), (-300, 560.0), (-300, -560.0)):
        a = X * (BACK + 60) + Y * (y + 90) + Z * z
        m = X * 120 + Y * (90 + y * 0.98) + Z * z * 1.0
        arm(w, a, m, 17, A)
        arm(w, m, c + W.unit(Y * y + Z * z) * 60, 17, A)
    w.part = "small"
    for r, n in ((26, 6), (64, 12), (102, 18)):
        for i in range(n):
            a = math.tau * i / n
            e = Y * math.cos(a) + Z * math.sin(a)
            w.plate(c + e * r + X * (-r * r / 500), W.unit(X + e * r / 250), np.cross(X, e), (35, 10, math.tau * r / n * 0.95), C)


def shade(w):
    """Five sheets in the shape of a kite, each a little smaller and flatter than the one below it."""
    for h in range(5):
        y0 = -505 - 47 * h
        rows = 13
        lx, lz = 930 - 22 * h, 560 + 22 * h
        w.part = "sheet"
        for i in range(rows):
            x = -lx + 2 * lx * (i + 0.5) / rows
            k = 1 - abs(x) / lx
            half = lz * min(1.0, 0.10 + 1.55 * k)
            m = max(1, round(2 * half / 84))
            for j in range(m):
                z = -half + 2 * half * (j + 0.5) / m

                def at_(x, z):
                    return X * x + Z * z + Y * (y0 + 18 * h * (abs(z) / lz) ** 2 - 22 * (abs(z) / lz) ** 2 * (h - 2) + 9 * math.sin(x / 90 + h) * math.sin(z / 110))
                p = at_(x, z)
                a, b = W.unit(at_(x + 5, z) - p), W.unit(at_(x, z + 5) - p)
                if np.linalg.norm(p) > 1130:
                    continue
                w.plate(p, W.unit(np.cross(b, a)), b, (2 * lx / rows * 0.96, 8, 2 * half / m * 0.97), (A, W.BLUE, B, W.BLUE, A)[h])
                if h == 0 and (i * 5 + j) % 8 == 3:
                    w.sow(p + Y * 8, Y, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    for z in (-1, 1):                                             # the poles that pulled it out
        arm(w, X * 0 + Z * z * 430 - Y * 480, X * 0 + Z * z * 860 - Y * 560, 20, C, "pole")
        arm(w, X * z * 640 - Y * 486, X * z * 900 - Y * 560, 20, C, "pole")


def tower(w):
    for x, z in ((-560, -110), (-560, 110), (-700, -110), (-700, 110)):
        arm(w, X * x + Z * z - Y * 480, X * (BACK - 40) + Z * z * 0.5 - Y * 340, 18, B, "pole")
    w.part = "pin"                                                # and the pins, letting go
    for i in range(40):
        a = math.tau * i / 40
        g = 0.5 + 0.5 * math.sin(2.7 * i)
        c = X * (930 * math.cos(a)) + Z * (560 * math.sin(a)) + Y * (-430 + 190 * g)
        if np.linalg.norm(c) > 1120 or np.linalg.norm(c) < 520:
            continue
        d = W.unit(Y + X * math.sin(i) + Z * math.cos(1.7 * i))
        w.plate(c, W.tangent_pair(d)[0], d, (9, 9, 34), C)
        w.plate(c + d * 21, d, W.tangent_pair(d)[0], (20, 6, 20), C)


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


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * lat + 1.4 * math.sin(2 * q)) < 0.6 else (B, 0))


def build(w):
    mirror(w)
    small(w)
    tower(w)
    shade(w)
    core(w)
    air.fill(w, "star", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="moon")
    land.first(w, "small", "pin", "mirror", "back", "arm", "pole", "sheet", "core")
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




SHOTS = {
    "whole": look(X * 900 + Y * 560 + Z * 420, X * -200 - Y * 60, 108, Y),
    "mirror": look(X * 330 + Y * 480 - Z * 470, X * -640 + Y * 120, 106, Y),
    "wing": look(X * -120 + Y * 330 + Z * 760, X * -560 + Y * 90 + Z * 420, 104, Y),
    "shade": look(X * 760 - Y * 380 + Z * 620, X * 60 - Y * 600, 104, Y),
    "between": look(X * 420 - Y * 628 + Z * 800, X * -80 - Y * 600, 100, Y),
    "behind": look(X * -960 + Y * 430 + Z * 60, X * -500 - Y * 40, 108, Y),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Moonshot", "cytoplasm": ("Spaceflight", "even"), "sky": "Nearmoon"}
FLORA = [
    {"species": "PowderPuff", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aphrodita", "Time", 4), ("Lampris", "Charge", 4), ("Buceros", "Space", 4), ("Skunk", "Mass", 2), ("Quetzal", "Mass", 4))]
HIVES = []
