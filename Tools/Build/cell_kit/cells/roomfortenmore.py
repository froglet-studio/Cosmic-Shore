"""Two long ropes turning opposite ways, and the core in the middle, jumping.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "roomfortenmore"
SEED = 3142
NAME = "All In Together, Never Mind the Weather"
DESCRIPTION = "Two girls have got a rope each end in both hands, so that is two ropes, and they are turning them opposite ways, and you have to jump the one and then straight away the other. The core is in. It has been in for two hundred and eleven. Its plaits go up when it comes down. Ten more have run in with it and nobody has touched the rope, and there is a rhyme, and the rhyme is getting faster. You are next. Watch the rope go by, and count, and fly in after it, and mind the other one."
ORIGIN = {
    "maker": "two turners, two ropes and a playground wall",
    "today": "a line that is always just leaving",
    "needs": "a rope seen everywhere it has just been",
}
G0 = 456.0
H = W.frame([0.10, 0.99, 0.05], [0.99, -0.10, -0.10])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

END = 905.0


def rope(q, wide, m=54):
    """A turning rope hangs outward: fat in the middle and nearly straight at the hands."""
    t = np.linspace(-1, 1, m + 1)
    r = wide * np.cos(t * math.pi / 2) ** 0.72
    o = X * math.cos(q) + Z * math.sin(q)
    y = np.sign(t) * END * (1 - (1 - np.abs(t)) ** 1.15)
    return np.array([o * a + Y * b for a, b in zip(r, y)])


def ropes(w):
    for k, (wide, way, start, hue) in enumerate(((830, 1, 0.3, A), (1010, -1, 2.2, B))):
        for g in range(17):                                       # where it has been, the newest the thickest
            q = start - way * 0.215 * g * (1 + 0.012 * g)
            P = rope(q, wide)
            fat = 34 if g == 0 else (31 if hue == A else 21) * (1 - g / 21)
            w.part = "rope" if g == 0 else "ghost"
            for i in range(len(P) - 1):
                if g > 9 and i % 2:
                    continue
                v = P[i + 1] - P[i]
                c = (P[i] + P[i + 1]) / 2
                o = X * math.cos(q) + Z * math.sin(q)
                if g == 0:
                    e = W.unit(np.cross(v, np.cross(o, Y)))
                    b = np.cross(W.unit(v), e)
                    for j in range(3):
                        a = math.tau * j / 3 + 0.6 * i
                        w.plate(c + (e * math.cos(a) + b * math.sin(a)) * 13, e * math.cos(a) + b * math.sin(a), v + (b * math.cos(a) - e * math.sin(a)) * 22, (21, 15, np.linalg.norm(v) * 1.02), C if j else hue)
                else:
                    w.plate(c, np.cross(v, np.cross(o, Y)), v, (fat, 6, np.linalg.norm(v) * 0.96), W.BLUE if g % 3 == 2 and hue == B else hue)


def turners(w):
    """One at each end, with a handle in each hand."""
    for z in (-1, 1):
        u = X * 0.0 + Y * z
        w.part = "turner"
        c = Y * z * 1100 - X * 0
        f = Z * z
        s = np.cross(X, f)
        P = lambda x, y, h: Y * z * 1010 + s * 0 + X * h + f * y + np.cross(X, f) * x
        for x in (-1, 1):                                         # lying along the wall, head to the sun
            w.plate(P(17 * x, 0, -120), f, X, (24, 24, 96), W.BLUE)
            w.plate(P(17 * x, 7, -176), X, f, (26, 14, 44), C)
            w.plate(P(47 * x, 22, 6), f, X + f * 1.2, (19, 19, 74), B if z > 0 else A)
            for g in range(4):
                w.plate(P((40 + 9 * g) * x, -8 - 6 * g, 92 - 21 * g), f, X, (15, 15, 20), C)
        w.plate(P(0, 0, -44), f, X, (92, 40, 62), C)
        w.plate(P(0, 0, 12), f, X, (62, 36, 54), B if z > 0 else A)
        w.plate(P(0, 0, 78), f, X, (56, 50, 56), W.BLUE)
        w.plate(P(0, -6, 110), X, f, (64, 14, 62), C)
        for x in (-1, 1):
            w.plate(P(13 * x, 27, 82), f, X, (9, 5, 11), C)
        w.plate(P(0, 27, 63), f, X, (22, 5, 6), B if z > 0 else A)


def face(w):
    """The core, two hundred and twelve."""
    G = G0 + 6
    at = lambda a, b, r: W.unit(Z * math.cos(a) * math.cos(b) + X * math.sin(a) * math.cos(b) + Y * math.sin(b)) * r
    w.part = "face"
    for x in (-1, 1):
        for g in range(3):
            for j in range((1, 7, 12)[g]):
                q = math.tau * j / (1, 7, 12)[g]
                r = 0.062 * g
                c = at(x * 0.33 + r * math.cos(q), 0.20 + r * math.sin(q) * 1.2, G + 14 - 2 * g)
                w.plate(c, c, Y, (30, 11, 34), C if g == 0 else (W.BLUE if g == 1 else A))
        for j in range(5):                                        # brows, up
            a = x * 0.33 + (j - 2) * 0.062
            c = at(a, 0.50 - 0.02 * (j - 2) ** 2, G + 14)
            w.plate(c, c, at(a + 0.02, 0.50 - 0.02 * (j - 1) ** 2, G + 14) - c, (17, 13, 34), B)
        for j in range(5):
            q = math.tau * j / 5
            c = at(x * 0.66 + 0.04 * math.cos(q), -0.10 + 0.04 * math.sin(q), G + 8)
            w.plate(c, c, Y, (22, 8, 22), C)
    for g in range(3):                                            # counting out loud
        for j in range((5, 11, 16)[g]):
            q = math.tau * j / (5, 11, 16)[g]
            r = 0.055 + 0.055 * g
            c = at(r * math.cos(q) * 1.15, -0.30 + r * math.sin(q), G + 6 + 8 * (g == 2))
            w.plate(c, c, at(r * math.cos(q + 0.1) * 1.15, -0.30 + r * math.sin(q + 0.1), G) - c, (24, 12, 27), C if g == 2 else B)
    w.part = "plait"
    for x in (-1, 1):
        p = at(x * 1.25, 0.62, G0 + 16)
        v = W.unit(p + Y * 260)
        for g in range(13):
            v = W.unit(v + Y * 0.10 + X * x * (0.10 if g < 5 else -0.08))
            s, f = W.tangent_pair(v)
            r = 34 * (1 - 0.045 * g)
            band = g in (1, 11)
            for j in range(3):
                q = math.tau * j / 3 + 1.05 * g
                o = s * math.cos(q) + f * math.sin(q)
                w.plate(p + o * r * 0.55, o, v + np.cross(v, o) * 0.8, (r * 1.15, r * 0.62, 36), A if band else C)
            p = p + v * 27
    w.part = "shoe"
    for x in (-1, 1):
        c = -Y * (G0 + 40) + X * x * 92 + Z * 20
        for g in range(3):
            w.plate(c - Y * (4 + 26 * g), Z, Y, (44, 44, 24), W.BLUE if g % 2 else B)
        w.plate(c - Y * 92 + Z * 26, Y, Z + Y * -0.35, (62, 34, 128), C)
        w.plate(c - Y * 114 + Z * 22, Y, Z + Y * -0.35, (68, 12, 138), A)


def cast(w):
    w.part = "people"
    for k in range(10):
        q = math.tau * (k + 0.5) / 10
        d = W.unit(X * math.cos(q) + Z * math.sin(q) + Y * 0.10 * (-1) ** k)
        if d @ Z > 0.75:
            continue
        person(w, d * (G0 + 26 + 22 * (k % 3)), d, np.cross(d, Y) * (-1) ** k, (A, B, C)[k % 3], (C, A, B)[k % 3], (2.2, 2.2) if k % 2 else (0.9, 0.9), 1.15)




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
    """Hair on top with a parting, a face, and a gingham frock from the middle down."""
    def hue(lat, q):
        if lat < -0.62:
            return (B if (int(q / (math.tau / 30)) + int((lat + 3) / 0.10)) % 2 else W.BLUE), 4
        front = math.cos(lat) * math.sin(q)
        if lat > 0.72 or (front < 0.10 and lat > -0.2):
            return (C if int(q / (math.tau / 44)) % 3 else W.BLUE), 5
        return W.BLUE, 0
    ball(w, 40, 14, hue)


def build(w):
    cast(w)
    face(w)
    turners(w)
    ropes(w)
    core(w)
    land.first(w, "face", "people", "shoe", "plait", "turner", "rope", "ghost", "core")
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




SHOTS = {
    "whole": look(Z * 1080 + Y * 60 + X * 150, Y * 0, 112, Y),
    "face": look(Z * 800 + X * 180 + Y * 60, Y * 20, 96, Y),
    "in": look(Z * 700 - X * 640 + Y * 120, X * 100 + Z * 500, 106, Y),
    "turner": look(Y * 760 + Z * 420 + X * 200, Y * 1010, 96, X),
    "behind": look(-Z * 820 + X * 460 + Y * 260, Y * 60, 106, Y),
    "under": look(-Y * 900 + Z * 430 + X * 160, -Y * 440, 100, Y),
}
PARTS = {"nucleus": "Ladder", "membrane": "Potholers", "cytoplasm": ("Snowday", "streams"), "sky": "Eclipse"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Teasel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Merops", "Space", 4), ("Tapejara", "Mass", 2), ("Tipula", "Charge", 4), ("Quetzalcoatlus", "Time", 2), ("Spoonwing", "Mass", 4))]
HIVES = []
