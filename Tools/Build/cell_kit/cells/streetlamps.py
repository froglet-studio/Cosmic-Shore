"""Last one out leave a light on.

They all left a light on.
"""
import math

import numpy as np

import land
import world as W

KEY = "streetlamps"
SEED = 1669
NAME = "Somebody Left a Light On"
DESCRIPTION = "Three empty roads go round the world at night, with a tall lamp every so often and a cone of light standing under each. Hardly anybody is about, only a few people waiting for a bus, walking a dog or looking for something they dropped. Fly from pool to pool along the kerb, or up inside a cone to the lamp, where it is busiest."
ORIGIN = {
    "maker": "the last hour of the night, and a council that pays the bill",
    "today": "light here comes from the sun or from one candle (At the Bottom of the Deep End, By One Candle)",
    "needs": "light that stands still in the dark with an edge you can cross",
}
H = W.frame([0.57, 0.66, 0.49], [0.81, -0.31, -0.50])
G0 = 456.0


def _road(k):
    """Three roads, each tilted from the last and none of them straight. They meet at crossroads."""
    n = 480
    tilt = W.unit(np.array([math.cos(2.09 * k), 0.62, math.sin(2.09 * k)]))
    a, b = W.tangent_pair(tilt)
    out = []
    for i in range(n + 1):
        e = math.tau * i / n
        lat = 0.10 * math.sin(3 * e + k)
        out.append(H @ W.unit((a * math.cos(e) + b * math.sin(e)) * math.cos(lat) + tilt * math.sin(lat)))
    return np.array(out)


ROADS = [_road(k) for k in range(3)]


def at(k, i, side=0.0, h=0.0):
    """(point, along, up, to the right) at step i of road k."""
    R = ROADS[k]
    n = len(R) - 1
    d, g = R[i % n], W.unit(R[(i + 1) % n] - R[(i - 1) % n])
    r = np.cross(d, g)
    u = W.unit(d * G0 + r * side)
    return u * (G0 + h), W.unit(g - u * (g @ u)), u, W.unit(r - u * (r @ u))


def others(k, d):
    """How far, round the world, the nearest other road is."""
    return min(math.acos(np.clip(np.max(ROADS[j] @ d), -1, 1)) for j in range(3) if j != k) * G0


def lamps():
    out = []
    for k in range(3):
        for q in range(9):
            i = round(480 * (q + 0.35 * k) / 9)
            side = 66 if q % 2 else -66
            p, g, u, r = at(k, i, side)
            if others(k, u) > 95 and all(u @ o[4] < math.cos(0.40) for o in out):
                out.append((k, i, side, p, u, g, r))
    return out


LAMPS = lamps()


def lamp(w, n):
    k, i, side, p, u, g, r = LAMPS[n]
    over = -r * np.sign(side)                                    # the arm leans out over the road
    hue, trim = W.TEAMS[k], W.TEAMS[(k + 1) % 3]
    tall = 300.0
    w.part = "post"
    for h in range(8):
        w.plate(u * (G0 + (h + 0.5) * tall / 8), over, u, (14 - 0.7 * h, 14 - 0.7 * h, tall / 8 * 0.95), hue)
    w.plate(u * (G0 + 8), u, over, (30, 14, 30), hue)
    A = lambda a: u * (G0 + tall + 34 * math.sin(a)) + over * (46 * (1 - math.cos(a)))
    for j in range(4):
        a, b = A(0.1 + 0.4 * j), A(0.1 + 0.4 * (j + 1))
        w.plate((a + b) / 2, g, b - a, (10, 10, np.linalg.norm(b - a) * 0.92), hue)
    c = u * (G0 + tall + 26) + over * 74
    w.part = "head"
    w.plate(c + u * 8, u, over, (32, 8, 60), hue)
    for z in (-1, 0, 1):
        w.plate(c - u * 3 + over * 19 * z, u, over, (22, 8, 16), trim)
    w.part = "cone"
    top, wide = tall + 4, 128.0
    m = 14
    for j in range(m):
        e = math.tau * j / m
        o = over * math.cos(e) + g * math.sin(e)
        a, b = c - u * 24 + o * 20, u * (G0 + 6) + over * 74 + o * wide
        v = b - a
        L = np.linalg.norm(v)
        for q in range(7):
            f = (q + 0.5) / 7
            if (j + q) % 2 and q < 5:
                continue
            w.plate(a + v * f, W.unit(np.cross(v, np.cross(u, o))), v, (6 + 17 * f, 4, L / 7 * 0.9), trim if j % 2 else W.BLUE)
    w.part = "pool"
    foot = u * G0 + over * 74
    uu = W.unit(foot)
    for j, rr in enumerate((18, 52, 86, 119)):
        nn = max(5, round(math.tau * rr / 33))
        for q in range(nn):
            e = math.tau * (q + 0.5 * (j % 2)) / nn
            o = over * math.cos(e) + g * math.sin(e)
            d = W.unit(uu * G0 + o * rr)
            w.plate(d * (G0 + 1), d, np.cross(d, o), (31, 5, math.tau * rr / nn * 0.95), trim if j in (0, 3) else W.BLUE)
    w.part = "moth"
    rng = np.random.default_rng(SEED + n)
    for q in range(9):                                           # busiest at the top
        e, rr, h = rng.uniform(0, math.tau), 34 + 9 * q % 40, -20 - 11 * q
        o = over * math.cos(e) + g * math.sin(e)
        t = np.cross(u, o)
        for z in (1, -1):
            w.plate(c + u * h + o * rr + t * 5.5 * z, W.unit(u + t * 0.55 * z), o, (10, 3, 13), hue)


def roads(w):
    for k in range(3):
        n = 80
        for q in range(n):
            i = 6 * q + 3
            _, _, u0, _ = at(k, i)
            far = others(k, u0)
            if far < 44 and k > 0 and min(math.acos(np.clip(np.max(ROADS[j] @ u0), -1, 1)) for j in range(k)) * G0 < 44:
                continue
            step = np.linalg.norm(at(k, i + 3)[0] - at(k, i - 3)[0]) * 0.985
            w.part = "road"
            for y in (-1, 0, 1):
                p, g, u, r = at(k, i, 30 * y, -9)
                w.plate(p, u, g, (28.5, 6, step * 0.95), W.BLUE)
            if far > 75:
                w.part = "kerb"
                for y in (-1, 1):
                    p, g, u, r = at(k, i, 53 * y, -8)
                    w.plate(p, u, g, (11, 9, step * 0.93), W.TEAMS[k] if q % 2 else W.BLUE)
                if q % 2 == 0:
                    w.part = "line"
                    p, g, u, r = at(k, i, 15, -4)
                    w.plate(p, u, g, (6, 3, step * 0.7), W.TEAMS[(k + 2) % 3])


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def people(w):
    """Not many."""
    for n in range(0, len(LAMPS), 2):
        k, i, side, p, u, g, r = LAMPS[n]
        hue, trim = W.TEAMS[(k + 2) % 3], W.BLUE
        z = np.sign(side)
        c, g, u, r = at(k, i + 9, side + 26 * z)
        kind = n // 2 % 4
        w.part = "person"
        if kind == 0:                                            # the bus is late
            person(w, c + g * 60, u, -r * z, 78, hue, trim, 0.05, (1.9, 0.1))
            w.part = "shelter"
            back = r * z
            for y in (-46, 0, 46):
                for h in range(3):
                    w.plate(c + g * y + back * 28 + u * (17 + 33 * h), back, u, (7, 7, 31), hue)
            for y in (-23, 23):
                w.plate(c + g * y + back * 28 + u * 64, back, g, (52, 5, 38), W.BLUE)
                w.plate(c + g * y + back * 4 + u * 107, W.unit(u - back * 0.12), g, (62, 6, 46), hue)
                w.plate(c + g * y + back * 14 + u * 26, u, g, (18, 6, 42), hue)
        elif kind == 1:                                          # the dog has found something
            person(w, c, u, g, 78, hue, trim, 0.3, (0.7, 0.1))
            q = c + g * 62
            w.part = "dog"
            w.plate(q + u * 19, r, g, (13, 12, 32), trim)
            w.plate(q + g * 21 + u * 14, r, g, (12, 11, 15), hue)
            w.plate(q - g * 22 + u * 31, r, W.unit(u - g * 0.5), (5, 5, 19), hue)
            for a in (-12, 12):
                for b in (-5, 5):
                    w.plate(q + g * a + r * b + u * 6, g, u, (5, 5, 13), trim)
        elif kind == 2:                                          # it is here because the light is better here
            q = c - r * z * 60
            v = W.unit(g * 0.9 + u * 0.25)
            w.plate(q + u * 28, W.unit(np.cross(v, r)), v, (20, 13, 34), hue)
            w.plate(q + g * 24 + u * 30, u, g, (13, 13, 13), trim)
            for b in (-7, 7):
                w.plate(q + g * 14 + r * b + u * 12, g, u, (7, 7, 25), hue)
                w.plate(q - g * 24 + r * b + u * 5, u, g, (9, 8, 31), trim)
        else:                                                    # a bench, a bin and a postbox
            back = r * z
            w.part = "bench"
            for h in range(3):
                w.plate(c + back * 16 + u * (30 + 11 * h), W.unit(back - u * 0.2), g, (8, 5, 78), hue)
                w.plate(c - back * (10 * h - 10) + u * 22, u, g, (8, 5, 78), hue)
            for y in (-30, 30):
                w.plate(c + g * y + u * 9, g, u, (26, 7, 19), trim)
            q = c + g * 78
            for h in range(3):
                w.plate(q + u * (12 + 21 * h), -back, u, (26, 26, 20), hue)
            w.plate(q + u * 72, u, back, (32, 9, 32), hue)
            w.plate(q + u * 56 - back * 15, back, g, (4, 5, 18), trim)


def houses(w):
    """Everybody else is asleep, or nearly."""
    P = np.concatenate([R[:-1] for R in ROADS])
    L = np.array([l[4] for l in LAMPS])
    put = []
    for d in W.fibonacci(300) @ H.T:
        near = math.acos(np.clip(np.max(P @ d), -1, 1)) * G0
        if not 118 < near < 175 or any(d @ q > math.cos(0.34) for q in put) or np.max(L @ d) > math.cos(0.30):
            continue
        n = len(put)
        put.append(d)
        f = P[int(np.argmax(P @ d))]
        f = W.unit(f - d * (f @ d))
        s = np.cross(d, f)
        hue = W.TEAMS[n % 3]
        high = 62 + 17 * (n % 3)
        w.part = "house"
        for x in (-1, 0, 1):
            for z in (-1, 1):
                for h in range(2):
                    lit = h == 1 and x == (n % 3) - 1 and z == 1
                    w.plate(d * (G0 + (h + 0.5) * high / 2 - 2) + s * 29 * x + f * 27 * z, f, d, (27.5, 6, high / 2 * 0.94), W.TEAMS[(n + 1) % 3] if lit else W.BLUE)
        for z in (-1, 1):
            for h in range(2):
                w.plate(d * (G0 + (h + 0.5) * high / 2 - 2) + s * 46 * z, s, d, (46, 6, high / 2 * 0.94), W.BLUE)
        for z in (-1, 1):
            for x in (-1, 0, 1):
                w.plate(d * (G0 + high + 16) + f * 18 * z + s * 33 * x, W.unit(d + f * z * 0.95), s, (45, 6, 31), hue)
        w.plate(d * (G0 + high + 38) + s * 30, f, d, (13, 13, 32), hue)
    return np.array(put)


def ground(w, put):
    A = H[:, 1]
    P = np.concatenate([R[:-1] for R in ROADS])
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            w.part = "grass"
            w.plate(d * (G0 - 20), d, np.cross(A, o), (29, 6, math.tau * r / n * 0.95), W.BLUE)
            if np.max(P @ d) < math.cos(0.19) and np.max(put @ d) < math.cos(0.17) and (i + 5 * j) % 5 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for n in range(len(LAMPS)):
        lamp(w, n)
    people(w)
    roads(w)
    ground(w, houses(w))
    land.first(w, "person", "dog", "head", "moth", "post", "bench", "shelter", "cone", "pool", "house", "line", "kerb", "road", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(n, along, out, h, th=130, fov=82):
    _, _, side, p, u, g, r = LAMPS[n % len(LAMPS)]
    return look(p + g * along - r * np.sign(side) * out + u * h, p - r * np.sign(side) * 60 + u * th, fov, u)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "road": look(at(0, 14, 0, 90)[0], at(0, 62, 0, 100)[0], 86),
    "bus": by(0, 330, 210, 130),
    "dog": by(2, 300, 230, 110, 110),
    "up": by(5, 30, 95, 40, 330, 96),
    "over": by(7, 260, 260, 480, 40),
}
PARTS = {"nucleus": "Lamp", "membrane": "Lasttoleave", "cytoplasm": ("Lamplight", "clumps"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 7), ("Firefly", "Time", 6), ("Hare", "Space", 4), ("Beetle", "Mass", 4))]
HIVES = []
