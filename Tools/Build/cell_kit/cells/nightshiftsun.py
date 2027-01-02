"""The sun arriving for work with a bicycle and a packed lunch, and somebody holding the gate.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nightshiftsun"
SEED = 4860
NAME = "It Is Not Late, It Is Winter"
DESCRIPTION = "It comes in by the side gate with its lunch on the handlebars. It is not late, it is winter. Somebody has got the kettle on. The night is putting its coat on and it has left everything how it found it."
ORIGIN = {
    "maker": "the sun, by the side gate",
    "today": "one bicycle, with a good bell",
    "needs": "somebody to put the kettle on",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    return R + 14


GATE = 0.98


def wheel(w, c, r):
    for q in range(2):
        w.part = "wheel"
        hoop(w, c, S, UP, r - 17 * q, round(math.tau * r / 30), (19, 9)[q], 13, ((A, A, W.BLUE), (W.BLUE,))[q], tilt=0)
    for i in range(14):
        a = math.tau * i / 14
        o = UP * math.cos(a) + F * math.sin(a)
        w.part = "wheel"
        w.plate(c + o * r * 0.46 + S * 5 * (-1) ** i, S, o, (5, 5, r * 0.70), W.BLUE)
    w.plate(c, S, UP, (22, 32, 22), A)


def rod(w, p0, p1, r=17, hue=A):
    n = max(2, round(float(np.linalg.norm(p1 - p0)) / 40))
    for m in range(n):
        w.part = "frame"
        w.plate(p0 + (p1 - p0) * (m + 0.5) / n, W.unit(np.cross(p1 - p0, S)), W.unit(p1 - p0), (r, r, float(np.linalg.norm(p1 - p0)) / n * 0.96), hue if m % 4 else W.BLUE)


def rest(w):
    back, front = P(-196, 0, 92), P(196, 0, 92)                   # it comes in by the side gate
    wheel(w, back, 104)
    wheel(w, front, 104)
    crank, seat, head = P(-30, 0, 88), P(-84, 0, 246), P(150, 0, 262)
    for p0, p1 in ((back, crank), (back, seat), (crank, seat), (crank, head), (seat, head), (front, P(140, 0, 310))):
        rod(w, p0, p1)
    for e in (-1, 1):
        rod(w, P(142, 10 * e, 312), P(132, 92 * e, 330), 14, C)
        for h in range(2):                                        # with its lunch on the handlebars
            w.part = "lunch"
            hoop(w, P(158, 80 * e, 258 - 34 * h), UP, F, 29 - 5 * h, 7, 32, 9, (B, W.BLUE) if h else (B,), tilt=0, off=h)
        w.part = "lunch"
        w.plate(P(150, 80 * e, 296), F, UP, (5, 5, 42), W.BLUE)
    w.part = "frame"
    w.plate(P(-86, 0, 262), UP, F, (52, 15, 78), B)
    c = P(-56, 0, 432)                                            # the sun
    orb(w, c, UP, F, 142, ((C, C, C, W.BLUE), (C, C, C)), "sun", 10, 42)
    for i in range(14):
        a = math.tau * i / 14
        o = UP * math.cos(a) + S * math.sin(a)
        for m in range(3):
            w.part = "ray"
            w.plate(c + o * (174 + 31 * m), F, o, (37 - 11 * m, 12, 29), C if m != 1 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        o = W.unit(F + S * 0.33 * e + UP * 0.18)
        w.plate(c + o * 152, o, UP, (23, 11, 41), B)
        w.plate(c + W.unit(F + S * 0.33 * e + UP * 0.48) * 152, F, W.unit(S * e + UP * 0.3), (11, 11, 44), B)
        for m in range(3):
            w.plate(c + W.unit(F + S * 0.13 * (m + 0.5) * e - UP * (0.34 - 0.035 * m * m)) * 153, F, W.unit(S * e + UP * 0.24 * m), (12, 11, 22), B)
        tube(w, [c + S * 128 * e - UP * 20, P(50, 140 * e, 372), P(128, 88 * e, 338)], 17, (C, C, W.BLUE), "limb", 21)
        foot = P(-30 + 44 * e, 34 * e, 88 + 42 * e)
        rod(w, P(-30, 20 * e, 88), foot - S * 4 * e, 12, B)
        tube(w, [P(-70, 52 * e, 306), P(50 + 14 * e, 48 * e, 236 + 20 * e), foot + UP * 16], 19, (C, C, W.BLUE), "limb", 23)
        w.part = "limb"
        w.plate(foot + UP * 3 + F * 12, UP, F, (31, 17, 58), B)
    for h in range(3):                                            # a flat cap
        w.part = "cap"
        hoop(w, c + UP * (136 + 18 * h), W.unit(UP - F * 0.12), F, (78, 84, 50)[h], (15, 16, 9)[h], (22, 20, 50)[h], 12, (B, B, W.BLUE), tilt=(0, 0.4, 2.2)[h], off=h % 2)
    for m in range(5):
        w.part = "cap"
        w.plate(c + UP * 122 + F * 96 + S * 27 * (m - 2) - F * 5 * (m - 2) ** 2, W.unit(UP + F * 0.3), F, (26, 11, 52), B)
    g, d, f, s = at_(GATE, 0, 0)                                  # somebody is holding the gate
    for e in (-1, 1):
        for h in range(7):
            w.part = "post"
            w.plate(d * (R + 40 + 58 * h) + s * 190 * e, f, d, (70, 70, 56), (B, A)[h % 2] if h % 3 else W.BLUE)
        orb(w, d * (R + 470) + s * 190 * e, d, f, 38, ((C,), (C, W.BLUE)), "post", 5, 24)
        turn = W.unit(f * 0.94 + s * 0.34 * e)                    # open
        for i in range(6):
            p = d * (R + 20) + s * 158 * e + turn * (20 + 31 * i)
            for h in range(4):
                w.part = "gate"
                w.plate(p + d * (32 + 52 * h + 5 * i * (h == 3)), np.cross(turn, d), d, (12, 9, 50), A)
            for h in (0, 1):
                w.plate(p + d * (52 + 140 * h), np.cross(turn, d), turn, (15, 17, 30), W.BLUE)
    n = 13
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        o = s * math.cos(a) + d * math.sin(a)
        w.part = "arch"
        w.plate(d * (R + 430) + o * 190 , o, W.unit(np.cross(f, o)), (62, 23, math.pi * 190 / n * 0.96), B if i % 3 else W.BLUE)
    for i in range(74):                                           # and the fence goes all of the way round
        b = math.tau * i / 74
        v = d * math.cos(b) + s * math.sin(b)
        if math.cos(b) > 0.87 or v @ d < -0.985:
            continue
        for h in range(2):
            w.part = "fence"
            w.plate(v * (R + 46 + 52 * h), f, v, (11, 11, 50), A if i % 2 else W.BLUE)
        w.plate(v * (R + 84), f, np.cross(f, v), (12, 9, (R + 84) * math.tau / 74 * 0.95), A)
    w.part = "keeper"
    p, e1, f1, s1 = at_(GATE - 0.14, 150, 0)
    person(w, e1 * (R + 18), e1, W.unit(-f1), A, B, (0.6, 2.4), 1.35)
    m0, dn, fn, sn = at_(GATE + 0.42, -205, 0)                    # the night, putting its coat on
    g0 = W.unit(-fn * 0.55 + sn * 0.8)
    q0 = np.cross(dn, g0)
    prof = ((118, 0), (110, 46), (100, 92), (90, 138), (80, 184), (74, 230), (72, 276), (58, 322))
    for h, (r, z) in enumerate(prof):
        w.part = "coat"
        k = round(math.tau * r / 36)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k
            o = g0 * math.cos(a) + q0 * math.sin(a)
            if o @ g0 > 0.93 and h < 6:                           # it does up down the front
                continue
            w.plate(dn * (R + 40 + z) + o * r, W.unit(o + dn * 0.2), dn, (math.tau * r / k * 0.96, 14, 45), W.BLUE if (i * 3 + h * 5) % 11 == 0 else B)
            if (i * 5 + h * 3) % 9 == 0:
                w.part = "star"
                w.plate(dn * (R + 40 + z) + o * (r + 12), o, W.unit(dn + q0), (13, 5, 13), C)
                w.part = "coat"
    orb(w, dn * (R + 428), dn, g0, 50, ((A, A, W.BLUE), (A,)), "coat", 6, 26)
    for e in (-1, 1):
        w.part = "star"
        w.plate(dn * (R + 434) + W.unit(g0 + q0 * 0.4 * e) * 56, g0, q0, (7, 9, 21), B)
        sh = dn * (R + 352) + q0 * 66 * e
        tube(w, [sh, sh + q0 * 84 * e + dn * (22 if e > 0 else -84), sh + q0 * (150 if e > 0 else 96) * e + dn * (92 if e > 0 else -160)], 21, (B, B, W.BLUE), "coat", 24)
    for h in range(2):
        w.part = "coat"
        hoop(w, dn * (R + 474 + 34 * h), dn, g0, (64, 34)[h], (13, 8)[h], (14, 40)[h], (13, 11)[h], (B, W.BLUE), tilt=(0.1, 0)[h])
    t, dh, fh, sh = at_(GATE + 0.30, 215, 0)                      # somebody has got the kettle on
    b = dh * (R + 16)
    hs(w, b, dh, W.unit(-sh), B, C, 2, 1.8, A)
    for m in range(4):
        puff(w, b + dh * (236 + 44 * m) + fh * 13 * m, dh, fh, 17 + 7 * m, W.BLUE, "steam", m, 0.85, 9, A)
    for i in range(38):                                           # the road
        t = -1.0 + 3.6 * i / 37
        c0, d0, f0, s0 = at_(t, 0, 0)
        for j in range(-2, 3):
            w.part = "road"
            w.plate(d0 * (rise(d0) + 11) + s0 * 45 * j, d0, f0, (43, 9, 3.6 / 37 * R * 0.97), (W.BLUE if i % 2 else C) if j == 0 else A)
        if i % 4 == 2 and abs(t - GATE) > 0.2:                    # it has left the lamps how it found them
            for e in (-1, 1):
                for h in range(3):
                    w.part = "lantern"
                    w.plate(d0 * (R + 40 + 50 * h) + s0 * 142 * e, f0, d0, (11, 11, 48), W.BLUE)
                orb(w, d0 * (R + 182) + s0 * 142 * e, d0, f0, 25, ((C,), (C, W.BLUE)), "lantern", 4, 20)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        t = t if t > -1.4 else t + math.tau
        return d @ UP > 0.74 or -1.2 < t < 2.75 and abs(y) < 200 or abs(d @ g_()) < 0.13 or 1.0 < t < 1.7 and abs(y) < 370

    def g_():
        return -UP * math.sin(GATE) + F * math.cos(GATE)

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        day = d @ g_() < 0
        if k % 3 != 1:
            hs(w, c + d * 2, d, f, W.BLUE if day else B, C if day else B, 1 + k % 2, 1.0, A if day else C)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 118, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (((C if (h // 2) % 3 else A) if d @ g_() < 0 else B) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if math.cos(q) > 0 else B) if int((lat + 1.6) * 6) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "bicycle", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "face", "star", "keeper", "lunch", "lantern", "frame", "wheel", "limb", "cap", "sun", "ray", "gate", "post", "arch", "steam", "coat", "fence", "road", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(640, 600, 330), P(60, 0, 230), 106, UP),
    "in": look(at_(1.16, 30, 330)[0], P(-20, 0, 380), 108, at_(1.1)[1]),
    "bike": look(P(150, 330, 230), P(-30, 0, 270), 108, UP),
    "night": look(at_(0.72, -40, 300)[0], at_(1.42, -200, 250)[0], 108, at_(1.0)[1]),
    "behind": look(P(-560, 90, 420), P(200, 0, 200), 106, UP),
    "kettle": look(at_(1.70, 40, 210)[0], at_(1.22, 210, 170)[0], 106, at_(1.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Heneedstogo", "cytoplasm": ("Birdsong", "streams"), "sky": "River"}
FLORA = [
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Mass", 4), ("Panda", "Time", 2), ("Micromys", "Space", 4), ("Myrmecobius", "Charge", 4), ("Hylobates", "Space", 4))]
HIVES = []
