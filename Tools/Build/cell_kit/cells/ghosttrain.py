"""Please remain seated until the ride has come to a complete stop.

It has never come to a complete stop.
"""
import math

import numpy as np

import land
import world as W

KEY = "ghosttrain"
SEED = 1741
NAME = "Keep Your Arms Inside"
DESCRIPTION = "A ghost train rattles twice round the world on trestles, in at the jaws of a great skull and on through spiders' webs, past ghosts that lean over the track, coffins with somebody getting out and hands coming up between the gravestones. The riders have not kept their arms inside. Follow the rails, or cut the corner between two crooked houses with one light on in each."
ORIGIN = {
    "maker": "a fairground, one wet winter, with a great deal of old bed linen",
    "today": "the graves here are quiet and the bones are honest ones (Whale Fall)",
    "needs": "things that jump out, and a set line past every one of them",
}
H = W.frame([0.66, 0.60, 0.45], [0.74, -0.52, -0.42])
G0 = 456.0


def _track():
    n = 960
    out = []
    for i in range(n + 1):
        e = 2 * math.tau * i / n
        lat = 0.66 * math.sin(1.5 * e)
        h = 78 + 84 * (1 + math.tanh(2.2 * math.cos(e / 2)))
        d = np.array([math.cos(e) * math.cos(lat), math.sin(lat), math.sin(e) * math.cos(lat)])
        out.append(H @ d * (G0 + h))
    return W.resample(np.array(out), 14.0)


TRACK = _track()
N = len(TRACK) - 1
UNIT = TRACK / np.linalg.norm(TRACK, axis=1)[:, None]


def at(s):
    """(point, along, up, to the right) at s, which runs from nought to one round the whole ride."""
    i = int(round(s * N)) % N
    p = TRACK[i]
    g = W.unit(TRACK[(i + 2) % N] - TRACK[(i - 2) % N])
    u = W.unit(p)
    r = W.unit(np.cross(g, u))
    return p, g, np.cross(r, g), r


def rails(w):
    for i in range(0, N - 1, 2):
        s = (i + 1) / N
        p, g, u, r = at(s)
        long = np.linalg.norm(TRACK[(i + 2) % N] - TRACK[i])
        w.part = "rail"
        for z in (-1, 1):
            w.plate(p + r * 17 * z, u, g, (6, 7, long * 0.94), W.TEAMS[2])
        w.part = "sleeper"
        w.plate(p - u * 8, u, r, (9, 6, 52), W.BLUE)
        if i % 10 == 0:                                          # and what holds it up
            d = W.unit(p)
            high = np.linalg.norm(p) - G0 - 14
            other = [j for j in range(0, N, 4) if min(abs(j - i), N - abs(j - i)) > 60 and UNIT[j] @ d > math.cos(0.10) and np.linalg.norm(TRACK[j]) < np.linalg.norm(p)]
            if other:
                continue
            w.part = "trestle"
            m = max(1, round(high / 42))
            for z in (-1, 1):
                foot, top = d * (G0 - 6) + r * (20 + high * 0.16) * z, p - u * 13 + r * 17 * z
                for k in range(m):
                    a, b = foot + (top - foot) * k / m, foot + (top - foot) * (k + 1) / m
                    w.plate((a + b) / 2, g, b - a, (8, 8, np.linalg.norm(b - a) * 0.94), W.BLUE)
            for k in range(1, m):
                x = 17 + (3 + high * 0.16) * (1 - k / m)
                w.plate(d * (G0 - 6 + high * k / m), g, r, (6, 6, 2 * x - 9), W.TEAMS[2])


def cars(w):
    for k in range(9):
        p, g, u, r = at((0.055 + k / 9) % 1.0)
        start = len(w.c)
        hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        for q in range(2):
            c = p - g * 70 * q
            w.part = "car"
            w.plate(c + u * 9, u, g, (40, 8, 58), hue)
            for z in (-1, 1):
                w.plate(c + u * 24 + r * 20 * z, r, g, (22, 5, 54), hue)
                w.plate(c + u * 39 + r * 20 * z - g * 20, r, u, (12, 5, 9), trim)
            w.plate(c + u * 27 + g * 29, W.unit(g + u * 0.35), r, (28, 6, 42), trim)
            w.plate(c + u * 21 - g * 28, g, r, (24, 6, 42), hue)
            w.part = "rider"
            for z in (-1, 1):
                b = c + r * 10 * z - g * 6
                w.plate(b + u * 31, g, u, (11, 10, 19), trim)
                w.plate(b + u * 51, g, u, (11, 11, 12), W.BLUE)
                for x in (-1, 1):
                    w.plate(b + u * 59 + r * 7.7 * x - g * 3, r, W.unit(u - g * 0.35), (3.4, 4, 26), trim if q else hue)
        land.grow(w, start, p - u * 4, 1.4)


def skull(w):
    """The way in."""
    p, g, u, r = at(0.0)
    c = p + u * 42
    R = 170.0
    f = -g                                                       # it looks at whoever is coming
    eyes = [W.unit(f * 0.80 + u * 0.36 + r * 0.46 * z) for z in (-1, 1)]
    w.part = "skull"
    m = 13
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        n = max(4, round(math.tau * R * math.sin(q) / 36))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = r * math.cos(e) + f * math.sin(e)
            d = u * math.cos(q) + o * math.sin(q)
            jaw = d @ u < -0.20
            gap = abs(d @ r) < 0.42 and -0.52 < d @ u < 0.02
            if gap or max(d @ y for y in eyes) > 0.925 or (d @ f > 0.80 and abs(d @ r) < 0.13 and 0.02 < d @ u < 0.30):
                continue
            k = R * (0.84 if jaw else 1.0) * (1 + 0.10 * max(0.0, -(d @ f)))
            w.plate(c + d * k, d, np.cross(u, o), (R * math.pi / m * 0.94, 8, math.tau * R * math.sin(q) / n * 0.93 * (0.86 if jaw else 1)), W.TEAMS[1])
    for y in eyes:                                               # lit from inside
        a, b = W.tangent_pair(y)
        for i in range(9):
            e = math.tau * i / 9
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + y * R * 0.95 + o * 56, W.unit(y - o * 0.5), np.cross(y, o), (16, 8, 36), W.TEAMS[0])
        w.plate(c + y * R * 0.74, y, a, (22, 22, 22), W.TEAMS[2])
    for i in range(-3, 4):
        d = W.unit(f * 0.93 + r * 0.135 * i)
        w.plate(c + d * R * 1.02 - u * 9, d, u, (20, 10, 42), W.BLUE)
        w.plate(c + W.unit(f * 0.80 + r * 0.13 * i - u * 0.58) * R * 0.93, W.unit(d - u * 0.4), u, (18, 10, 31), W.BLUE)


def web(w, s, spider):
    p, g, u, r = at(s)
    w.part = "web"
    R, m = 128.0, 11
    hue = W.TEAMS[2]
    c = p + u * 30
    spokes = [r * math.cos(math.tau * (i + 0.3) / m) + u * math.sin(math.tau * (i + 0.3) / m) for i in range(m)]
    for i, o in enumerate(spokes):
        for k in range(3):
            w.plate(c + o * (57 + 30 * k), g, o, (4, 4, 27), hue)
        o2 = spokes[(i + 1) % m]
        for k, rr in enumerate((49, 75, 101, 127)):
            a, b = c + o * rr, c + o2 * rr
            mid = (a + b) / 2 * 1.0 - W.unit(o + o2) * rr * 0.06
            w.plate(mid, g, b - a, (4, 4, np.linalg.norm(b - a) * 0.86), W.BLUE if k % 2 else hue)
    if spider:
        w.part = "spider"
        q = c + u * 83 - g * 19
        w.plate(q + u * 23, g, u, (46, 34, 48), W.TEAMS[0])
        w.plate(q - u * 12, g, u, (26, 22, 23), W.TEAMS[1])
        for z in (-1, 1):
            w.plate(q - u * 26 + r * 6 * z - g * 5, u, r, (6, 7, 8), W.TEAMS[2])
            for k in range(4):
                a = 0.95 - 0.62 * k
                v = W.unit(r * z * math.cos(a) + u * math.sin(a))
                k1 = q - u * 8 + v * 36 - g * 17
                w.plate(q - u * 8 + v * 27 - g * 9, np.cross(v, g), W.unit(v * 32 - g * 17), (6, 6, 36), W.TEAMS[0])
                x = W.unit(v + (r * z * 0.1 - u * 0.75 if k > 1 else u * 0.4))
                w.plate(k1 + x * 31 + v * 8 + g * 9, np.cross(x, g), W.unit(x * 30 + g * 13), (5, 5, 50), W.TEAMS[1])


def ghost(w, p, f, u, tall, hue, trim, seed):
    """Most of a bed sheet, coming at you with its arms up."""
    s = np.cross(u, f)
    q = tall / 150.0
    n = 9
    w.part = "ghost"
    rows = ((150, 9, 0.9), (138, 21, 0.45), (117, 28, 0.08), (92, 31, -0.06), (66, 36, -0.14), (40, 42, -0.18), (14, 48, -0.2))
    for j, (z, R, tilt) in enumerate(rows):
        back = -((150 - z) / 150.0) ** 2 * 62
        m = n if j else 4
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = f * math.cos(e) + s * math.sin(e)
            wave = 1 + (0.13 * math.cos(3 * e + seed) if j > 3 else 0)
            drop = 9 * math.sin(4 * e + seed) if j == 6 else 0
            if j == 6 and i % 3 == 2:
                continue
            w.plate(p + (u * (z + drop) + f * back + o * R * wave) * q, W.unit(o + u * tilt), np.cross(u, o), (25 * q, 5 * q, math.tau * R * wave / m * 0.93 * q), hue)
    for z in (-1, 1):
        w.plate(p + (u * 126 + f * 28 + s * 10 * z) * q, f, u, (9 * q, 9 * q, 17 * q), trim)
        v = W.unit(f * 0.75 + s * z * 0.75 + u * 0.38)
        for k in range(2):
            w.plate(p + (u * 100 + s * 30 * z + f * 6) * q + v * (12 + 22 * k) * q, W.unit(u - v * (u @ v)), v, ((17 - 4 * k) * q, 7 * q, 21 * q), hue)
        w.plate(p + (u * 88 + s * 31 * z + f * 8) * q + v * 30 * q, s, u, (17 * q, 3 * q, 22 * q), hue)
    w.plate(p + (u * 106 + f * 30) * q, f, u, (15 * q, 8 * q, 13 * q), trim)


def coffin(w, p, f, u, hue, seed):
    s = np.cross(u, f)
    w.part = "coffin"
    lean = W.unit(u - f * 0.12)
    f = W.unit(f + u * 0.12)
    shape = [(-19, 0), (-33, 88), (-17, 128), (17, 128), (33, 88), (19, 0)]
    P = lambda x, z, y=0.0: p + s * x + lean * z + f * y
    for (x0, z0), (x1, z1) in zip(shape, shape[1:] + shape[:1]):
        a, b = P(x0, z0), P(x1, z1)
        w.plate((a + b) / 2, np.cross(b - a, f), b - a, (30, 5, np.linalg.norm(b - a) * 0.93), hue)
    for x in (-13, 13):
        w.plate(P(x, 60, -15), f, lean, (24, 4, 112), W.BLUE)
    hinge = P(36, 60, 15)                                        # the lid, on its way
    v = W.unit(s * 0.45 + f * 0.9)
    for k in (0, 1):
        w.plate(hinge + v * (14 + 27 * k), np.cross(v, lean), lean, (25, 5, 116 - 14 * k), hue)
    bones(w, P(-3, 8, 9), f, lean, s, seed)


def bones(w, p, f, u, s, seed):
    w.part = "bones"
    hue, t = W.TEAMS[1], 0.55 + 0.4 * math.sin(seed)
    for z in range(4):
        w.plate(p + u * (52 + 9 * z), f, u, (6, 6, 7), hue)
    for k in range(3):
        for z in (-1, 1):
            w.plate(p + u * (62 + 9 * k) + s * 9 * z + f * 4, W.unit(f + s * z * 0.6), W.unit(s * z - u * 0.25), (4, 4, 13), hue)
    w.plate(p + u * 104, f, u, (19, 18, 17), hue)
    w.plate(p + u * 91 + f * 5, f, s, (6, 11, 12), hue)
    for z in (-1, 1):
        w.plate(p + u * 105 + s * 4.6 * z + f * 10, f, u, (5, 4, 6), W.TEAMS[0])
        w.plate(p + u * 47 + s * 6 * z, f, W.unit(s * z + u * 0.4), (8, 6, 13), hue)
        w.plate(p + u * 32 + s * 8 * z + f * 3, s, u, (6, 6, 23), hue)
        w.plate(p + u * 9 + s * 8 * z + f * (9 if z > 0 else 0), s, u, (5, 5, 21), hue)
        v = W.unit(f * 0.9 + s * z * 0.4 + u * t * z)
        w.plate(p + u * 86 + s * 15 * z + v * 12, np.cross(v, s), v, (5, 5, 24), hue)
        w.plate(p + u * 86 + s * 15 * z + v * 36 + u * 2, np.cross(v, s), W.unit(v + u * 0.3), (4.5, 4.5, 21), hue)
        for x in (-1, 0, 1):
            w.plate(p + u * 90 + s * (15 * z + 4.4 * x) + v * 52, u, W.unit(v + s * 0.2 * x), (3, 3, 10), hue)


def hand(w, d, f, hue, seed):
    """Up out of the ground, for no good reason."""
    s = np.cross(d, f)
    p = d * (G0 - 8)
    w.part = "hand"
    for k in range(3):
        w.plate(p + d * (13 + 25 * k), f, d, (25 - 2 * k, 21 - 2 * k, 23), hue)
    w.plate(p + d * 96, f, d, (45, 18, 40), hue)
    for x in range(-2, 2):
        a = (x + 0.5) * 11.5
        bend = 0.25 + 0.16 * ((x + seed) % 3)
        q = p + d * 117 + s * a
        v = W.unit(d + s * 0.09 * (x + 0.5))
        for k in range(3):
            w.plate(q + v * 11, W.unit(np.cross(v, s)), v, (9.4, 9, 20), hue)
            q = q + v * 21.5
            v = W.unit(v + f * bend)
    v = W.unit(d * 0.7 + s * 0.8)
    for k in range(2):
        w.plate(p + d * 88 + s * 27 + v * (9 + 20 * k), np.cross(v, f), v, (10, 10, 19), hue)
        v = W.unit(v + d * 0.5)


def house(w, d, f, n):
    """Nobody has lived here for years. Somebody has left a light on."""
    s = np.cross(d, f)
    hue, trim = W.TEAMS[2], W.TEAMS[0]
    for k, (x, wide, floors, top) in enumerate(((0, 74, 3, 74), (62, 44, 5, 92), (-58, 40, 2, 60))):
        lean = W.unit(d + s * (0.10 if k == 1 else -0.06) * (1 if n % 2 else -1))
        c = d * (G0 - 8) + s * x + f * (-10 if k else 0)
        X, Y = np.cross(lean, f), W.unit(np.cross(np.cross(lean, f), lean))
        Y = Y if Y @ f > 0 else -Y
        for h in range(floors):
            for i, o in enumerate((X, Y, -X, -Y)):
                t = np.cross(lean, o)
                for z in (-1, 1):
                    lit = i == 1 and z == 1 and ((k == 1 and h == 4) or (k == 0 and h == 1 and n % 2))
                    w.part = "house"
                    w.plate(c + lean * (21 + 41 * h) + o * wide / 2 + t * wide * 0.24 * z, o, lean, (wide * 0.40, 6, 38), trim if lit else W.BLUE if (h + z) % 2 else hue)
        peak = c + lean * (41 * floors)
        m = 4
        for j in range(m):
            f0 = (j + 0.5) / m
            for i, o in enumerate((X, Y, -X, -Y)):
                rr = (wide * 0.62) * (1 - f0) + 1
                w.part = "roof"
                w.plate(peak + lean * (top * f0 + 2) + o * rr, W.unit(o * top + lean * wide * 0.62), np.cross(lean, o), (top / m * 1.12, 5, max(5, 2 * rr * 0.88)), hue)


def grave(w, d, f, n, rng):
    s = np.cross(d, f)
    u = W.unit(d + s * rng.uniform(-0.2, 0.2) + f * rng.uniform(-0.14, 0.14))
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    p = d * (G0 - 9)
    hue = W.TEAMS[n % 3]
    w.part = "grave"
    if n % 3 == 0:
        w.plate(p + u * 32, f, u, (10, 8, 58), hue)
        w.plate(p + u * 44, f, s, (10, 9, 36), hue)
    else:
        w.plate(p + u * 21, f, u, (32, 8, 40), W.BLUE if n % 2 else hue)
        w.plate(p + u * 45, f, s, (8, 8, 23), W.BLUE if n % 2 else hue)
        w.plate(p + u * 27 + f * 5, f, s, (5, 4, 19), W.TEAMS[(n + 1) % 3])


def bats(w):
    rng = np.random.default_rng(SEED + 3)
    w.part = "bat"
    for k in range(46):
        p, g, u, r = at((0.10 + 0.19 * (k // 12) * 1.27 + 0.004 * (k % 12)) % 1.0)
        c = p + u * rng.uniform(95, 210) + r * rng.uniform(-90, 90)
        f = W.unit(g + r * rng.uniform(-0.5, 0.5) + u * rng.uniform(-0.2, 0.4))
        s = W.unit(np.cross(f, u))
        n = np.cross(s, f)
        hue = W.TEAMS[k // 12 % 3]
        w.plate(c, n, f, (7, 7, 15), hue)
        a = rng.uniform(-0.3, 0.7)
        for z in (-1, 1):
            v = s * z * math.cos(a) + n * math.sin(a)
            w.plate(c + v * 13, np.cross(f, v), v, (15, 3, 17), hue)
            x = s * z * math.cos(a - 0.7) + n * math.sin(a - 0.7)
            w.plate(c + v * 22 + x * 9 - f * 3, np.cross(f, x), x, (11, 3, 17), hue)


def ground(w, clear):
    A = H[:, 1]
    rough = land.noise(SEED, 2.4)
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            k = float(np.asarray(rough(d)).ravel()[0])
            path = abs(k) < 0.13
            w.part = "path" if path else "earth"
            w.plate(d * (G0 - (17 if path else 21)), d, np.cross(A, o), (29, 9 if path else 6, math.tau * r / n * 0.95), W.TEAMS[1] if path else W.BLUE)
            if not path and np.max(UNIT @ d) < math.cos(0.13) and np.max(clear @ d) < math.cos(0.10) and (i + 5 * j) % 4 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    rng = np.random.default_rng(SEED)
    rails(w)
    cars(w)
    skull(w)
    for k, s in enumerate((0.075, 0.125, 0.86, 0.915)):
        web(w, s, k % 2 == 0)
    put = []
    far = lambda d, a: not put or np.max(np.array(put) @ d) < math.cos(a)
    for d in W.fibonacci(260) @ H.T:                             # houses first, where there is room
        x = float(np.max(UNIT @ d))
        if math.cos(0.42) < x < math.cos(0.27) and far(d, 0.75) and len(put) < 7:
            f = UNIT[int(np.argmax(UNIT @ d))]
            house(w, d, W.unit(f - d * (f @ d)), len(put))
            put.append(d)
    homes = len(put)
    for k in range(22):                                          # then everything that jumps out
        s = (0.155 + 0.031 * k + 0.004 * math.sin(5 * k)) % 1.0
        p, g, u, r = at(s)
        z = 1 if k % 2 else -1
        d = W.unit(p + r * z * (92 if k % 3 == 0 else 80))
        if any(d @ q > math.cos(0.21) for q in put[:homes]) or not far(d, 0.13) or np.max(np.delete(UNIT, [(int(s * N) + j) % N for j in range(-24, 25)], 0) @ d) > math.cos(0.13):
            continue
        f = W.unit(-r * z - g * 0.45)
        f = W.unit(f - d * (f @ d))
        high = np.linalg.norm(p) - G0
        if k % 3 == 0:
            ghost(w, d * (G0 + max(4, high - 66)), f, d, 158, W.TEAMS[0], W.TEAMS[1], k)
        elif k % 3 == 1:
            coffin(w, d * (G0 - 6), f, d, W.TEAMS[(k // 3) % 2 * 2], k)
        else:
            hand(w, d, f, W.TEAMS[(k // 3) % 2], k)
        put.append(d)
    for k in range(9):                                           # and some that are only passing
        s = (0.02 + k / 9 + 0.05) % 1.0
        p, g, u, r = at(s)
        z = 1 if k % 2 else -1
        ghost(w, p + u * 135 + r * 125 * z, W.unit(-r * z + g * 0.8), W.unit(u + r * z * 0.25), 128, W.TEAMS[0], W.TEAMS[2], k + 40)
    n = 0
    for d in W.fibonacci(420) @ H.T:
        if np.max(UNIT @ d) < math.cos(0.12) and far(d, 0.15):
            f = UNIT[int(np.argmax(UNIT @ d))]
            grave(w, d, W.unit(f - d * (f @ d)), n, rng)
            n += 1
    bats(w)
    ground(w, np.array(put))
    land.first(w, "skull", "rider", "car", "bones", "spider", "ghost", "hand", "coffin", "rail", "web", "roof", "house", "grave", "bat", "sleeper", "trestle", "path", "earth")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def ride(s, h, side, ahead, th=40, fov=86):
    p, g, u, r = at(s)
    q, _, v, _ = at((s + ahead) % 1.0)
    return look(p + u * h + r * side, q + v * th, fov, u)


SHOTS = {
    "whole": look(W.unit(at(0.93)[0] + at(0.93)[3] * 330) * 1080, at(0.0)[0] * 0.42, 84),
    "skull": ride(0.955, 120, 95, 0.045, 60, 78),
    "web": ride(0.035, 60, -30, 0.045, 50),
    "ghosts": ride(0.225, 60, 0, 0.05),
    "coffins": ride(0.36, 70, 0, 0.05),
    "over": ride(0.60, 260, 120, 0.08, 0, 88),
}
PARTS = {"nucleus": "Haunted", "membrane": "Thelastcleanone", "cytoplasm": ("Vespers", "streams"), "sky": "Allfrill"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 6), ("Firefly", "Time", 7), ("Beetle", "Mass", 5), ("Hare", "Space", 3))]
HIVES = []
