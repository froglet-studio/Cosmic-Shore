"""A post box with its front open and the core in it, and three snails who've come for the letters.

They only eat the ones with nice glue.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "snailpost"
SEED = 1866
NAME = "They Have Eaten a Birthday Card"
DESCRIPTION = "There's a village in Norfolk and they weren't getting their letters. And they were getting some of them, but they'd got holes in. And there's a woman had a birthday card with the bottom half gone. She doesn't know who it's from. It's just got, all my, and then it stops. And they've all been looking at the postman. And he's opened the box up one morning and there's snails in it. There's eleven of them. They get in at the slot when it's wet. They're after the glue, but they have the paper as well. They're partial to a stamp. And he's took them out and put them over the hedge, and they were back by the Thursday. They've been posted. So he's put a brush across the slot, like you'd have on a front door. And there's a notice on it, and it says, please push your letters right down, snails. And they've had the corner off that."
SUBJECT = "snails eating the letters inside a village post box in Norfolk, stamps and envelope glue"
PARTS = {"nucleus": "Nautilus", "membrane": "Roots", "cytoplasm": ("Rain", "even"), "sky": "Murk"}
ORIGIN = {
    "maker": "three living snails who are partial to a stamp",
    "today": "somebody whose card stops half way through",
    "needs": "a post box in Norfolk, on a wet week",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POSTBOX, LETTERS, SNAILS = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)



def snail(w, b, n, d, k):
    """b where its foot is, n off the wall, d the way it's going"""
    s = W.unit(np.cross(n, d))
    F = [b + d * x * k + n * (30 * k + 26 * k * (abs(x) > 190)) for x in range(-280, 300, 20)]; tube_(w, W.resample(np.array(F), 18), [(0, 26 * k), (0.4, 78 * k), (0.8, 74 * k), (1, 54 * k)], "foot", 32, 34, lambda t, a, i, q: W.BLUE if i % 3 == 0 else SNAILS, n)
    c = b + n * 176 * k - d * 40 * k                                       # and its house on its back
    for q in range(150):
        t = q / 149; a = 5.0 * math.pi * t; R = (178 - 150 * t) * k; o = d * math.cos(a) + n * math.sin(a); r = max(26 * k, 0.36 * R)
        for j in range(7):
            e = (j - 3) / 3 * 1.35; p = c + o * (R - r * 0.35) + (o * math.cos(e) + s * math.sin(e)) * r + s * 60 * k * t; w.part = "shell"
            if q % 3 == 0:
                w.plate(p, W.unit(o * math.cos(e) + s * math.sin(e)), W.unit(-d * math.sin(a) + n * math.cos(a)), (max(24, r * 0.40), 44, max(24, R * 0.30)), W.BLUE if j in (1, 5) else SNAILS)
    for m in (-1, 1):
        h = b + d * 300 * k + n * 70 * k; H = [h + s * m * (22 + 13 * j) * k + n * 34 * j * k + d * 22 * j * k for j in range(6)]; w.part = "horn"; rd(w, [p for p in H if np.linalg.norm(p) < 1110], 24, 36, 34, SNAILS); lump(w, H[-1] + n * 30 * k, s, d, n, (30, 30, 30), 8, 24, lambda i, g: W.BLUE, "eyeball", 30)


def box(w):
    prof = [(-640, 560), (-560, 540)] + [(-460 + 100 * k, 520) for k in range(11)]
    for g, (y, R) in enumerate(prof):
        n = int(math.tau * R / 82)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a)
            if o @ Z > 0.50 and -420 < y < 380:                             # he's opened the box up
                continue
            w.part = "side"; p = o * R + Y * y
            if np.linalg.norm(p) > 500:
                w.plate(p, o, Y, (math.tau * R / n * 0.9, 11, 94), W.BLUE if g == 1 or (g > 1 and i % 9 == 0) else POSTBOX)
    for j in range(6):                                                     # its cap
        R = (590, 550, 460, 340, 210, 90)[j]; y = (590, 650, 695, 725, 742, 752)[j]; n = max(6, int(math.tau * R / 92))
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "cap"; w.plate(o * R + Y * y, W.unit(Y + o * (0.9 if j < 2 else 0.35)), o, (math.tau * R / n * 0.9, 18, 96), W.BLUE if j == 0 else POSTBOX)
    for i in range(9):                                                     # they get in at the slot
        w.part = "slot"; q = (i - 4) / 4 * 0.42; o = X * math.sin(q) + Z * math.cos(q)
        for t in (-1, 1):
            w.plate(o * 570 + Y * (450 + 40 * t), o, Y, (50, 40, 26), W.BLUE)
    for j in range(7):                                                     # the door, and what it says on it
        for i in range(8):
            p = at(-560, -340 + 100 * j, 420) + W.unit(at(-0.75, 0, 0.62)) * 58 * i; w.part = "door"
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(at(0.62, 0, 0.75)), Y, (54, 24, 94), W.BLUE if i in (0, 7) else POSTBOX)


def letter(w, p, n, u, k, q, tag="letter"):
    n = W.unit(n); u = W.unit(u - n * (u @ n)); s = W.unit(np.cross(u, n))
    for i in range(5):
        for j in range(3):
            if (i + 5 * j + q) % 15 in (3, 4, 9):                          # they'd got holes in
                continue
            w.part = tag; w.plate(p + s * 52 * (i - 2) * k + u * 52 * (j - 1) * k, n, u, (50 * k, 40, 50 * k), W.BLUE if i == 4 and j == 2 or (j == 1 and i in (1, 2)) else LETTERS)


def letters(w):
    for q in range(17):
        a = math.radians(20 + 140 * ((q * 0.618) % 1)); r = 620 + 26 * (q % 12); p = at(r * math.cos(a), -560 - 14 * (q % 5) + 0.10 * r, r * math.sin(a))
        letter(w, p, at(0.35 * math.sin(q * 2), 0.8, 0.5), at(math.cos(q), 0.2, math.sin(q)), 1.0, q)
    for q, (x, y, z) in enumerate(((-300, 20, 760), (380, -170, 780), (820, 330, 380), (-840, -470, 240), (640, -420, 600))):
        letter(w, at(x, y, z), at(-0.3 * np.sign(x), 0.1, 1), at(0.4 * math.sin(q * 2.2), 1, 0), 1.15, 3 * q)


def hedge(w):
    for q in range(120):
        a = q * W.GOLDEN; r = 600 + 400 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -760 + 40 * math.sin(q), r * math.sin(a)); w.part = "grass"
        if np.linalg.norm(p) < 1070:
            w.plate(p, W.unit(at(math.cos(a * 3), 0.4, math.sin(a * 3))), Y, (34, 20, 110), W.BLUE if q % 5 == 0 else POSTBOX)


def build(w):
    snail(w, at(40, 800, 90), W.unit(at(0.05, 0.62, 0.78)), W.unit(at(1, -0.10, 0.02)), 1.0)
    snail(w, at(590, 60, 330), W.unit(at(0.80, 0.05, 0.60)), W.unit(at(-0.10, 1, 0.05)), 0.92)
    snail(w, at(-500, -520, 560), W.unit(at(-0.30, 0.62, 0.72)), W.unit(at(0.95, 0.1, 0.25)), 0.86)
    box(w)
    letters(w)
    hedge(w)
    B.first(w, "eyeball", "horn", "shell", "foot", "letter", "slot", "door", "cap", "side", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "top": {"pos": at(260, 900, 1240).tolist(), "target": at(80, 700, 260).tolist(), "fov": 70},
    "letters": {"pos": at(-420, -60, 1300).tolist(), "target": at(-260, -380, 440).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Beetle", "Time"), ("Mouse", "Charge"), ("Swallow", "Space"))]
HIVES = []
