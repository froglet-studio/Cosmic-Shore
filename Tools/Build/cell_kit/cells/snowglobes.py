"""Five snow globes shaken all at once: open glass, a turned base, a small world in each, and the snow still going round.

The glass is only its hoops and ribs, so any side is a way in. Each globe holds one thing big enough to fly round,
and its snow is laid on one swirl that has not settled.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "snowglobes"
SEED = 491
NAME = "Snow Globes"
DESCRIPTION = "Five snow globes have just been shaken. Slip in between the ribs of glass, ride the snow round a whole small world, and leave by any side you like."
ORIGIN = {
    "maker": "a bubble that closed on a piece of somewhere else and kept its weather",
    "today": "a cell has one weather from wall to wall (ECOSYSTEM 41.3.3)",
    "needs": "a membrane inside a membrane, and a current of its own in each",
}
rng0 = np.random.default_rng(SEED)
SPOTS = [W.unit(d + 0.05 * rng0.normal(size=3)) for d in W.fibonacci(5)]
R = 232.0
MID = 838.0


def fr(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return d, a, b


def ring(w, d, a, h, r, m, wide, thick, team, tilt=0.0, skip=None, k=0.94):
    b = np.cross(d, a)
    for i in range(m):
        if skip and skip(i):
            continue
        e = math.tau * (i + 0.5) / m
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * h + o * r, W.unit(o * math.cos(tilt) + d * math.sin(tilt)), np.cross(d, o), (wide, thick, 2 * r * math.tan(math.pi / m) * k), team(i) if callable(team) else team)


def globe(w, k):
    d, a, b = fr(k)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    w.part = "glass"
    for q, l in enumerate((-0.78, -0.10, 0.72)):      # hoops, and eight ribs that meet at the crown
        ring(w, d, a, MID + R * math.sin(l), R * math.cos(l), max(12, round(30 * math.cos(l))), 9, 7, W.BLUE, l)
    for i in range(8):
        e = math.tau * i / 8
        o = a * math.cos(e) + b * math.sin(e)
        top = 1.40 if i % 2 == 0 else 0.72
        n = round((top + 0.86) * R / 42)
        for q in range(n):
            l = -0.86 + (top + 0.86) * (q + 0.5) / n
            v = o * math.cos(l) + d * math.sin(l)
            w.plate(d * MID + v * R, v, d * math.cos(l) - o * math.sin(l), (9, 7, (top + 0.86) * R / n * 0.95), W.BLUE)
    w.part = "base"                                              # a turned base, hollow, with a band of plaques
    for q, (h, r, wide, tilt, tm) in enumerate(((-196, 150, 34, 0.55, A), (-226, 176, 34, 0.0, A), (-262, 184, 36, 0.0, None), (-298, 190, 34, 0.0, A), (-326, 206, 30, 0.45, A))):
        ring(w, d, a, MID + h, r, 18, wide, 9, tm or (lambda i: A if i % 3 else W.BLUE), tilt)              # each globe has a base of one colour
    w.part = "floor"
    for q, r in enumerate((26, 62, 98, 134)):
        ring(w, d, a, MID - 176 + 10 * math.cos(r / 60), r, max(6, round(math.tau * r / 42)), 33, 6, W.BLUE if q % 2 else A, math.pi / 2)
    w.part = "snow"                                              # two arms of snow, still going round
    for s in range(2):
        for i in range(26):
            f = i / 25
            e = math.tau * (s / 2 + 1.25 * f)
            h = -120 + 285 * f
            r = math.sqrt(max(0, (R - 34) ** 2 - h * h)) * (0.94 - 0.12 * math.sin(math.pi * f))
            c = d * (MID + h) + (a * math.cos(e) + b * math.sin(e)) * r
            z = W.unit(np.cross(d, c - d * (c @ d)) + d * 50)
            for j in range(3):                                   # a flake: three bars crossed
                g = math.pi * j / 3 + e
                o = W.unit(c - d * MID)
                x = W.unit(np.cross(o, z))
                w.plate(c - o * 7 * j, o, z * math.cos(g) + x * math.sin(g), (6, 5, 25 - 3 * j), W.BLUE)
    for q in range(3):
        e = math.tau * q / 3 + 0.4
        o = a * math.cos(e) + b * math.sin(e)
        w.sow(d * 460 + o * 250, d, (W.BED, W.WATER, W.BED)[q])
    w.sow(d * (MID - 262) + a * 198, a, W.LEDGE)
    w.sow(d * (MID - 262) - a * 198, -a, W.CLIMB)
    w.sow(d * (MID + R + 12), d, W.BASKET)
    return d, a, b, A, B, C


def cone(w, c, d, a, h, r, tiers, team, m=9):
    """A fir: skirts that flare, each tucked into the one above."""
    b = np.cross(d, a)
    for q in range(tiers):
        f = q / tiers
        r0, r1 = r * (1 - f) * 1.0 + 6, r * (1 - f) * 0.48 + 3
        z0 = h * f
        z1 = z0 + h / tiers * 1.05
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            go = o * (r1 - r0) + d * (z1 - z0)
            w.plate(c + o * (r0 + r1) / 2 + d * (z0 + z1) / 2, np.cross(t, go), go, ((r0 + r1) * math.tan(math.pi / m) * 0.92, 6, np.linalg.norm(go) * 0.95), team)


def house(w, c, d, a, S, team, trim):
    """Four walls with a door and windows, a steep roof, a chimney."""
    b = np.cross(d, a)
    w.part = "house"
    for s in (-1, 1):
        for q in (-1, 1):
            w.plate(c + a * s * 50 * S + b * q * 28 * S + d * 26 * S, a, d, (34 * S, 7, 52 * S), team)
            w.plate(c + b * s * 46 * S + a * q * 32 * S + d * 26 * S, b, d, (30 * S, 7, 52 * S), team)
        w.plate(c + a * s * 50 * S + d * 66 * S, a, d, (56 * S, 7, 24 * S), team)
        w.plate(c + a * s * 50 * S + d * 88 * S, a, d, (26 * S, 7, 18 * S), team)
        for q in (-1, 1):
            n = W.unit(b * s + d * 0.95)
            go = W.unit(np.cross(n, a))
            w.plate(c + b * s * 32 * S + d * 78 * S + a * q * 32 * S, n, go, (62 * S, 8, 84 * S), trim)
    for s in (-1, 1):
        w.plate(c + a * 26 * S + b * 24 * S + d * 116 * S + a * s * 9 * S, a, d, (20 * S, 5, 46 * S), team)
        w.plate(c + a * 26 * S + b * 24 * S + d * 116 * S + b * s * 9 * S, b, d, (20 * S, 5, 46 * S), team)


def shell(w, c, r, d, a, team, rows=6, skip=None):
    b = np.cross(d, a)
    for q in range(rows):
        l = -math.pi / 2 + math.pi * (q + 0.5) / rows
        m = max(5, round(2 * rows * math.cos(l)))
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            o = (a * math.cos(e) + b * math.sin(e)) * math.cos(l) + d * math.sin(l)
            if skip and skip(o):
                continue
            w.plate(c + o * r, o, d - o * (d @ o) + 1e-6, (math.tau * r * math.cos(l) / m * 0.90, 7, math.pi * r / rows * 0.90), team)


def scenes(w, k, d, a, b, A, B, C):
    g = d * (MID - 168)
    if k == 0:                                                   # a village green
        for i, (u, v, S) in enumerate(((-62, -30, 1.0), (56, -56, 0.82), (22, 66, 0.9))):
            e = 0.9 * i
            house(w, g + a * u + b * v, d, a * math.cos(e) + b * math.sin(e), S, C, W.BLUE)          # lit walls, snow on the roofs
        w.part = "fir"
        cone(w, g - a * 40 + b * 96, d, a, 190, 40, 5, B)
    elif k == 1:                                                 # a snowman as tall as a tower
        w.part = "snowman"
        shell(w, g + d * 66, 78, d, a, A, 7)
        shell(w, g + d * 170, 56, d, a, A, 6)
        shell(w, g + d * 250, 40, d, a, A, 5)
        w.part = "hat"
        ring(w, d, a, MID - 168 + 282, 46, 12, 34, 7, B, math.pi / 2)
        for q in range(2):
            ring(w, d, a, MID - 168 + 300 + 30 * q, 31, 9, 28, 7, C if q == 0 else B)
        w.part = "scarf"
        ring(w, d, a, MID - 168 + 214, 50, 13, 22, 12, B, 0.2)
        for q in range(4):
            w.plate(g + d * (196 - 25 * q) + a * (52 + 6 * q) + b * 24, a, d, (22, 7, 24), B if q % 2 else C)
        for q in range(4):
            w.plate(g + d * 252 + a * (44 + 17 * q), b, a, (15 - 3 * q, 13 - 3 * q, 17), C)
        for s in (-1, 1):
            w.plate(g + d * 264 + a * 38 + b * s * 15, a, d, (10, 7, 11), B)
            w.rod([g + d * 178 + b * s * 52, g + d * 214 + b * s * 104, g + d * 258 + b * s * 122], 9, 8, 34, C)
            w.rod([g + d * 214 + b * s * 104, g + d * 212 + b * s * 138], 7, 6, 30, C)
        for q in range(3):
            w.plate(g + d * (192 - 30 * q) + a * (53 + 5 * q), a, d, (12, 8, 12), B)
    elif k == 2:                                                 # one great fir with a star
        w.part = "fir"
        cone(w, g + d * 26, d, a, 250, 118, 7, A, 13)
        ring(w, d, a, MID - 168 + 12, 20, 6, 30, 8, C)
        w.part = "star"
        c = g + d * 304
        for q in range(5):
            e = math.tau * q / 5
            o = d * math.cos(e) + a * math.sin(e)
            w.plate(c + o * 18, b, o, (15, 8, 30), B)
        w.part = "garland"
        n = 74
        for i in range(n):
            f = i / n
            e = math.tau * 4 * f
            r = 118 * (1 - f) + 14
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(g + d * (40 + 236 * f) + o * r, o, W.unit(np.cross(d, o) + d * 0.1), (12, 9, 24), B if i % 3 else C)
    elif k == 3:                                                 # a lighthouse on a rock
        w.part = "light"
        for q in range(7):
            r = 56 - 4.2 * q
            ring(w, d, a, MID - 142 + 32 * q, r, 11, 30, 8, B if q % 2 else W.BLUE, 0.13, (lambda i, q=q: q in (0, 3, 5) and i == q))
        ring(w, d, a, MID - 142 + 218, 48, 11, 22, 7, C, math.pi / 2)
        for q in range(8):
            e = math.tau * q / 8
            w.plate(g + d * 268 + (a * math.cos(e) + b * math.sin(e)) * 27, a * math.cos(e) + b * math.sin(e), d, (7, 6, 40), A)
        cone(w, g + d * 288, d, a, 44, 38, 2, C, 8)
        w.part = "beam"
        for s in (-1, 1):
            for q in range(4):
                for t in (-1, 1):
                    w.plate(g + d * 266 + a * s * (56 + 32 * q) + b * t * (8 + 6 * q), b, W.unit(a * s + b * t * 0.18), (18 + 6 * q, 5, 30), A)
        w.part = "rock"
        for q in range(15):
            e = math.tau * q / 15
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(g + o * (92 + 14 * math.sin(3 * q)) + d * 12, W.unit(o + d * 0.7), np.cross(d, o), (44, 9, 34), C)
    else:                                                        # mountains, with a moon over them
        w.part = "peak"
        for i, (u, v, h, r) in enumerate(((0, 10, 232, 92), (-88, -42, 150, 60), (82, -48, 170, 62), (18, 104, 116, 48))):
            c = g + a * u + b * v
            m = 9
            for q in range(5):
                f0, f1 = q / 5, (q + 1) / 5
                for j in range(m):
                    e = math.tau * (j + 0.5) / m + i
                    o = a * math.cos(e) + b * math.sin(e)
                    t = b * math.cos(e) - a * math.sin(e)
                    k0 = 1 + 0.18 * math.sin(3 * e + i)
                    go = -o * r * k0 * (f1 - f0) + d * h * (f1 - f0)
                    rr = r * k0 * (1 - (f0 + f1) / 2)
                    w.plate(c + o * rr + d * h * (f0 + f1) / 2, np.cross(t, go), go, (2 * rr * math.tan(math.pi / m) * 0.90, 7, np.linalg.norm(go) * 0.93), W.BLUE if q > 2 else (A, B, C, A)[i])
        w.part = "moon"
        shell(w, d * (MID + 128) - a * 84 + b * 40, 32, d, a, B, 5)


def ground(w):
    """The shelf they stand on: drifts of packed snow in long low lines, and flakes that got out."""
    room = detail.Room(w)
    S = np.array(SPOTS)
    w.part = "drift"
    for p in W.fibonacci(620):
        k = int(np.argmax(S @ p))
        g = math.acos(np.clip(S[k] @ p, -1, 1))
        if g < 0.40:
            continue
        t = W.unit(np.cross(p, S[k]))
        w.plate(p * (451 + 4 * math.sin(16 * g)), W.unit(p + W.unit(S[k] - p * (S[k] @ p)) * 0.18 * math.cos(16 * g)), t, (26, 6, 46), W.GOLD if int(g * 26) % 3 == 0 else W.BLUE)          # lamplight on the snow
    w.part = "flake"
    n = 0
    for i, p in enumerate(W.fibonacci(60)):
        c = p * (600 + 460 * ((i * 0.618) % 1))
        if n >= 14 or not room.free(c, 62, 6):
            continue
        n += 1
        x, y = W.tangent_pair(W.unit(p + 0.5 * np.array([math.sin(i), math.cos(2 * i), math.sin(3 * i)])))
        z = np.cross(x, y)
        team = W.TEAMS[i % 3]
        for q in range(6):                                       # a great flake: six arms, each with two pairs of barbs
            e = math.pi * q / 3
            v = x * math.cos(e) + y * math.sin(e)
            w.plate(c + v * 32, z, v, (9, 6, 48), team)
            for h in (26, 44):
                for s in (-1, 1):
                    u = x * math.cos(e + s * math.pi / 3) + y * math.sin(e + s * math.pi / 3)
                    w.plate(c + v * h + u * 11, z, u, (6, 5, 17), team)


def weather(w):
    """It has got out. Flakes as big as doors, no two alike, coming down between the globes."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 330)
    w.part = "great flake"
    for k, p in enumerate(e.places(74, 78, 200)):
        q = W.unit(p)
        n = W.unit(q * math.cos(1.9 * k) + W.tangent_pair(q)[k % 2] * math.sin(1.9 * k))
        size = min(118, 0.86 * float(e.clear(p)[0])) * (0.62 + 0.38 * ((k * 0.618) % 1))
        setting.flake(w, p, n, size, W.TEAMS[2] if k % 4 == 0 else W.BLUE, W.TEAMS[k % 2], k, (0.38 + 0.2 * ((k * 0.38) % 1), 0.74))


def build(w):
    for k in range(5):
        scenes(w, k, *globe(w, k))
    weather(w)
    ground(w)


def shot(k, out, h, th, e=0.3, fov=86):
    d, a, b = fr(k)
    o = a * math.cos(e) + b * math.sin(e)
    return {"pos": (d * (MID + h) + o * out).tolist(), "target": (d * (MID + th)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "snowman": shot(1, 420, 30, 10, 0.4, 72),
    "village": shot(0, 330, 90, -70, 0.7, 78),
    "fir": shot(2, 430, 20, 0, 1.4, 72),
    "light": shot(3, 200, 40, 20, 0.9, 100),
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Constellation", "cytoplasm": ("Pinewood", "globes"), "sky": "Attic"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 5), ("Silkmoth", "Space", 4), ("Swallow", "Time", 4), ("Beetle", "Mass", 4))]
HIVES = []
