"""One of the mouths on the underside of a leaf, with the core in the opening. A leaf has a hundred thousand.

Two cells lie side by side, bent like a pair of brackets. When they fill with water they bow apart and the leaf breathes; when they are thirsty they
go slack and it holds its breath. Every scrap of wood there is came in by one of these, out of the air.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "pore"
SEED = 1185
NAME = "Breathing Room"
DESCRIPTION = "The mouth of a leaf, wide open on a good morning. Two cells hold it, bent like a pair of brackets, and they are full of water and very pleased with themselves. Air goes in. A little water goes out, which is the price. Fly in between the two of them, past the core, and there are rooms behind, great loose cells hung with green lamps. This is where trees come from. They come out of the air."
ORIGIN = {
    "maker": "a mouth that opens in the morning and closes when it is thirsty",
    "today": "a plant grows at one rate from the hour it is planted (GROWTH LAW 36)",
    "needs": "a flora with a mouth: open while its cell holds crystals enough, shut and growing no more when it does not",
}
GUARD, SKIN, LAMP = W.TEAMS
N = W.unit([0.34, 0.40, 0.85])                                               # out of the leaf, into the open air
X = W.unit(np.cross([0.1, 1.0, 0.15], N))
Y = np.cross(N, X)
LONG, SHORT = 800.0, 672.0


def ring_at(f):
    return X * math.cos(f) * LONG + Y * math.sin(f) * SHORT


def fat(f):
    return 118 + 100 * abs(math.sin(f)) ** 1.6


def lamp(w, c, n, R):
    """A green body: a lens of plates with the stacks showing through."""
    x, y = W.tangent_pair(n)
    w.part = "lamp"
    for z in (-1, 1):
        for j in range(7):
            f = math.tau * j / 7 + 0.4 * z
            o = x * math.cos(f) + y * math.sin(f)
            w.plate(c + o * R * 0.62 + n * z * R * 0.22, W.unit(n * z + o * 0.45), o, (R * 0.50, 12, R * 0.66), LAMP)
    for q in (-0.5, 0, 0.5):
        w.plate(c + x * q * R, n, x, (R * 0.34, R * 0.24, R * 0.34), W.BLUE)


def brackets(w):
    """The two of them: hoops laid across like the hoops of a barrel, which is why they bend when they swell. Panes left out to see the lamps by."""
    for m in (1, -1):
        F = np.linspace(0.035, math.pi - 0.035, 400) * m
        P = np.array([ring_at(f) for f in F])
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = int(run[-1] / 50)
        for i in range(n):
            f = float(np.interp((i + 0.5) / n * run[-1], run, F))
            c, g = ring_at(f), W.unit(ring_at(f + 0.01) - ring_at(f - 0.01))
            out = W.unit(np.cross(g, N))
            if out @ c < 0:
                out = -out
            end = min(i, n - 1 - i)
            r = fat(f) * min(1, 0.55 + 0.16 * end) + 5 * (i % 2)
            k = int(math.tau * r / 50)
            for j in range(k):
                a = math.tau * (j + 0.5 * (i % 2)) / k
                o = out * math.cos(a) + N * math.sin(a)
                if math.sin(a) > 0.1 and math.sin(0.62 * i + 2.0 * a) > 0.72:
                    continue
                w.part = "guard" if i % 4 else "hoop"
                w.plate(c + o * r, o, np.cross(g, o), (44, 12, math.tau * r / k * 0.89), GUARD if i % 4 else W.BLUE)
            if i % 4 == 2 and r > 150:
                a = 1.3 * i
                lamp(w, c + (out * math.cos(a) + N * math.sin(a)) * r * 0.40, W.unit(out * math.cos(a) + N * math.sin(a)), 52)
        for lift, wide, part in ((0.92, 34, "lip"), (1.28, 26, "lip edge")):  # the lip: a ledge of wax over the inner edge, above and below
            for z in (1, -1):
                L = []
                for f in F[12:-12]:
                    c, g = ring_at(f), W.unit(ring_at(f + 0.01) - ring_at(f - 0.01))
                    out = W.unit(np.cross(g, N))
                    out = out if out @ c > 0 else -out
                    a = math.radians(118)
                    L.append(c + (out * math.cos(a) + N * z * math.sin(a)) * (fat(f) * lift + 22))
                w.part = part
                w.rod(np.array(L), wide, 12, 42, GUARD if lift < 1 else W.BLUE, normal=N, fill=0.93)


def level(r):
    return -0.00055 * max(0.0, r - 820) ** 2


def skin(w):
    """The rest of the skin: cells like the pieces of a jigsaw, so that nothing can pull them apart."""
    cells = 17
    seam = lambda r, k: math.tau * k / cells + 0.085 * math.sin(r / 23 + 2.1 * k)
    for m in range(2):                                                       # the crooked walls between them
        for k in range(cells):
            Q = []
            for r in np.arange(905, 1160, 9):
                f = seam(r, k)
                p = (X * math.cos(f) + Y * math.sin(f)) * r + N * (level(r) + (34 if m else -34))
                e = math.hypot(math.cos(f) * LONG, math.sin(f) * SHORT) + fat(f)
                if r > e + 24 and np.linalg.norm(p) < 1160:
                    Q.append(p)
            if len(Q) > 6:
                w.part = "seam"
                w.rod(np.array(Q), 12, 52, 30, W.BLUE, normal=lambda p: N, fill=0.95)
    for i in range(8):
        r = 800 + 47 * i
        n = int(math.tau * r / 45)
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            e = math.hypot(math.cos(f) * LONG, math.sin(f) * SHORT)
            if r < e + fat(f) * 0.92 + 28 or r > 1140:
                continue
            u = (f / math.tau * cells) % 1
            near = min(abs(f - seam(r, k)) for k in range(cells + 1)) * r
            if near < 30:
                continue
            o = X * math.cos(f) + Y * math.sin(f)
            w.part = "skin"
            for z in (1, -1):
                h = 40 + 26 * math.sin(math.pi * u)
                w.plate(o * r + N * (level(r) + z * h), W.unit(N * z + 0.35 * math.cos(math.pi * u) * -np.cross(N, o)), o, (39, 9, 41), SKIN if z > 0 or (i + j) % 3 else W.BLUE)


def rooms(w):
    """Behind the mouth: loose cells with arms, touching here and there and with air between, each one hung with lamps against its wall."""
    C = []
    for k in range(400):
        h = -330 - 720 * ((k * 0.7548) % 1)
        r = 900 * math.sqrt((k * 0.5698) % 1)
        a = 2.39996 * k
        p = (X * math.cos(a) + Y * math.sin(a)) * r + N * h
        R = 118 + 26 * (k % 3) / 2
        if not 455 + R < np.linalg.norm(p) < 1150 - R or any(np.linalg.norm(p - q) < R + s + 62 for q, s in C):
            continue
        C.append((p, R))
    ways = []
    for i, (p, R) in enumerate(C):
        for j in sorted(range(len(C)), key=lambda j: np.linalg.norm(C[j][0] - p))[1:4]:
            if (j, i) not in ways and np.linalg.norm(C[j][0] - p) < 430:
                ways.append((i, j))
    for i, (p, R) in enumerate(C):
        arms = [W.unit(C[b if a == i else a][0] - p) for a, b in ways if i in (a, b)]
        n = int(4 * math.pi * R * R / 1750)
        for q, d in enumerate(W.fibonacci(n)):
            if any(d @ a > 0.87 for a in arms) or math.sin(4 * d @ X + i) * math.sin(5 * d @ Y + 2 * i) > 0.42:
                continue
            w.part = "room"
            w.plate(p + d * R, d, W.tangent_pair(d)[0], (39, 8, 39), SKIN if q % 5 else W.BLUE)
        for q, d in enumerate(W.fibonacci(6)):
            if not any(d @ a > 0.75 for a in arms):
                lamp(w, p + d * (R - 46), d, 38)
    w.part = "arm"
    for a, b in ways:
        (p, R), (q, S) = C[a], C[b]
        d = W.unit(q - p)
        long = np.linalg.norm(q - p)
        t = R * 0.86
        while t < long - S * 0.86:
            u = (t - R * 0.86) / max(1, long - (R + S) * 0.86)
            w.ring(p + d * (t + 15), d, 40 + 20 * abs(2 * u - 1) ** 2, 27, 10, 8, SKIN, face="out")
            t += 32


def breath(w):
    """What goes in and what goes out. In: two round the one, in a row. Out: one, with two small ones for ears."""
    e = setting.Empty(w, N, 400)
    for k, p in enumerate(e.places(105, 48, 140, low=470, where=lambda p: p @ N > 60)):
        z = W.unit(np.array([math.sin(2.1 * k), math.cos(3.3 * k), math.sin(1.1 * k + 2)]))
        x, y = W.tangent_pair(z)
        if k % 2:
            w.part = "air"
            w.plate(p, y, z, (24, 24, 22), W.BLUE)
            for m in (-1, 1):
                w.plate(p + z * m * 33, y, z, (32, 32, 30), LAMP)
        else:
            w.part = "water"
            w.plate(p, y, z, (35, 35, 35), GUARD)
            for m in (-1, 1):
                d = W.unit(z * 0.61 + x * m * 0.79)
                w.plate(p + d * 36, y, d, (19, 19, 20), W.BLUE)


def build(w):
    brackets(w)
    skin(w)
    rooms(w)
    breath(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lamp", "lip", "guard", "hoop", "skin", "room")
    room.open_starts(w)


def eye(p, q, fov=92, up=Y):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(N * 1120 - Y * 200, N * 0, 108),
    "lips": eye(N * 420 + X * 640 - Y * 120, -X * 200 + Y * 420 + N * 60, 98),
    "rooms": eye(-N * 330 + X * 560 - Y * 60, -N * 720 - X * 300, 100, N),
    "along": eye(X * 1090 + N * 330, X * 200 + N * 40, 96, N),
}
PARTS = {"nucleus": "Chameleon", "membrane": "Riceterraces", "cytoplasm": ("Tenfold", "streams"), "sky": "Leafcarriers"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weevil", "Mass"), ("Hopper", "Space"), ("Cicada", "Time"), ("Mouse", "Charge"))]
HIVES = []
