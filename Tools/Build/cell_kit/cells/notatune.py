"""Six bells rung in every order, laid out as the paths the bells take.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notatune"
SEED = 3212
NAME = "Nobody Is Playing a Tune"
DESCRIPTION = "There are six bells and six people, and each of them can do one thing, which is to pull a rope. You cannot play a tune like that, so they do something else. They ring all six, one after another, and then they ring them again in a different order, and nobody is allowed to move more than one place at a time, and no order may ever come up twice. Each ribbon here is one bell, all the way through, going over some and under others. It takes them about as long as it takes to boil an egg. Nobody has written it down, they simply know it. The village has asked whether they could do it on another day. Fly along one ribbon and see if it brings you back where you started. It will, but not as the same bell."
ORIGIN = {
    "maker": "sixty rows of six, no two the same",
    "today": "Plain Bob, as it has been rung since about 1650",
    "needs": "ribbons that cross and never touch",
}
G0 = 456.0
H = W.frame([0.14, 0.92, 0.36], [0.94, -0.02, -0.33])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

MIDDLE = 850.0
PLACE = 0.215                     # how far apart two places are, as an angle
HUES = (C, W.BLUE, A, B, A, C)


def at(q, r, t):
    return ((X * math.cos(q) + Z * math.sin(q)) * math.cos(t) + Y * math.sin(t)) * r


def rows():
    """Plain Bob on six bells: five leads of twelve changes, and then rounds again."""
    row, out = [0, 1, 2, 3, 4, 5], [[0, 1, 2, 3, 4, 5]]
    for k in range(60):
        still = (0, 5) if k % 2 else ()                           # hunting: all swap, then all but the outside two
        if k % 12 == 11:
            still = (0, 1)
        row = list(row)
        i = 0
        while i < 6:
            if i in still:
                i += 1
            else:
                row[i], row[i + 1] = row[i + 1], row[i]
                i += 2
        out.append(row)
    return out


ROWS = rows()
assert ROWS[-1] == ROWS[0] and len({tuple(r) for r in ROWS[:-1]}) == 60


def side(place):
    return (place - 2.5) * PLACE


def path(bell):
    """The bell's way round as points (round, out, across): out when it is going up a place, in when it is coming down."""
    pl = [r.index(bell) for r in ROWS]
    out = []
    for k in range(60):
        a, b = pl[k], pl[k + 1]
        for g in np.linspace(0, 1, 6)[:-1]:
            e = g * g * (3 - 2 * g)
            out.append((math.tau * (k + g) / 60, MIDDLE + 30 * (b - a) * math.sin(math.pi * g), side(a + (b - a) * e)))
    out.append(out[0][:1] + out[0][1:])
    out[-1] = (math.tau, out[0][1], out[0][2])
    return np.array(out)


def ribbons(w):
    """One band to a bell, with a pale line down the middle."""
    for bell in range(6):
        p = path(bell)
        P = np.array([at(*x) for x in p])
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = round(d[-1] / 46)
        e = np.linspace(0, d[-1], n + 1)
        Q = np.stack([np.interp(e, d, P[:, i]) for i in range(3)], 1)
        for i in range(n):
            c, v = (Q[i] + Q[i + 1]) / 2, Q[i + 1] - Q[i]
            u = W.unit(c)
            size = np.linalg.norm(v) * 1.0
            w.part = "ribbon"
            w.plate(c, u, v, (42, 12, size), HUES[bell])
            w.part = "line"
            w.plate(c + u * 10, u, v, (9, 6, size), W.BLUE if bell != 1 else B)


def bells(w):
    """The bells themselves, over the place where every row begins, and each of them half way through its swing."""
    for b in range(6):
        t = side(b)
        q = 0.0
        K = 1.25 - 0.09 * (5 - b)
        c = at(q, 1010, t * 1.03)
        u, y = W.unit(c), W.unit(np.cross(c, at(0.01, 1010, t) - c))
        f = np.cross(y, u)
        a = 0.95 * math.sin(1.05 * b + 0.4)
        v = -u * math.cos(a) + f * math.sin(a)                    # the way its mouth looks
        x2 = np.cross(y, v)
        w.part = "bell"
        for g, (z, r) in enumerate(((8, 24), (30, 33), (52, 40), (74, 52))):
            n = 9
            for i in range(n):
                s = math.tau * i / n
                o = y * math.cos(s) + x2 * math.sin(s)
                w.plate(c + (v * z + o * r) * K, o - v * 0.25 * (g > 1), v, (math.tau * r / n * 0.93 * K, 7 * K, 22 * K), HUES[b] if g != 2 else W.BLUE)
        w.plate(c + v * -3 * K, v, y, (34 * K, 9 * K, 34 * K), HUES[b])
        w.part = "clapper"
        w.plate(c + (v * 62 + x2 * 20 * math.sin(a * 2)) * K, y, v, (10 * K, 10 * K, 66 * K), B if HUES[b] != B else A)
    w.part = "beam"
    for z in range(-7, 8):
        c = at(0, 1046, z * PLACE * 0.42)
        w.plate(c, c, Y - W.unit(c) * (W.unit(c) @ Y), (24, 16, 82), B)


def ringers(w):
    """Six people, six ropes, and a floor to stand on, which is the core."""
    for b in range(6):
        t = side(b) * 1.0
        u = at(0.0, 1, t)
        f = W.unit(at(0.3, 1, t) - u) * (1 if b % 2 else -1)
        e = at(0.06 * (-1 if b % 2 else 1), 1, t)
        w.part = "people"
        person(w, e * (G0 + 3), e, f, (A, B, C)[b % 3], (C, A, B)[b % 3], (2.95, 2.95), 1.2)
        w.part = "rope"
        for g in range(5):
            r = G0 + 105 + 58 * g
            w.plate(u * (r + 10), f, u, (9, 9, 52), (C if g == 0 else W.BLUE))
        for g in range(4):                                        # and up again above the ribbons
            w.plate(u * (884 + 26 * g), f, u, (7, 7, 22), W.BLUE)


def church(w):
    """The rest of the village, on the far side, with its windows shut."""
    for k in range(16):
        q = math.pi + (k % 8 - 3.5) * 0.25
        t = -0.30 if k < 8 else 0.30
        u = at(q, 1, t)
        s, f = W.unit(at(q + 0.01, 1, t) - u), None
        f = np.cross(u, s)
        c = u * (G0 + 2)
        big = 1.0 + 0.25 * ((k * 0.618) % 1)
        w.part = "house"
        for z in (-1, 1):
            w.plate(c + (s * z * 30 + u * 24) * big, s, u, (54 * big, 7, 48 * big), W.BLUE)
            w.plate(c + (f * z * 28 + u * 24) * big, f, u, (54 * big, 7, 48 * big), W.BLUE if k % 3 else B)
            w.plate(c + (s * z * 19 + u * 62) * big, u + s * z * 0.85, f, (50 * big, 8, 70 * big), (C, B, A)[k % 3])
        w.plate(c + (s * 14 + f * 14 + u * 86) * big, s, u, (11, 11, 34), C)
        if k % 4 == 1:
            w.part = "people"
            e = at(q, 1, 0)
            person(w, e * (G0 + 3), e, at(q + 0.4, 1, 0), (A, B, C)[k % 3], (B, C, A)[k % 3], (2.9, 2.9), 1.1)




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
    ball(w, 32, 10, lambda lat, q: (W.BLUE, 0))


def build(w):
    bells(w)
    ringers(w)
    church(w)
    ribbons(w)
    core(w)
    land.first(w, "people", "clapper", "bell", "rope", "house", "line", "ribbon", "beam", "core")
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
    "whole": look(at(0.85, 1120, 1.02), at(0.35, 500, 0.0), 104, Y),
    "over": look(at(1.9, 1130, 0.0), at(2.7, 820, 0.0), 104, at(1.9, 1, 0)),
    "ringers": look(at(0.62, 590, 0.10), at(0.0, 640, 0.0), 108, at(0.3, 1, 0)),
    "bells": look(at(0.42, 1100, 0.42), at(0.0, 990, 0.0), 96, at(0.2, 1, 0)),
    "between": look(at(4.2, 852, 0.10), at(4.7, 850, -0.06), 108, at(4.2, 1, 0)),
    "village": look(at(2.45, 640, 0.0), at(3.3, 560, 0.0), 104, at(2.7, 1, 0)),
}
PARTS = {"nucleus": "Vault", "membrane": "Carillon", "cytoplasm": ("Allfools", "layers"), "sky": "Lessbrass"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Theraphosa", "Time", 4), ("Lyrebird", "Space", 4), ("Parasaurolophus", "Charge", 2), ("Carnotaurus", "Mass", 2), ("Corythosaurus", "Space", 2))]
HIVES = []
