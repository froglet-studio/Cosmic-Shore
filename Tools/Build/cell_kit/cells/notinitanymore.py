"""He has pulled the handle, and he is not in it any more.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notinitanymore"
SEED = 2976
NAME = "You Get a Tie"
DESCRIPTION = "There is a handle between his knees, it is yellow and black, and he hopes that he does not have to. And when he does, first of all the roof goes. It has to, or it would be his head. And then the chair goes. It is a gun, really, it is a gun with a chair on it, and then there is a rocket underneath as well. And he is up there, sitting down, with nothing round him at all. He is a bit shorter than he was. And then the chair lets go, and there is an umbrella, and it is ever so quiet. The aeroplane has gone on without him. And if you have ever done it then they send you a tie. There are more than seven thousand people with that tie, and you can not buy it."
SUBJECT = "The ejection seat: canopy jettison, rocket seat leaving a jet, drogue and parachute, Martin-Baker Ejection Tie Club, Bernard Lynch 1946"
ORIGIN = {
    "maker": "somebody who was sorry about a friend of his",
    "today": "he is out, and it has just gone very quiet",
    "needs": "a handle between your knees, and not wanting to",
}
SEAT, HIM, FIRE = W.TEAMS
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

def build(w):
    F = -Z
    P = lambda a, b, c: np.array([a, b, c], float)
    for m in range(17):                                                      # his helmet
        a = math.pi * (m + 0.5) / 17
        r = 476 * math.sin(a)
        n = max(6, round(math.tau * r / 60))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.sin(a) * math.cos(g), math.cos(a), math.sin(a) * math.sin(g)])
            if o[1] < -0.52 or (o[2] < -0.40 and o[1] < 0.42):
                continue
            stripe = abs(o[0]) < 0.10 or 0.20 < abs(o[0]) < 0.27
            fill(w, o * 476, o, UP - o * o[1] + 0.01 * X, (math.tau * r / n * 0.9, 18, 80), W.BLUE if stripe else HIM, "helmet", 430, 1172)
    for i in range(27):                                                      # the edge of it, and his visor
        g = -1.12 + 2.24 * i / 26
        for y, d in ((0.44, SEAT), (0.36, W.BLUE), (-0.02, W.BLUE)):
            o = W.unit(P(math.sin(g) * 0.93, y, -math.cos(g) * 0.93))
            fill(w, o * 500, o, X * math.cos(g) + Z * math.sin(g), (28, 20, 41), d, "visor", 430, 1172)
    for m in range(5):                                                       # his mask, and the pipe that he breathes out of
        r = 205 - 30.0 * m
        ring(w, P(0, -205 - 9 * m, -400 - 34 * m), W.unit(P(0, -0.25, -1)), r, round(math.tau * r / 42), (18, 38), SEAT if m != 3 else W.BLUE, "mask", skip=None)
    tube(w, [P(0, -270, -560), P(40, -420, -620), P(190, -500, -540), P(330, -560, -330)], (50, 46, 44, 44), W.BLUE, "pipe", 9, 26.0, lambda u, g: W.BLUE if int(u * 13) % 2 else SEAT)
    for i in range(-5, 6):                                                   # the chair. It is all that he has got
        for k in range(-11, 11):
            y = 47.0 * k
            fill(w, P(59 * i * (1 if k < 6 else 1 - 0.07 * (k - 5)), y, 520 + 0.00016 * y * y), Z, X, (43, 30, 54), SEAT if abs(i) < 5 or k % 4 else W.BLUE, "chair", 440, 1172)
    for e in (-1, 1):
        for k in range(-13, 12):
            fill(w, P(345 * e, 47 * k, 560), X * e, UP, (80, 32, 42), FIRE if k % 6 else W.BLUE, "rails", 440, 1172)
    for i in range(-5, 6):
        for j in range(-6, 9):
            if 58 * j > -330:
                fill(w, P(59 * i, -590, 58 * j), UP, X, (54, 30, 54), SEAT, "chair", 440, 1172)
    for e in (-1, 1):                                                        # his legs, and his arms
        T.limb(w, [P(150 * e, -510, 120), P(180 * e, -500, -180), P(190 * e, -505, -470), P(180 * e, -700, -560), P(170 * e, -880, -570)], 66, HIM, 52, lambda t: 1.05 - 0.35 * t)
        for m in range(4):
            fill(w, P(168 * e, -915, -590 - 34 * m), UP, Z, (84, 52, 32), FIRE, "boots", 440, 1172)
        T.limb(w, [P(400 * e, -330, 200), P(470 * e, -470, -110), P(330 * e, -500, -430), P(75 * e, -470, -690)], 44, HIM, 46)
    for i in range(15):                                                      # and that is the handle
        g = math.tau * i / 15
        o = X * math.cos(g) + UP * math.sin(g)
        fill(w, P(0, -440, -735) + o * np.array([110, 66, 0]), P(0, 0, -1), np.cross(Z, o), (27, 27, 36), FIRE if i % 2 else W.BLUE, "handle", 440, 1172)
    for q in range(4):                                                       # the rocket that is underneath
        c = P((-170, 170, -170, 170)[q], -640, (30, 30, 330, 330)[q])
        for m in range(3):
            ring(w, c - UP * (18 + 30 * m), UP, 46 + 13 * m, 10 + 2 * m, (14, 28), SEAT if m else W.BLUE, "rocket")
        for m in range(8):
            r = 58 * (1 - m / 9.0) + 8
            for i in range(max(4, round(math.tau * r / 40))):
                g = math.tau * i / max(4, round(math.tau * r / 40)) + 0.4 * m
                o = P(math.cos(g), 0, math.sin(g))
                fill(w, c - UP * (112 + 45 * m) + o * r, o - UP * 0.2, UP, (30, 13, 47), FIRE if m % 4 != 3 else W.BLUE, "fire", 440, 1172)
    for i in range(46):                                                      # and the smoke, going all the way back down to it
        u = i / 45
        p = P(-120 - 560 * u, -760 - 60 * math.sin(math.pi * u), -260 - 420 * u)
        for q in W.fibonacci(5):
            fill(w, p + q * (22 + 14 * math.sin(math.pi * u)), q, W.tangent_pair(q)[0], (24, 9, 24), W.BLUE, "smoke", 440, 1172)
    c, f = P(-760, -560, -520), W.unit(P(0.72, 0.18, -0.55))                  # that is the aeroplane. It has not noticed
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    for m in range(13):
        x = -270 + 43.0 * m
        r = 44 * min(1.0, 0.25 + 0.17 * (12 - m)) if m > 6 else 44
        ring(w, c + f * x, f, r, max(5, round(math.tau * r / 26)), (12, 39), HIM if m not in (8, 9) else W.BLUE, "aeroplane")
    for e in (-1, 1):
        for i in range(8):
            for j in range(max(1, 5 - i // 2)):
                fill(w, c + s * e * (62 + 33 * i) + f * (30 - 30 * j - 23 * i), u, s, (27, 11, 30), HIM if i != 6 else W.BLUE, "aeroplane", 440, 1172)
    for i in range(4):
        for j in range(3):
            fill(w, c + u * (56 + 30 * i) + f * (-190 - 30 * j - 14 * i), s, u, (27, 11, 27), FIRE, "aeroplane", 440, 1172)
    c = P(770, 330, -470)                                                    # the roof went first
    a = W.unit(P(0.5, 0.72, -0.3))
    x, y = W.tangent_pair(a)
    for m in range(6):
        b = math.pi / 2 * (m + 0.5) / 6
        n = max(5, round(math.tau * 165 * math.sin(b) / 46))
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(b) + (x * math.cos(g) + y * math.sin(g) * 1.35) * math.sin(b)
            fill(w, c + o * 165, o, np.cross(a, o) + 0.01 * x, (40, 12, 42), W.BLUE if m < 5 else SEAT, "roof", 440, 1172)
    for m in range(9):                                                       # and the umbrella is just starting
        b = 1.35 * (m + 0.5) / 9
        r = 480 * math.sin(b)
        n = 24 if m > 2 else 12
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, P(0, 640 + 430 * math.cos(b), 200) + o * r, UP * math.cos(b) + o * math.sin(b), o * math.cos(b) - UP * math.sin(b), (math.tau * r / n * 0.9, 13, 68), (FIRE if (i // (n // 12)) % 2 else SEAT) if m < 8 else W.BLUE, "umbrella", 440, 1172)
    for i in range(12):
        g = math.tau * i / 12
        T.limb(w, [P(468 * math.cos(g), 735, 200 + 468 * math.sin(g)), P(300 * math.cos(g), 640, 330 + 230 * math.sin(g)), P(250 * (1 if math.cos(g) > 0 else -1), 520, 520)], 5, W.BLUE, 40)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "handle", "visor", "mask", "pipe", "boots", "helmet", "limb", "aeroplane", "roof", "umbrella", "rocket", "fire", "chair", "rails", "smoke")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 30, -1172], [0, -20, 0], 118),
    "handle": eye([-330, -240, -1100], [0, -430, -400], 88),
    "under": eye([720, -760, -460], [-60, -260, 60], 104),
    "over": eye([-900, 560, -420], [100, 120, 0], 104),
}
PARTS = {"nucleus": "Peel", "membrane": "Secretbase", "cytoplasm": ("Splinter", "streams"), "sky": "Overhang"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crane", "Space", 2), ("Butterfly", "Time", 3))]
HIVES = []
