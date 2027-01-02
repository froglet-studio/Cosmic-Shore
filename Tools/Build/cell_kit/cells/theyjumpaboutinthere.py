"""Everybody told her that they stay where they are.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyjumpaboutinthere"
SEED = 3236
NAME = "She Asked the Corn"
DESCRIPTION = "You know that corn that is all different colours, the spotty sort. She wanted to know why it had got spots. Everybody else thought it was all written down in a row, in a plant, like beads on a string, and that the beads stay where they are. And she grew some, and she walked up and down in it every day, and she knew every single one of them. And she looked at the seeds. And there was one that was meant to be purple, and it was not, and then it had got purple freckles. And she worked it out. One of the beads had jumped. It had got out of its place and it had gone and sat down in the middle of a different one, and that turned it off, and when it jumped out again it came back on. And she told everybody, and there was no noise at all, and one of them laughed. So she stopped telling them. She carried on doing it. And it was thirty years, and then they rang up, and it was the prize."
SUBJECT = "Barbara McClintock and the jumping genes, transposons, in maize: a cob of spotted Indian corn seen from the end with kernels of all colours, one kernel jumping from its row, chromosomes and her rows of corn at Cold Spring Harbor"
ORIGIN = {
    "maker": "somebody who asked it every day for thirty years",
    "today": "one of them is out of its place again",
    "needs": "to be listened to",
}
RED, GOLD, LEAF = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    N = 24
    def kd(i, m):                                                            # it had got spots
        k = (i * 7 + m * 11 + (i * m) % 5) % 13
        return RED if k < 5 else GOLD if k < 10 else W.BLUE
    for m in range(17):                                                      # you know that corn that is all different colours
        z = -300 + 74 * m; R = 505 if m < 10 else 505 * math.cos((m - 9) / 9 * math.pi / 2) ** 0.7
        for i in range(N):
            a = math.tau * i / N + 0.03 * math.sin(m); v = P(math.cos(a), math.sin(a), 0); p = v * R + Z * z; t0 = P(-v[1], v[0], 0)
            if not 485 < np.linalg.norm(p) < 1100 or R < 120 or (i in (4, 5) and m == 1): continue
            c = kd(i, m); ww = math.tau * R / N * 0.86; fill(w, p, v, Z, (ww, 58, 66), c, "you know that corn that is all different colours", 446, 1130)
            if c is W.BLUE and m < 12:                                       # freckles
                for s in range(3): fill(w, p + v * 37 + t0 * ww * 0.27 * (s - 1) + Z * 17 * ((s * 2 + i) % 3 - 1), v, Z, (15, 13, 15), RED, "it had got purple freckles", 446, 1130)
    for i in range(N):                                                       # the end of it
        a = math.tau * (i + 0.5) / N; v = P(math.cos(a), math.sin(a), 0); fill(w, v * 440 - Z * 335, v * 0.4 - Z, v, (84, 40, 62), W.BLUE if i % 4 == 0 else GOLD, "like beads on a string", 446, 1130)
    for n in range(9):                                                       # the leaves pulled back
        a = -math.pi / 2 + (n - 4) * 0.60; v = P(math.cos(a), math.sin(a), 0); t0 = P(-v[1], v[0], 0)
        if n == 4: continue
        for m in range(12):
            t = m / 11; r = 560 + 470 * math.sin(t * math.pi / 2); z = 330 - 560 * t + 240 * t * t; p = v * r + Z * z + UP * (-50 * t * t); wd = 190 * math.sin(math.pi * (0.22 + 0.74 * t)) ** 0.8; dd = W.unit(v * (1 - t * 0.8) - Z * (1.2 - t))
            nn = W.unit(np.cross(dd, t0)); nn = nn * (1 if nn[2] < 0 else -1)
            for k in range(-2, 3):
                q = p + t0 * wd * k / 2.3 + nn * 20 * (2 - abs(k)) * -0.8
                if 560 < np.linalg.norm(q) < 1112: fill(w, q, nn + t0 * 0.3 * k, dd, (wd / 2.3 * 0.94, 14, 56), W.BLUE if k == 0 or m == 11 else LEAF, "she grew some", 446, 1130)
    for i in range(26):                                                      # and the silk
        a = math.tau * i / 26 + 0.1; b = 0.5 * math.sin(3 * i)
        for m in range(4): p = P(math.cos(a + 0.1 * m * b) * (560 + 62 * m), math.sin(a + 0.1 * m * b) * (560 + 62 * m), -310 - 40 * m + 26 * math.sin(m + i)); fill(w, p, -Z, W.unit(P(math.cos(a), math.sin(a), -0.6)), (13, 13, 66), GOLD if i % 3 else W.BLUE, "she grew some", 446, 1130) if i % 2 else None
    for m in range(9):                                                       # one of the beads had jumped
        t = m / 8; a = 1.18 + 0.9 * t; r = 560 + 330 * math.sin(math.pi * t) ; p = P(math.cos(a) * r, math.sin(a) * r, -290 - 180 * math.sin(math.pi * t))
        if m == 4: 
            for (s, col) in ((92, RED),): fill(w, p, P(0.3, 0.8, -0.5), P(0.9, -0.2, 0.3), (92, 74, 104), col, "one of the beads had jumped", 446, 1130); [fill(w, p + P(0, 0, -1) * 62 + X * 28 * j, -Z, UP, (16, 13, 40), W.BLUE, "one of the beads had jumped", 446, 1130) for j in (-1, 0, 1)]
        else: fill(w, p, -Z, P(-math.sin(a), math.cos(a), 0), (17, 14, 42), W.BLUE, "one of the beads had jumped", 446, 1130)
    def chrom(c, f, k, dm):                                                  # it was all written down in a row
        s = W.unit(np.cross(UP, f))
        for g in (-1, 1):
            for h in (-1, 1):
                for m in range(6): 
                    t = m / 5; fill(w, c + s * g * (14 + 60 * t * t) * k + UP * h * (18 + 150 * t) * k, f, UP * h + s * g * 0.7 * t, (40 * k, 36 * k, 31 * k), W.BLUE if m == (2 if h > 0 else 4) else GOLD if m == 3 and g == h else dm, "it was all written down in a row", 446, 1130)
    for (x, y, z, k, dm) in ((-700, 420, -420, 1.1, RED), (720, 330, -430, 1.0, LEAF), (-560, 740, -260, 0.8, LEAF), (840, -60, -380, 0.8, RED), (-860, 20, -330, 0.85, LEAF)): chrom(P(x, y, z), W.unit(P(-x * 0.3, 0, -1)), k, dm)
    c = P(-210, -900, -520); f = W.unit(P(0.9, 0, -0.35)); man(w, c, UP, f, LEAF, 1.75, ((0.8, 0.9), (0.7, 0.8)), 0.0, hat=W.BLUE, part="she worked it out")      # she looked at the seeds
    s = np.cross(UP, f); ms = c + f * 250 + UP * 190
    fill(w, ms - UP * 180, UP, f, (150, 30, 170), GOLD, "she looked at the seeds", 446, 1130)
    for m in range(3): fill(w, ms - UP * (150 - 50 * m) + f * 50, f, UP, (32, 32, 48), W.BLUE if m == 1 else RED, "she looked at the seeds", 446, 1130)
    fill(w, ms - UP * 110 - f * 10, UP, f, (80, 18, 110), RED, "she looked at the seeds", 446, 1130); rod(ms - UP * 70 + f * 14, ms + UP * 90 - f * 50, 40, RED, "she looked at the seeds", 42, 2); fill(w, ms + UP * 6 + f * 40, f, UP, (36, 20, 110), GOLD, "she looked at the seeds", 446, 1130)
    for (x, z) in ((470, -560), (640, -420), (560, -700), (350, -760), (760, -560), (-560, -640), (-700, -480), (-440, -800)):      # she walked up and down in it every day
        b = P(x, -900, z); b = b * min(1, 1080 / np.linalg.norm(b))
        for m in range(7): fill(w, b + UP * 58 * m, P(math.cos(m), 0, math.sin(m)), UP, (24 - m, 24 - m, 55), LEAF if m % 3 else W.BLUE, "she walked up and down in it every day", 446, 1130)
        for m in range(6):
            a = 2.4 * m + x; d = P(math.cos(a), 0, math.sin(a))
            for j in range(3): fill(w, b + UP * (80 + 50 * m + 34 * j - 17 * j * j) + d * (34 + 42 * j), np.cross(d, UP) * 0.3 + UP, d + UP * (0.7 - 0.7 * j), (26 - 5 * j, 13, 46), LEAF if j < 2 else W.BLUE, "she walked up and down in it every day", 446, 1130)
        for j in range(5): a = 1.26 * j; fill(w, b + UP * 440 + P(math.cos(a), 1.5, math.sin(a)) * 22, P(math.sin(a), 0, -math.cos(a)), P(math.cos(a) * 0.5, 1, math.sin(a) * 0.5), (13, 13, 62), GOLD, "she walked up and down in it every day", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she looked at the seeds", "she worked it out", "limb", "one of the beads had jumped", "it was all written down in a row", "it had got purple freckles", "like beads on a string", "she walked up and down in it every day", "you know that corn that is all different colours", "she grew some")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([240, -520, -1240], [-40, -560, -300], 82),
    "jump": eye([760, 700, -900], [120, 330, -150], 88),
    "side": eye([-1140, 240, 200], [0, 0, 160], 98),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Chromosomes", "cytoplasm": ("Popcorn", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wasp", "Space", 4), ("Grasshopper", "Time", 4), ("OrchidMantis", "Mass", 4), ("Alucita", "Charge", 4), ("Ichneumon", "Mass", 4))]
HIVES = []
