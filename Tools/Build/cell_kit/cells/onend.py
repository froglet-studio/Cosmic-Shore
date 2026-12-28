"""The root of one hair, in its pocket in the skin, on a cold morning.

Nothing about a hair is alive except the bottom of it. An onion of cells sits over a small warm hill of blood, dividing faster than almost anything else in
the body, and what it pushes up is already dying: it hardens, it is roofed with scales, and it leaves by the pocket it was made in. Beside it are a gland to
oil it, a ring of nerves to notice it, and one tiny muscle whose only job is to stand it up, from when there was enough of it to be worth standing.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onend"
SEED = 1039
NAME = "Standing on End"
DESCRIPTION = "The root of one hair, deep in its pocket in the skin. The core is in the bulb it grows from. Fly up the middle of the hair and out where it was cut, then come back down between the hair and its pocket. The band slanting away to the side is a muscle. It has just felt a draught, and it has pulled."
ORIGIN = {
    "maker": "a skin with a cold morning to get through",
    "today": "a plant grows from its tips and stays where it grew",
    "needs": "a plant that grows from its root and pushes everything it has made ahead of it",
}
POCKET, HAIR, WARM = W.TEAMS
UP = np.array([0.0, 0.0, 1.0])
DOOR = -math.pi / 2                                                       # the pocket is cut open on this side
SKIN = 800.0


def mid(z):
    """The line the hair takes: up, and then leaning as the muscle pulls it."""
    t = max(z - 380, 0) / 750
    return np.array([-150 * t ** 1.7, 0.0, z])


def bulb(z):
    """How far out the living onion stands, and the hair above it."""
    if z < 330:
        return 545 * math.sqrt(max(1 - ((z + 20) / 600) ** 2, 0.02))
    s = min((z - 330) / 240, 1)
    s = s * s * (3 - 2 * s)
    return 443 * (1 - s) + 196 * s


def pocket(z):
    s = min(max((z - 250) / 330, 0), 1)
    s = s * s * (3 - 2 * s)
    r = 715 * math.sqrt(max(1 - ((z + 20) / 860) ** 2, 0.05))
    flare = 150 * max((z - 640) / 160, 0) ** 2
    return r * (1 - s) + 352 * s + flare


def ground(d):
    """The height of the skin, a distance out from the hair: a bump."""
    return SKIN + 34 - 225 * (max(d - 500, 0) / 420) ** 1.25


def away(q, more=0.0):
    return abs((q - DOOR + math.pi) % math.tau - math.pi) < 0.92 + more


def ball(w, c, r, dom, size=44, skip=None):
    n = int(4 * math.pi * r * r / size ** 2 * 0.82)
    for i, d in enumerate(W.fibonacci(n)):
        if skip is not None and d @ skip > 0.72:                          # a mouth to go in by
            continue
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (size * 0.88, 11, size * 0.88), W.BLUE if i % 9 == 0 else dom)


def build(w):
    rng = w.rng
    w.part = "matrix"                                                     # the onion, alive: fat round cells at the bottom, longer as they are pushed up
    z, m = -470.0, 0
    while z < 560:
        r = bulb(z)
        c = mid(z)
        long = 46 + 40 * max(z, 0) / 560
        n = max(int(math.tau * r / 58), 8)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            if away(q, -0.42) and -250 < z < 230:                         # one window, to the core
                continue
            o = np.array([math.cos(q), math.sin(q), 0])
            slope = (bulb(z + 4) - bulb(z - 4)) / 8
            nrm = W.unit(o - UP * slope)
            w.plate(c + o * r, nrm, W.unit(UP + o * slope), (50, 26, long * 0.88), W.BLUE if (i * 3 + m * 5) % 13 == 0 else HAIR)
        z += long * (0.55 if abs(z) > 380 and z < 0 else 0.96)
        m += 1
    w.part = "scale"                                                      # and the hair, roofed like a house, every tile open upward
    z, m = 575.0, 0
    while z < 1105:
        c = mid(z)
        ax = W.unit(mid(z + 5) - mid(z - 5))
        x = W.unit(np.array([1.0, 0, 0]) - ax * ax[0])
        y = np.cross(ax, x)
        n = 15
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            o = x * math.cos(q) + y * math.sin(q)
            ragged = 9 * math.sin(5 * q + 2.1 * m)
            w.plate(c + o * 200 + ax * ragged, W.unit(o - ax * 0.30), W.unit(ax + o * 0.30), (74, 13, 62), W.BLUE if m % 4 == 0 else HAIR)
        z += 51
        m += 1
    w.part = "colour"                                                     # what makes it dark, in grains up the inside
    for k in range(5):
        P = np.array([mid(z) + np.array([math.cos(math.tau * k / 5 + z / 260), math.sin(math.tau * k / 5 + z / 260), 0]) * (bulb(z) - 52) for z in np.linspace(500, 1080, 16)])
        w.rod(P, 20, 16, 44, WARM, fill=0.62)
    w.part = "pocket"                                                     # the pocket, cut open
    z, m = -700.0, 0
    while z < SKIN - 20:
        r = pocket(z)
        c = mid(z)
        n = int(math.tau * r / 78)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            if away(q):
                continue
            o = np.array([math.cos(q), math.sin(q), 0])
            slope = (pocket(z + 4) - pocket(z - 4)) / 8
            w.plate(c + o * r, W.unit(o - UP * slope), W.unit(UP + o * slope), (70, 14, 64), W.BLUE if m % 6 == 0 else POCKET)
        z += 68 / math.sqrt(1 + min(abs((pocket(z + 4) - pocket(z - 4)) / 8), 1.2) ** 2)
        m += 1
    for e in (-1, 1):                                                     # its two cut edges
        w.part = "edge"
        q = DOOR + e * 0.95
        P = np.array([mid(z) + np.array([math.cos(q), math.sin(q), 0]) * (pocket(z) + 6) for z in np.linspace(-690, SKIN - 30, 40)])
        w.rod(P, 30, 30, 62, W.BLUE, fill=0.96)
    w.part = "skin"                                                       # the skin outside: small flat islands with furrows between, drawn up in a bump round the hair
    lip = mid(SKIN)
    for a in range(-15, 16):
        for b in range(-15, 16):
            x, y = (a + 0.5 * (b % 2)) * 66, b * 58
            d = math.hypot(x - lip[0], y)
            if d < 512 or math.hypot(x, y) > 985 or y < -330:
                continue
            z = ground(d)
            if x * x + y * y + z * z > 1160 ** 2:
                continue
            furrow = abs(math.sin(x / 105 + y / 190)) < 0.24 or abs(math.sin(y / 120 - x / 210)) < 0.24
            g = np.array([(x - lip[0]) / d, y / d, 0]) * 0.62
            w.plate(np.array([x, y, z - (30 if furrow else 0)]), W.unit(UP + g), np.array([0, 1.0, 0]), (60, 15, 52), W.BLUE if furrow else POCKET)
    w.part = "under"                                                      # its underside, where it is made: a quilt of pegs
    for i, d in enumerate(W.fibonacci(620)):
        x, y = d[0] * 930, d[1] * 930
        e = math.hypot(x - lip[0], y)
        if d[2] < 0 or e < 540 or y < -330 or math.hypot(x, y) > 930:
            continue
        w.plate(np.array([x, y, ground(e) - 78]), np.array([1.0, 0, 0]), UP, (30, 30, 46), W.BLUE if i % 4 == 0 else POCKET)
    w.part = "down"                                                       # and the small hairs nobody sees, all up as well
    for i in range(13):
        q = -0.42 + (math.pi + 0.84) * i / 12
        e = 590 + 130 * ((i * 0.618) % 1)
        foot = lip + np.array([math.cos(q), math.sin(q), 0]) * e
        foot[2] = ground(e)
        if math.hypot(foot[0], foot[1]) > 860:
            continue
        P = np.array([foot + UP * 165 * s + np.array([-50 * s * s, 24 * math.sin(3 * s + i), 0]) for s in np.linspace(0, 1, 9)])
        w.rod(P, 24, 24, 30, HAIR, fill=0.9, taper=lambda s: 1.25 - 0.95 * s)
        w.part = "bump"
        for j in range(8):
            a = math.tau * j / 8
            o = np.array([math.cos(a), math.sin(a), 0])
            w.plate(foot + o * 52 + UP * 24, W.unit(o + UP), np.cross(o, UP), (36, 14, 32), POCKET)
        w.part = "down"
    w.part = "muscle"                                                     # the one that stands it up
    A, B = np.array([640.0, -330.0, -60.0]), np.array([905.0, -270.0, 520.0])
    ax = W.unit(B - A)
    u, v = W.tangent_pair(ax)
    for k in range(19):
        q = 2.39996 * k
        r = 25 * math.sqrt(k)
        o = u * math.cos(q) * r + v * math.sin(q) * r
        P = np.array([A + (B - A) * s + o * (0.72 + 0.75 * math.sin(math.pi * s)) for s in np.linspace(-0.02, 1.0, 14)])
        w.rod(P, 30, 30, 62, lambda i, n, k=k: W.BLUE if i % 4 == 0 else WARM, fill=0.92)
    w.part = "gland"                                                      # and the gland that oils it, a bunch of soft bubbles on a short neck
    for e in (-1, 1):
        root = np.array([-590.0, 330.0, 380.0]) if e > 0 else np.array([-600.0, -230.0, 390.0])
        for d, r in zip(W.fibonacci(8), (118, 96, 104, 88, 110, 92, 100, 86)):
            c = root + np.array([-120.0, 40 * e, -40]) + d * 158
            if np.linalg.norm(c) + r > 1150 or np.hypot(c[0], c[1]) - r < pocket(c[2]) + 4:
                continue
            ball(w, c, r, WARM, 50, W.unit(root - c))
    w.part = "nerve"                                                      # nerves standing in a ring round it, to notice if it is touched
    for i in range(26):
        q = math.tau * i / 26
        if away(q, 0.08):
            continue
        o = np.array([math.cos(q), math.sin(q), 0])
        P = np.array([mid(z) + o * (pocket(z) + 30) for z in np.linspace(470, 660, 6)])
        w.rod(P, 17, 17, 40, W.BLUE if i % 3 == 0 else WARM, fill=0.96, taper=lambda s: 1.3 - 0.7 * s)
    w.part = "blood"                                                      # the blood comes in at the bottom, goes round, and leaves
    for e in (-1, 1):
        P = [np.array([e * 70 + 46 * math.cos(z / 95 + (e > 0) * math.pi), 46 * math.sin(z / 95 + (e > 0) * math.pi), z]) for z in np.linspace(-1140, -640, 20)]
        w.rod(np.array(P), 44, 44, 58, WARM, fill=0.95)
        for k in range(6):
            g = DOOR + 1.0 + (math.tau - 2.0) * (k + 0.5 + 0.2 * e) / 6
            Q = []
            for s in np.linspace(0, 1, 22):
                z = -650 + 900 * s
                q = g + 0.24 * e * math.sin(4.2 * s)
                Q.append(np.array([math.cos(q), math.sin(q), 0]) * (60 + (pocket(z) - 98 - 60) * min(s * 4.5, 1) ** 0.7) + UP * z)
            w.rod(np.array(Q), 24, 24, 56, lambda i, n: W.BLUE if i % 7 == 6 else WARM, fill=0.93)
    w.part = "fat"                                                        # below it all the fat, in globes, keeping the warmth in
    n = 0
    for d in W.fibonacci(74):
        if d[2] > -0.12:
            continue
        r = 96 + 18 * rng.random()
        c = d * (1158 - r)
        if math.hypot(c[0], c[1]) < 300 or math.hypot(c[0], c[1]) - r * 0.85 < pocket(max(c[2], -780)):
            continue
        ball(w, c, r, POCKET, 47, -d)
        n += 1
    k = 0
    for t in range(300):
        q = DOOR + 1.1 + (math.tau - 2.2) * ((t * 0.618) % 1)
        z = (-420, -120, 180, 720)[t % 4]
        o = np.array([math.cos(q), math.sin(q), 0])
        w.sow(mid(z) + o * (pocket(z) - 24), -o, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "edge", "muscle", "nerve", "colour", "blood")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


SHOTS = {
    "whole": eye((250, -1050, 520), (50, 0, 170), 108),
    "scales": eye((-330, -640, 1010), (0, 40, 640), 104),
    "muscle": eye((330, -900, 60), (800, -240, 350), 100),
    "gap": eye((560, -300, -240), (430, 420, 140), 108),
}
PARTS = {"nucleus": "Rootball", "membrane": "Chromosomes", "cytoplasm": ("Ash", "clumps"), "sky": "Wishingwells"}
FLORA = [
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.25},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kitten", "Charge"), ("Wolf", "Mass"), ("Porcupine", "Space"), ("Silverfish", "Time"))]
HIVES = []
