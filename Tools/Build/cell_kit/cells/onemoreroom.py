"""A shell that a single cell built while it drifted in the open sea. It began as one round room, and every time it outgrew
the last it blew another beside it, bigger, and moved in. Thirteen rooms wind round the core, each with a door into
the next, all of them pierced with pores and bristling with long spines. Out of the last door runs the sticky net it
fishes with.
"""
import math

import numpy as np

import room
import world as W

KEY = "onemoreroom"
SEED = 451
NAME = "One More Room"
DESCRIPTION = "A drifter smaller than a grain of sand built this, one round room at a time, each bigger than the last. Go in by the great arch where its net pours out, and fly down through all thirteen rooms to the one it was born in."
ORIGIN = {
    "maker": "a living drifter of one cell, which blows a new room when it outgrows the old one and never leaves the others",
    "today": "the world lays the rooms, the spines and the net",
    "needs": "a creature that builds its own house: it eats until it is too big, then lays one more room and moves the door",
}
YOUNG, MIDDLE, GROWN = W.TEAMS
AXIS = W.unit([0.30, 0.90, 0.31])
_X, _Y = W.tangent_pair(AXIS)
COUNT, FIRST, GROWTH = 13, 62.0, 1.147
R = FIRST * GROWTH ** np.arange(COUNT)
D = 432 + R                                                     # every room rests on the core


def on(lat, lon, r):
    return (AXIS * math.sin(lat) + (_X * math.cos(lon) + _Y * math.sin(lon)) * math.cos(lat)) * r


def wind():
    """The middles of the rooms: a coil that climbs from low on the core to above its waist, each room set into the last."""
    out, lon = [], 0.0
    for i in range(COUNT):
        lat = -1.02 + 1.30 * (i / (COUNT - 1)) ** 0.8
        if i:
            want = 0.86 * (R[i] + R[i - 1])
            while np.linalg.norm(on(lat, lon, D[i]) - out[-1]) < want:
                lon += 0.004
        out.append(on(lat, lon, D[i]))
    return np.array(out)


C = wind()
TEAM = [YOUNG] * 10 + [MIDDLE] * 2 + [GROWN]
ARCH = W.unit(W.unit(C[-1] - C[-2]) + 0.55 * W.unit(C[-1]) * -1 + 0.5 * AXIS)          # the way the last door faces


def inside(p, i, slack=0.0):
    return np.linalg.norm(p - C[i]) < R[i] + slack


def walls(w):
    for i in range(COUNT):
        ahead = W.unit(C[min(i + 1, COUNT - 1)] - C[max(i - 1, 0)])
        u, v = W.tangent_pair(ahead)
        pane = 13 + 0.105 * R[i]
        rows = max(6, round(math.pi * R[i] / pane))
        for a in range(rows):                                   # courses round the way through, like the staves of a barrel
            th = math.pi * (a + 0.5) / rows
            n = max(4, round(math.tau * R[i] * math.sin(th) / pane))
            for b in range(n):
                f = math.tau * (b + 0.5 * (a % 2)) / n
                o = u * math.cos(f) + v * math.sin(f)
                d = ahead * math.cos(th) + o * math.sin(th)
                p = C[i] + d * R[i]
                if any(inside(p, j, 7) for j in range(COUNT) if j != i):
                    continue                                    # a door where two rooms meet
                if i == COUNT - 1 and d @ ARCH > math.cos(0.62):
                    continue                                    # the arch
                along, across = W.unit(np.cross(d, np.cross(ahead, d))), W.unit(np.cross(ahead, d))
                long, wide = math.pi * R[i] / rows, math.tau * R[i] * math.sin(th) / n
                if (a * 2 + b * 3) % 7 == 0:                    # a pore, with a collar that stands out of the wall
                    w.part = "collar"
                    for q in (-1, 1):
                        for g, h, reach, size in ((along, across, long, wide), (across, along, wide, long)):
                            w.plate(p + g * q * reach * 0.40 + d * (9 + 0.03 * R[i]), g, h, (10 + 0.035 * R[i], 4.5, size * 0.66), W.BLUE)
                    continue
                w.part = "wall"
                w.plate(p, d, along, (wide * 0.92, 7 + 0.022 * R[i], long * 0.92),
                        W.BLUE if (a * 5 + b) % 23 == 0 else TEAM[i])


def lips(w):
    """A thick pale rim round every door, so the way on shows from the room before."""
    w.part = "lip"
    for i in range(COUNT - 1):
        a, b = C[i], C[i + 1]
        gap = np.linalg.norm(b - a)
        t = (gap ** 2 + R[i] ** 2 - R[i + 1] ** 2) / (2 * gap)
        q = math.sqrt(max(1.0, R[i] ** 2 - t ** 2))
        w.ring(a + (b - a) / gap * t, (b - a) / gap, q, 10 + 0.05 * R[i], 8, max(10, round(q / 7)), W.BLUE)
    q = R[-1] * math.sin(0.62)
    at = C[-1] + ARCH * R[-1] * math.cos(0.62)
    w.ring(at, ARCH, q + 4, 40, 15, 30, GROWN)
    w.ring(at + ARCH * 26, ARCH, q + 14, 14, 10, 30, W.BLUE)


def spines(w):
    """Long needles, out along the wall's own way, thickest at the foot; the little green lodgers sit on them in the sun."""
    for i in range(COUNT):
        for k, d in enumerate(W.fibonacci(round(26 + R[i] * 0.16))):
            a = C[i] + d * (R[i] + 9)
            if d @ W.unit(C[i]) < -0.05 or any(inside(a + d * 60, j, 12) for j in range(COUNT) if j != i) or (i == COUNT - 1 and d @ ARCH > 0.70):
                continue
            L = 90 + 1.1 * R[i]
            while L > 40 and np.linalg.norm(a + d * L) > 1165:
                L -= 10
            if L <= 45:
                continue
            w.part = "spine"
            w.rod([a + d * L * t for t in np.linspace(0, 1, 5)], 9 + 0.012 * R[i], 9 + 0.012 * R[i], max(34, L / 5), W.BLUE if k % 5 == 0 else TEAM[i],
                  taper=lambda t: 1.15 - 0.85 * t)
            if k % 4 == 1:
                w.sow(a + d * L * 0.5 + W.tangent_pair(d)[0] * 12, W.tangent_pair(d)[0], (W.LEDGE, W.CLIMB)[k // 4 % 2])


def net(w):
    """The fishing net: threads that pour from the arch and spread over the bare top of the core, knotted to each other."""
    mouth = C[-1] + ARCH * R[-1] * 0.9
    u, v = W.tangent_pair(ARCH)
    rng = np.random.default_rng(SEED)
    lines = []
    for k in range(18):
        f = math.tau * k / 18
        a = mouth + (u * math.cos(f) + v * math.sin(f)) * R[-1] * 0.36
        far = W.unit(AXIS * 0.75 - W.unit(C[-1]) * 0.55 + (u * math.cos(f) + v * math.sin(f)) * 0.95)
        b = far * (560 + 420 * ((k * 7) % 18) / 18)
        m = (a + b) / 2
        m = W.unit(m) * max(np.linalg.norm(m), 700)
        t = np.linspace(0, 1, 26)[:, None]
        p = a * (1 - t) ** 2 + 2 * m * t * (1 - t) + b * t * t
        p += np.sin(t * 9 + k) * 14 * t * W.unit(np.cross(b - a, m))
        lines.append(p)
        w.part = "net"
        w.rod(p, 9, 6, 32, (YOUNG, MIDDLE)[k % 2], taper=lambda t: 1.3 - 0.8 * t, normal=lambda q: q)
        if k % 2 == 0:
            w.sow(p[-1] + W.unit(p[-1]) * 6, W.unit(p[-1]), W.WATER)
    for k in range(18):                                         # rungs between neighbours, and what it has caught
        a, b = lines[k], lines[(k + 1) % 18]
        for s in (9, 14, 19, 23):
            if np.linalg.norm(a[s] - b[s]) < 210 and np.linalg.norm((a[s] + b[s]) / 2) > 440:
                w.part = "net"
                w.rod([a[s], (a[s] + b[s]) / 2 + W.unit(a[s]) * -10, b[s]], 5, 5, 30, W.BLUE)
        if k % 3 == 1:
            c = a[17] + W.unit(a[17]) * 34
            w.part = "catch"
            for n in W.fibonacci(16):
                w.plate(c + n * 21, n, W.tangent_pair(n)[0], (12, 5, 12), GROWN)


def floor(w):
    """The old skin of the core that no room covers: scales, and beds to plant."""
    w.part = "skin"
    for k, d in enumerate(W.fibonacci(620)):
        p = d * 430
        if any(inside(p, j, 34) for j in range(COUNT)):
            continue
        w.plate(p, d, np.cross(d, AXIS), (26, 6, 34), W.BLUE if math.sin(9 * d @ AXIS + 3 * d @ _X) > 0.55 else GROWN)
        if k % 13 == 0:
            w.sow(d * 437, d, W.BED)


def build(w):
    lips(w)
    walls(w)
    spines(w)
    net(w)
    floor(w)
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


SHOTS = {
    "whole": {"azimuth": 60, "elevation": 48, "radius": 1130, "distance": 1.04, "centreOrigin": True, "fov": 74},
    "arch": eye(C[-1] + ARCH * R[-1] * 2.0 + AXIS * 60, C[-1] - ARCH * 80, 86),
    "through": eye(C[-1] + W.unit(C[-1] - C[-2]) * 150, C[-3], 96, W.unit(C[-1])),
    "spines": eye(C[8] + W.unit(C[8]) * (R[8] + 190) + AXIS * -120, C[6], 86),
}
PARTS = {"nucleus": "Bud", "membrane": "Veins", "cytoplasm": ("Ring", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Trumpet", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Salp", "Space"), ("Wisp", "Time"), ("Spore", "Space"), ("Glasscud", "Mass"))]
HIVES = []
