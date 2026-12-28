"""It only moves for a bit, and then it has a rest.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onestepandwait"
SEED = 2965
NAME = "Go, and Stop, and Go, and Stop"
DESCRIPTION = "That wheel goes round all the time. It never stops, it does not know how. And it has got one pin on it. And the other wheel has got slots, it looks like a flower, and it does not do anything at all until the pin comes round and gets in the slot, and then it goes one bit, and the pin gets out, and it stops. It has to wait for the pin to come all the way back. And that is how you get a film. If the pictures went past all smooth then it would only be a smear. It has got to go and stop, and go and stop, twenty-four times, and you only see the stops. In between it is dark. Half the time that you were in the pictures you were sitting in the dark, and you did not notice."
SUBJECT = "The Geneva drive or Maltese cross: continuous rotation turned into intermittent steps by a pin and a slotted wheel, film projector mechanism, sprocket and film strip"
ORIGIN = {
    "maker": "a clockmaker, who only wanted to stop you winding it too far",
    "today": "the pin has just got into the slot, so it is going to go",
    "needs": "to stop for a bit, or it is only a smear",
}
STEPS, PIN, FILM = W.TEAMS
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

SLOTS = 8
BIG = 735.0                                                                  # the wheel with the slots
APART = BIG / math.cos(math.pi / SLOTS)                                      # how far off the middle of the other one is
REACH = BIG * math.tan(math.pi / SLOTS)                                      # and how long its arm is
DROP = 2.55                                                                  # which way it is, from the middle
TURN = 0.10                                                                  # how far it has got


def flat(g):
    return np.array([math.cos(g), math.sin(g), 0.0])


def film(u):
    """The film. It comes down, it goes round behind, and it makes a loop so that it does not snap."""
    a = math.tau * u
    return np.array([560 * math.sin(a) + 230 * math.sin(2 * a), 830 * math.cos(a), 480 + 220 * math.cos(2 * a) + 60 * math.sin(a)])


def build(w):
    hub = flat(DROP) * APART
    for z, thick in ((-62.0, 26), (62.0, 26)):                               # it has a front and a back
        r = 452.0
        while r < BIG - 8:
            n = round(math.tau * r / 40)
            for i in range(n):
                g = math.tau * (i + 0.5) / n
                p = flat(g) * r
                near = math.remainder(g - DROP - TURN, math.tau / SLOTS)
                if abs(r * math.sin(near)) < 44 and r > 470:                 # a slot
                    continue
                far = math.remainder(g - DROP - TURN - math.pi / SLOTS, math.tau / SLOTS)
                if np.linalg.norm(flat(far) * r - np.array([APART, 0, 0])) < 238:   # and a bite out, for the round bit to sit in
                    continue
                fill(w, p + Z * z, Z * z, flat(g), (math.tau * r / n * 0.9, thick, 34), STEPS, "steps", 440, 1172)
            r += 38.0
    for s in range(SLOTS):                                                   # the sides of the slots
        g = DROP + TURN + math.tau * s / SLOTS
        for e in (-1, 1):
            t = np.array([-math.sin(g), math.cos(g), 0]) * e
            for k in range(6):
                fill(w, flat(g) * (490 + 43.0 * k) + t * 52, t, flat(g), (100, 16, 39), W.BLUE, "slot", 440, 1172)
    for m in range(6):                                                       # the one that never stops
        r = 24 + 35.0 * m
        n = max(6, round(math.tau * r / 38))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            if m > 3 and abs(math.remainder(g - DROP - math.pi, math.tau)) < 0.75:
                continue
            for z in (-104.0, 104.0):
                fill(w, hub + flat(g) * r + Z * z, Z * z, flat(g), (math.tau * r / n * 0.9, 22, 31), PIN if m != 4 else W.BLUE, "driver", 440, 1172)
    a = DROP + math.pi - 0.27
    for k in range(9):
        for z in (-134.0, 134.0):
            fill(w, hub + flat(a) * (30 + 33.5 * k) + Z * z, Z * z, flat(a), (64 - 3 * k, 26, 31), PIN, "arm", 440, 1172)
    for m in range(9):
        ring(w, hub + flat(a) * (REACH + 4) + Z * (-128 + 32.0 * m), Z, 27, 8, (14, 29), FILM if m % 2 else W.BLUE, "pin")
    for r, z in ((62, -128), (62, 128), (40, -160), (40, 160)):
        ring(w, hub + Z * z, Z, r, round(math.tau * r / 32), (18, 30), W.BLUE if r > 50 else PIN, "hub")
    n = 88                                                                   # the film
    for i in range(n):
        u = (i + 0.5) / n
        p, t = film(u), W.unit(film(u + 0.003) - film(u - 0.003))
        o = np.cross(t, X)
        o = W.unit(o if o @ (p - Z * 420) > 0 else -o)
        s = np.cross(o, t)
        long = np.linalg.norm(film(u + 0.5 / n) - film(u - 0.5 / n))
        for e in (-1, 1):
            for h in (-0.25, 0.25):
                fill(w, p + s * e * 148 + t * long * h, o, t, (18, 16, long * 0.36), FILM, "film", 440, 1172)
            fill(w, p + s * e * 116, o, t, (36, 16, long * 0.92), FILM, "film", 440, 1172)
        if i % 4 == 0:
            for q in range(-2, 3):
                fill(w, p + s * 39.0 * q, o, s, (30, 18, 36), FILM, "film", 440, 1172)
        elif i % 4 == 2:                                                     # somebody is walking. He never moves, he is only different each time
            go = math.sin(i / 4 * 1.25)
            man(w, p + o * 20 - t * 46, t, s, PIN, 0.44, ((0.6 * go, -0.4), (-0.6 * go, -0.4)), stride=0.85 * go, part="walking")
    for k in range(9):                                                       # the light. It is only on when it has stopped
        for q in range(-1, 2):
            r = 40 + 17.0 * k
            for i in range(8):
                if q == 0:
                    g = math.tau * i / 8 + 0.2 * k
                    fill(w, np.array([690.0 + 26 * k, -560 - 16.0 * k, -330 - 44.0 * k]) + (flat(g)) * r, flat(g), np.array([0.4, -0.3, -0.8]), (17, 11, 38), W.BLUE, "light", 440, 1172)
    for m in range(5):                                                       # the lamp that it comes out of
        ring(w, np.array([660.0 - 30 * m, -545 + 10.0 * m, -290 + 44.0 * m]), W.unit(np.array([-0.5, 0.2, 0.84])), 66 + 6 * m, 13, (18, 42), PIN if m % 2 else FILM, "lamp")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "walking", "limb", "pin", "arm", "hub", "slot", "driver", "steps", "lamp", "light", "film")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1172], [0, 0, 0], 114),
    "pin": eye([-420, 160, -900], [-560, 330, 0], 86),
    "film": eye([-300, -60, 1172], [30, 0, 300], 108),
    "edge": eye([980, 330, -560], [-60, 40, 60], 104),
}
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Clockwork", "cytoplasm": ("Trio", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Time", 3), ("Swift", "Space", 3))]
HIVES = []
