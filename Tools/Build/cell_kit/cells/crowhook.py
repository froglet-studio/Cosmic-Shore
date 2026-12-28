"""A crow leaning into a glass tube with a bent piece of wire, and the core is the little bucket at the bottom.

Nobody had given her a hook.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crowhook"
SEED = 1444
NAME = "Nobody Had Given Her a Hook"
DESCRIPTION = "There were two bits of wire on the table, a hooked one and a straight one, and there was a small bucket with some meat in it down a tube. It was to see which one she'd pick. Then the other crow flew off with the hooked one. So she had a go with the straight one. It doesn't work, a straight one. She stopped, and she took it over to where some sticky tape was, and jammed the end in, and pulled, and it came out bent, and she went back and got the bucket. It was a Tuesday. Nobody'd ever shown her wire, it doesn't grow where she's from. They wrote it down and looked at each other. They did it again and she did it again, nine times out of ten, and once she just picked up the whole tube and shook it."
SUBJECT = "A New Caledonian crow bending wire into a hook tool (Betty)."
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Itisallintheneck", "cytoplasm": ("Fixings", "even"), "sky": "Beingreasonable"}
ORIGIN = {
    "maker": "living crows, and something worth fishing for",
    "today": "a hook, made on purpose by somebody with no hands",
    "needs": "a glass tube with a lunch in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WIRE, TUBE, CROW = W.TEAMS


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


def crow(w):
    P = curve([at(-860, 560, -20), at(-660, 680, -10), at(-360, 770, 0), at(-60, 820, 20), at(180, 830, 50)], 700, 960, 23); tube_(w, P, [(0, 60), (0.25, 104), (0.6, 138), (0.85, 118), (1, 84)], "crow", 34, 11, lambda t, f, i, q: W.BLUE if i % 6 == 5 else CROW, Z)
    N = curve([P[-1], at(360, 850, 120), at(500, 850, 190)], 640, 1000, 22); tube_(w, N, [(0, 84), (1, 76)], "neck", 30, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else CROW, Z)
    c = N[-1] + at(70, -40, 40); f = W.unit(at(0.22, -0.92, 0.30)); s = W.unit(np.cross(f, X)); u = np.cross(s, f); u = u if u @ X > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (96, 98, 108), 116, (29, 16, 29), lambda i, d: W.BLUE if i % 12 == 0 else CROW)
    w.part = "bill"; B0 = [hold(c + f * (106 + 20 * i) - u * 0.5 * i * i, 474, 1140) for i in range(9)]; w.rod(B0, 62, 58, 20, lambda i, *_: W.BLUE if i == 3 else CROW, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.88 + f * 0.36 + u * 0.12) * 106; d = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), d, f, (34, 22, 34), WIRE); w.plate(hold(e + d * 18, 474, 1145), d, f, (18, 18, 18), W.BLUE)
        for j in range(7):
            w.part = "wing"; V = [at(60 - 27 * i, 850 - 25 * j - 7 * i, m * (140 + 8 * math.sin(0.2 * i) - 6 * j)) for i in range(36 - 3 * j)]; w.rod([hold(v, 474, 1130) for v in V], 25, 13, 27, lambda i, *_, j=j: W.BLUE if i % 9 == 8 else CROW, normal=Z)
        leg_(w, [at(-60 + 50 * m, 700, 60 * m), at(-120 + 130 * m, 600, 90 * m), at(-160 + 330 * m, 560, 60 * m)], [(0, 52), (0.5, 26), (1, 24)], "leg", CROW, WIRE, 22, 13)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([hold(P[0] + at(-30 - 24 * i, 6 - 13 * i, 16 * j + 2 * i * j), 474, 1125) for i in range(11)], 30, 13, 24, lambda i, *_: W.BLUE if i == 10 else CROW, normal=Y)
    return B0[-1]


def wire(w, b):
    """Straight, as far as the end, and then not."""
    K = curve([b + at(-20, 80, 0), b, at(580, 200, 330), at(520, -120, 350), at(490, -420, 330), at(380, -560, 280), at(240, -540, 270), at(200, -440, 300)], 474, 1000, 17); w.part = "wire"; w.rod([hold(v, 474, 1130) for v in K], 30, 30, 17, lambda i, *_: W.BLUE if i % 9 == 8 else WIRE)
    H = [at(490 * math.cos(a), 490 * math.sin(a), 130) for a in np.linspace(math.pi * 1.04, math.pi * 1.96, 72)]; w.part = "handle"; w.rod(H, 28, 28, 21, lambda i, *_: W.BLUE if i % 8 == 7 else WIRE)


def tube(w):
    for i in range(40):                                                    # glass, so mostly not there
        a = i / 40 * math.tau; V = [at(660 * math.cos(a), 290 - 25 * k, 620 * math.sin(a)) for k in range(44)]; V = [v for v in V if 480 < np.linalg.norm(v) < 1110]
        if i % 2 == 0 and not (math.sin(a) > 0.55 and abs(math.cos(a)) < 0.75):
            w.part = "tube"; w.rod(V, 15, 8, 25, lambda k, *_: W.BLUE if k % 13 == 12 else TUBE, normal=at(math.cos(a), 0, math.sin(a)))
    for y, th in ((300, 34), (60, 14), (-200, 14), (-450, 14), (-700, 34)):
        for i in range(76):
            a = i / 76 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "tube ring"; w.plate(hold(at(672 * math.cos(a), y, 632 * math.sin(a)), 474, 1110), o, Y, (49, 8, th), W.BLUE if i % 12 == 0 else TUBE)
    for i in range(150):                                                   # the table
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 150); p = at(r * math.cos(a), -800 - 0.00008 * r * r, r * math.sin(a)); w.part = "table"
        if np.linalg.norm(p) < 1105:
            w.plate(p, Y, X, (96, 6, 50), W.BLUE if i % 9 == 0 else TUBE)
    for i in range(34):                                                    # the sticky tape, off to one side
        a = i / 34 * math.tau; w.part = "tape"
        for j in range(3):
            p = at(-830 + 84 * math.cos(a), -420 + 84 * math.sin(a), 190 + 24 * j); w.plate(hold(p, 474, 1130), at(math.cos(a), math.sin(a), 0), Z, (15, 18, 22), WIRE)


def build(w):
    b = crow(w)
    wire(w, b)
    tube(w)
    B.first(w, "eye", "bill", "wire", "handle", "head", "neck", "leg", "tail", "wing", "crow", "tape", "tube ring", "tube", "table")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 520, 940).tolist(), "target": at(590, 560, 160).tolist(), "fov": 74},
    "hook": {"pos": at(420, -420, 1020).tolist(), "target": at(360, -470, 300).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []
