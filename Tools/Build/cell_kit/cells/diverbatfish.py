"""A batfish that's come along on the dive, right behind him, and the core's his light.

It's not after anything. It likes to come.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "diverbatfish"
SEED = 2074
NAME = "He Has Been Told Not to Give It a Name"
DESCRIPTION = "A batfish that's come along on the dive, and the core's his light. It meets him at the ladder. He's told them, he's said there's one that comes with me, and they've said yes, all right. And it's as big as a tea tray and it's as thin as a letter. And he goes round the wreck and it goes round the wreck. He looks in a hole, and it has a look in the hole. He's stopped to do his strap up, and it's stopped. And he's put his thumb up, which means going up. And it's come up with him as far as it can. And it waits there under the boat. And he's not supposed to call it anything. It's called Brian."
SUBJECT = "A longfin batfish (Platax) following a scuba diver like a dog."
PARTS = {"nucleus": "Koi", "membrane": "Pleasedonottouchhim", "cytoplasm": ("Bubbles", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living batfish with nothing else on",
    "today": "a diver who isn't meant to call it Brian",
    "needs": "a wreck by a dive boat's ladder",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DIVER, WRECK, BATFISH = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def ro_(w, tag, c, o, u, r, n, wide, th, C):
    """a flat ring of n plates that looks along o"""
    g = W.unit(np.cross(u, o)); h = np.cross(o, g); w.part = tag
    for i in range(n):
        a = i / n * math.tau; v = g * math.cos(a) + h * math.sin(a); w.plate(c + v * r, o, v, (math.tau * r / n * 0.9, th, wide), C(i) if callable(C) else C)


def sea_(w, y, C, tag, th=26, amp=30):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, y + amp * math.sin(i * 0.8 + j * 0.7), 110 * j); w.part = tag
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.008 * amp * math.cos(i * 0.8 + j * 0.7)), X, (106, th, 106), W.BLUE if (2 * i + j) % 7 == 0 else C)

def ear_(w, c, s, u, f, x, y, L, wide, lean, C, tag="ear", n=5, inside=None):
    """two ears that stand up: x and y where on the head, L how long, lean how far out"""
    for m in (-1, 1):
        d = W.unit(u + s * m * lean); w.part = tag; rd(w, [c + s * m * x + u * y + d * L * k / (n - 1) for k in range(n)], wide, 26, L / n * 1.1, lambda k, *_: W.BLUE if k in (1, 2) else C, taper=lambda t: 1.15 - 0.75 * t, normal=f)



def fish(w):
    """it's as thin as a letter"""
    c = at(770, 190, 40); a = W.unit(at(-1, 0, 0.12)); n = W.unit(np.cross(a, Y)); n = n if n @ Z > 0 else -n
    for i in range(-9, 10):                                                # one big flat disc, and it stands on its edge
        for j in range(-15, 16):
            x = i / 7.2; y = j / 7.2; r = math.hypot(x, y); fin = 0
            if r > 1:                                                      # and it's got a sail top and bottom
                sw = (-x - 0.10) / 0.62; top = 1.0 + 0.95 * max(0, 1 - (sw - 0.42) ** 2 * 5)
                if not (abs(y) < top and -0.75 < x < 0.36 and abs(y) > 0.7):
                    continue
                fin = 1
            p = c + a * 40 * i + Y * 40 * j - n * (26 * r * r if r < 1 else 26)
            if not 470 < np.linalg.norm(p) < 1120:
                continue
            w.part = "fin" if fin else "side"; band = abs(x - 0.62) < 0.09 or abs(x - 0.16) < 0.08; w.plate(p, n, Y, (36, 36, 36), DIVER if band and not fin else W.BLUE if fin and (i + j) % 5 == 0 or band else BATFISH)
    e = c + a * 40 * 4.4 + Y * 40 * 1.6; eye_(w, e + n * 22, n, Y, 40, DIVER)
    for k in range(4):
        w.part = "lips"; w.plate(c + a * (40 * 7.4 + 12 * (k % 2)) + Y * (-40 + 24 * k) + n * 10, a, Y, (30, 40, 21), W.BLUE)
    for m in (-1, 1):
        w.part = "tail"
        for k in range(6):
            for g in range(3):
                p = c - a * (292 + 36 * g) + Y * m * (18 + 30 * k + 3 * g * k)
                if np.linalg.norm(p) < 1120:
                    w.plate(p, n, a, (27, 34, 32), W.BLUE if g == 2 else BATFISH)


def diver(w):
    """he's stopped to do his strap up"""
    B_ = curve([at(-560, 690, 120), at(-700, 470, 60), at(-790, 230, -20)], 560, 1050, 18); tube_(w, B_, [(0, 96), (0.5, 116), (1, 92)], "suit", 42, 19, lambda t, a, i, q: W.BLUE if i % 8 == 4 else DIVER, Z)
    c = at(-440, 800, 200); f = W.unit(at(0.72, -0.40, 0.60)); s, u = hd(w, c, f, (92, 100, 96), 110, (32, 27, 32), lambda i, d: DIVER)
    for i in range(18):
        t = i / 18 * math.tau; w.part = "mask"; o = s * math.cos(t) * 1.3 + u * math.sin(t); w.plate(c + f * 88 + o * 50 + u * 18, f, W.unit(o), (26, 34, 26), W.BLUE)
    w.part = "regulator"; w.plate(c + f * 118 - u * 48, f, u, (56, 54, 44), WRECK)
    T = curve([at(-650, 720, -110), at(-790, 480, -150), at(-860, 300, -190)], 600, 1080, 18); tube_(w, T, [(0, 50), (0.2, 76), (1, 76)], "tank", 36, 26, lambda t, a, i, q: W.BLUE if t < 0.2 or i % 6 == 5 else WRECK, Z)
    for P in ([at(-500, 640, 200), at(-330, 560, 330), at(-190, 440, 390)], [at(-640, 560, 160), at(-600, 380, 330), at(-420, 280, 440)]):   # his light
        L = curve(P, 540, 960, 17); tube_(w, L, [(0, 52), (1, 36)], "arm", 28, 22, lambda t, a, i, q: W.BLUE if t > 0.85 else DIVER, Z)
    for z, dx in ((90, 0), (-90, -40)):
        L = curve([at(-780, 220, z), at(-860 + dx, -20, z + 30), at(-780 + dx, -250, z + 60)], 560, 1080, 18); tube_(w, L, [(0, 72), (1, 42)], "leg", 34, 20, lambda t, a, i, q: DIVER, X); g = L[-1]
        for k in range(1, 7):
            for j in (-1, 0, 1):
                w.part = "flipper"; p = g + at(12 * k + 30 * j * (0.7 + 0.12 * k), -34 * k, 6 * k)
                if np.linalg.norm(p) < 1120:
                    w.plate(p, Z, Y, (28 + 2 * k, 32, 32), W.BLUE if j == 0 else WRECK)
    for i in range(34):                                                    # which means going up
        a = i * 1.9; h = i / 34; p = at(-380 + 130 * math.sin(a) * (0.3 + h), 890 + 190 * h, 220 - 160 * h + 60 * math.cos(a)); w.part = "bubble"
        if np.linalg.norm(p) < 1120:
            w.plate(p, Z, Y, (20 + 14 * (i % 3), 24, 20 + 14 * (i % 3)), W.BLUE if i % 3 else DIVER)


def wreck(w):
    for k in range(15):                                                    # he looks in a hole, and it has a look in the hole
        z = 640 - 92 * k; hw = 470 * math.sin(math.pi * min(1, (k + 1.6) / 9)) if k < 7 else 470
        for g in range(-6, 7):
            b = g / 6 * 1.15; p = at(hw * math.sin(b), -400 - 250 * math.cos(b) - 6 * k, z); w.part = "hull"
            if 500 < np.linalg.norm(p) < 1120 and not (abs(k - 8) < 2 and 1 < g < 5) and (k * 7 + g * 5) % 13:
                w.plate(p, W.unit(at(math.sin(b), -math.cos(b) * 1.4, 0)), Z, (82, 13, 84), W.BLUE if g in (-6, 6) or (k + g) % 9 == 0 else WRECK)
    for q in range(12):
        a = q * W.GOLDEN; R = 640 + 220 * ((q * 0.7549) % 1); p0 = at(R * math.cos(a), -760 + 60 * (q % 2), R * math.sin(a)); w.part = "weed"; rd(w, [p for p in [p0 + at(20 * math.sin(k + q), 52 * k, 14 * math.cos(k)) for k in range(4 + q % 3)] if 560 < np.linalg.norm(p) < 1110], 34, 26, 50, lambda k, *_: W.BLUE if k % 3 == 2 else WRECK)


def build(w):
    fish(w)
    diver(w)
    wreck(w)
    big_(w, at(-440, 800, 200), 1.2, "head", "mask", "regulator")
    B.first(w, "eye", "lips", "mask", "regulator", "head", "arm", "bubble", "suit", "tank", "leg", "flipper", "side", "fin", "tail", "hull", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 420, 1440).tolist(), "target": at(40, 240, -100).tolist(), "fov": 78},
    "diver": {"pos": at(-1000, 420, 1040).tolist(), "target": at(-160, 220, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Squid", "Time"), ("Krill", "Charge"), ("Crab", "Space"))]
HIVES = []
