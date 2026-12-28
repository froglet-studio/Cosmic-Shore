"""It is a tree, and something very small has eaten all the middle of it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ninehundredholesinonebellows"
SEED = 3036
NAME = "Everybody Has Got to Breathe Out Together"
DESCRIPTION = "It is a pipe, but it is a tree. It is a tree that the ants had. They ate all the middle of it and they left the outside, because the outside tastes horrible, and then somebody came and knocked on it. And they knock on every single one until one of them says yes. And there is a bit of wax on the end for his mouth. And he puts it on the ground and he goes. It is one note! It is only one note. And there are about six animals in it. There is a kangaroo, going along, and there is a dog, and there is a bird who laughs. And he does not stop. He does not ever stop. I held my breath to see and I had to go and sit down. And he showed me. You fill up your cheeks like a hamster, and then you squeeze your cheeks, and you keep blowing with that. And while you are doing that, you have a little sniff. You breathe in and you breathe out at the same time. You can not! I said. And he said, you do it with water. And he gave me a straw. And it took me until Thursday. And there is somebody who snores next door to us, and he played it for a whole summer, and then he did not snore any more."
SUBJECT = "a didgeridoo, a eucalyptus trunk hollowed by termites, circular breathing, drone with animal calls, beeswax mouthpiece"
ORIGIN = {
    "maker": "some ants, who only like the middle",
    "today": "it is one note, and there are about six animals in it",
    "needs": "to breathe in and breathe out at the same time",
}
TREE, ANTS, ANIMALS = W.TEAMS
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


def pic(w, rows, c, ax, ay, size, key, part, thick=22):
    """A flat cut-out, from a picture made of letters. key says what colour each letter is."""
    n = np.cross(ax, ay)
    for r, row in enumerate(rows):
        for k, ch in enumerate(row):
            if ch in key:
                q = c + ax * (k - (len(row) - 1) / 2) * size + ay * ((len(rows) - 1) / 2 - r) * size
                fill(w, q, n, ay, (size * 0.92, thick, size * 0.92), key[ch], part, 424, 1172)


ROO = ["....a.a...........", "....aaa...........", "..aaaaa...........", "...aaaaa..........", ".....aaaaa........", "....aaaaaaa.......", "...a.aaaaaaaa.....", "..a..aaaaaaaaa....", ".....aaaaaaaaaa...", "......aaaaaaaaaa..", ".......aaa.aaaaaa.", "......aaa....aaaaa", ".....aa........aaa", "..aaaa...........a"]
DOG = ["..a.a.............", ".aaaa...........a.", "aaaaaa.........aa.", ".aaaaaaaaaaaaaaa..", "...aaaaaaaaaaaaa..", "...aaaaaaaaaaaaa..", "...aaa.....aaaaa..", "...a.a.....a..aa..", "..aa.a....aa...a.."]
BIRD = ["...aaaa........", ".aaaaaaa.......", "bbbbaaaaa......", "...aaaaaaaa....", "....aaaaaaaaa..", "....aaaaaaaaaaa", ".....aaaaaaa...", "......aa.a.....", "......bb.b....."]

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    A = W.unit(P(0.95, -0.30, 0))                                            # it is a pipe, but it is a tree
    B = P(-A[1], A[0], 0)
    if B[1] < 0:
        B = -B
    rad = lambda s: float(np.interp(s, [-900, -760, -480, -200, 200, 560, 900], [76, 88, 250, 505, 520, 560, 640]))
    m = 38
    for i in range(m):
        s = -890 + 1760 * (i + 0.5) / m
        r = rad(s)
        n = max(10, round(math.tau * r / 56))
        sl = (rad(s + 8) - rad(s - 8)) / 16
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = B * math.cos(g) - Z * math.sin(g)
            bump = 1 + 0.035 * math.sin(3 * g + s / 130)
            if -430 < s < 640 and math.sin(g) > 0.18 and math.cos(g) > -0.72 + 0.12 * math.sin(s / 60):               # they left the outside
                continue
            fill(w, A * s + o * r * bump, o - A * sl, A + o * sl, (math.tau * r / n * 0.92, 18, 1760 / m * 0.92), W.BLUE if i in (0, 5, 6, 37) or (k * 7 + i * 3) % 29 == 0 else TREE, "a tree", 424, 1172)
    for i in range(12):                                                      # there is a bit of wax on the end for his mouth
        g = math.tau * i / 12
        o = B * math.cos(g) + Z * math.sin(g)
        fill(w, A * -912 + o * 70, o, A, (32, 36, 34), W.BLUE, "wax", 424, 1172)
    for k in range(15):                                                      # it is a tree that the ants had
        g0 = math.pi * (1.02 + 0.075 * k * 0.9)
        for i in range(40):
            s = -400 + 26 * i
            if s > 620:
                continue
            g = g0 + 0.16 * math.sin(s / 90 + 2.1 * k)
            o = B * math.cos(g) - Z * math.sin(g)
            r = rad(s) - 46
            if (i + 3 * k) % 11 == 0:
                continue
            fill(w, A * s + o * r, o, A + np.cross(A, o) * 0.16 * r / 90 * math.cos(s / 90 + 2.1 * k), (17, 20, 24), ANTS if k % 3 else W.BLUE, "roads", 424, 1172)
    for k in range(64):                                                      # they ate all the middle of it
        s = -390 + 1000 * ((k * 0.7549) % 1)
        g = math.pi * (1.0 + 0.98 * ((k * 0.5698) % 1))
        o = B * math.cos(g) - Z * math.sin(g)
        r = rad(s) - 82
        q = A * s + o * r
        if np.linalg.norm(q) < 440:
            r = rad(s) - 60
            q = A * s + o * r
        d = W.unit(A * math.cos(k) + np.cross(A, o) * math.sin(k))
        for e, z in ((-1, 26), (0, 15), (1, 32)):
            fill(w, q + d * 25 * e, o, d, (z, 22, 23), W.BLUE if e == -1 else ANTS, "ants", 424, 1172)
    h = A * -1010 + B * 40                                                   # you fill up your cheeks like a hamster
    for q in W.fibonacci(130):
        fill(w, h + q * P(120, 140, 120), q, W.tangent_pair(q)[0], (41, 16, 41), ANTS, "him", 424, 1172)
    for e in (-1, 1):
        for q in W.fibonacci(26):
            fill(w, h + A * 62 + P(0, -52, 92 * e) + q * 58, q, W.tangent_pair(q)[0], (31, 14, 31), W.BLUE if e < 0 else ANTS, "him", 424, 1172)
    tube(w, [h + P(-10, -150, 0), h + P(60, -330, -30), h + P(190, -560, -40)], [74, 140, 160], ANTS, "him", 16, 46)
    for e in (-1, 1):
        a = h + P(110, -300, 110 * e - 30)
        tube(w, [a, a + P(170, -60, 46 * e), A * -640 + P(0, -120, 80 * e)], [44, 38, 34], ANTS, "him", 9, 36, lambda u, g: W.BLUE if u > 1.6 else ANTS)
    key = {"a": ANIMALS, "b": W.BLUE}                                        # there is a kangaroo, going along
    pic(w, ROO, P(250, 680, -430), X * -1 * 1.0, UP, 33, key, "the kangaroo", 30)
    pic(w, ROO, P(660, 610, -180), W.unit(P(-0.9, 0, 0.35)), UP, 26, key, "the kangaroo", 30)
    pic(w, DOG, P(-300, 850, -330), X * -1, UP, 28, key, "the dog", 30)      # and there is a dog
    pic(w, BIRD, P(-680, 760, 60), W.unit(P(-0.95, 0, -0.3)), UP, 29, key, "a bird who laughs", 30)
    for k in range(6):                                                       # and he does not stop. He does not ever stop
        s = 910 + 22 * k
        r = 560 - 84 * k
        n = round(math.tau * r / 54)
        for i in range(n):
            g = math.tau * i / n
            o = B * math.cos(g) + Z * math.sin(g)
            fill(w, A * (s - 40) + o * r, A, np.cross(A, o), (22, 18, math.tau * r / n * 0.86), ANIMALS if k % 2 else W.BLUE, "one note", 424, 1172)
    for i in range(-15, 16):                                                 # and he puts it on the ground
        for j in range(-14, 15):
            x, z = 58 * i, 58 * j
            y = -905 + 26 * math.sin(x / 170) * math.cos(z / 150)
            fill(w, P(x, y, z), UP, X, (55, 13, 55), W.BLUE if (i * 3 + j * 5) % 13 == 0 else ANIMALS, "ground", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wax", "ants", "roads", "him", "the kangaroo", "the dog", "a bird who laughs", "a tree", "one note", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1165], [0, 0, 0], 120),
    "ants": eye([240, 160, -900], [0, -160, 200], 96),
    "cheeks": eye([-900, 260, -700], [-760, 80, 0], 90),
    "end": eye([1040, 60, -500], [200, 0, 0], 104),
}
PARTS = {"nucleus": "Accordion", "membrane": "Geckos", "cytoplasm": ("Emmet", "even"), "sky": "Sundown"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ant", "Mass", 6), ("Moth", "Space", 3), ("Lantern", "Charge", 3))]
HIVES = []
