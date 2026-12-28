"""It is a lid with a lot of buttons, and they all have to go down at once.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fivelittledoors"
SEED = 3016
NAME = "She Has Got the Wrong Glasses On"
DESCRIPTION = "The letters come down the wire, only they are not letters, they are five little yes or noes. Yes, no, no, yes, yes. And there is a typewriter, and there is nobody at it. And it starts! All by itself. It goes ching, chugga chugga chugga, and the paper comes up, and it says something, and it was somebody in Leeds who said it. Just now. You can see it coming out. And if you are in the room then you all go and stand round it. And the bell means look. If there is one bell then it is the football. And ten bells is the most, and that is only for when it is the king, or a war. And my nan worked in there, and one day it did ten, and nobody moved. She said that the noise was the thing. There were sixty of them all in one room, all talking, and nobody's mouth was open. And there was a tape with holes in. When they were bored they learnt to read the holes. And at Christmas they made it do a picture of a lady out of only full stops."
SUBJECT = "a teleprinter typing by itself in a newsroom, five unit code, punched paper tape, ten bells, telex"
ORIGIN = {
    "maker": "somebody in Leeds, just now",
    "today": "ten bells, and nobody has moved",
    "needs": "to say who it was",
}
MACHINE, TAPE, INK = W.TEAMS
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

FONT = {"L": ("#..", "#..", "#..", "#..", "###"), "E": ("###", "#..", "##.", "#..", "###"), "D": ("##.", "#.#", "#.#", "#.#", "##."), "S": ("###", "#..", "###", "..#", "###"), "H": ("#.#", "#.#", "###", "#.#", "#.#"),
        "I": ("###", ".#.", ".#.", ".#.", "###"), "T": ("###", ".#.", ".#.", ".#.", ".#."), "K": ("#.#", "#.#", "##.", "#.#", "#.#"), "N": ("#.#", "###", "###", "###", "#.#"), "G": ("###", "#..", "#.#", "#.#", "###"), ":": ("...", ".#.", "...", ".#.", "...")}
FIVE = {"T": 16, "H": 5, "E": 1, "K": 15, "I": 6, "N": 12, "G": 26, "S": 20, " ": 4, "O": 24, "M": 28, "B": 25, "A": 3}

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    said = "THE KING IS IN THE BATH THE KING IS IN THE BATH "
    turns, n = 0.93, 92
    def way(t):
        g = -math.pi / 2 + 0.10 + math.tau * turns * t
        r = 560 + 200 * t
        return P(r * math.cos(g), -440 + 860 * t ** 2.6 + 24 * math.sin(3 * g), r * math.sin(g))
    for k in range(n):                                                       # there is a tape with holes in, and she can read the holes
        t = (k + 0.5) / n
        c = way(t)
        a = W.unit(way(t + 0.002) - way(t - 0.002))
        o = W.unit(c * P(1, 0, 1))
        o = W.unit(o - a * (o @ a))
        up = np.cross(a, o)
        up = up if up[1] > 0 else -up
        long = np.linalg.norm(way(t + 0.5 / n) - way(t - 0.5 / n))
        code = FIVE.get(said[(k // 2) % len(said)], 9)
        for j in range(13):
            bit = (j - 1) // 2
            hole = k % 2 == 0 and j % 2 == 1 and 0 <= bit < 5 and code >> bit & 1
            if hole:
                continue
            fill(w, c + up * 25 * (j - 6), o, a, (23.5, 11, long * 0.95), W.BLUE if j in (0, 12) else TAPE, "tape", 424, 1172)
    for i in range(-10, 11):                                                 # and the paper comes up, all by itself
        for j in range(14):
            y = 430 + 50 * j
            z = 330 + 90 * math.sin(j / 13 * 1.6) - 20 * j
            fill(w, P(50 * i, y, z), P(0, 0.25, -1), X, (48, 11, 47), TAPE if abs(i) == 10 and j % 2 else W.BLUE, "paper", 424, 1172)
    def say(word, x0, y0, d, z):
        for q, ch in enumerate(word):
            if ch == " ":
                continue
            for r, row in enumerate(FONT[ch]):
                for c, dot in enumerate(row):
                    if dot == "#":
                        y = y0 - d * r
                        j = (y - 430) / 50
                        fill(w, P(x0 + (4 * q + c) * d, y, 330 + 90 * math.sin(j / 13 * 1.6) - 20 * j - 34), Z, UP, (d * 0.94, 20, d * 0.94), INK, "just now", 424, 1172)
    say("LEEDS:", -390, 1040, 34, 0)
    say("ITS THE", -440, 850, 33, 0)
    say("KING", -270, 660, 34, 0)
    for i in range(-14, 15):                                                 # the roller, and it goes ching
        for q in range(10):
            g = math.tau * q / 10
            fill(w, P(50 * i, 400 + 72 * math.sin(g), 230 + 72 * math.cos(g)), P(0, math.sin(g), math.cos(g)), X, (43, 15, 47), W.BLUE if abs(i) in (12, 14) else MACHINE, "roller", 424, 1172)
    for e in (-1, 1):                                                        # it has got its lid off
        for i in range(17):
            for j in range(13):
                z, y = -420 + 55 * i, -700 + 55 * j + 0
                if j > 5 + 0.45 * i:
                    continue
                fill(w, P(800 * e, y, z), X, UP, (52, 11, 52), W.BLUE if j == int(5 + 0.45 * i) or i in (0, 16) else MACHINE, "case", 424, 1172)
    for i in range(-14, 15):
        for j in range(17):
            fill(w, P(55 * i, -716, -430 + 55 * j), UP, X, (52, 11, 52), MACHINE if (i + j) % 4 else W.BLUE, "case", 424, 1172)
        for j in range(5):
            fill(w, P(55 * i, -690 + 52 * j, 470), Z, UP, (52, 10, 48), MACHINE, "case", 424, 1172)
    for r in range(4):                                                       # and there is nobody at it
        for i in range(10):
            x = -430 + 96 * i + 26 * r
            y = -640 + 74 * (3 - r) * 0.8
            z = -900 + 84 * (3 - r)
            down = (i * 7 + r * 3) % 11 == 0
            c = P(x, y - (34 if down else 0), z)
            for m in range(2):
                ring(w, c + UP * 9 * m, UP, 33 - 2 * m, 9, (13, 24), INK if down else MACHINE, "keys")
            fill(w, c + UP * 14, UP, X, (30, 13, 30), INK if down else W.BLUE, "keys", 424, 1172)
            for m in range(3):
                fill(w, c - UP * (26 + 32 * m) + Z * 13 * m, Z, UP, (13, 13, 29), W.BLUE, "keys", 424, 1172)
    for k in range(34):                                                      # the little arms all jump up at the paper
        g = math.pi * (k + 0.5) / 34
        jump = k in (9, 16, 24)
        a = P(470 * math.cos(g), -470, -60 - 300 * math.sin(g))
        b = P(450 * math.cos(g), -350, -120 - 340 * math.sin(g)) if not jump else P(330 * math.cos(g), 300, -380)
        a = a * max(1, 470 / np.linalg.norm(a))
        b = b * max(1, 480 / np.linalg.norm(b))
        m = 4 if not jump else 16
        for i in range(m):
            q = a + (b - a) * (i + 0.5) / m
            if jump:
                q = q * max(1, 462 / np.linalg.norm(q))
            fill(w, q, Z, b - a, (15, 15, np.linalg.norm(b - a) / m * 0.9), INK if jump else W.BLUE, "arms of it", 424, 1172)
        fill(w, b, W.unit(b), UP, (38, 26, 38), INK, "arms of it", 424, 1172)
    for k in range(10):                                                      # ten bells is the most
        g = math.pi * (k + 0.5) / 10
        c = P(900 * math.cos(g), 330 + 430 * math.sin(g), -200 + 0 * k)
        for m in range(5):
            ring(w, c + UP * (40 - 22 * m), UP, (22, 42, 50, 56, 68)[m], 6 + m * 2, (13, 21), INK if m < 4 else W.BLUE, "bells")
        fill(w, c - UP * 72, UP, X, (22, 24, 22), MACHINE, "bells", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "just now", "bells", "keys", "arms of it", "roller", "tape", "paper", "case")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-100, 260, -1140], [0, 60, 0], 116),
    "tape": eye([-980, 120, -460], [0, 0, 0], 104),
    "keys": eye([260, -200, -1130], [0, -330, -300], 98),
    "paper": eye([160, 930, -640], [0, 640, 200], 100),
}
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Thebottomline", "cytoplasm": ("Hemming", "even"), "sky": "Seamstress"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
