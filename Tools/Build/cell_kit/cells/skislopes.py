"""Lunch is at the top. The car is at the bottom.
"""
import math

import numpy as np

import land
import world as W

KEY = "skislopes"
SEED = 1823
NAME = "Pizza, Not Chips"
DESCRIPTION = "Six white mountains stand round this world, and every one of them has a run winding down it from the summit with poles to go between. Chairs go up on a rope from each mountain to the next, fir trees crowd the bottoms of the slopes, and on two great ramps somebody has just let go and is leaning out over their skis. Take the chair up, pick a run, and keep your knees bent."
ORIGIN = {
    "maker": "a winter with nothing else to do and a great many mountains",
    "today": "snow here falls or lies about (Snowfall, Hoarfrost, Nobody Remembers Why)",
    "needs": "a steep place and a rope to the top of it",
}
H = W.frame([0.38, 0.80, 0.46], [0.90, -0.42, -0.01])
A = H[:, 1]
G0 = 456.0
WIDE = 0.60                                                      # how far round the world the foot of a mountain is from its top


def _peaks():
    out = []
    for k, d in enumerate(([1, 0, 0], [0, 1, 0.12], [0, 0, 1], [-1, 0.05, 0], [0, -1, 0.1], [0, 0.1, -1])):
        d = H @ W.unit(np.array(d, float))
        a, b = W.tangent_pair(d)
        t = 1.1 * k
        out.append((d, a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t), 300 + 38 * (k % 3)))
    return out


PEAKS = _peaks()


def on(k, x, e, h=0.0):
    """On mountain k, at a fraction x of the way from the top to the foot, at bearing e. A few spurs run down it."""
    d, a, b, tall = PEAKS[k]
    o = a * math.cos(e) + b * math.sin(e)
    q = WIDE * x
    spur = 1 + 0.12 * x * math.cos(5 * e + k)
    y = tall * (1 - x) ** 1.25 * spur
    v = d * math.cos(q) + o * math.sin(q)
    return v * (G0 + y + h)


def tilt(k, x, e):
    """(point, normal, down the slope, across the slope)"""
    p = on(k, x, e)
    dn = W.unit(on(k, x + 0.01, e) - p)
    ac = W.unit(on(k, x, e + 0.02 / max(x, 0.05)) - p)
    n = W.unit(np.cross(dn, ac))
    if n @ p < 0:
        n = -n
    return p, n, dn, W.unit(np.cross(n, dn))


def run_line(k, f):
    """The run down mountain k: (x, bearing) at a fraction f of the way."""
    x = 0.17 + 0.74 * f
    return x, 0.9 * k + 4.3 * f ** 0.85 + 0.05 * math.sin(f * 17) / x


def mountains(w):
    for k in range(6):
        hue = W.TEAMS[1]
        rows = 13
        line = [run_line(k, f) for f in np.linspace(0, 1, 160)]
        L = np.array([on(k, x, e) for x, e in line])
        for j in range(rows):
            x = (j + 0.6) / rows * 0.98
            r = math.sin(WIDE * x) * np.linalg.norm(on(k, x, 0))
            n = max(5, round(math.tau * r / 36))
            deep = np.linalg.norm(on(k, x + 0.5 / rows, 0) - on(k, x - 0.5 / rows, 0))
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                p, nn, dn, ac = tilt(k, x, e)
                if np.min(np.linalg.norm(L - p, axis=1)) < 40:
                    continue
                rock = math.cos(5 * e + k) < -0.55 and x < 0.45
                w.part = "rock" if rock else "snow"
                w.plate(p - nn * (5 if rock else 11), nn, ac, (deep * 0.93, 12 if rock else 7, math.tau * r / n * 0.93), hue if rock else W.BLUE)
        w.part = "piste"
        m = 30
        pts = [on(k, *run_line(k, i / m)) for i in range(m + 1)]
        for i in range(m):
            x, e = run_line(k, (i + 0.5) / m)
            p, nn, dn, ac = tilt(k, x, e)
            v = pts[i + 1] - pts[i]
            s = W.unit(np.cross(nn, v))
            for z in (-1, 1):
                w.plate(p - nn * 8 + s * 15 * z, nn, v, (28, 6, np.linalg.norm(v) * 0.93), W.TEAMS[2])


def gates(w):
    """Between the poles, please."""
    for k in range(6):
        for g in range(9):
            f = 0.10 + 0.098 * g
            x, e = run_line(k, f)
            p, nn, dn, ac = tilt(k, x, e)
            up = W.unit(p)
            x2, e2 = run_line(k, f + 0.02)
            v = W.unit(on(k, x2, e2) - p)
            s = W.unit(np.cross(up, v))
            hue = W.TEAMS[g % 2]
            w.part = "gate"
            for z in (-1, 1):
                b = p + s * 33 * z - nn * 4
                w.plate(b + up * 25, v, up, (5, 5, 52), hue)
                w.plate(b + up * 41 - s * z * 11, v, s, (18, 3, 17), hue)


def skier(w, p, up, v, tall, hue, trim, lean, tuck=0.5):
    s = np.cross(v, up)
    u = W.unit(up + s * lean)
    s2 = W.unit(np.cross(v, u))
    q = tall / 100.0
    P = lambda x, y, z: p + (s2 * x + v * y + u * z) * q
    w.part = "skier"
    for x in (-1, 1):
        w.plate(P(9 * x, 4, 3), u, v, (8 * q, 4 * q, 104 * q), trim)
        w.plate(P(9 * x, 58, 10), W.unit(u - v * 0.8), W.unit(v + u * 0.8), (8 * q, 4 * q, 19 * q), trim)
        w.plate(P(8 * x, 5, 17), v, W.unit(u + v * 0.35), (10 * q, 11 * q, 24 * q), W.BLUE)
        w.plate(P(8 * x, 0, 37), v, W.unit(u - v * 0.6), (11 * q, 11 * q, 24 * q), W.BLUE)
        w.plate(P(22 * x, 16, 50), u, W.unit(v * 0.8 + s2 * x * 0.5 - u * 0.4), (7 * q, 7 * q, 30 * q), hue)
        w.plate(P(33 * x, -8, 28), s2, W.unit(-v * 0.8 - u * 0.55), (3 * q, 3 * q, 66 * q), trim)
    t = W.unit(u + v * tuck)
    w.plate(P(0, -2, 48) + t * 17 * q, W.unit(np.cross(s2, t)), t, (25 * q, 15 * q, 34 * q), hue)
    w.plate(P(0, 4, 56) + t * 36 * q, v, u, (15 * q, 16 * q, 16 * q), trim)
    return P


def skiers(w):
    for k in range(6):
        for g in range(4):
            f = 0.14 + 0.235 * g
            x, e = run_line(k, f)
            p, nn, dn, ac = tilt(k, x, e)
            x2, e2 = run_line(k, f + 0.015)
            x3, e3 = run_line(k, f + 0.05)
            v = W.unit(on(k, x2, e2) - p)
            v2 = W.unit(on(k, x3, e3) - on(k, x2, e2))
            u = W.unit(nn * 0.6 + W.unit(p) * 0.4)
            v = W.unit(v - u * (v @ u))
            turn = float(np.cross(v, u) @ (v2 - v)) * 1.6
            hue, trim = W.TEAMS[(k + g) % 3], W.TEAMS[(k + g + 1) % 3]
            skier(w, p + nn * 2, u, v, 66, hue, trim, float(np.clip(turn, -0.6, 0.6)))
            w.part = "spray"                                     # what the edges throw up
            s = np.cross(v, u) * (-1 if turn > 0 else 1)
            for i in range(7):
                q = W.unit(s * (0.7 + 0.1 * i) + u * (0.9 - 0.10 * i) - v * 0.5)
                w.plate(p + s * 14 - v * (14 + 9 * i) + q * (16 + 3 * i), W.unit(np.cross(q, v)), q, (9, 3, 24 + 3 * (i % 3)), W.BLUE)


def firs(w):
    """Thick at the bottom, with nobody in them but the hares."""
    rng = np.random.default_rng(SEED)
    n = 0
    for c in W.fibonacci(620):
        d = W.unit(c + rng.normal(size=3) * 0.02)
        near = sorted(range(6), key=lambda k: -(PEAKS[k][0] @ d))[:1][0]
        q = math.acos(np.clip(PEAKS[near][0] @ d, -1, 1)) / WIDE
        if q < 0.84 or n > 118:
            continue
        clear = True
        for k in range(6):
            pt = on(k, *run_line(k, 1.0))
            if np.linalg.norm(pt - d * G0) < 75:
                clear = False
        if not clear:
            continue
        a, b = W.tangent_pair(d)
        big = rng.uniform(0.8, 1.35)
        foot = d * (G0 + (12 if q < 1 else -14))
        n += 1
        hue = W.TEAMS[0]
        w.part = "fir"
        w.plate(foot + d * 9 * big, a, d, (8, 8, 20 * big), W.BLUE)
        for j in range(4):
            r = (25 - 5.6 * j) * big
            m = 5 if j < 2 else 3
            for i in range(m):
                e = math.tau * (i + 0.5 * (j % 2)) / m + n
                o = a * math.cos(e) + b * math.sin(e)
                v = W.unit(o * 0.62 - d * 0.8)
                w.plate(foot + d * (28 + 21 * j) * big + o * r * 0.55, W.unit(o * 0.8 + d * 0.62), v, (max(6.0, math.tau * (r * 0.55 - 4 * big) / m * 0.95), 5, 24 * big), W.BLUE if j == 3 else hue)
        if n % 3 == 0:
            w.sow(d * (G0 - 6) + a * 30, d, (W.BED, W.CLIMB, W.LEDGE)[n // 3 % 3])


def lifts(w):
    """Up from the foot of one mountain to the top of the next."""
    for k in range(6):
        j = (k + 2) % 6 if k % 2 == 0 else (k + 4) % 6
        d0, d1 = PEAKS[k][0], PEAKS[j][0]
        top = on(j, 0.0, 0) + d1 * 26
        way = W.unit(d1 - d0 * (d0 @ d1))
        ang = math.acos(np.clip(d0 @ d1, -1, 1))
        D = lambda f: W.unit(d0 * math.cos(WIDE * 0.93 + (ang - WIDE * 0.93) * f) + way * math.sin(WIDE * 0.93 + (ang - WIDE * 0.93) * f))
        s = np.cross(D(0.5), way)
        s = W.unit(s)
        hue = W.TEAMS[k % 3]
        r0, r1 = G0 + 118, np.linalg.norm(top) + 12
        C = lambda f: D(f) * (r0 + (r1 - r0) * f ** 1.6 - 16 * abs(math.sin(4 * math.pi * f)))
        w.part = "rope"
        pts = W.resample(np.array([C(f) for f in np.linspace(0, 1, 60)]), 40.0)
        for z in (-1, 1):
            for p, q in zip(pts, pts[1:]):
                v = q - p
                w.plate((p + q) / 2 + s * 24 * z, W.unit(p), v, (3.5, 3.5, np.linalg.norm(v) * 0.97), W.BLUE)
        w.part = "pylon"
        for i in range(5):
            f = i / 4
            c = C(f)
            u = W.unit(c)
            near = max(range(6), key=lambda m: PEAKS[m][0] @ u)
            q = math.acos(np.clip(PEAKS[near][0] @ u, -1, 1)) / WIDE
            low = G0 - 10 if q >= 1 else G0 + PEAKS[near][3] * (1 - q) ** 1.25 * 0.9
            high = np.linalg.norm(c) - 5
            n = max(1, round((high - low) / 44))
            for h in range(n):
                w.plate(u * (low + (high - low) * (h + 0.5) / n), s, u, (13, 13, (high - low) / n * 0.95), hue)
            w.plate(u * (high + 11), u, s, (13, 9, 72), hue)
        w.part = "chair"
        for i in range(7):
            f = (i + 0.5) / 7
            for z in (-1, 1):
                c = C(f + 0.03 * z) + s * 24 * z
                u = W.unit(c)
                g = W.unit(C(f + 0.03) - C(f - 0.03)) * z
                g = W.unit(g - u * (g @ u))
                w.plate(c - u * 17, s, u, (4, 4, 30), W.BLUE)
                w.plate(c - u * 47 + g * 4, u, s, (16, 5, 40), hue)
                w.plate(c - u * 35 - g * 6, g, s, (20, 4, 40), hue)
                if z == 1 and i % 2 == 0:                        # somebody going up
                    for y in (-1, 1):
                        t = W.TEAMS[(k + i + (y > 0)) % 3]
                        w.plate(c - u * 32 + s * 10 * y + g * 5, g, u, (13, 9, 21), t)
                        w.plate(c - u * 16 + s * 10 * y + g * 5, g, u, (9, 9, 9), W.BLUE)
                        w.plate(c - u * 58 + s * 10 * y + g * 15, u, g, (5, 3, 52), t)


def jumps(w):
    """Two ramps, and the moment after."""
    for k in range(2):
        d = H @ W.unit(np.array(([1, 1, 1], [-1, -1, 1])[k], float))
        a = W.unit(PEAKS[(1, 4)[k]][0] - d * (PEAKS[(1, 4)[k]][0] @ d))
        f = -a
        s = np.cross(d, f)
        hue, trim = W.TEAMS[k], W.TEAMS[(k + 1) % 3]
        P = lambda x, y, z: d * (G0 - 10 + z) + f * y + s * x
        # in-run: down from the tower and out along the table
        curve = [(-330 + 27 * i, 40 + 330 * (1 - min(1, i / 11.5)) ** 1.9) for i in range(14)]
        w.part = "ramp"
        for (y0, z0), (y1, z1) in zip(curve, curve[1:]):
            v = f * (y1 - y0) + d * (z1 - z0)
            nn = W.unit(np.cross(s, v))
            nn = nn if nn @ d > 0 else -nn
            L = np.linalg.norm(v)
            for x in (-1, 0, 1):
                w.plate(P(19 * x, (y0 + y1) / 2, (z0 + z1) / 2), nn, v, (17, 7, L * 0.95), W.BLUE if x else trim)
            for x in (-1, 1):
                w.plate(P(33 * x, (y0 + y1) / 2, (z0 + z1) / 2 + 7), s, v, (17, 6, L * 0.95), hue)
        for i in (0, 3, 6, 9):
            y, z = curve[i]
            ground = math.sqrt(max(1.0, (G0 - 14) ** 2 - y * y)) - (G0 - 10)
            n = max(1, round((z - 12 - ground) / 48))
            for x in (-1, 1):
                for h in range(n):
                    w.plate(P(25 * x, y, ground + (z - 12 - ground) * (h + 0.5) / n), f, d, (10, 10, (z - 12 - ground) / n * 0.95), hue)
            for h in range(n - 1):
                w.plate(P(0, y, ground + (z - 12 - ground) * (h + 1) / n), f, s, (8, 8, 40), trim)
        w.plate(P(0, -352, 392), d, s, (52, 8, 84), hue)         # the hut at the top
        for x in (-1, 1):
            w.plate(P(36 * x, -352, 422), s, d, (46, 6, 48), hue)
            w.plate(P(22 * x, -352, 462), W.unit(d + s * 0.6 * x), W.unit(s - d * 0.6 * x), (60, 6, 52), trim)
        # and out: eight moments of one jump
        air = [(60 + 74 * i, 66 + 58 * i - 9.6 * i * i) for i in range(8)]
        for i, (y, z) in enumerate(air):
            c = d * (G0 - 10) + f * y + d * z
            r = np.linalg.norm(c)
            low = G0 + 20
            if r < low:
                c = c * low / r
            y2, z2 = y + 10, z + 10 * (58 - 19.2 * i) / 74
            v = W.unit(f * (y2 - y) + d * (z2 - z))
            u = W.unit(d - v * (d @ v))
            if i in (2, 5):
                big = 1.25
                w.part = "jumper"
                for x in (-1, 1):
                    t = W.unit(v + s * 0.32 * x + u * 0.42)
                    w.plate(c + s * 21 * x * big + t * 14 * big, W.unit(np.cross(s, t)), t, (15 * big, 5, 158 * big), trim)
                t = W.unit(v * 0.9 + u * 0.42)
                nn = W.unit(np.cross(s, t))
                for x in (-1, 1):
                    w.plate(c + s * 9 * x + t * 2 + u * 13, nn, t, (13, 13, 56 * big), W.BLUE)
                    w.plate(c + s * 24 * x + t * 48 + u * 13, nn, W.unit(t + s * 0.22 * x), (9, 9, 50), hue)
                w.plate(c + t * 62 + u * 14, nn, t, (32, 18, 48), hue)
                w.plate(c + t * 100 + u * 18, nn, t, (19, 19, 21), trim)
            else:
                w.part = "trace"
                for x in (-1, 1):
                    w.plate(c + s * 14 * x, u, W.unit(v + s * 0.2 * x), (6, 4, 46), hue)


def floor(w):
    """The valleys, under all of it."""
    m = 46
    ends = [on(k, *run_line(k, 1.0)) for k in range(6)]
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 38))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            if max(d @ p[0] for p in PEAKS) > math.cos(WIDE * 0.985):
                continue
            w.part = "valley"
            w.plate(d * (G0 - 18), d, np.cross(A, o), (29, 7, math.tau * r / n * 0.94), W.BLUE)


def build(w):
    gates(w)
    skiers(w)
    jumps(w)
    lifts(w)
    mountains(w)
    firs(w)
    floor(w)
    land.first(w, "skier", "jumper", "gate", "ramp", "chair", "rope", "pylon", "trace", "piste", "rock", "spray", "snow", "fir", "valley")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def slope(k, f, back, high, side=0.0, fov=84, ahead=0.16):
    p = on(k, *run_line(k, f))
    q = on(k, *run_line(k, min(1.0, f + ahead)))
    v = W.unit(q - p)
    u = W.unit(p)
    return look(p - v * back + u * high + np.cross(v, u) * side, q + u * 20, fov, u)


def ramp(k, x, y, z, y2, z2, fov=84):
    d = H @ W.unit(np.array(([1, 1, 1], [-1, -1, 1])[k], float))
    a = W.unit(PEAKS[(1, 4)[k]][0] - d * (PEAKS[(1, 4)[k]][0] @ d))
    f, s = -a, np.cross(d, -a)
    c = d * (G0 - 10)
    return look(c + s * x + f * y + d * z, c + f * y2 + d * z2, fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 30, "radius": 1020, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "slope": slope(0, 0.42, 150, 105, 110),
    "gates": slope(3, 0.42, 160, 120, 130),
    "jump": ramp(0, 330, 190, 190, 170, 110),
    "ramp": ramp(1, -230, 330, 200, -80, 150, 88),
    "chairs": look(PEAKS[2][0] * 830 + PEAKS[2][1] * 330, PEAKS[2][0] * 640 - PEAKS[2][1] * 30, 84),
}
PARTS = {"nucleus": "Druse", "membrane": "Alwaysabigger", "cytoplasm": ("Snowday", "streams"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "Lupin", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 6), ("Ram", "Mass", 5), ("Swallow", "Time", 4), ("Firefly", "Charge", 4))]
HIVES = []
