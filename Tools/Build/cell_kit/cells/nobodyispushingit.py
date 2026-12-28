"""Everybody has got one finger on it and nobody is pushing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyispushingit"
SEED = 3021
NAME = "It Can Not Spell Either"
DESCRIPTION = "It is a board, and it has got all of the letters on, and it says yes in one corner and no in the other corner, and at the bottom it says goodbye. And you turn off the big light. And there is a little table, with three legs, no bigger than a biscuit, and you all put one finger on it. And you all say, is there anybody there. And nothing. And then it goes. It goes! And everybody says, it is you, and everybody says, it is not. And nobody is lying. That is the thing. There was a man called Mister Faraday, and he put some bits of card under their fingers with soft glue in the middle, so that he could see who went first, the table or the hand. And it was the hands. All of them were pushing, and all of them thought that it was pulling them. It only takes a tiny bit each. So there really was somebody there. There were five. It said that my cousin would marry a B, O, G. And then her mum came in with the crisps and it never told us the rest."
SUBJECT = "a Ouija board, planchette under several fingertips, letters in an arc, yes and no, ideomotor effect, Faraday's table turning"
ORIGIN = {
    "maker": "five people, and every one of them says that it was not",
    "today": "it is on its way to the G",
    "needs": "somebody to come in with the crisps",
}
BOARD, HANDS, LETTERS = W.TEAMS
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

FONT = {"A": ".#.#.#####.##.#", "B": "##.#.###.#.###.", "C": ".###..#..#...##", "D": "##.#.##.##.###.", "E": "####..##.#..###", "F": "####..##.#..#..", "G": ".###..#.##.#.##", "H": "#.##.#####.##.#",
        "I": "###.#..#..#.###", "J": "..#..#..##.#.#.", "K": "#.##.###.#.##.#", "L": "#..#..#..#..###", "M": "#.#######.##.#.", "N": "##.#.##.##.##.#", "O": ".#.#.##.##.#.#.", "P": "##.#.###.#..#..", "Q": ".#.#.##.#.#...#",
        "R": "##.#.###.#.##.#", "S": ".###...#...###.", "T": "###.#..#..#..#.", "U": "#.##.##.##.####", "V": "#.##.##.##.#.#.", "W": "#.##.#######.#.", "X": "#.##.#.#.#.##.#", "Y": "#.##.#.#..#..#.", "Z": "###..#.#.#..###"}

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    def letter(ch, c, r, u, d, dom, part, thick=22):
        for k, dot in enumerate(FONT[ch]):
            if dot == "#":
                fill(w, c + r * d * (k % 3 - 1) + u * d * (2 - k // 3), np.cross(r, u), u, (d * 0.94, thick, d * 0.94), dom, part, 424, 1172)
    for a, word in enumerate(("ABCDEFGHIJKLM", "NOPQRSTUVWXYZ")):            # it has got all of the letters on
        for k, ch in enumerate(word):
            g = math.pi * (0.5 + 0.045) - (k - 6) * (0.262 if a == 0 else 0.300) - 0.045 * math.pi
            R = 850 if a == 0 else 590
            o = P(math.cos(g), math.sin(g), 0)
            r = P(math.sin(g), -math.cos(g), 0)
            lit = ch == "G"
            letter(ch, o * R - Z * (0 if a == 0 else 60), r, o, 33 if a == 0 else 29, LETTERS if not lit else W.BLUE, "letters", 26)
            if lit:
                for i in range(26):
                    h = math.tau * i / 26
                    fill(w, o * R + (r * math.cos(h) + o * math.sin(h)) * 116 - Z * 20, r * math.cos(h) + o * math.sin(h), Z, (22, 14, 34), LETTERS, "letters", 424, 1172)
    for word, x in (("YES", -1), ("NO", 1)):
        for k, ch in enumerate(word):
            letter(ch, P(x * 800 + 104 * (k - (len(word) - 1) / 2), -170, -330), X, UP, 30, LETTERS, "yes and no")
    A = 0.30                                                                 # and you turn off the big light
    N = P(0, math.cos(A), -math.sin(A))
    F = P(0, math.sin(A), math.cos(A))
    O = P(0, -640, -80)
    B = lambda x, z, y=0.0: O + X * x + F * z + N * y
    for i in range(-15, 16):
        for j in range(-11, 12):
            x, z = 60.0 * i, 60.0 * j
            if abs(i) > 13 and abs(j) > 9:
                continue
            rim = abs(i) == 15 or abs(j) == 11 or (abs(i) == 13 and abs(j) < 10) or (abs(j) == 9 and abs(i) < 14)
            fill(w, B(x, z), N, X, (56, 14, 56), W.BLUE if rim else BOARD, "board", 424, 1172)
    for k, ch in enumerate("GOODBYE"):                                       # and at the bottom it says goodbye
        letter(ch, B(108 * (k - 3), -470, 20), X, F, 29, LETTERS, "goodbye", 18)
    c0 = (40.0, -90.0)                                                       # there is a little table, no bigger than a biscuit
    for m in range(6):
        r = 96 + 38 * m
        n = round(math.tau * r / 40)
        for i in range(n):
            g = math.tau * i / n
            hr = 1.0 + 0.24 * math.cos(g - math.pi / 2) ** 3 * (m / 5)
            fill(w, B(c0[0] + r * hr * math.cos(g), c0[1] + r * hr * math.sin(g), 118), N, X * math.cos(g) + F * math.sin(g), (math.tau * r / n * 0.9, 22, 35), W.BLUE if m in (0, 5) else HANDS, "little table", 418, 1172)
    for k in range(3):
        g = math.pi / 2 + math.tau * k / 3
        for m in range(3):
            fill(w, B(c0[0] + 215 * math.cos(g), c0[1] + 215 * math.sin(g), 28 + 29 * m), X, N, (26, 26, 27), W.BLUE, "little table", 418, 1172)
    whose = (BOARD, HANDS, LETTERS, BOARD, HANDS)
    for k in range(5):                                                       # everybody has got one finger on it, and nobody is pushing
        g = -math.pi / 2 + (k - 2) * 0.86
        d = X * math.cos(g) + F * math.sin(g)
        s = np.cross(N, d)
        tip = B(c0[0], c0[1], 152) + d * 212
        j = lambda a, b, c=0.0: tip + d * a + N * b + s * c
        tube(w, [j(0, 0), j(62, 46), j(140, 60), j(226, 44)], [17, 22, 26, 30], whose[k], "fingers", 9, 30, lambda u, a: W.BLUE if u < 0.35 else whose[k])
        for q in range(3):                                                   # the other fingers are all folded up
            c = 48 * (q - 0.35) + 30
            tube(w, [j(232, 40, c), j(160, 66, c), j(142, 26, c), j(196, 6, c)], [27, 25, 22, 19], whose[k], "fingers", 8, 30)
        tube(w, [j(150, 0, -46), j(206, 10, -62), j(270, 24, -40)], [18, 22, 26], whose[k], "fingers", 8, 30)
        tube(w, [j(240, 30, 40), j(310, 20, 36), j(400, -4, 24), j(620, -30, 10)], [70, 74, 54, 64], whose[k], "hands", 11, 42, lambda u, a: W.BLUE if 1.9 < u < 2.25 else whose[k])
    for k in range(9):                                                       # is there anybody there?
        t = k / 8
        for i in range(22):
            g = math.tau * i / 22
            r = 520 + 20 * math.sin(4 * g + k)
            if abs(math.sin(g)) > 0.6 or (i + k) % 3 == 0:
                continue
            fill(w, P(r * math.cos(g), -380 + 74 * k, r * math.sin(g) * 1.0 + 60), P(math.cos(g), 0, math.sin(g)), P(-math.sin(g), 0.15, math.cos(g)), (17, 10, 84), W.BLUE, "anybody", 430, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "letters", "yes and no", "goodbye", "little table", "fingers", "hands", "anybody", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 180, -1150], [0, 0, 0], 116),
    "fingers": eye([420, 160, -1010], [40, -430, -200], 92),
    "above": eye([-420, 860, -640], [0, -300, 0], 104),
    "behind": eye([260, 330, 1100], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Steamroller", "membrane": "Watchers", "cytoplasm": ("Ghost", "even"), "sky": "Spooks"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 5), ("Lantern", "Charge", 3), ("Beetle", "Mass", 3))]
HIVES = []
