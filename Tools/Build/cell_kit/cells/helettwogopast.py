"""It is a bat and nobody is hitting anything with it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "helettwogopast"
SEED = 3335
NAME = "They Would Have Been Good Ones as Well"
DESCRIPTION = "It was the last bit and they were losing. And there were two men out, and if there was one more then it was all over and they could go home. And some people had gone home. And everybody else said, if we can only get to Casey. And the next two were no good at all, and they both hit it. So there was one on that one and one on that one, and there he was. He came out ever so slowly. He was smiling. And he put his hat up a bit, to say hello, and he rubbed some dirt on his hands and he wiped it off on his shirt. And there were five thousand people. And the first one came, and he watched it. He just looked at it go by. And he said, that is not my sort. And the man said, one. And they wanted to kill the man, and Casey put up his hand and they stopped. And another one came. And he let that one go as well. And the man said, two. And then he was not smiling. And he had his teeth together, and he banged the bat on the plate. And you could see all of his arms. And here it comes. And there was such a wind. It blew people's hats round. And somewhere it is sunny, and there is a band on, and people are laughing. But it is not here. He missed it."
SUBJECT = "Casey at the Bat by Ernest Thayer: the mighty baseball slugger strikes out, Mudville, the great bat swinging round, the ball with its stitches, the catcher and umpire, five thousand in the stand"
ORIGIN = {
    "maker": "nine men and a newspaper",
    "today": "he is thinking about it",
    "needs": "to have hit one of the others",
}
CROWD, BAT, STITCH = W.TEAMS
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
    def seam(t): a = math.tau * t; return W.unit(P(math.cos(a) + 0.44 * math.cos(3 * a), 0.88 * math.sin(2 * a) * 1.1, math.sin(a) - 0.44 * math.sin(3 * a)))      # it is a ball
    turn = lambda v: P(v[0] * 0.8 - v[2] * 0.6, v[1], v[0] * 0.6 + v[2] * 0.8)
    for m in range(66):
        t = m / 66; v = turn(seam(t)); d = W.unit(turn(seam(t + 0.004)) - turn(seam(t - 0.004))); s = np.cross(v, d)
        fill(w, v * 474, v, d, (15, 14, 40), W.BLUE, "and here it comes", 446, 1130); [fill(w, v * 478 + s * g * 32, v, s * g + d * 0.7, (15, 18, 52), STITCH, "and here it comes", 446, 1130) for g in (-1, 1)]
    a0, a1 = P(-650, -330, -420), P(420, -560, -620)                          # and there was such a wind
    pts = [a0 + (a1 - a0) * t for t in (0, 0.03, 0.06, 0.25, 0.45, 0.65, 0.85, 1.0, 1.08)]; tube(w, pts, [58, 58, 36, 38, 50, 76, 100, 104, 78], BAT, "he banged the bat on the plate", 16, 50, lambda t, k: W.BLUE if k in (6, 7, 16) else BAT)
    for q in range(5):
        r = 560 + 84 * q; [fill(w, P(math.sin(b) * r, -600 + 26 * q + 60 * math.cos(b), -math.cos(b) * r * 0.9), UP + P(math.sin(b), 0, -math.cos(b)) * 0.4, P(math.cos(b), 0.06, math.sin(b)), (17 - 2 * (q % 2), 12, r * 0.086), W.BLUE if (m + q) % 4 == 0 else BAT, "it blew people's hats round", 446, 1130) for m, b in enumerate([0.72 + 0.095 * j for j in range(8 + 3 * q)]) if np.linalg.norm(P(math.sin(b) * r, -600 + 26 * q, -math.cos(b) * r * 0.9)) < 1090]
    c = P(-690, -760, -210); f = P(0.55, 0, -0.8); man(w, c, UP, f, STITCH, 2.35, ((1.4, 0.7), (1.5, 0.6)), 0.6, part="he was smiling and then he was not"); hd = c + UP * 182 * 2.35
    disc(hd + UP * 34, UP, 78, BAT, "he put his hat up a bit", 30, 13); [fill(w, hd + W.unit(f) * (84 + 28 * m) + UP * 28 + P(0.8, 0, 0.55) * q * 32, UP, f, (30, 12, 27), BAT, "he put his hat up a bit", 446, 1130) for m in range(2) for q in (-1, 0, 1)]; ball(hd + UP * 34, 66, BAT, "he put his hat up a bit", 28, 13, None, lambda q: q[1] > 0.15)
    mt = P(700, -170, -330)                                                   # he watched it go by
    for i in range(5): a = -0.9 + 0.45 * i; d = W.unit(P(-0.25 + 0.15 * abs(i - 2), math.cos(a), math.sin(a))); tube(w, [mt + d * 40, mt + d * 130 + P(-20, 0, 0), mt + d * (210 - 16 * abs(i - 2)) + P(-66, 0, 0)], [44, 40, 28], BAT, "that is not my sort", 9, 38, lambda t, k: W.BLUE if k == 3 else BAT)
    disc(mt, P(-1, 0.1, -0.2), 104, STITCH, "that is not my sort", 38, 22, lambda t: W.BLUE if t < 0.4 else BAT); c = P(850, -620, -180); man(w, c, UP, P(-1, 0, -0.3), CROWD, 1.7, ((1.5, 1.9), (0.6, 0.4)), 0.4, part="the man said one"); 
    c = P(900, -350, 190); man(w, c, UP, P(-0.9, 0, -0.5), STITCH, 1.7, ((0.4, 2.1), (0.3, 0.2)), part="the man said two")
    for r in range(5):                                                        # and there were five thousand people
        R = 640 + 88 * r; y = -330 + 118 * r
        for i in range(24 + 3 * r):
            a = math.radians(-14 + 208 * i / (23 + 3 * r)); p = P(math.cos(a) * R, y, math.sin(a) * R * 0.94 + 60)
            if not 470 < np.linalg.norm(p) < 1075: continue
            v = P(-math.cos(a), 0, -math.sin(a)); fill(w, p - UP * 44 - v * 10, UP, P(-math.sin(a), 0, math.cos(a)), (60, 20, 84), W.BLUE if i % 6 == 0 else CROWD, "there were five thousand people", 446, 1130)
            u = 0.36 + 0.06 * math.sin(i * 2.7 + r); [fill(w, p + q * P(26, 30, 26) + UP * 12, q, W.tangent_pair(q)[0], (25, 12, 25), W.BLUE if q @ v > 0.5 else CROWD if (i * 5 + r * 3) % 7 else STITCH, "there were five thousand people", 446, 1130) for q in W.fibonacci(9)]
            if (i * 3 + r) % 4 == 0: fill(w, p + UP * 52, UP, X, (58, 14, 58), BAT if i % 2 else STITCH, "it blew people's hats round", 446, 1130)
    for i in range(-7, 8):                                                    # but it is not here
        for j in range(-6, 7): p = P(i * 86, -850, j * 86); fill(w, p, UP, X, (81, 20, 81), W.BLUE if abs(i) + abs(j) == 6 else STITCH if abs(i) + abs(j) < 6 else CROWD, "but it is not here", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and here it comes", "he put his hat up a bit", "he was smiling and then he was not", "the man said one", "the man said two", "limb", "that is not my sort")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bat": eye([-300, -160, -1420], [-40, -420, 0], 72),
    "casey": eye([-1060, -80, -1060], [-460, -360, 0], 76),
    "crowd": eye([420, 460, -1240], [0, -40, 200], 88),
}
PARTS = {"nucleus": "Satellites", "membrane": "Bunting", "cytoplasm": ("Popcorn", "even"), "sky": "Theyallwenthome"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "DragonTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 5), ("Myrmecocystus", "Charge", 4), ("Solifuge", "Mass", 4), ("ViolinBeetle", "Time", 4), ("Ceratotherium", "Mass", 2))]
HIVES = []
