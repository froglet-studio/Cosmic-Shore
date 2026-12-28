"""A bat over a basketball hoop, and the core's the ball, and it's going in.

They've stopped the game. It hasn't.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bathoop"
SEED = 1658
NAME = "There Are Six on the Court"
DESCRIPTION = "It's the third quarter, there's eighteen thousand people, and there's a bat. It's come down off the roof for the moths, they've got very good lights. It goes the length of the court in about a second. And there's ten of the biggest men in the world, they're seven foot, and they've all sat down on the floor with their shirts over their heads. The referee's blown his whistle. He's blown it at the bat. They've turned the lights off, and that's worse. They've put the lights on. There's a mascot come out with a net, he can't see out of his head. And it's done another lap. It went through the hoop. It did, it went clean through, from underneath, and it's all gone up, everybody's on their feet. And there was one of them stood there, a tall thin one, and he just put his hand up as it went by. He'd got it. He walked off with it. He'd to have eleven injections. He got a bigger cheer than the winners."
SUBJECT = "A living bat flying round a basketball court and stopping the game."
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Itwasonlydamp", "cytoplasm": ("Bat", "propeller"), "sky": "Onlyuptoyourknees"}
ORIGIN = {
    "maker": "a living bat, and some very good lights",
    "today": "eighteen thousand people",
    "needs": "San Antonio, in the third quarter, at Halloween",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COURT, HOOP, BAT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def bat(w):
    P = curve([at(0, 610, 300), at(0, 720, 340), at(0, 800, 380)], 600, 900, 18); tube_(w, P, [(0, 58), (0.4, 104), (1, 86)], "bat", 30, 28, lambda t, f, i, q: W.BLUE if (i + 2 * q) % 6 == 0 else BAT, Z)
    c = at(0, 880, 420); f = W.unit(at(0, -0.30, 0.95)); s, u = hd(w, c, f, (96, 92, 90), 150, (30, 17, 30), lambda i, d: W.BLUE if i % 10 == 0 else BAT); w.part = "snout"; w.rod([c + f * (86 + 17 * i) - u * (18 + 3 * i) for i in range(3)], 62, 50, 17, lambda i, *_: HOOP if i == 2 else W.BLUE, normal=u); w.part = "tooth"
    for m in (-1, 1):
        w.plate(c + f * 108 - u * 62 + s * m * 17, f, u, (13, 14, 34), W.BLUE); eye_(w, c + s * m * 46 + u * 26 + f * 82, W.unit(f + s * m * 0.4), u, 38, HOOP); w.part = "ear"
        for i in range(6):
            for j in range(-1, 2):
                if abs(j) <= 2.1 * (1 - i / 6.5):
                    w.plate(hold(c + s * m * (64 + 13 * i) + u * (72 + 25 * i) + s * 31 * j, 500, 1132), f, u, (28, 18, 24), W.BLUE if j == 0 and i < 4 else BAT)
        A = [at(m * 90, 760, 330), at(m * 360, 900, 290), at(m * 620, 800, 260)]; w.part = "arm"; w.rod(list(curve(A, 640, 1080, 26)), 44, 40, 26, W.BLUE); h = A[-1]
        tips = [at(m * 1010, 380, 200), at(m * 860, 210, 210), at(m * 640, 240, 220), at(m * 420, 420, 250), at(m * 110, 590, 290)]; roots = [h, h, h, at(m * 480, 860, 275), at(m * 90, 730, 320)]
        for q in range(5):
            if q < 4:
                w.part = "finger"; n = int(np.linalg.norm(tips[q] - roots[q]) / 30); rd(w, [hold(roots[q] + (tips[q] - roots[q]) * (k + 0.5) / n + W.unit(at(m, 0.6, 0)) * 34 * math.sin(math.pi * (k + 0.5) / n), 500, 1112) for k in range(n)], 22, 26, 30, W.BLUE)
            if q == 4:
                continue
            for a in range(1, 8):                                          # and the skin between
                for b in range(1, 5):
                    t = a / 8 + 0.03; v = b / 5; P0 = roots[q] + (tips[q] - roots[q]) * t; P1 = roots[q + 1] + (tips[q + 1] - roots[q + 1]) * t; sag = 1 - 0.20 * math.sin(math.pi * v) * t; p = P0 + (P1 - P0) * v; p = roots[q] * (1 - sag) * 0.5 + p * (0.5 + 0.5 * sag); wd = np.linalg.norm(P1 - P0) / 5; ln = np.linalg.norm(tips[q] - roots[q]) / 8
                    if 492 < np.linalg.norm(p) < 1112 and wd > 9:
                        w.part = "skin"; w.plate(p - Z * 14, W.unit(Z + X * m * 0.1), W.unit(tips[q] - roots[q]), (wd * 0.90, 38, ln * 0.86), BAT)
        w.part = "foot"; rd(w, [at(m * (34 + 5 * i), 590 - 20 * i, 310 + 6 * i) for i in range(4)], 22, 22, 20, W.BLUE)


def court(w):
    n = 46
    for i in range(n):                                                     # the hoop
        a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "rim"
        for k in range(6):
            b = k / 6 * math.tau; v = o * (560 + 36 * math.cos(b)) + Y * (190 + 36 * math.sin(b)) + Z * 0; w.plate(v, W.unit(o * math.cos(b) + Y * math.sin(b)), np.cross(Y, o), (30, 20, math.tau * 560 / n * 0.88), HOOP if k % 3 else W.BLUE)
    for q in range(16):                                                    # and the net
        for m in (-1, 1):
            Q = []
            for k in range(17):
                t = k / 16; a = q / 16 * math.tau + m * t * 1.18; r = 560 - 20 * t + 70 * t * t * 0; Q.append(at(r * math.cos(a), 140 - 760 * t, r * math.sin(a)) * 1.0)
            w.part = "net"; rd(w, Q, 20, 18, 50, lambda k, *_: W.BLUE if k % 4 == 0 else HOOP)
    for i in range(-7, 8):                                                 # it's gone up to forty-one
        for j in range(8):
            p = at(82 * i, 160 + 82 * j, -650); w.part = "board"
            if 600 < np.linalg.norm(p) < 1106:
                e = abs(i) == 7 or j in (0, 7) or (abs(i) == 2 and 1 < j < 5) or (abs(i) < 2 and j in (1, 5)); w.plate(p, Z, Y, (77, 24, 77), W.BLUE if e else COURT)
    for i in range(-13, 14):
        for j in range(-4, 10):
            p = at(82 * i + 41 * (j % 2), -800, 82 * j); r = math.hypot(p @ X, (p @ Z) - 330); w.part = "floor"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (39, 9, 78), HOOP if 300 < r < 385 else W.BLUE if (i * 3 + j) % 7 == 0 else COURT); w.plate(p + Z * 41, Y, X, (39, 9, 78), HOOP if 300 < r < 385 else COURT)
    for q, x in enumerate((-700, -480, 500, 720)):                         # with their shirts over their heads
        h, s = man_(w, at(x, -780, 330 + 120 * (q % 2)), 190, W.unit(at(-np.sign(x) * 0.4, 0.9, 0.2)), COURT if q % 2 else HOOP, BAT, "man")
    for q in range(40):                                                    # eighteen thousand
        b = math.radians(200 + 140 * q / 39); p = at(1010 * math.cos(b), -300 + 60 * (q % 3), 930 * math.sin(b)); w.part = "crowd"
        if 700 < np.linalg.norm(p) < 1090:
            w.plate(p, W.unit(-p), Y, (54, 30, 70), W.BLUE if q % 3 == 0 else COURT); w.plate(p + Y * 62, W.unit(-p), Y, (34, 26, 38), HOOP)


def build(w):
    bat(w)
    court(w)
    B.first(w, "eye", "snout", "tooth", "ear", "head", "foot", "arm", "finger", "skin", "bat", "rim", "net", "manface", "man", "crowd", "board", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 860, 1240).tolist(), "target": at(0, 720, 300).tolist(), "fov": 82},
    "floor": {"pos": at(-520, -420, 1160).tolist(), "target": at(-300, -700, 300).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
