"""It is ten thousand men and they are only half way.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "neitherupnordown"
SEED = 3058
NAME = "He Has Left His Hat at the Top"
DESCRIPTION = "There is a hill. And there are ten thousand men, and they have all got red coats on, and they are all in a line, and they are going up it. And there are ten thousand men, and they are coming down. And it is the same ones! It is the same men. He marched them up to the top, and they got there, and it was very windy, and there was not anybody to fight. And he looked at his map. And he marched them down again. And in the middle there is a bit where they are not up and they are not down, and that is the worst, my grandad says, that is where you get told. He was in the army. He said that is all that it is. You carry a thing up a hill, and then somebody comes, and you carry it down. And nobody knows which duke it was. There are about five. They all say that it was one of the others. And there is one man at the back and he has only just started going up. And they are all coming down past him. And they do not say anything. And they have all got to do it with the same foot, only when there is a bridge. Then they must not! They have to go all higgledy piggledy. Because if they all do left at the same time, the bridge will do it as well. There was one that did. It got the hang of it, and then it was in the river."
SUBJECT = "The Grand Old Duke of York marching ten thousand men up and down a hill, Broughton bridge resonance of marching in step"
ORIGIN = {
    "maker": "a duke, and there are about five of them, and it was one of the others",
    "today": "he is at the top, and it is very windy",
    "needs": "somebody to fight, or else his hat",
}
HILL, THEM, DRUM = W.TEAMS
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
    prof = [(-840, 800), (-600, 745), (-300, 655), (0, 545), (240, 465), (420, 385), (500, 300)]
    rad = lambda y: float(np.interp(y, [a for a, _ in prof], [b for _, b in prof]))
    turns = 3.0
    def way(v, off):                                                         # up one side of the road and down the other, wound round
        y = -760 + 1200 * v
        g = -math.pi / 2 + math.tau * turns * (v - 0.5)
        r = rad(y) + 62 + off
        return P(r * math.cos(g), y, r * math.sin(g)), P(math.cos(g), 0, math.sin(g)), P(-math.sin(g), 0.13, math.cos(g))
    N = 250
    for i in range(N):                                                       # there is a hill
        v = (i + 0.5) / N
        q0, o, t = way(v, 0)
        L = math.tau * turns * rad(q0[1]) / N * 1.18
        for j in range(4):
            q, o, t = way(v, -84 + 48 * j)
            fill(w, q, UP - t * 0.13, t, (45, 9, L * 0.92), W.BLUE if j == 3 else HILL, "the road", 424, 1172)
        for j in range(3):
            q, o, t = way(v, -110 + 8 * j)
            fill(w, q - UP * (40 + 56 * j), o + UP * 0.2, t, (52, 7, L * 0.92), W.BLUE if (i * 3 + j * 7) % 23 == 0 else HILL, "a hill", 424, 1172)
    def pawn(c, up, f, col, s, flag):
        side = np.cross(up, f)
        for e in (-1, 1):
            fill(w, c + side * 13 * s * e + f * 9 * s * e + up * 22 * s, f, up - f * 0.35 * e, (17 * s, 17 * s, 40 * s), W.BLUE, "ten thousand men", 424, 1172)
        fill(w, c + up * 66 * s, f, up, (48 * s, 26 * s, 44 * s), col, "ten thousand men", 424, 1172)
        fill(w, c + up * 100 * s, f, up, (24 * s, 24 * s, 20 * s), W.BLUE, "ten thousand men", 424, 1172)
        fill(w, c + up * 132 * s, f, up, (30 * s, 30 * s, 40 * s), DRUM, "ten thousand men", 424, 1172)
        fill(w, c + side * 36 * s + up * 104 * s, f, up - f * 0.15, (9 * s, 9 * s, 96 * s), W.BLUE, "ten thousand men", 424, 1172)
    M = 132                                                                  # and it is the same ones
    for i in range(M):
        v = 0.02 + 0.95 * (i + 0.5) / M
        for lane, way_ in ((-52, 1), (28, -1)):
            if lane > 0 and i % 2:
                continue
            q, o, t = way(v, lane)
            pawn(q + UP * 14, UP, t * way_, THEM, 0.78, False)
    top = P(0, 560, 0)
    for m in range(4):
        rr = 70 + 62 * m
        n = round(math.tau * rr / 56)
        for i in range(n):
            g = math.tau * i / n
            q = P(rr * math.cos(g), 552 - 0.0009 * rr * rr, rr * math.sin(g))
            fill(w, q, P(math.cos(g) * 0.3, 1, math.sin(g) * 0.3), P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.92, 20, 57), HILL, "the top", 424, 1172)
    man(w, P(-90, 566, -40), UP, W.unit(P(-0.3, 0, -1)), DRUM, 2.5, ((0.5, 1.2), (1.55, 0.2)), 0.35, part="the duke")          # and he looked at his map
    for i in range(4):
        for j in range(3):
            fill(w, P(-215 + 42 * i, 760 + 38 * j, -190 - 9 * (i % 2)), Z, UP, (39, 9, 35), W.BLUE if (i + j) % 2 else HILL, "his map", 424, 1172)
    fp = P(170, 580, 40)                                                     # and it was very windy
    for i in range(11):
        fill(w, fp + UP * 38 * i, Z, UP, (18, 18, 35), W.BLUE, "a flag", 424, 1172)
    for i in range(9):
        for j in range(5):
            q = fp + P(30 + 39 * i, 240 + 37 * j + 20 * math.sin(i * 0.9), 34 * math.sin(i * 0.8))
            fill(w, q, P(-0.6 * math.cos(i * 0.8), 0, 1), X + Z * 0.6 * math.cos(i * 0.8) + UP * 0.4 * math.cos(i * 0.9), (34, 10, 37), DRUM if j != 2 and i != 3 else W.BLUE, "a flag", 424, 1172)
    hc = P(560, 610, -330)                                                   # that is his hat
    for q in W.fibonacci(46):
        if q[1] > -0.2:
            fill(w, hc + q * P(66, 78, 66), q, W.tangent_pair(q)[0], (34, 12, 34), DRUM, "his hat", 424, 1172)
    for i in range(17):
        g = math.tau * i / 17
        fill(w, hc + P(104 * math.cos(g), -14 + 40 * abs(math.cos(g)), 74 * math.sin(g)), P(math.cos(g) * 0.4, 1, math.sin(g)), P(-math.sin(g), 0, math.cos(g)), (46, 12, 31), W.BLUE, "his hat", 424, 1172)
    for k in range(3):                                                       # and there are the drums
        g = -math.pi / 2 + (-0.5 + 0.5 * k)
        c = P(860 * math.cos(g), -640, 860 * math.sin(g))
        f = W.unit(P(-math.cos(g) * 0.2, 0, -1))
        man(w, c - UP * 120, UP, f, THEM, 1.7, ((0.8, 1.2), (0.8, 1.2)), 0.35, hat=True, part="the drummers")
        for m in range(3):
            ring(w, c + f * 96 + UP * (24 + 32 * m), UP, 64, 12, (16, 30), W.BLUE if m != 1 else DRUM, "a drum")
        for i in range(-1, 2):
            fill(w, c + f * 96 + UP * 104 + X * 38 * i, UP, Z, (36, 10, 96), W.BLUE, "a drum", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the duke", "limb", "his map", "his hat", "a flag", "a drum", "the drummers", "ten thousand men", "the top", "the road", "a hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 100, -1168], [0, 0, 0], 124),
    "road": eye([-560, -60, -1010], [0, -160, -500], 100),
    "top": eye([-420, 900, -560], [0, 660, 0], 96),
    "side": eye([1090, 200, -260], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Stonehead", "membrane": "Whatkeptyou", "cytoplasm": ("Pawn", "even"), "sky": "Lowpass"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Beetle", "Time", 3), ("Ant", "Mass", 4))]
HIVES = []
