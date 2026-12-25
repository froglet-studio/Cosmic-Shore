"""The part is the same as the whole, and so is the part of the part.

Take a triangle. Stand a smaller one on the middle of every side, and there are twelve sides, and you know what to do with them. Every time you do it the edge
grows by a third. In the end the edge is longer than anything you can name, and the whole thing would still fit on a plate.
"""
import math

import numpy as np

import land
import world as W

KEY = "fractals"
SEED = 1381
NAME = "And So On"
DESCRIPTION = "Eight huge shapes are each made of small copies of themselves, which are made of smaller copies still. One is a ring packed with rings, with a smaller ring in every gap. One is a single line that visits every room of a cube, and one is a snowflake at five ages that you can fly down the middle of."
ORIGIN = {
    "maker": "a growth that only knows one step, and takes it again wherever it finds itself",
    "today": "one cube, cut the same way three times (Square Halls)",
    "needs": "a doorway, and through it a smaller doorway",
}
H = W.frame([0.61, 0.52, 0.60], [0.7, -0.7, -0.1])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1), (-1, -1, -1), (1, 1, -1), (1, -1, 1), (-1, 1, 1))]


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.4 + 0.8 * k
    x = a * math.cos(t) + b * math.sin(t)
    y = np.cross(d, x)
    return d, x, y


def lean(k, q):
    """The same three axes, tipped over so that a corner or an edge comes first."""
    d, x, y = axes(k)
    up = W.unit(d * math.cos(q) + x * math.sin(q))
    return np.array([W.unit(x - up * (x @ up)), np.cross(up, W.unit(x - up * (x @ up))), up])


def star(w, k, side=351.0):
    """Six cubes set on the six sides of a cube, and then the same again with that for a cube, and again."""
    c, A = SPOTS[k] * 800, lean(k, 0.62)
    arms = np.array([(0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    s = side / 27
    w.part = "star"
    for i, u in enumerate(arms):
        for j, v in enumerate(arms):
            for l, z in enumerate(arms):
                p = c + (u * 9 + v * 3 + z) * s @ A
                w.plate(p, A[2], A[0], (s * 0.93,) * 3, W.BLUE if l == 0 else W.TEAMS[(k + (j + 1) // 2) % 3] if i else W.TEAMS[k % 3])


def circles(w, k, R=196.0):
    """Three hoops that touch, in a hoop. There is always room for one more in the gap, and then there are three more gaps."""
    c, A = SPOTS[k] * 800, lean(k, 1.15)
    q = 1 / (1 + 2 / math.sqrt(3))
    first = [(-1.0, 0j)] + [(1 / q, (1 - q) * complex(math.cos(t), math.sin(t))) for t in (0.3, 0.3 + math.tau / 3, 0.3 + 2 * math.tau / 3)]
    out = [(*v, 0) for v in first]

    def fill(a, b, d, old, deep):                                # the other circle that touches a, b and d
        bend = 2 * (a[0] + b[0] + d[0]) - old[0]
        if bend > R / 15.0 or deep > 6:
            return
        z = (2 * (a[0] * a[1] + b[0] * b[1] + d[0] * d[1]) - old[0] * old[1]) / bend
        new = (bend, z)
        out.append((*new, deep))
        for x, y, o in ((a, b, d), (a, d, b), (b, d, a)):
            fill(x, y, new, o, deep + 1)
    for i in range(4):
        three = [first[j] for j in range(4) if j != i]
        fill(*three, first[i], 1)
    w.part = "hoop"
    for bend, z, deep in out:
        r = R / abs(bend) - 3.5
        h = 0 if bend < 0 else (46 - 9 * deep) * (1 if deep % 2 else -1)
        n = max(5, int(math.tau * r / 25))
        for i in range(n):
            e = math.tau * i / n
            o = A[0] * math.cos(e) + A[1] * math.sin(e)
            w.plate(c + A[0] * z.real * R + A[1] * z.imag * R + A[2] * h + o * r, o, np.cross(A[2], o), (34 if bend < 0 else 24, 5, math.tau * r / n * 0.90), W.BLUE if bend < 0 else W.TEAMS[(k + deep) % 3])


def pyramid(w, k, side=400.0):
    c, A = SPOTS[k] * 800, lean(k, 0.0)
    V = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float) / (2 * math.sqrt(2)) * side
    a = W.unit(V[0])
    B = np.array([W.tangent_pair(a)[0], W.tangent_pair(a)[1], a])
    V = V @ B.T @ A                                              # one point straight up
    n = 3
    todo = [(np.zeros(3), side, 0, 0)]
    while todo:
        o, s, deep, first = todo.pop()
        if deep == n:
            w.part = "edge"
            P = [o + v * s / side for v in V]
            for i in range(4):
                for j in range(i):
                    g = P[j] - P[i]
                    w.plate(c + (P[i] + P[j]) / 2, (P[i] + P[j]) / 2 - o, W.unit(g), (8, 8, s * 0.76), (W.BLUE, *W.TEAMS)[first])
            continue
        for i in range(4):
            todo.append((o + V[i] * s / side / 2, s / 2, deep + 1, i if deep == 0 else first))


def line(n):
    """Hilbert's line, which goes once through every room of a cube: write the number of a step in eights, and undo the turns."""
    out = []
    for h in range(8 ** n):
        X = [0, 0, 0]
        for b in range(3 * n):
            if h >> (3 * n - 1 - b) & 1:
                X[b % 3] |= 1 << (n - 1 - b // 3)
        t = X[2] >> 1
        for i in (2, 1):
            X[i] ^= X[i - 1]
        X[0] ^= t
        q = 2
        while q != 1 << n:
            p = q - 1
            for i in (2, 1, 0):
                if X[i] & q:
                    X[0] ^= p
                else:
                    t = (X[0] ^ X[i]) & p
                    X[0] ^= t
                    X[i] ^= t
            q <<= 1
        out.append(X)
    return np.array(out, float)


def thread(w, k, side=366.0):
    c, A = SPOTS[k] * 800, lean(k, 0.62)
    P = line(3)
    assert np.all(np.abs(np.diff(P, axis=0)).sum(1) == 1)
    s = side / 8
    P = c + (P - 3.5) * s @ A
    w.part = "thread"
    for i in range(len(P) - 1):
        g = P[i + 1] - P[i]
        n = A[2] if abs(W.unit(g) @ A[2]) < 0.5 else A[0]
        w.plate((P[i] + P[i + 1]) / 2, n, W.unit(g), (10, 10, s - 13), W.TEAMS[(k + i // 171) % 3])
    for i, p in enumerate(P):
        w.plate(p, A[2], A[0], (11, 11, 11), W.BLUE)


def koch(n, r=1.0):
    P = [r * np.array([math.cos(t), math.sin(t)]) for t in (math.pi / 2, math.pi / 2 - math.tau / 3, math.pi / 2 - 2 * math.tau / 3)]
    for _ in range(n):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            g = (b - a) / 3
            out = np.array([-g[1], g[0]])
            Q += [a, a + g, a + g * 1.5 + out * math.sqrt(3) / 2, a + 2 * g]
        P = Q
    return np.array(P)


def flake(w, k):
    """The same snowflake at five ages, one behind another, from a triangle to more corners than you can count."""
    c, A = SPOTS[k] * 800, lean(k, 1.25)
    for n in range(5):
        P = koch(min(n, 3), 178 if n < 4 else 205)
        z = (n - 2) * 82
        w.part = "flake"
        for a, b in zip(P, np.roll(P, -1, 0)):
            L = np.linalg.norm(b - a)
            m = max(1, round(L / 34))
            g = W.unit(A[0] * (b - a)[0] + A[1] * (b - a)[1])
            for q in range(m):
                p = a + (b - a) * (q + 0.5) / m
                w.plate(c + A[0] * p[0] + A[1] * p[1] + A[2] * z, np.cross(A[2], g), g, (30, 6 if L > 20 else 4, L / m * (0.93 if m > 1 else 0.80 if L > 20 else 0.60)), (W.BLUE, *W.TEAMS)[(n + 1) % 4 if n != 3 else (k % 3) + 1])


def dragon(w, k, turns=9):
    """Fold a strip of paper in half nine times, always the same way, and open every fold to a right angle."""
    c, A = SPOTS[k] * 800, lean(k, 0.9)
    s = 25.0
    p, d = np.zeros(2), 0
    P = [p]
    for i in range(1, 2 ** turns + 1):
        p = p + (np.array([1, 0]), np.array([0, 1]), np.array([-1, 0]), np.array([0, -1]))[d]
        P.append(p)
        low = i & -i
        d = (d + (1 if (i // low) % 4 == 1 else -1)) % 4
    P = np.array(P, float)
    P -= (P.max(0) + P.min(0)) / 2
    w.part = "dragon"
    for i in range(len(P) - 1):
        a, b = P[i] * s, P[i + 1] * s
        m = (a + b) / 2
        h = 95 * (i / len(P) - 0.5)                              # it climbs a little, so that it never touches itself
        g = W.unit(A[0] * (b - a)[0] + A[1] * (b - a)[1])
        w.plate(c + A[0] * m[0] + A[1] * m[1] + A[2] * h, np.cross(A[2], g), g, (26, 5, s * 0.78), W.TEAMS[(k + i // 128) % 3] if (i // 128) % 4 != 3 else W.BLUE)


def octa(w, k, r=228.0):
    """Six where there was one, three times. The middles that are left out are doors."""
    c, A = SPOTS[k] * 800, lean(k, 0.3)
    dirs = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    seen = set()
    for i, a in enumerate(dirs):
        for j, b in enumerate(dirs):
            o = a * r / 2 + b * r / 4
            if tuple(np.round(o, 3)) in seen:
                continue
            seen.add(tuple(np.round(o, 3)))
            q = r / 4
            w.part = "octa"
            for m in range(6):
                for l in range(m):
                    if abs(dirs[m] @ dirs[l]) > 0.5:
                        continue
                    p, g = o + (dirs[m] + dirs[l]) * q / 2, dirs[m] - dirs[l]
                    key = tuple(np.round(p, 2))
                    if key in seen:
                        continue
                    seen.add(key)
                    w.plate(c + p @ A, (dirs[m] + dirs[l]) @ A, W.unit(g) @ A, (9, 9, q * 1.4142 - 15), W.TEAMS[(k + i // 2) % 3])


def tree(w, k):
    """One stem, two smaller stems on it, and two on each of those. Lungs, rivers and lightning are all done this way."""
    d, x, y = axes(k)

    def grow(p, u, v, L, wide, n):
        if n == 8:
            return
        w.part = "tree"
        m = max(1, round(L / 36))
        for i in range(m):
            w.plate(p + u * L * (i + 0.5) / m, v, u, (wide, wide, L / m * 0.94), W.TEAMS[(k + n) % 3] if n % 2 == 0 else W.BLUE)
        q = p + u * (L + 3)
        s = np.cross(u, v)
        for z in (1, -1):
            g = W.unit(u * math.cos(0.60) + s * z * math.sin(0.60))
            grow(q + g * wide * 0.35, g, W.unit(np.cross(g, W.unit(np.cross(v, g)) * 0.35 + v)), L * 0.76, max(4, wide * 0.74), n + 1)
    grow(d * (G0 - 4), W.unit(d), x, 172, 30, 0)


def ground(w):
    """Twenty triangles, each with its middle taken out, and the middles of what is left."""
    f = (1 + math.sqrt(5)) / 2
    V = np.array([W.unit(np.array(v, float)) for v in [(0, s, t * f) for s in (1, -1) for t in (1, -1)] + [(s, t * f, 0) for s in (1, -1) for t in (1, -1)] + [(t * f, 0, s) for s in (1, -1) for t in (1, -1)]]) @ H.T
    D = V @ V.T
    m = max(D[0][j] for j in range(1, 12))
    F = [(i, j, l) for i in range(12) for j in range(i) for l in range(j) if min(D[i, j], D[j, l], D[i, l]) > m - 1e-6]
    N = 16
    for q, (i, j, l) in enumerate(F):
        for a in range(N):
            for b in range(N - a):
                for flip in (0, 1):
                    if flip and a + b >= N - 1:
                        continue
                    e = 2 / 3 if flip else 1 / 3
                    u, v = (a + e) / N, (b + e) / N
                    d = W.unit(V[i] * u + V[j] * v + V[l] * (1 - u - v))
                    hole = flip or (a & b) != 0
                    if flip and (a + b) % 2:                     # half of the pieces between are enough to stand on
                        continue
                    g = W.unit(V[j] - V[i])
                    g = W.unit(g - d * (g @ d))
                    w.part = "floor" if hole else "triangle"
                    w.plate(d * (G0 - (15 if hole else 9)), d, g, (21, 5 if hole else 9, 25), W.BLUE if hole else W.TEAMS[q % 3])
                    if a % 5 == 2 and b % 5 == 1 and not flip:
                        w.sow(d * (G0 - 3), d, (W.BED, W.CLIMB, W.LEDGE)[(a + b + q) % 3])


def build(w):
    star(w, 0)
    pyramid(w, 1)
    thread(w, 2)
    flake(w, 3)
    dragon(w, 4)
    octa(w, 5)
    tree(w, 6)
    circles(w, 7)
    ground(w)
    land.first(w, "star", "hoop", "edge", "thread", "flake", "dragon", "octa", "tree", "triangle", "floor")


def by(k, u, v, h, look=800, fov=80):
    d, x, y = axes(k)
    return {"pos": (d * h + x * u + y * v).tolist(), "target": (d * look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "star": by(0, -250, 260, 930),
    "circles": by(7, 330, 90, 930),
    "pyramid": by(1, 90, 400, 800),
    "thread": by(2, -300, 240, 860),
    "flake": by(3, -390, 30, 860),
    "dragon": {"pos": (SPOTS[4] * 800 + lean(4, 0.9)[2] * 380 + lean(4, 0.9)[0] * 60).tolist(), "target": (SPOTS[4] * 800).tolist(), "fov": 84, "up": SPOTS[4].tolist()},
    "octa": by(5, 250, 270, 850),
    "tree": by(6, 90, 430, 800, 720, 84),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Veins", "cytoplasm": ("Snowflake", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Space", 5), ("Beetle", "Mass", 5), ("Hummingbird", "Time", 4))]
HIVES = []
