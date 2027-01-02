"""It is a clock and it is a candle and there are some nails in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itdropsoneontheplate"
SEED = 3043
NAME = "It Goes Ting and It Is Ten O'Clock"
DESCRIPTION = "It is only a candle. But she has stuck some nails in it, all the way up the side, and they are all the same distance. And she lights it. And you have to go to bed. And it burns, and it burns, and it gets down to a nail, and there is not any candle for it to be stuck in any more. So it falls off, and there is a tin plate, and it goes ting. And that is an hour! That is how you know, and you do not even have to open your eyes. And there was a king, a long time ago, and he was always late, and he had promised to do half of everything for God. And he did not know how much half was. So he got six candles, and they were all as fat as each other. But he lived in a tent, and there was a draught, and they went too fast, and it was bedtime at dinner. So he had an ox horn, and he scraped it until it was so thin that you could see through it, and he made it a little house. And that was the first lantern. It was only because he wanted to be on time. And I counted my ones. There were eight tings and then I missed some. And in the morning it is only a puddle, and all of the time is in it."
SUBJECT = "a candle clock with nails that drop on a metal plate, King Alfred's horn lantern"
ORIGIN = {
    "maker": "a king who was always late",
    "today": "it is just going to go ting",
    "needs": "a little house, because of the draught",
}
LANTERN, CANDLE, FLAME = W.TEAMS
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
    r0 = 268.0
    for j in range(12):                                                      # it is only a candle
        y = -905 + 42 * j
        n = 32
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            if y + 21 > -478 + 30 * math.sin(3 * g):
                continue
            fill(w, o * r0 + UP * y, o, UP, (math.tau * r0 / n * 0.92, 24, 39), W.BLUE if j % 4 == 0 else CANDLE, "the candle", 424, 1172)
    for r in (40, 100, 160, 220):
        n = round(math.tau * r / 50)
        for i in range(n):
            g = math.tau * i / n
            fill(w, P(r * math.cos(g), -492 - 0.0008 * r * r, r * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * r / n * 0.9, 13, 54), W.BLUE if r == 160 else CANDLE, "a puddle", 424, 1172)
    for k in range(9):                                                       # and all of the time is in it
        g = math.tau * k / 9 + 0.2
        o = P(math.cos(g), 0, math.sin(g))
        for i in range(3 + (k * 5) % 6):
            fill(w, o * (r0 + 24) + UP * (-505 - 34 * i), o, UP, (34 - 2 * i, 20, 33), W.BLUE, "drips", 424, 1172)
    for k in range(5):                                                       # she has stuck some nails in it, all the way up the side
        for e, g in enumerate((-math.pi / 2 - 0.95, -math.pi / 2 + 0.95, math.pi / 2)):
            o = P(math.cos(g), 0, math.sin(g))
            c = o * (r0 + 14) + UP * (-565 - 74 * k)
            for i in range(6):
                fill(w, c + o * (14 + 27 * i), UP, o, (15, 15, 25), LANTERN, "nails", 424, 1172)
            for q in range(2):
                fill(w, c + o * (180 + 10 * q), o, UP if q == 0 else np.cross(o, UP), (44, 11, 44), LANTERN, "nails", 424, 1172)
    for k, (x, y, z, a) in enumerate(((-330, -640, -330, 0.6), (380, -760, -300, 2.0), (-230, -850, -470, 1.2))):          # so it falls off
        d = P(math.cos(a), math.sin(a), 0.2)
        for i in range(6):
            fill(w, P(x, y, z) + d * 27 * (i - 2.5), Z, d, (15, 15, 25), LANTERN, "falling", 424, 1172)
        fill(w, P(x, y, z) + d * 88, d, Z, (46, 12, 46), W.BLUE, "falling", 424, 1172)
        for m in range(3):
            for e in (-1, 1):
                fill(w, P(x, y + 90 + 44 * m, z) + X * 34 * e, Z, UP, (8, 9, 34 - 6 * m), W.BLUE, "falling", 424, 1172)
    for r in range(8):                                                       # and there is a tin plate
        rr = 320 + 52 * r
        n = round(math.tau * rr / 56)
        for i in range(n):
            g = math.tau * i / n
            o = P(math.cos(g), 0, math.sin(g))
            fill(w, o * rr + UP * (-930 + (30 if r == 7 else 0)), UP - o * (0.8 if r == 7 else 0), o, (math.tau * rr / n * 0.92, 12, 49), W.BLUE if r in (2, 7) else LANTERN, "a tin plate", 424, 1172)
    tc = P(380, -905, -420)                                                  # and it goes ting
    for k in range(4):
        r = 60 + 62 * k
        n = round(math.tau * r / 34)
        for i in range(n):
            g = math.tau * i / n
            if (i + k) % 4 == 0:
                continue
            q = tc + P(r * math.cos(g), 24 + 34 * k, r * math.sin(g))
            fill(w, q, UP, P(-math.sin(g), 0, math.cos(g)), (11, 13, 27), FLAME if k % 2 == 0 else W.BLUE, "ting", 424, 1172)
    for k in range(26):                                                      # the middle of it is as hot as it gets
        g0 = math.tau * k / 26
        for i in range(27):
            u = i / 26
            y = -400 + 1180 * u
            r = 505 * math.sin(math.pi * (0.24 + 0.76 * u) ** 0.92) ** 0.9 * (1 - 0.12 * math.sin(5 * u + g0))
            g = g0 + 0.8 * u
            o = P(math.cos(g), 0, math.sin(g))
            if u > 0.5 and k % 2 and r < 260 or (o[2] < -0.55 and u < 0.62):
                continue
            q = o * r + UP * y + X * 46 * u * u * math.sin(3 * u)
            if np.linalg.norm(q) < 446:
                q = q / np.linalg.norm(q) * 446
            fill(w, q, o, UP + P(-o[2], 0, o[0]) * 0.32, (min(62, math.tau * r / 26 * 0.7), 13, 41), W.BLUE if k % 13 == 0 else FLAME, "the flame", 424, 1172)
    R = 800.0                                                                # he made it a little house
    for k in range(6):
        g = math.tau * (k + 0.5) / 6 - math.pi / 2
        o = P(math.cos(g), 0, math.sin(g))
        g1 = g + math.tau / 6
        o1 = P(math.cos(g1), 0, math.sin(g1))
        for i in range(22):
            y = -600 + 54 * i
            fill(w, o * R + UP * y, o, UP, (52, 46, 51), LANTERN if i % 7 else W.BLUE, "posts", 424, 1172)
        for i in range(15):
            q = o * R + (o1 - o) * R * (i + 0.5) / 15
            nn = o + o1
            for y in (-630, 590):
                fill(w, q + UP * y, nn, o1 - o, (52, 40, 50), LANTERN, "posts", 424, 1172)
            for j in range(8):                                               # and he scraped it until you could see through it
                ap = 1 - 0.115 * (j + 0.5)
                fill(w, q * ap + UP * (630 + 47 * j), UP * 0.9 + nn * 0.5, o1 - o, (50, 12, 50 * ap), W.BLUE if (i + 2 * j) % 9 == 0 else LANTERN, "roof", 424, 1172)
        if k == 5:
            continue                                                         # that one is the door
        if k in (0, 4, 2):
            for i in range(13):
                for j in range(18):
                    if (i * 7 + j * 5) % 4 == 0:
                        continue
                    q = o * R + (o1 - o) * R * (i + 1.5) / 15 - (o + o1) * 14
                    fill(w, q + UP * (-560 + 62 * j), o + o1, UP, (48, 5, 57), CANDLE, "horn", 424, 1172)
    for i in range(22):
        g = math.pi * i / 21
        fill(w, P(120 * math.cos(g), 1000 + 110 * math.sin(g), 0), P(math.cos(g), math.sin(g), 0), P(-math.sin(g), math.cos(g), 0), (34, 24, 17), W.BLUE, "handle", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "falling", "nails", "drips", "a puddle", "the candle", "the flame", "ting", "a tin plate", "posts", "handle", "horn", "roof")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 60, -1165], [0, 0, 0], 120),
    "ting": eye([520, -620, -930], [100, -760, -200], 92),
    "door": eye([120, 160, -700], [0, 0, 0], 116),
    "side": eye([-1060, 420, 300], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Candles", "membrane": "Hewashesyoudry", "cytoplasm": ("Candlelit", "even"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Charge", 4), ("Anglerfish", "Charge", 2), ("Comet", "Time", 4), ("Lemur", "Mass", 3), ("Zeus", "Space", 4))]
HIVES = []
