"""It is a train and he has not let go of the whistle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhishandonthebrake"
SEED = 3329
NAME = "The Clock Stopped at Eight Minutes to Four"
DESCRIPTION = "He liked to be on time. It was all he was known for. And it was not even his turn, somebody was poorly. And it was raining, and they were an hour and a half late when they started. And he said to the man with the shovel, we are going to have a good one. And they went so fast that they made it all up, nearly every minute, and they were only two behind. And the man with the shovel was called Sim. And there was a bend. And there was another train that was too long to fit in the side, so the end of it was sticking out on the line. And there was a man with a lamp. And Sim saw two red lights. And he shouted, there is something on the line. And the driver said, jump, Sim. And Sim jumped. And he could have jumped as well. And he pulled the brake on and he held on to it, and he held on to the whistle, so that they would hear him. And it went right through one with hay in it, and one with corn. And it had been going seventy-five, and he got it down to thirty-five. And everybody on the train woke up on the floor, and they were all right. All of them. And it was only him. And they found his watch. And they say that corn came up along by the track there, for years."
SUBJECT = "Casey Jones and the wreck of the Cannonball Express at Vaughan Mississippi, April 1900: steam locomotive number 382, his hand on the brake and the whistle cord, fireman Sim Webb jumping, corn from the smashed boxcar"
ORIGIN = {
    "maker": "somebody who liked to be on time",
    "today": "he has got it down to thirty-five",
    "needs": "one more minute",
}
TRAIN, WAGON, CORN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for h, (R, z) in enumerate(((560, -60), (572, 40), (572, 140), (572, 240), (572, 340))):      # it is a train and it is coming
        k = 44; [fill(w, P(math.cos(a) * R, math.sin(a) * R, z), P(math.cos(a), math.sin(a), 0), Z, (math.tau * R / k * 0.93, 13, 94), W.BLUE if h == 2 else TRAIN, "it was going seventy five", 446, 1130) for a in [math.tau * (i + 0.5 * (h % 2)) / k for i in range(k)]]
    for r, (R, z) in enumerate(((478, -110), (536, -108))): k = round(math.tau * R / 56); [fill(w, P(math.cos(a) * R, math.sin(a) * R, z), -Z, P(-math.sin(a), math.cos(a), 0), (52, 13, 52), W.BLUE if r == 0 and i % 2 else TRAIN, "it was going seventy five", 446, 1130) for i, a in enumerate([math.tau * j / k for j in range(k)])]
    [fill(w, P(math.cos(a) * 536, math.sin(a) * 536, -138), -Z, X, (24, 22, 24), CORN, "it was going seventy five", 446, 1130) for a in [math.tau * i / 20 for i in range(20)]]
    lamp = P(0, 520, -330); [fill(w, lamp + P(math.cos(a) * 92, math.sin(a) * 92, 40 * q), P(math.cos(a), math.sin(a), 0), Z, (44, 11, 38), TRAIN if q else W.BLUE, "the man saw two red lights", 446, 1130) for q in range(3) for a in [math.tau * i / 13 for i in range(13)]]; disc(lamp, -Z, 78, CORN, "the man saw two red lights", 30, 16, lambda t: W.BLUE if t < 0.5 else CORN)
    for h in range(4): R = (78, 72, 78, 106)[h]; [fill(w, P(math.cos(a) * R, 610 + 66 * h, 100 + math.sin(a) * R), P(math.cos(a), 0.2 if h == 3 else 0, math.sin(a)), UP, (math.tau * R / 12 * 0.92, 11, 62), W.BLUE if h == 2 else TRAIN, "it was going seventy five", 446, 1130) for a in [math.tau * i / 12 for i in range(12)]]
    for m in range(9): c = P(60 + 70 * m, 860 + 16 * m - 6 * m * m, 140 + 60 * m); [fill(w, c + q * (60 + 8 * m), q, W.tangent_pair(q)[0], (48, 14, 48), W.BLUE, "he held on to the whistle", 446, 1130) for q in W.fibonacci(9)] if np.linalg.norm(c) < 1000 else None
    for x in range(-8, 9): fill(w, P(x * 78, -470 - 0 * x, -330), -Z, X, (92, 14, 74), W.BLUE if abs(x) in (8, 4) else TRAIN, "it was going seventy five", 446, 1130)
    for x in range(-9, 10):                                                   # the front of it goes out to a point
        a = P(x * 72, -520, -330); b = P(x * 52, -800, -680 + 34 * abs(x)); rod(a, b, 24, CORN if x % 2 else TRAIN, "there is something on the line", 58, 6)
    for x in range(-9, 10): fill(w, P(x * 54, -822, -700 + 34 * abs(x)), UP, P(1, 0, 0.62 * (1 if x > 0 else -1 if x < 0 else 0)), (44, 13, 60), TRAIN, "there is something on the line", 446, 1130)
    for g in (-1, 1):
        for z in (-40, 330): [fill(w, P(g * 640, -560 + math.sin(a) * R, z + math.cos(a) * R), P(g, 0, 0), P(0, math.cos(a), -math.sin(a)), (30, 13, math.tau * R / k * 0.92), W.BLUE if R < 150 and i % 2 else TRAIN, "it was going seventy five", 446, 1130) for R, k in ((170, 22), (116, 14)) for i, a in enumerate([math.tau * j / k for j in range(k)])]
        [fill(w, P(g * 620, -790, z * 80), UP, Z, (44, 40, 76), W.BLUE if z % 3 == 0 else CORN, "there is something on the line", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(g * 620, -790, z * 80)) < 1105]
        bf = P(g * 470, -470, -380); disc(bf, -Z, 66, WAGON, "it was going seventy five", 30, 24, lambda t: W.BLUE if t > 0.7 else WAGON)
    [fill(w, P(x * 82, -835, z * 116), UP, X, (56, 26, 78), W.BLUE if (x + z) % 5 == 0 else WAGON, "there is something on the line", 446, 1130) for x in range(-9, 10) for z in range(-6, 7) if np.linalg.norm(P(x * 82, -835, z * 116)) < 1110]
    for g in (-1, 1): [fill(w, P(g * (650 + 70 * q), -40 + 84 * r, 380), -Z, UP, (66, 13, 80), W.BLUE if r == 5 or q == 0 and r == 0 else TRAIN, "it was going seventy five", 446, 1130) for q in range(3) for r in range(-4, 6) if not (q == 1 and r in (2, 3))]
    he = P(740, 60, 270); man(w, he, UP, P(-0.2, 0, -1), CORN, 1.35, ((1.4, 0.4), (0.7, 2.1)), part="he held on to it"); rod(he + P(-60, 330, -60), P(300, 660, 60), 12, W.BLUE, "he held on to the whistle", 50)
    ji = P(-740, -330, -400); man(w, ji, W.unit(P(-0.5, 1, -0.1)), P(-1, 0, -0.4), CORN, 1.35, ((1.4, 1.7), (1.2, 1.8)), 0.8, part="and Sim jumped")
    for n, v in enumerate(W.fibonacci(90)):                                   # right through one with hay in it, and one with corn
        if v[2] > 0.05 or abs(v[0]) < 0.34 and v[1] > -0.5 or v[1] > 0.8: continue
        c = v * (820 + 200 * ((n * 0.7549) % 1)) + P(0, -40, 0); c = c * min(1, 1060 / np.linalg.norm(c)); d = W.unit(v + P(math.sin(n * 2.1), math.cos(n * 1.3), 0) * 0.8)
        if n % 3 == 0: [fill(w, c + d * (q * 68) + W.unit(np.cross(d, v)) * 0, v, d, (74, 22, 65), W.BLUE if q == 0 else WAGON, "it went right through one with hay in it", 446, 1130) for q in (-1, 0, 1)]
        else: [fill(w, c + d * (q * 22 - 40) + W.unit(np.cross(d, v)) * g * 11, v, d, (20, 16, 20), W.BLUE if (q + g) % 3 == 0 else CORN, "and one with corn", 446, 1130) for q in range(5) for g in (-1, 1)]; [fill(w, c - d * 76 + W.unit(np.cross(d, v)) * g * 26, v, d + W.unit(np.cross(d, v)) * g * 0.6, (17, 12, 62), WAGON, "and one with corn", 446, 1130) for g in (-1, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the man saw two red lights", "he held on to it", "he held on to the whistle", "and Sim jumped", "limb", "and one with corn", "it went right through one with hay in it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "front": eye([-420, -160, -1420], [0, -140, 0], 72),
    "him": eye([1120, 420, -900], [560, 160, 0], 72),
    "sim": eye([-1140, 60, -1000], [-400, -200, 0], 84),
}
PARTS = {"nucleus": "Turbine", "membrane": "Signals", "cytoplasm": ("Barley", "even"), "sky": "Switchback"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Dachshund", "Space", 4), ("Colugo", "Charge", 4), ("Opabinia", "Mass", 4), ("Paddlefish", "Space", 4))]
HIVES = []
