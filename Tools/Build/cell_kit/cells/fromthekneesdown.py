"""Her face is not doing anything, and underneath there is a riot.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fromthekneesdown"
SEED = 3018
NAME = "You Have to Keep Your Arms Still or It Is Cheating"
DESCRIPTION = "She has got her arms down by her sides, and her face is not doing anything at all, and underneath there is a riot. She has got wood on her shoes. And there is a whole line of them, and they all come down at the same time, and it is like somebody dropping a drawer. And the top half has not noticed! It is as if she is standing in a lift. And her hair is a wig, and it goes up and down, boing. My gran said that it was because of the kitchens. They were so small and there were so many people that you could only go up. And they took the door off, and they put it on the floor, to dance on, because the floor was only mud. That is why you need to keep it all on a door. And some of them put a horse's skull under it so that it was louder. And if you put a glass of water on her head then it is still there at the end. Only do not do that with my cousin."
SUBJECT = "a line of Irish step dancers with rigid arms and hard shoes, dancing on a door"
ORIGIN = {
    "maker": "a very small kitchen with a lot of people in it",
    "today": "the top half has not noticed",
    "needs": "a door",
}
DOOR, DRESS, HAIR = W.TEAMS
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
    P = lambda a, b, c: np.array([a, b, c], float)
    G = -560.0
    for i in range(-15, 16):                                                 # they took the door off, and they put it on the floor
        for j in range(-15, 16):
            x, z = 61.0 * i, 61.0 * j
            if math.hypot(x, z) > 960:
                continue
            panel = i % 8 in (0, 1) or j % 10 in (0, 1)
            fill(w, P(x, G - 14 + (10 if panel else 0), z), UP, X, (57, 4, 57), W.BLUE if i % 8 == 0 or j % 10 == 0 else DOOR, "door", 424, 1172)
    for m in range(3):
        ring(w, P(330, G + 16 + 20 * m, -330), UP, 44 - 12 * m, 10 - 2 * m, (16, 18), HAIR, "door knob")
    n = 6
    for k in range(n):                                                       # and there is a whole line of them
        g = -math.pi / 2 + math.tau * (k + 0.5) / n
        o = P(math.cos(g), 0, math.sin(g))
        f = W.unit(o + 0.35 * P(0, 0, -1))
        f = W.unit(f * P(1, 0, 1))
        s = np.cross(UP, f)
        K = 3.0
        c = o * 720 + UP * (G + (34 if k % 2 else 10))
        h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * K
        tube(w, [h(0, 118), h(0, 140), h(0, 164), h(0, 178)], [21 * K, 24 * K, 26 * K, 12 * K], DRESS, "dresses", 13, 34, lambda u, a: W.BLUE if 0.9 < u < 1.25 else DRESS)
        for m in range(4):                                                   # that is all the skirt that she needs
            r = (24 + 8.5 * m) * K
            q = round(math.tau * r / 34)
            for i in range(q):
                a = math.tau * i / q
                d = f * math.cos(a) + s * math.sin(a)
                wob = 1 + 0.10 * math.sin(6 * a)
                fill(w, h(0, 114 - 11 * m) + d * r * wob, d + UP * 0.75, UP - d * 0.75, (31, 12, 38), W.BLUE if m == 3 or i % 6 == 0 and m == 2 else DRESS, "skirts", 424, 1172)
        for e in (-1, 1):                                                    # she has got to keep her arms still
            for i in range(9):
                fill(w, h(0, 170 - 9 * i, 33 * e), s, UP, (24, 24, 25), DRESS if i < 7 else W.BLUE, "arms by their sides", 424, 1172)
        for q in W.fibonacci(46):                                            # and her face is not doing anything at all
            fill(w, h(2, 200) + q * 17 * K, q, W.tangent_pair(q)[0], (26, 20, 26), HAIR if q @ f < 0.25 or q[1] > 0.75 else W.BLUE, "faces", 424, 1172)
        for e in (-1, 1):
            fill(w, h(20, 203, 6.5 * e), f, UP, (13, 11, 13), DOOR, "eyes", 424, 1172)
        fill(w, h(20, 192), f, s, (9, 11, 30), DRESS, "eyes", 424, 1172)
        for i in range(17):                                                  # her hair is a wig, and it goes boing
            a = 2.4 * i
            v = -f * abs(math.cos(a)) * 0.8 + s * math.sin(a)
            hop = 9 if k % 2 == 0 else -3
            for m in range(3):
                z = h(-2, 208 - 13 * m + hop) + v * (23 + 2 * m) * K
                fill(w, z, v, UP * 0.9 + np.cross(UP, v) * 0.45, (27, 32, 34), HAIR, "wigs", 424, 1172)
        for i in range(5):                                                   # it is like somebody dropping a drawer
            e = (-1) ** i
            u_ = ((k * 2 + i * 3) % 5) / 4
            knee = h(24 * u_ + 5, 48 + 15 * u_, (7 + 6 * i * 0.5) * e)
            foot = h(52 * u_ - 12, 6 + 44 * u_ * (i % 2 == 0), (8 + 14 * (i // 2)) * e)
            for a, b, r in ((h(0, 84, 9 * e), knee, 15), (knee, foot, 12)):
                m = 4
                for q in range(m):
                    fill(w, a + (b - a) * (q + 0.5) / m, s, b - a, (r * 2, r * 1.6, np.linalg.norm(b - a) / m * 0.93), W.BLUE, "legs, all of them", 424, 1172)
            for q in range(3):
                fill(w, foot + f * (20 * q - 6) - UP * 8, UP, f, (34, 26, 19), DOOR, "hard shoes", 424, 1172)
            if u_ < 0.3:
                for q in range(8):                                           # bang
                    a = math.tau * q / 8
                    d = f * math.cos(a) + s * math.sin(a)
                    fill(w, P(foot[0], G + 10, foot[2]) + d * 74, UP, d, (11, 11, 36), HAIR, "bang", 424, 1172)
    c = h(2, 200)
    g = -math.pi / 2 + math.tau * 0.5 / n
    top = P(math.cos(g), 0, math.sin(g)) * 720 + UP * (G + 10 + 226 * 3.0)
    for m in range(4):                                                       # it is still there at the end
        ring(w, top + UP * (16 + 26 * m), UP, 30 + 3 * m, 9, (9, 24), W.BLUE if m != 1 else DOOR, "glass of water")
    # some of them put a horse's skull under it, so that it was louder
    b = P(0, -800, -330)
    for m in range(13):
        t = m / 12
        x = -330 + 660 * t
        r = 118 - 62 * t + 26 * math.sin(math.pi * min(1, t * 2.2))
        for i in range(15):
            a = math.tau * i / 15
            d = P(0, math.cos(a), math.sin(a))
            if m in (3, 4) and abs(math.cos(a) - 0.35) < 0.42 or math.cos(a) < -0.75 and t > 0.3:
                continue
            fill(w, b + X * x + d * r, d, X, (math.tau * r / 15 * 0.9, 10, 50), DOOR, "horse's skull", 424, 1172)
    for i in range(10):
        for e in (-1, 1):
            fill(w, b + P(0 + 36 * i, -118 + 4 * i, 46 * e), Z, UP, (24, 20, 34), W.BLUE, "horse's skull", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eyes", "glass of water", "faces", "wigs", "hard shoes", "legs, all of them", "arms by their sides", "dresses", "skirts", "bang", "door knob", "horse's skull", "door")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1150], [0, -60, 0], 116),
    "one": eye([-560, -160, -1000], [-330, -260, -500], 88),
    "skull": eye([560, -880, -520], [0, -780, -300], 84),
    "above": eye([620, 800, -560], [0, -160, 0], 108),
}
PARTS = {"nucleus": "Marchers", "membrane": "Sewers", "cytoplasm": ("Trio", "even"), "sky": "Pleats"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Mass", 4), ("Earwig", "Space", 4), ("Cassida", "Mass", 3), ("Casuarius", "Charge", 2), ("Corgi", "Time", 4))]
HIVES = []
