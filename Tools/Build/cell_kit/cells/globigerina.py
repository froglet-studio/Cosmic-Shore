"""A globigerina at dusk, curled round the core, with its lodgers coming home.

It is one cell in a shell it has built a room at a time, each larger than the last. Out of the shell stand hundreds of spines as thin as breath, and it keeps
algae. Every morning they go out along the spines to sit in the sun, and every evening they are carried in again. When it dies the shell sinks. Half the floor
of the sea is this, and it is what a white cliff is made of, one room at a time.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "globigerina"
SEED = 1117
NAME = "Home by Dark"
DESCRIPTION = "One drifting animal in a shell of round rooms, each larger than the last, curled round the core. Go in at the great mouth and fly down through the doorways until you no longer fit. Outside, a cloud of lodgers rides the spines. They go out to the sun every morning and come home every evening, and the sun is on its way down now."
ORIGIN = {
    "maker": "a drifting animal of one cell that outgrows its house, and adds a room",
    "today": "it is laid whole, at the hour when half its lodgers are indoors",
    "needs": "plants that live on a creature and ride out along its limbs by day",
}
LODGER, SHELL, FLESH = W.TEAMS
AX = W.unit([0.52, -0.38, 0.77])
X, Y = W.tangent_pair(AX)
ROOMS = 10


def plan():
    """[(centre, radius)] from the first room to the last, each leaning on the core and through the wall of the one before."""
    R = [292 / 1.17 ** i for i in range(ROOMS)][::-1]
    out, a = [], 0.0
    for i, r in enumerate(R):
        q = 424 + r + 4
        if i:
            p, s = 424 + R[i - 1] + 4, R[i - 1]
            D = 0.84 * (r + s)
            a += math.acos(max(-1, min(1, (p * p + q * q - D * D) / (2 * p * q))))
        b = -0.30 + 0.34 * i / (ROOMS - 1)                                    # it climbs a little as it curls
        out.append((((X * math.cos(a) + Y * math.sin(a)) * math.cos(b) + AX * math.sin(b)) * q, r))
    return out, a


HOUSE, END = plan()
LAST, BIG = HOUSE[-1]
AHEAD = W.unit(np.cross(AX, LAST))                                            # the way it was growing
MOUTH = W.unit(AHEAD * 0.92 + W.unit(LAST) * 0.28 + AX * 0.30)
LENS = W.unit(AX * 1.05 - AHEAD * 0.42)
SUN = W.unit(W.unit(LAST) * 0.35 + AX * 0.85 - AHEAD * 0.2)


def lace(w, c, R, dom, shut, size=44.0):
    """A ball of pierced shell: a ring of plates round every pore, none where `shut` says the wall is not there."""
    n = max(int(4 * R * R / (size * size) * 0.84), 8)
    gap = math.sqrt(4 * math.pi / n)
    for d in W.fibonacci(n):
        if shut(c + d * R):
            continue
        x, y = W.tangent_pair(d)
        k = 7
        rr = 0.36 * gap
        for j in range(k):
            a = math.tau * j / k
            o = x * math.cos(a) + y * math.sin(a)
            q = W.unit(d + o * math.tan(rr))
            w.plate(c + q * R, W.unit(q + o * 0.34), np.cross(q, o), (0.36 * gap * R, 10, math.tau * rr * R / k * 0.96), dom)


def small(w, c, ax, R):
    """A young one: five rooms and a few spines."""
    x, y = W.tangent_pair(ax)
    a = 0.0
    w.part = "young"
    balls = []
    for i in range(5):
        r = R / 1.3 ** (4 - i)
        a += 1.15
        balls.append((c + (x * math.cos(a) + y * math.sin(a)) * r * 1.02 + ax * 7 * i, r))
    for i, (p, r) in enumerate(balls):
        for d in W.fibonacci(int(8 + r * 0.42)):
            q = p + d * r
            if all(np.linalg.norm(q - b) > s for j, (b, s) in enumerate(balls) if j != i):
                w.plate(q, d, W.tangent_pair(d)[0], (r * 0.56, 9, r * 0.56), SHELL)
    w.part = "quill"
    for i, d in enumerate(W.fibonacci(16)):
        w.rod(np.array([c + d * R * 1.7, c + d * R * 2.4, c + d * R * 3.0]), 6, 6, 32, W.BLUE, taper=lambda t: 1 - 0.5 * t, fill=0.95)


def build(w):
    inside = lambda p, skip: any(j != skip and np.linalg.norm(p - c) < r + 7 for j, (c, r) in enumerate(HOUSE))
    for i, (c, r) in enumerate(HOUSE):
        w.part = "shell"
        last = i == ROOMS - 1
        lace(w, c, r, SHELL, lambda p: inside(p, i) or np.linalg.norm(p) < 432 or (last and (p - c) @ MOUTH > 0.80 * r), size=48 if r > 120 else 34)
    # a lip round each doorway, and a grand one round the mouth
    w.part = "door"
    for (a, r), (b, s) in zip(HOUSE[:-1], HOUSE[1:]):
        D = np.linalg.norm(b - a)
        t = (D * D + r * r - s * s) / (2 * D)
        rim = math.sqrt(max(r * r - t * t, 1))
        u = (b - a) / D
        n = max(int(math.tau * rim / 27), 6)
        w.ring(a + u * t, u, rim + 2, 24, 26, n, FLESH, fill=0.95)
    w.part = "mouth"
    for k, (h, wide) in enumerate(((0.80, 22), (0.88, 17))):
        w.ring(LAST + MOUTH * BIG * h, MOUTH, BIG * math.sqrt(1 - 0.80 ** 2) + 9 + 14 * k, wide, 24, 30, FLESH, fill=0.95)
    # the animal itself: threads that stream through every door and out at the mouth, and fork as they go
    w.part = "flesh"
    line = [c * (1.0 + 0.02 * math.sin(i)) for i, (c, r) in enumerate(HOUSE)] + [LAST + MOUTH * BIG * 0.95]
    line = np.array(line)
    for _ in range(3):                                                       # rounded, so that it does not turn sharply in a room
        q = [line[0]]
        for a, b in zip(line[:-1], line[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        line = np.array(q + [line[-1]])
    line = W.resample(line, 30)
    for g in range(4):
        P = []
        x = AX
        for i, p in enumerate(line):
            u = W.unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)])
            x = W.unit(x - u * (x @ u))
            y = np.cross(u, x)
            t = i / len(line)
            wide = 0.36 * (24 + 230 * t ** 2)
            a = math.tau * g / 4 + 0.10 * i
            P.append(p + (x * math.cos(a) + y * math.sin(a)) * wide)
        w.rod(np.array(P), 27, 23, 32, FLESH, fill=0.94, taper=lambda t: 0.6 + 0.5 * t)
    mouth = LAST + MOUTH * BIG * 0.98
    m1, m2 = W.tangent_pair(MOUTH)
    w.part = "stream"
    base = math.atan2(float(mouth @ Y), float(mouth @ X))
    for g in range(11):
        a = math.tau * g / 11
        o = m1 * math.cos(a) + m2 * math.sin(a)
        start = mouth + o * BIG * 0.42
        lat, high = float(o @ AX), float(o @ W.unit(mouth))                  # it fans out over the open side of the world, and forks
        goal_b, goal_r = 1.15 * lat, 800 + 300 * high
        reach = 1.05 + 0.45 * ((g * 0.618) % 1)

        def at(s, off=0.0):
            t = base + 0.18 + reach * s
            b = goal_b * min(1, 0.35 + s) + off + 0.07 * math.sin(7 * s + g)
            q = ((X * math.cos(t) + Y * math.sin(t)) * math.cos(b) + AX * math.sin(b)) * (goal_r + 40 * math.sin(5 * s + 2 * g))
            f = min(1, s / 0.30)
            f = f * f * (3 - 2 * f)
            p = start * (1 - f) + q * f + MOUTH * 200 * f * (1 - f)
            n = np.linalg.norm(p)
            return p / n * min(max(n, 470), 1135)
        w.rod(np.array([at(s) for s in np.linspace(0, 1, 60)]), 25, 22, 38, FLESH, fill=0.94, taper=lambda t: 1.1 - 0.75 * t)
        for k, h in enumerate((0.38, 0.55, 0.72)):
            z = 1 if (g + k) % 2 else -1
            w.rod(np.array([at(h + 0.03 + 0.30 * e, z * (0.05 + 0.42 * e ** 0.8)) for e in np.linspace(0, 1, 16)]), 15, 13, 33, FLESH, fill=0.94, taper=lambda t: 1 - 0.6 * t)
    # the spines, and the lodgers on them: far out on the side the sun is on, nearly home on the other
    k = 0
    for i, (c, r) in enumerate(HOUSE):
        n = int(12 + 52 * (r / BIG) ** 1.6)
        for j, d in enumerate(W.fibonacci(n)):
            root = c + d * r
            if inside(root, i) or np.linalg.norm(root) < 470 or (i == ROOMS - 1 and d @ MOUTH > 0.62):
                continue
            e = W.unit(d + 0.55 * W.unit(root))
            b = float(root @ e)
            far = -b + math.sqrt(max(b * b - root @ root + 1150 ** 2, 0))
            far = min(far, 640)
            if e @ LENS > 0.50 or far < 90 or min(np.linalg.norm(root + e * far * s) for s in (0.2, 0.5, 1)) < 440:
                continue
            if any(inside(root + e * far * s, i) for s in (0.15, 0.3, 0.5, 0.8)):
                continue
            w.part = "spine"
            w.rod(np.array([root + e * 16, root + e * (far - 4)]), 10, 10, 54, W.BLUE, taper=lambda t: 1 - 0.62 * t, fill=0.96)
            x, y = W.tangent_pair(e)
            day = 0.5 + 0.5 * float(W.unit(root) @ SUN)
            w.part = "lodger"
            for m in range(3):
                s = 34 + (far - 60) * min(1, (0.08 + 0.80 * day) * (0.50 + 0.25 * m)) 
                if m and s - was < 52:
                    s = was + 52
                was = s
                if s > far - 16:
                    break
                big = 12 + 5 * ((k * 0.618) % 1)
                o = x * math.cos(k) + y * math.sin(k)
                q = root + e * s + o * (big + 14)
                for f in (e, o, np.cross(e, o)):
                    for z in (-1, 1):
                        w.plate(q + f * z * big, f, e if f is not e else o, (big * 1.35, 12, big * 1.35), LODGER)
                k += 1
    # others, further off
    n = 0
    for i, d in enumerate(W.fibonacci(40)):
        p = d * (820 + 190 * ((i * 0.618) % 1))
        if min(np.linalg.norm(p - c) - r for c, r in HOUSE) > 330 and (d @ LENS < 0.55) and np.linalg.norm(p - mouth) > 420 and i % 3 != 1:
            small(w, p, W.unit(np.cross(d, X) + 0.6 * d * (1 if i % 2 else -1)), 58 + 34 * ((i * 0.38) % 1))
            n += 1
    # chalk, on its way to the bottom: broken pieces of older shells, lying in arcs round the core
    w.part = "chalk"
    for i, d in enumerate(W.fibonacci(64)):
        c = d * (452 + 24 * ((i * 0.618) % 1))
        if min(np.linalg.norm(c - h) - r for h, r in HOUSE) < 40:
            continue
        x, y = W.tangent_pair(d)
        a0 = 2.4 * i
        for j in range(7):
            a = a0 + 0.46 * j
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(c + o * 46, W.unit(d + o * 0.8), np.cross(d, o), (30, 9, 19), SHELL if i % 3 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(24)):
        w.sow(d * 500, d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "door", "mouth", "flesh", "stream")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(LENS * 1168, LAST * 0.16 - AHEAD * 60, 104, W.unit(LAST)),
    "mouth": eye(W.unit(LAST + MOUTH * 700) * 1130, LAST, 92, AX),
    "inside": eye(LAST + MOUTH * BIG * 0.72, HOUSE[-2][0], 104, AX),
    "lodgers": eye(W.unit(-AHEAD * 0.9 + AX * 0.35 + W.unit(LAST) * 0.9) * 1150, HOUSE[-2][0] * 0.8, 98, W.unit(LAST)),
}
PARTS = {"nucleus": "Mindthestep", "membrane": "Nestingdolls", "cytoplasm": ("Diatom", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Time"), ("Krill", "Charge"), ("Salp", "Mass"), ("Glaucus", "Space"), ("Spore", "Time"))]
HIVES = []
