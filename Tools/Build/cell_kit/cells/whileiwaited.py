"""It is all hills, and it is only for one door in the whole world.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whileiwaited"
SEED = 2969
NAME = "He Did It While I Waited"
DESCRIPTION = "You give him yours, and he puts it in one side, and he puts a new one in the other side that has not got anything on it. It is just flat. And there is a finger, and there is a wheel, and they are on the same arm. The finger goes up and down over yours, over all the hills, and it can not feel anything, it is only a finger. But the wheel has got to go wherever the finger goes. It makes a terrible noise and all gold comes off. And when he gives it to you it is hot. It is the same. It is the same hills. And you go home and you put it in the door, and there are five little pins sitting in there, and they have never met it before, and they all stand up exactly right, and it turns."
SUBJECT = "Key cutting: a duplicating machine with a tracer following the bitting of one key while a cutting wheel copies it on a blank, pin tumbler lock, brass swarf"
ORIGIN = {
    "maker": "a man in a very small shop, who also does heels",
    "today": "he is half way along, and there is gold going everywhere",
    "needs": "yours, and a flat one, and one arm for both of them",
}
SHOP, BLANK, BRASS = W.TEAMS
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)

AT = 40.0                                                                    # how far along he has got
LOW, HIGH = -640.0, -505.0
CUTS = ((-500, 88), (-330, 30), (-160, 102), (10, 58), (180, 18), (350, 94))


def hills(x):
    """How far down it is. It is only right for one door."""
    d = 0.0
    for c, deep in CUTS:
        d = max(d, min(deep, deep + 46 - abs(x - c) * 1.05))
    return HIGH - max(0.0, d) if x > -650 else HIGH - (-650 - x) * 1.1


def key(w, z, done, dom, part):
    """A key, on its back. The hills go along the top. done says how much of it has been cut."""
    x = -750.0
    while x < 560:
        top = hills(x) if x < done or x < -650 else HIGH
        n = max(1, round((top - LOW) / 46))
        for m in range(n):
            y = LOW + (top - LOW) * (m + 0.5) / n
            for e in (-1, 1):
                fill(w, np.array([x, y, z + 21 * e]), Z * e, X, ((top - LOW) / n * 0.9, 17, 29), W.BLUE if m == 1 and n > 2 else dom, part, 440, 1172)
        nxt = hills(x + 32) if x + 32 < done or x < -682 else HIGH
        fill(w, np.array([x + 8, (top + nxt) / 2 + 13, z]), np.array([-(nxt - top), 32.0, 0]), np.array([32.0, nxt - top, 0]), (66, 13, math.hypot(32, nxt - top) * 0.88), dom, part, 440, 1172)
        x += 32.0
    for m in range(4):                                                       # the end that you hold
        r = 58 + 37.0 * m
        n = round(math.tau * r / 38)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            fill(w, np.array([745 + r * math.cos(g), (LOW + HIGH) / 2 + 26 + r * math.sin(g), z]), Z, np.array([math.cos(g), math.sin(g), 0]), (math.tau * r / n * 0.88, 34, 32), dom, part, 440, 1172)


def build(w):
    key(w, -470.0, 9999.0, BRASS, "yours")
    key(w, 470.0, AT, BLANK, "the new one")
    for i in range(19):                                                      # the arm. It is all one arm
        g = math.pi * (i + 0.5) / 19
        p = np.array([AT, -110 + 640 * math.sin(g), -470 * math.cos(g)])
        o = W.unit(np.array([0, math.sin(g) / 640, -math.cos(g) / 470]))
        t = np.cross(X, o)
        for e in (-1, 1):
            fill(w, p + X * 46 * e, X, t, (88, 20, 80), SHOP, "arm", 440, 1172)
        fill(w, p + o * 36, o, t, (84, 20, 84), SHOP if i % 4 else W.BLUE, "arm", 440, 1172)
    for m in range(6):                                                       # the finger. It can not feel anything
        fill(w, np.array([AT, -150 - 53.0 * m, -470.0]), Z, UP, (72 - 9 * m, 72 - 9 * m, 49), SHOP if m < 5 else W.BLUE, "finger", 440, 1172)
    c = np.array([AT, hills(AT) + 178, 470.0])                               # and the wheel
    for m in range(5):
        r = 28 + 34.0 * m
        n = max(6, round(math.tau * r / 32))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = X * math.cos(g) + UP * math.sin(g)
            for e in (-1, 1):
                fill(w, c + o * r + Z * 14 * e, Z * e + (o * 0.0), o + np.cross(Z, o) * (0.5 if m == 4 else 0), (math.tau * r / n * 0.86, 15, 31), BRASS if m == 4 else W.BLUE if m == 2 else SHOP, "wheel", 440, 1172)
    for m in range(7):                                                       # the motor
        ring(w, c + Z * (78 + 41.0 * m), Z, 122 if m < 6 else 70, 18 if m < 6 else 10, (20, 36), BLANK if m % 3 else W.BLUE, "motor")
    for i in range(420):                                                     # and all gold comes off
        u = (i * 0.7549) % 1
        v = (i * 0.5698) % 1
        a = 0.35 + 1.0 * v
        d = 150 + 640 * u
        p = np.array([AT, hills(AT) + 20, 470.0]) + np.array([-math.cos(a) * d, math.sin(a) * d - 0.00062 * d * d, 150 * (((i * 0.618) % 1) - 0.5) * (0.4 + u) - 90 * u])
        t = np.array([-math.cos(a), math.sin(a) - 0.00124 * d, 0.2])
        fill(w, p, np.cross(t, Z + 0.3 * X * math.sin(i)), t, (9, 8, 42 - 18 * u), BRASS if i % 5 else W.BLUE, "sparks", 455, 1172)
    for z in (-470.0, 470.0):                                                # the two things that hold them
        for i in range(-2, 3):
            for e in (-1, 1):
                for m in range(4):
                    fill(w, np.array([480 + 52.0 * i, LOW - 24 + 47.0 * m, z + 84 * e]), Z * e, X, (43, 28, 47), SHOP if m != 3 else W.BLUE, "vice", 440, 1172)
    for i in range(-17, 18):                                                 # the bench
        for j in range(-15, 16):
            p = np.array([59.0 * i, -716.0, 62.0 * j])
            fill(w, p, UP, X, (57, 14.5, 54), SHOP if (i + 3 * j) % 11 else BLANK, "bench", 440, 1140)
    for i in range(22):                                                      # everybody else's. They are all up on the hooks
        g = math.tau * (i + 0.5) / 22
        o = np.array([math.cos(g), 0, math.sin(g)])
        t = np.cross(o, UP)
        a = o * 760 + UP * (650 + 90 * (i % 2))
        dom = BLANK if i % 2 else BRASS
        ring(w, a, o, 44, 10, (15, 22), dom, "hooks")
        for m in range(6):
            fill(w, a - UP * (72 + 31.0 * m), o, UP, (36 if m != 0 else 48, 16, 28), dom, "hooks", 440, 1172)
            if m > 1:
                fill(w, a - UP * (72 + 31.0 * m) + t * (26 + 6 * ((i * 7 + m * 5) % 3)), o, UP, (18, 14, 22), dom, "hooks", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wheel", "finger", "arm", "yours", "the new one", "motor", "vice", "hooks", "sparks", "bench")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 90, -1165], [0, -60, 0], 114),
    "yours": eye([-420, -260, -1010], [60, -560, -300], 96),
    "wheel": eye([-560, -120, 1000], [60, -330, 380], 92),
    "hooks": eye([-840, 330, -640], [100, 330, 60], 100),
}
PARTS = {"nucleus": "Campervan", "membrane": "Keys", "cytoplasm": ("Overthehills", "even"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ammon", "Time", 3), ("Pachycephalosaurus", "Mass", 2), ("Triceratops", "Mass", 2), ("Styracosaurus", "Space", 2), ("Porcupine", "Charge", 2))]
HIVES = []
