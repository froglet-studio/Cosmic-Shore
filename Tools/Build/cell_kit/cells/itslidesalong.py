"""It is a stick, and it is doing the sums.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itslidesalong"
SEED = 2972
NAME = "They Went to the Moon on a Stick"
DESCRIPTION = "It is only two rulers. You slide one along the other one, and there is a little window with a hair in it, and you look under the hair, and that is the answer. You do not have to do anything. It is because the numbers are not the same distance apart, they are all squashed up at one end. So if you put a length on the end of another length, then you have timesed it. A vicar did it first. And they had them in their top pockets, all of them, all the men in white shirts, and they did the whole of the Moon like that. There was one that went there. And then one Christmas there was a thing with buttons, and everybody put their stick in a drawer. It still knows. You only have to slide it."
SUBJECT = "The slide rule: logarithmic scales sliding past each other, cursor hairline, William Oughtred, Apollo engineers with a Pickett, replaced by the pocket calculator in 1972"
ORIGIN = {
    "maker": "a vicar with two rulers",
    "today": "somebody is working out how to get to the Moon, and it is nearly dinner time",
    "needs": "you to look under the hair",
}
RULE, SLIDE, MEN = W.TEAMS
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

BACK = 455.0                                                                 # how far behind it is
HALF = 960.0
SHIFT = 215.0                                                                # how far he has slid it
LONG = 1560.0                                                                # from the one to the ten


def ticks(w, x0, y, up, dom, part):
    """The numbers. They are not the same distance apart. They get all squashed up at that end."""
    marks = [(1 + 0.1 * k, k % 10 == 0, k % 5 == 0) for k in range(91)]
    last = -9999.0
    for v, big, mid in marks:
        x = x0 + LONG * math.log10(v)
        if abs(x) > HALF - 14 or (x - last < 15 and not big):
            continue
        last = x
        tall = 92 if big else 62 if mid else 38
        m = max(1, round(tall / 46))
        for i in range(m):
            fill(w, np.array([x, y + up * (6 + tall * (i + 0.5) / m), BACK - 24]), Z, UP, (13 if big else 8, 15, tall / m * 0.92), dom, part, 430, 1172)
        if big:                                                              # as many as it is
            for i in range(round(v)):
                fill(w, np.array([x + 20 * (i % 3) - 20, y + up * (118 + 20 * (i // 3)), BACK - 24]), Z, X, (13, 15, 13), dom, part, 430, 1172)


def build(w):
    n = 33
    for i in range(n):
        x = HALF * (2 * (i + 0.5) / n - 1)
        for y, tall in ((-388, 58), (-326, 58), (-264, 58), (-202, 58), (202, 58), (264, 58), (326, 58), (388, 58)):
            fill(w, np.array([x, y, BACK]), Z, X, (tall - 3, 22, 2 * HALF / n * 0.94), RULE, "rule", 440, 1172)
        for y in (-425, 425):
            fill(w, np.array([x, y, BACK - 10]), UP, X, (60, 15, 2 * HALF / n * 0.94), W.BLUE, "rule", 440, 1172)
    for i in range(33):                                                      # and the one that slides
        x = SHIFT + 58.0 * (i - 16)
        for y in (-140, -83, -28, 28, 83, 140):
            fill(w, np.array([x, y, BACK - 14]), Z, X, (52, 22, 54), SLIDE, "slide", 440, 1172)
    ticks(w, -780.0, 174.0, 1, MEN, "numbers")
    ticks(w, -780.0, -174.0, -1, MEN, "numbers")
    ticks(w, -780.0 + SHIFT, 168.0, -1, W.BLUE, "numbers on the slide")
    ticks(w, -780.0 + SHIFT, -168.0, 1, W.BLUE, "numbers on the slide")
    c = -470.0                                                               # the little window. You push it along
    for z in (BACK - 86, BACK + 70):
        for k in range(24):
            for e in (-1, 1):
                fill(w, np.array([c + 150.0 * e, 43.0 * (k - 11.5), z]), Z, UP, (44, 24, 39), MEN if k % 6 else W.BLUE, "window", 440, 1172)
        for e in (-1, 1):
            for k in range(-3, 4):
                fill(w, np.array([c + 48.0 * k, 520.0 * e, z]), Z, X, (56, 24, 45), MEN, "window", 440, 1172)
    for k in range(26):                                                      # the hair. That is the answer
        fill(w, np.array([c, 40.0 * (k - 12.5), BACK - 86]), Z, UP, (10, 14, 37), W.BLUE, "hair", 440, 1172)
    for i, x in enumerate((-860, -730, -250, 520, 660, 800)):                # all the men in white shirts
        man(w, np.array([x, 445.0, BACK + 4]), UP, -Z + 0.5 * X * (1 if x < 0 else -1), RULE if i % 2 else MEN, 0.95, ((0.8, 0.2 + 0.3 * (i % 3)), (0.2, 0.9 if i == 2 else -0.3)), part="men")
    c = np.array([610.0, 700.0, -560.0])                                     # that is where they were going
    for q in W.fibonacci(150):
        d = min(np.linalg.norm(q - W.unit(np.array(v))) - r for v, r in (((-0.5, 0.2, -0.8), 0.36), ((0.3, -0.5, -0.8), 0.26), ((0.1, 0.7, -0.6), 0.30), ((-0.6, -0.6, -0.3), 0.3)))
        fill(w, c + q * 128, q, W.tangent_pair(q)[0], (32, 14, 32), RULE if d < 0 else W.BLUE, "moon", 440, 1172)
    was = None
    for k in range(64):                                                      # and that is how they went
        t = k / 63
        g = -2.5 + 6.6 * t
        p = np.array([-560 + 1040 * t, -640 + 1230 * t ** 1.2 + 90 * math.sin(math.pi * t), -640 - 90 * math.sin(math.pi * t)])
        if was is not None and k % 2:
            fill(w, (p + was) / 2, Z, p - was, (11, 11, np.linalg.norm(p - was) * 0.9), W.BLUE, "way there", 440, 1172)
        was = p
    r0 = np.array([-300.0, -430.0, -720.0])
    d = W.unit(np.array([0.72, 0.68, -0.1]))
    for m in range(9):                                                       # it is only small
        r = 27 if m < 6 else 27 - 8 * (m - 5)
        ring(w, r0 + d * 24.0 * (m - 3), d, r, max(5, round(math.tau * r / 21)), (10, 22), SLIDE if m % 3 else W.BLUE, "rocket")
    for i in range(-10, 11):                                                 # the drawer that they all got put in
        for j in range(-8, 9):
            p = np.array([61.0 * i, -700 + 0.0, 60.0 * j - 110])
            fill(w, p, UP, X, (55, 17, 57), RULE if (i // 4 + j) % 5 else SLIDE, "drawer", 455, 1165)
    for k in range(15):
        g = k * W.GOLDEN
        a = np.array([-760 + 1520 * ((k * 0.7549) % 1), -664.0 + 6 * (k % 3), -560 + 800 * ((k * 0.5698) % 1)])
        t = np.array([math.cos(g), 0, math.sin(g)])
        for m in range(-3, 4):
            for e in (-1, 0, 1):
                fill(w, a + t * 40 * m + np.cross(t, UP) * 24 * e + UP * (0 if e else 7), UP, t, (21, 15, 37), (SLIDE if e == 0 else MEN) if m != 1 else W.BLUE, "sticks", 455, 1165)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hair", "numbers", "numbers on the slide", "men", "limb", "window", "slide", "rule", "rocket", "moon", "way there", "sticks", "drawer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, 60, -1165], [-60, 20, 0], 104),
    "numbers": eye([-760, 120, -420], [-460, 40, 460], 100),
    "men": eye([-420, 760, -760], [-700, 440, 400], 92),
    "moon": eye([-160, 330, -1130], [380, 440, -500], 92),
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Setittofour", "cytoplasm": ("Pawn", "planet"), "sky": "Moonrise"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Beetle", "Time", 3), ("Swift", "Space", 3))]
HIVES = []
