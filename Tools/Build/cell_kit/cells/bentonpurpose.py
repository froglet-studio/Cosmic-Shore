"""It is bent on purpose, and so it goes straight.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "bentonpurpose"
SEED = 3019
NAME = "He Only Has the One Oar and He Is Fat on That Side"
DESCRIPTION = "It is a boat, and it is black, all of them have to be black, and if you look at it from on top it is a banana. One side of it is fatter than the other side. I thought that he had bumped it. But he only rows on the one side! So it wants to go round in a circle, and the boat is bent the other way, and it wants to go round in that circle, and so it goes straight. It is two wrongs. And he stands up at the back and he does not sit down all day, and the oar is not even tied on. It just lies in a sort of wooden elbow, and it has got eight different places to put it, one for going, and one for stopping, and one for round the corner. And there is a big metal comb on the front, and that is only there because he is on the back. They weigh the same. If he eats too much then they have to get a new comb. It is what the man told us. And he can put it in a gap with one finger on each side. He shouts oy, before the corner."
SUBJECT = "a Venetian gondola, asymmetric hull, single oar in a forcola, iron ferro comb on the prow, gondolier standing at the stern"
ORIGIN = {
    "maker": "two wrongs",
    "today": "he is going round the corner, oy",
    "needs": "a finger's width on each side",
}
PALACE, BOAT, WATER = W.TEAMS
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
    P = lambda a, b, c: np.array([a, b, c], float)
    f = W.unit(P(-0.90, 0, -0.44))
    s = np.cross(UP, f)
    if s[2] > 0:
        s = -s                                                               # out towards you
    n = 46
    def rib(t):                                                              # it is a banana
        a = -1010 + 2020 * t
        lift = 330 * abs(2 * t - 1) ** 2.6
        bend = 95 * (1 - (2 * t - 1) ** 2)
        fat = 215 * max(0.05, 1 - abs(2 * t - 1) ** 2.2) ** 0.8
        return f * a + s * (bend - 40) + UP * (-505 + lift), fat
    for m in range(n):
        t = (m + 0.5) / n
        c, fat = rib(t)
        a = W.unit(rib(t + 0.01)[0] - rib(t - 0.01)[0])
        long = np.linalg.norm(rib(t + 0.5 / n)[0] - rib(t - 0.5 / n)[0])
        for j in range(11):
            g = math.pi * j / 10
            side = 1.25 if math.cos(g) > 0 else 0.80                         # and it is fat on that side
            q = c + s * fat * side * math.cos(g) - UP * (140 * math.sin(g) ** 0.7 * min(1, fat / 120))
            fill(w, q, s * math.cos(g) - UP * math.sin(g), a, (max(16, fat * 0.36), 20, long * 0.94), W.BLUE if j in (0, 10) else BOAT, "boat", 424, 1172)
        if 0.16 < t < 0.84:
            for j in range(-2, 3):
                fill(w, c + s * fat * 0.42 * j - UP * 62, UP, a, (fat * 0.38, 13, long * 0.94), PALACE if (m // 2) % 2 else W.BLUE, "boat floor", 424, 1172)
    c, _ = rib(1.0)                                                          # there is a big metal comb on the front
    base = c + f * 10
    for i in range(15):
        y = -130 + 40 * i
        q = base + UP * y + f * (46 * math.sin(i / 14 * math.pi) - 10)
        fill(w, q, s, UP, (62, 22, 37), W.BLUE, "comb", 424, 1172)
        if i in (2, 4, 6, 8, 10, 12):
            for k in range(3):
                fill(w, q + f * (52 + 36 * k), s, f, (22, 18, 34), WATER, "comb", 424, 1172)
    for i in range(7):
        g = 2.6 - 0.42 * i
        fill(w, base + UP * 505 + f * (60 + 92 * math.cos(g)) + UP * 92 * math.sin(g), s, f * -math.sin(g) + UP * math.cos(g), (66, 22, 38), W.BLUE, "comb", 424, 1172)
    st, _ = rib(0.075)                                                       # and he is on the back. They weigh the same
    c = st + UP * 26
    K = 2.5
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * K
    tube(w, [h(0, 84), h(6, 112), h(14, 152)], [50, 60, 66], WATER, "him", 12, 26, lambda u, a: W.BLUE if int(u * 7) % 2 else WATER)
    for e in (-1, 1):
        tube(w, [h(0, 84, 11 * e), h(16 * e, 44, 13 * e), h(30 * e, 3, 13 * e)], [36, 31, 25], BOAT, "him", 8, 36)
    for q in W.fibonacci(48):
        fill(w, h(20, 194) + q * 58, q, W.tangent_pair(q)[0], (26, 13, 26), W.BLUE if q @ W.unit(f + s) > 0.05 else BOAT, "head", 424, 1172)
    for m in range(4):
        ring(w, h(20, 214 + 1 * m), UP, 26 + 26 * m, 6 + 5 * m, (12, 24), WATER, "hat")
    ring(w, h(20, 222), UP, 54, 11, (13, 30), BOAT, "hat")
    ring(w, h(20, 236), UP, 48, 10, (13, 26), WATER, "hat")
    elbow = rib(0.24)[0] + s * 235 + UP * 90                                 # it just lies in a sort of wooden elbow
    for i in range(6):
        fill(w, elbow - UP * (22 + 30 * i) + f * 16 * math.sin(i), s, UP, (30, 26, 28), BOAT, "elbow", 424, 1172)
    grip = h(34, 140, 26)
    d = W.unit(elbow - grip)
    for i in range(27):
        q = grip + d * (-90 + 42 * i)
        blade = i > 17
        if q[1] < -900:
            break
        fill(w, q, s, d, (66 if blade else 24, 18 if blade else 24, 40), W.BLUE if i % 9 == 0 else PALACE, "oar", 424, 1172)
    for e in (-1, 1):
        tube(w, [h(12, 150, 26 * e), h(28, 128, 34 * e), grip + d * (40 if e > 0 else -40)], [24, 21, 17], WATER, "arms", 7, 30)
    seat = rib(0.5)[0]                                                       # that is where you sit, and you hold hands
    for i in range(-3, 4):
        for j in range(3):
            fill(w, seat + s * 50 * i - f * 330 + UP * (-20 + 46 * j + 20 * (1 - abs(i) / 3)), f, UP, (47, 26, 43), WATER if j < 2 else W.BLUE, "seat", 424, 1172)
            fill(w, seat + s * 50 * i - f * (300 - 44 * j) - UP * 26, UP, f, (47, 22, 41), WATER, "seat", 424, 1172)
    WL = -640.0
    for i in range(-18, 19):                                                 # and the street is all water
        for j in range(-18, 19):
            x, z = 60.0 * i, 60.0 * j
            y = WL + 13 * math.sin(x / 90 + z / 140) + 9 * math.sin(z / 60)
            if (i * 5 + j * 7) % 9 == 0:
                continue
            fill(w, P(x, y, z), P(0.12 * math.sin(x / 90), 1, 0.1), X, (55, 9, 55), W.BLUE if (i + 2 * j) % 7 == 0 else WATER, "canal", 424, 1172)
    for k in range(9):                                                       # and all of the houses are standing in it
        g = 0.18 + (math.pi - 0.36) * k / 8
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-math.sin(g), 0, math.cos(g))
        tall = 15 + (k * 5) % 6
        for i in range(-3, 4):
            for j in range(tall):
                q = o * 880 + t * 47 * i + UP * (WL + 26 + 49 * j)
                a, b = abs(i), j % 6
                window = a in (1, 2) and b in (2, 3) and j > 2
                arch = a in (1, 2) and b == 4 and j > 2
                if window:
                    continue
                fill(w, q, -o, UP, (44, 17, 46), W.BLUE if arch or b == 0 else PALACE, "palaces", 424, 1172)
    for k in range(5):                                                       # and there are poles, like a barber's
        q = P(-560 + 330 * k, WL, -760 + 60 * ((k * 2) % 3))
        if k in (1, 2):
            continue
        for m in range(11):
            ring(w, q + UP * (20 + 42 * m), UP, 25, 7, (18, 39), BOAT if m % 2 else W.BLUE, "poles", 0.4 * m)
        for v in W.fibonacci(12):
            fill(w, q + UP * 492 + v * 30, v, W.tangent_pair(v)[0], (24, 12, 24), WATER, "poles", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "hat", "oar", "elbow", "arms", "him", "comb", "seat", "boat", "boat floor", "poles", "palaces", "canal")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1150], [0, -60, 0], 116),
    "comb": eye([-760, 60, -820], [-420, -160, -100], 100),
    "him": eye([560, 120, -960], [500, -160, 0], 92),
    "above": eye([-260, 1060, -300], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Steamroller", "membrane": "Lampions", "cytoplasm": ("Confetti", "even"), "sky": "Itisagoodslide"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Moth", "Space", 3), ("Kitten", "Mass", 2))]
HIVES = []
