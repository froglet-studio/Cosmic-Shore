"""A euglena on its way to the light, with the core for its heart.

It is a plant that swims, or an animal that sits in the sun, and nobody has ever settled which. It has one eye and the eye cannot see: it is only a red
spot that throws a shadow. But the whole creature rolls as it swims, so once every turn, if it is heading the wrong way, the shadow falls on the place that
feels light. A blink means steer. When the blinking stops it is going the right way, and it keeps going until it blinks again.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onceround"
SEED = 1097
NAME = "Once Every Turn"
DESCRIPTION = "A euglena rolling toward the light, with the core for its heart. Its skin is ten long strips wound from end to end, and the ways between them are open. Follow one round from the tail to the mouth, slip inside among the green plates, and come out along the whip that pulls it. It has one eye, which cannot see and is how it steers."
ORIGIN = {
    "maker": "a pond with the sun on it",
    "today": "it is laid whole, caught in the middle of a turn",
    "needs": "a body whose strips slide along each other, so that it can roll, stretch and squeeze through",
}
GREEN, SKIN, SUN = W.TEAMS
AX = W.unit([0.80, -0.28, 0.53])                                          # which way it is swimming
X, Y = W.tangent_pair(AX)
FRONT, TAIL, WIDE = 1010.0, 1125.0, 540.0
STRIPS, TURNS = 10, 0.95


def girth(z):
    """Blunt in front, drawn out to a point behind."""
    if z > 0:
        return WIDE * max(0.0, 1 - (z / (FRONT + 40)) ** 2.3) ** 0.62
    t = -z / TAIL
    return WIDE * (max(0.0, 1 - t ** 1.9) ** 1.12 * 0.97 + 0.03)


def spot(z, a, lift=0.0):
    r = girth(z) + lift
    return AX * z + (X * math.cos(a) + Y * math.sin(a)) * r


def turn(z):
    return math.tau * TURNS * (z + TAIL) / (FRONT + TAIL)


def face(z, a):
    e = 4.0
    p = spot(z, a)
    u = W.unit(spot(z + e, a) - spot(z - e, a))
    v = -X * math.sin(a) + Y * math.cos(a)
    n = np.cross(v, u)
    n = W.unit(n)
    o = X * math.cos(a) + Y * math.sin(a)
    return p, (n if n @ o > 0 else -n)


def small(w, c, ax, long, wide, spin):
    """Another one, further off, going the same way."""
    a, b = W.tangent_pair(ax)
    for g in range(5):
        Q = []
        for t in np.linspace(-0.97, 0.95, 20):
            r = wide * (1 - abs(t) ** 2.2) ** 0.7 if t > 0 else wide * (1 - abs(t) ** 1.6)
            q = math.tau * g / 5 + 2.4 * t + spin
            Q.append(c + ax * long * t + (a * math.cos(q) + b * math.sin(q)) * r)
        w.rod(np.array(Q), 27, 12, 34, SKIN if g % 2 else GREEN, taper=lambda t: 0.35 + 0.65 * math.sin(math.pi * t), fill=0.95)
    S = np.linspace(0, 1, 16)
    w.rod(np.array([c + ax * long * (0.95 + 0.75 * s) + a * 34 * math.sin(5 * s) * s + b * 26 * math.cos(5 * s) * s for s in S]), 10, 10, 26, SUN, fill=0.95)


def build(w):
    # the strips: each a shallow ridge three plates wide, with an open way between it and the next
    for g in range(STRIPS):
        z = -TAIL + 60
        rims = ([], [])
        j = 0
        while z < FRONT - 45:
            r = girth(z)
            mid = turn(z) + math.tau * g / STRIPS
            share = 0.60 if abs(z) < 700 else 0.60 + 0.22 * min((abs(z) - 700) / 250, 1)
            half = math.pi / STRIPS * share
            ahead = W.unit(spot(z + 6, turn(z + 6) + math.tau * g / STRIPS) - spot(z - 6, turn(z - 6) + math.tau * g / STRIPS))
            slant = abs(ahead @ AX)
            across = 2 * half * r * slant
            k = 3 if across > 96 else 2 if across > 54 else 1
            for m in range(k):
                a = mid + half * (2 * (m + 0.5) / k - 1)
                p, n = face(z, a)
                o = np.cross(n, ahead)
                hump = 0.32 * (2 * (m + 0.5) / k - 1)
                nn = W.unit(n + o * hump * (1 if o @ (spot(z, a + 0.05) - p) > 0 else -1))
                w.part = "strip"
                w.plate(p + n * (14 if k == 3 and m == 1 else 0), nn, ahead, (max(across / k * 0.92, 14), 10, 45), SKIN)
            for i, side in enumerate((-1, 1)):
                rims[i].append(spot(z, mid + side * (half + 0.016), -6))
            z += 48 * slant
            j += 1
        w.part = "seam"
        w.rod(np.array(rims[1]), 15, 24, 44, W.BLUE, fill=0.97)
    # inside: green plates against the wall, each with a bright store of food in its middle
    w.part = "green"
    spots = [(z, math.tau * (i + 0.5 * (j % 2)) / n + 0.2 * j) for j, (z, n) in enumerate(((-760, 3), (-600, 5), (-420, 6), (440, 6), (620, 5), (790, 3))) for i in range(n)]
    stores = []
    for z, a in spots:
        r = girth(z) - 78
        c = AX * z + (X * math.cos(a) + Y * math.sin(a)) * r
        if np.linalg.norm(c) < 520:
            c = W.unit(c) * 520
        n = W.unit(c - AX * (c @ AX))
        x, y = W.tangent_pair(n)
        stores.append((c, n))
        for ring, (rr, k) in enumerate(((30, 6), (63, 11), (92, 16))):
            for i in range(k):
                q = math.tau * i / k + 0.3 * ring
                o = x * math.cos(q) + y * math.sin(q)
                reach = rr * (1 + (0.16 * math.sin(5 * q) if ring == 2 else 0))
                w.plate(c + o * reach - n * reach * reach * 0.0022, W.unit(n + o * reach * 0.004), o, (29, 13, math.tau * rr / k * 0.88), GREEN)
    w.part = "store"
    for c, n in stores:
        for s in (-1, 1):
            w.plate(c - n * 24 * s, n, W.tangent_pair(n)[0], (34, 20, 34), SUN)
    # bars of the same stuff, laid up loose for a dark day
    w.part = "bar"
    for i in range(16):
        z = (-1) ** i * (500 + 26 * (i // 2))
        a = 2.4 * i
        r = 0.42 * girth(z)
        c = AX * z + (X * math.cos(a) + Y * math.sin(a)) * r
        d = W.unit(AX + 0.6 * (X * math.sin(a) - Y * math.cos(a)))
        w.rod(np.array([c - d * 60, c, c + d * 60]), 26, 26, 38, SUN, fill=0.93)
    # the mouth, a deep throat of rings, and the eye at the side of it
    w.part = "throat"
    for j in range(6):
        z = FRONT + 12 - 46 * j
        r = 84 + 20 * math.sin(1.0 * j) + (34 if j == 0 else 0)
        k = max(int(math.tau * r / 40), 6)
        for i in range(k):
            a = math.tau * (i + 0.5 * (j % 2)) / k
            o = X * math.cos(a) + Y * math.sin(a)
            w.plate(AX * z + o * r, o, AX, (math.tau * r / k * 0.9, 12, 40), W.BLUE)
    w.part = "eye"
    eyes = AX * 855 + X * 205
    n = W.unit(X + 0.35 * AX)
    for d in W.fibonacci(90):
        if d @ n < -0.15:
            continue
        w.plate(eyes + d * 74, d, W.unit(np.cross(d, (0.2, 0.9, 0.4))), (25, 24, 25), SUN)
    # the whip: out of the throat, over the front, and back in one long wind round the body
    S = np.linspace(0, 1, 260)
    P = [AX * 760, AX * 900, AX * 1040 + X * 8]
    for s in S:
        z = 1075 - 1500 * s ** 1.25
        r = 60 + (max(girth(z), 0) + 190 - 60) * min(1, (s / 0.16)) ** 0.8 if s < 0.16 else girth(z) + 190 + 26 * math.sin(26 * s)
        a = 0.4 - 7.4 * s
        q = AX * z + (X * math.cos(a) + Y * math.sin(a)) * r
        m = np.linalg.norm(q)
        P.append(q * min(1, 1120 / m))
    P = W.resample(np.array(P), 24)
    w.part = "whip"
    w.rod(P, 34, 34, 46, SUN, taper=lambda t: 1 - 0.45 * t, fill=0.95)
    w.part = "hair"
    for i in range(6, len(P) - 3, 2):
        u = W.unit(P[i + 1] - P[i - 1])
        o = W.unit(P[i] - AX * (P[i] @ AX))
        v = np.cross(u, o)
        for s in (-1, 1):
            d = W.unit(v * s + u * -0.5)
            w.rod(np.array([P[i] + d * 24, P[i] + d * 52, P[i] + d * 78 - u * 10]), 7, 7, 26, W.BLUE, fill=0.95)
    # others, all going the same way, each at its own point in the turn
    w.part = "other"
    for i, (a, z, r) in enumerate(((2.0, -560, 890), (2.9, -120, 990), (3.9, -640, 850), (5.2, -80, 1000), (2.3, 380, 940), (4.5, 420, 930))):
        small(w, AX * z + (X * math.cos(a) + Y * math.sin(a)) * r, W.unit(AX + 0.12 * X * math.sin(3 * i)), 118 + 9 * (i % 3), 40 + 4 * (i % 2), 1.1 * i)
    k = 0
    for i in range(300):
        g = i % STRIPS
        z = -720 + 1450 * ((i * 0.618) % 1)
        p, n = face(z, turn(z) + math.tau * g / STRIPS)
        w.sow(p + n * 22, n, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "seam", "eye", "throat", "whip", "other", "store", "bar")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(W.unit(X * 0.75 + Y * 0.55 + AX * 0.10) * 1165, AX * -10, 106, W.unit(0.75 * Y - 0.55 * X)),
    "mouth": eye(W.unit(AX * 1.0 + X * 0.55 + Y * 0.1) * 1165, AX * 520, 100, Y),
    "between": eye(spot(-560, turn(-560) + math.pi / STRIPS, 130), spot(60, turn(60) + math.pi / STRIPS, -40), 100, X * math.cos(turn(-560) + 0.31) + Y * math.sin(turn(-560) + 0.31)),
    "inside": eye(AX * -930 + X * 5, AX * -300 + X * 120, 112, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Drop", "streams"), "sky": "River"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Wisp", "Charge"), ("Glasscud", "Mass"), ("Isopod", "Space"), ("Plume", "Time"))]
HIVES = []
