"""A junction of old sewers, and what somebody once flushed down it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "somebodyflushedit"
SEED = 509
NAME = "Somebody Flushed It"
DESCRIPTION = "A junction of old sewers, and what somebody once flushed down it. It was the length of a finger at the time and nobody thought it would live. It goes most of the way round now. It has a seat round its neck from one attempt to go home, and a duck it has decided is its friend. Five pipes lead out. It has tried all of them."
ORIGIN = {
    "maker": "laid in brick a hundred years ago, and swum down every day since by one resident",
    "today": "a creature is as large as its body plan says; this one has had nothing to stop it",
    "needs": "a creature that keeps growing for as long as its cell is left alone",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.06, 0.99, 0.12]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


START, LONG = 0.5, 3.35                                         # the bend of it, tail to neck, in radians


def back(t):
    """Along its spine: a point on the ground line, the way it is going, and up."""
    x = START + LONG * t
    d = at(-0.10 + 0.17 * math.sin(2.6 * x), x)
    e = at(-0.10 + 0.17 * math.sin(2.6 * (x + 0.01)), x + 0.01)
    go = W.unit(e - d * float(e @ d))
    return d, go, np.cross(d, go)


def girth(t):
    """Half its width and half its height."""
    f = math.sin(math.pi * min(1, t / 0.66) / 2) ** 1.35
    if t > 0.80:
        f *= 1 - 0.32 * (t - 0.80) / 0.20
    return 22 + 122 * f, 26 + 76 * f


def alligator(w):
    n = 54
    for k in range(n):
        t = (k + 0.5) / n
        d, go, s = back(t)
        b, h = girth(t)
        c = d * (FLOOR + 14 + h)
        L = LONG * (FLOOR + 14 + h) / n
        many = max(6, int(round(math.pi * (b + h) / 46)))
        for j in range(many):
            f = math.tau * (j + 0.5 * (k % 2)) / many
            q = c + d * h * math.cos(f) + s * b * math.sin(f)
            under = math.cos(f) < -0.35
            w.part = "belly" if under else "hide"
            w.plate(q, W.unit(d * math.cos(f) / h + s * math.sin(f) / b), go, (math.hypot(h * math.sin(f), b * math.cos(f)) * math.tau / many * 0.92, 14, L * 0.92), GOLD if under else JADE)
        w.part = "ridge"
        if k > 2 and k % 2:
            for z in ((-0.42, 0.42) if t > 0.34 else (0.0,)):
                q = c + d * h * math.sqrt(1 - z * z) + s * b * z
                w.rod([q + d * 8, q + d * (30 + 30 * math.sin(math.pi * min(1, t * 1.25))) - go * 16], 34, 14, 26, RUBY, normal=s, taper=lambda x: 1 - 0.6 * x, fill=0.95)
    w.part = "leg"
    for t, back_ in ((0.52, True), (0.86, False)):
        d, go, s = back(t)
        b, h = girth(t)
        for e in (-1, 1):
            a = d * (FLOOR + 60) + s * e * b
            k = a + s * e * 74 + d * 10 + go * (-34 if back_ else 34)
            q = k + go * (64 if back_ else 44) + s * e * 18 - d * 26
            limb(w, [a, k, q], 34, JADE, 34)
            w.part = "claw"
            for j in (-1, 0, 1):
                p = q + np.cross(d, go) * j * 24
                w.rod([p, p + go * 44 - d * 6], 17, 14, 22, GOLD, normal=d, taper=lambda x: 1 - 0.5 * x, fill=0.95)
            w.part = "leg"


def head(w):
    d, go, s = back(1.0)
    b, h = girth(1.0)
    c = d * (FLOOR + 30 + h) + go * 34
    p = lambda x, y, z=0.0: c + go * x + d * y + s * z
    for up, part in ((1, "head"), (-1, "jaw")):                # two long halves, open at the front
        w.part = part
        ax = W.unit(go + d * (0.34 if up > 0 else 0.02))
        n = np.cross(s, ax) * -1
        n = n if float(n @ d) > 0 else -n
        for k in range(9):
            x = 24 + 45 * k
            half = 104 - 42 * min(1, k / 4.5) + 16 * (k in (7, 8))
            m = max(2, int(round(2 * half / 48)))
            for j in range(m):
                z = ((j + 0.5) / m - 0.5) * 2 * half
                arch = (1 - (z / half) ** 2) * 30 * (1 if up > 0 else -0.6)
                w.plate(p(0, 26 * up) + ax * x + n * arch + s * z, W.unit(n * up + s * z / half * 0.5), ax, (2 * half / m * 0.93, 18, 42), JADE)
            for e in (-1, 1):                                  # teeth
                q = p(0, 26 * up) + ax * x + s * e * (half - 6) - n * up * 14
                w.part = "tooth"
                w.rod([q, q - n * up * (30 + 14 * (k % 3 == 1))], 15, 13, 24, GOLD, normal=s, taper=lambda t: 1 - 0.6 * t, fill=0.95)
                w.part = part
    w.part = "tongue"
    w.rod([p(40, -4), p(180, 0), p(300, 14)], 62, 14, 44, RUBY, normal=d, fill=0.94)
    ax = W.unit(go + d * 0.34)
    w.part = "eye"
    for e in (-1, 1):
        q = p(0, 26) + ax * 62 + s * e * 58 + d * 62
        ball_of(w, q, 30, d, JADE, 22, 11, skip=lambda o, e=e: angle(o, W.unit(s * e + go * 0.8 + d * 0.2)) < 0.9)
        w.ring(q + W.unit(s * e + go * 0.8 + d * 0.2) * 26, W.unit(s * e + go * 0.8 + d * 0.2), 17, 16, 13, 8, GOLD, fill=0.95)
        w.ring(p(0, 26) + ax * 404 + s * e * 26 + d * 40, W.unit(d + go * 0.4), 13, 18, 13, 7, RUBY, fill=0.95)
    return p(0, 26) + ax * 250 + d * 34, ax, d


def duck(w, c, go, d, S):
    """Its friend."""
    s = np.cross(d, go)
    w.part = "duck"
    hull(w, c + d * 40 * S, go, d, [(-62 * S, 12 * S, 14 * S, 26 * S), (-30 * S, 34 * S, 42 * S, 4 * S), (16 * S, 38 * S, 46 * S, 0), (52 * S, 16 * S, 20 * S, 4 * S)], GOLD, pane=27 * S, thick=10)
    h = c + d * 104 * S + go * 28 * S
    ball_of(w, h, 32 * S, d, GOLD, 21 * S, 10)
    w.part = "duck face"
    w.rod([h + go * 30 * S, h + go * 62 * S], 34 * S, 13 * S, 20 * S, RUBY, normal=d, fill=0.95)
    for e in (-1, 1):
        w.ring(h + W.unit(go + s * e * 0.8 + d * 0.3) * 33 * S, W.unit(go + s * e * 0.8 + d * 0.3), 7 * S, 11, 9, 6, JADE, fill=0.95)


def pipe(w, m, i):
    """A way out. The water comes in by it."""
    w.part = "pipe"
    for k, (r, y, tone) in enumerate(((232, WALL - 10, JADE), (232, WALL - 62, JADE), (262, WALL - 104, RUBY))):
        w.ring(m * y, m, r, 48, 26, int(r / 9), tone, fill=0.95)
    w.part = "bolt"
    for k in range(10):
        o = line(m, math.tau * k / 10)
        w.add(m * (WALL - 142) + o * 262, W.frame(m, o), (26, 26, 22), GOLD)
    fall = W.unit(-AXIS + m * float(AXIS @ m)) if abs(float(AXIS @ m)) < 0.95 else line(m, 0)
    side = np.cross(m, fall)
    w.part = "water"                                           # it slides out and drops to the floor
    for z in range(-2, 3):
        pts = [m * (WALL - 620 * t) + fall * (178 + 150 * t * t) + side * (z * 52 + 12 * math.sin(6 * t + z + i)) for t in np.linspace(0, 1, 14)]
        pts = [q for q in pts if np.linalg.norm(q) > FLOOR + 34]
        w.rod(pts, 40, 10, 54, JADE if z == 0 else W.BLUE, normal=lambda q, fall=fall: fall, fill=0.86)


def wheel(w, m, i):
    """A valve. It has been painted over so many times that it is mostly paint."""
    w.part = "valve"
    w.rod([m * (WALL - 20), m * (WALL - 110)], 34, 34, 42, JADE, normal=line(m, 0), fill=0.95)
    w.ring(m * (WALL - 122), m, 96, 24, 24, 18, RUBY, fill=0.95)
    for k in range(5):
        o = line(m, math.tau * k / 5 + i)
        w.rod([m * (WALL - 122) + o * 22, m * (WALL - 122) + o * 82], 18, 18, 28, RUBY, normal=m, fill=0.94)


def plunger(w, d, i):
    w.part = "plunger"
    tip = W.unit(d + line(d, 1.9 * i) * 0.3)
    c = d * (FLOOR + 8)
    turned(w, c, tip, [(0, 70), (34, 66), (62, 38), (76, 16)], lambda t, g: RUBY, course=26, pane=34)
    w.rod([c + tip * 80, c + tip * 300], 20, 20, 44, GOLD, normal=line(d, 0), fill=0.94)


def main(w, a, b, r, tone):
    """An old main, still hung across the middle. It leaks, so you can get in and out of it along the way."""
    w.part = "main"
    n = max(6, int(round(angle(a, b) * r / 52)))
    for k in range(n):
        t = (k + 0.5) / n
        d = W.unit(a * math.sin((1 - t) * angle(a, b)) + b * math.sin(t * angle(a, b)))
        go = W.unit(b - d * float(b @ d)) if t < 0.5 else W.unit(d * float(a @ d) - a)
        if k % 7 not in (4, 5):
            w.ring(d * r, go, 98 if k % 7 not in (3, 6) else 112, 48, 13 if k % 7 not in (3, 6) else 24, 14, tone if k % 7 not in (3, 6) else GOLD, fill=0.94)


def ring_lost(w, d):
    """She said that it had been stolen."""
    a = line(d, 0.4)
    c = d * (FLOOR + 122)
    w.part = "lost ring"
    w.ring(c, a, 104, 34, 26, 22, GOLD, fill=0.95)
    q = c + d * 122
    for k, (y, r) in enumerate(((0, 30), (24, 52), (50, 44), (68, 22))):
        w.ring(q + d * y, d, r, 23, 13, max(6, int(r / 5)), RUBY, fill=0.93)


def teeth_lost(w, d):
    """He said nothing for a week."""
    a = line(d, 1.2)
    s = np.cross(d, a)
    w.part = "false teeth"
    for up, y in ((1, 104), (-1, 40)):
        lean = 0.36 * up
        for k in range(11):
            f = -1.35 + 2.7 * k / 10
            o = a * math.cos(f) + s * math.sin(f)
            q = d * (FLOOR + 14 + y + up * 22 + lean * 74 * math.cos(f)) + o * 92
            w.plate(q, o, d, (25, 24, 34), RUBY)
            w.plate(q - d * up * 34, o, d, (23, 17, 27), GOLD)


MANHOLE = at(1.28, 0.6)
PIPES = [at(0.30, 0.3), at(0.42, 2.0), at(0.30, 3.7), at(0.45, 5.2), at(-0.95, 1.6)]
VALVES = choose(5, 0.6, lambda d: rest(d, 0.52, PIPES) and angle(d, MANHOLE) > 0.6, 1100)
SPINE = [back(t)[0] for t in np.linspace(0, 1.12, 40)]
LOST = choose(2, 1.0, lambda d: rest(d, 0.62, SPINE), 700)
PLUNGERS = choose(3, 0.7, lambda d: rest(d, 0.52, SPINE) and rest(d, 0.45, LOST), 1500)


def cut(d, more=0.0):
    return angle(d, MANHOLE) < 0.21 + more or any(angle(d, m) < 0.19 + more for m in PIPES)


def build(w):
    alligator(w)
    q, go, d = head(w)
    duck(w, q, -go, W.unit(d - go * float(d @ go)), 1.05)
    w.part = "seat"                                            # from the time it nearly got home
    d, go, s = back(0.955)
    b, h = girth(0.955)
    c = d * (FLOOR + 14 + h)
    w.rod([c + s * (b + 40) * math.cos(x) + d * (h + 40) * math.sin(x) for x in np.linspace(0, math.tau, 29)[:-1]], 30, 46, 36, RUBY, normal=go, closed=True, fill=0.94)
    for i, m in enumerate(PIPES):
        pipe(w, m, i)
    for i, m in enumerate(VALVES):
        wheel(w, m, i)
    for i, m in enumerate(PLUNGERS):
        plunger(w, m, i)
    ring_lost(w, LOST[0])
    teeth_lost(w, LOST[1])
    main(w, at(0.75, 2.75), at(0.80, 4.55), 830, RUBY)
    main(w, at(-0.75, 0.2), at(-0.55, 5.0), 820, RUBY)
    main(w, at(-0.62, 2.35), at(-0.70, 3.7), 850, JADE)
    w.part = "grating"                                         # the street, a long way up
    w.ring(MANHOLE * (WALL - 16), MANHOLE, 250, 52, 40, 27, GOLD, fill=0.95)
    u, v = W.tangent_pair(MANHOLE)
    for k in range(-2, 3):
        L = math.sqrt(214 ** 2 - (k * 78) ** 2)
        w.rod([MANHOLE * (WALL - 10) + v * k * 78 - u * L, MANHOLE * (WALL - 10) + v * k * 78 + u * L], 24, 22, 56, GOLD, normal=MANHOLE, fill=0.94)
    w.part = "rung"                                            # and the way up to it, down one side
    for k in range(17):
        a = 0.30 + 0.070 * k
        q = MANHOLE * math.cos(a) + u * math.sin(a)
        if rest(q, 0.27, PIPES):
            w.rod([q * 1066 - v * 62, q * 1066 + v * 62], 18, 18, 40, GOLD, normal=q, fill=0.94)
            for e in (-1, 1):
                w.add(q * 1086 + v * e * 62, W.frame(q, v), (16, 16, 34), GOLD)
    w.part = "arch"                                            # brick ribs over every pipe
    for m in PIPES:
        for k in range(18):
            o = line(m, math.tau * k / 18)
            w.plate(W.unit(m + o * 0.315) * (WALL - 22), m, o, (84, 26, 62), RUBY if k % 2 else W.BLUE)
    w.part = "brick"
    rows = 32
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 176)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.04):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.90, 15, math.tau * math.cos(la) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, SPINE) and rest(d, 0.22, PLUNGERS) and rest(d, 0.36, LOST)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.17) and rest(x, 0.20, VALVES)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "tooth", "eye", "duck face", "claw")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


_d, _g, _s = back(1.0)
_m = back(0.62)
SHOTS = {
    "whole": eye(_d * 760 + _g * 800 + _s * 330, _d * 500 - _g * 60, _d, 98),
    "head": eye(_d * 640 + _g * 700 - _s * 260, _d * 560 + _g * 130, _d, 86),
    "body": eye(_m[0] * 860 + _m[2] * 460, _m[0] * 520 + _m[1] * 120, _m[0], 92),
    "main": eye(at(0.75, 2.62) * 830, at(0.79, 3.3) * 832, at(0.75, 2.9), 92),
    "pipe": eye(PIPES[2] * 480 + AXIS * 420, PIPES[2] * 1090 - AXIS * 60, AXIS, 88),
    "street": eye(MANHOLE * 560 - W.tangent_pair(MANHOLE)[0] * 260, MANHOLE * 1100 + W.tangent_pair(MANHOLE)[0] * 160, W.tangent_pair(MANHOLE)[0], 92),
}
PARTS = {"nucleus": "Chairs", "cytoplasm": ("Nightshift", "funnel"), "sky": "Culvert"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.1},
    {"species": "GlowThreads", "element": "Space", "count": 7, "cap": 10, "sites": W.WATER, "scale": 1.2},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Morel", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Charge"), ("CaveFish", "Space"), ("Firefly", "Mass"), ("Harvestman", "Time"), ("Copepod", "Time"))]
HIVES = []
