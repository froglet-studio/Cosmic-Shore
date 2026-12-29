"""A sewing box with the lid down: buttons, reels, scissors and pins, and the lining half unzipped."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "stitchintime"
SEED = 277
NAME = "A Stitch in Time"
DESCRIPTION = "The inside of a sewing box. Every button has four holes and every hole is a way through. Dive down the middle of a cotton reel, follow its thread across the box to the eye of the needle, and get out by a zip that somebody has left half undone."
ORIGIN = {
    "maker": "kept: every button here came off something, and was put by in case it should be wanted",
    "today": "a trail follows a pilot and fades; the thread here is a trail that somebody has kept hold of",
    "needs": "a thread that a pilot can take in tow, and that sews two things together where it has been through both",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.45, 0.84, 0.30]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


def button(w, c, face, team):
    """A button with four holes, each wide enough for a wing, and a raised rim."""
    u, v = W.tangent_pair(face)
    R = 186
    holes = [(u * a + v * b) * 62 for a in (-1, 1) for b in (-1, 1)]
    w.part = "button"
    w.ring(c, face, R, 30, 30, 26, team, fill=0.95)
    for h in holes:
        w.ring(c + h, face, 45, 15, 20, 9, team, fill=0.94)
    for a in range(-7, 8):
        for b in range(-7, 8):
            o = u * (a + 0.5 * (b % 2)) * 26 + v * b * 25
            if np.linalg.norm(o) < 160 and all(np.linalg.norm(o - h) > 65 for h in holes):
                w.plate(c + o, face, u, (23, 14, 24), team)


def reel(w, d, team, tall):
    """A cotton reel on its end: two pale wheels, the thread wound between them, and a hole right down the middle."""
    w.part = "reel"
    for h in (10, tall):
        for r, n, long in ((62, 12, 36), (100, 18, 34)):
            for k in range(n):
                f = math.tau * (k + 0.5 * (r > 80)) / n
                u, v = W.tangent_pair(d)
                o = u * math.cos(f) + v * math.sin(f)
                w.plate(d * (FLOOR + h) + o * r, d, o, (math.tau * r / n * 0.92, 17, long), W.BLUE)
        w.ring(d * (FLOOR + h), d, 122, 9, 25, 22, W.BLUE, fill=0.95)
    w.part = "thread"
    rows = int((tall - 44) / 26)
    for j in range(rows):
        t = (j + 0.5) / rows
        w.ring(d * (FLOOR + 32 + (tall - 44) * t), d, 74 + 12 * math.sin(math.pi * t), 15, 20, 15, team, fill=0.95)


def needle(w, eye_at, tip):
    """A needle: a long spike with an eye to go through."""
    a = W.unit(tip - eye_at)
    n = W.tangent_pair(a)[0]
    side = np.cross(a, n)
    w.part = "needle"
    loop = [eye_at + a * 74 * math.cos(f) + side * 40 * math.sin(f) for f in np.linspace(0, math.tau, 17)[:-1]]
    w.rod(loop, 23, 20, 30, RUBY, normal=n, fill=0.95, closed=True)
    w.rod([eye_at + a * 86, tip], 30, 30, 60, RUBY, normal=n, fill=0.97, taper=lambda t: 1.0 - 0.75 * max(0.0, t - 0.55) / 0.45)


def strand(w, a, b, swing, team):
    """Loose thread from a to b, going round the core and never through it."""
    ua, ub = W.unit(a), W.unit(b)
    th = angle(ua, ub)
    n = W.unit(np.cross(ua, ub) + 1e-6 * AXIS)
    pts = []
    for t in np.linspace(0, 1, 90):
        q = (ua * math.sin((1 - t) * th) + ub * math.sin(t * th)) / max(1e-6, math.sin(th))
        r = np.linalg.norm(a) * (1 - t) + np.linalg.norm(b) * t + 90 * math.sin(math.pi * t)
        pts.append(W.unit(q) * r + n * swing * math.sin(math.tau * 1.5 * t) * math.sin(math.pi * t))
    w.part = "strand"
    w.rod(np.array(pts), 15, 15, 46, team, normal=lambda p: p, fill=0.94)


def scissors(w, c, up, face, team):
    """A pair of scissors, open. The way through is between the blades, or by either handle."""
    side = np.cross(up, face)
    w.part = "scissors"
    for e in (-1, 1):
        a = W.unit(up * math.cos(0.30) + side * e * math.sin(0.30))
        n = np.cross(a, face)
        z = face * e * 11
        for k in range(6):                                     # a blade, narrowing to its point
            wide = 58 * (1 - (k / 6.4) ** 1.7)
            w.plate(c + z + a * (44 + 48 * k) - n * e * (29 - wide / 2), face, a, (wide, 13, 45), team)
        w.rod([c + z - a * 26, c + z - a * 96], 34, 16, 36, team, normal=face, fill=0.94)
        h = c + z - a * 176 - n * e * 14
        pts = [h + a * 84 * math.cos(f) + n * 56 * math.sin(f) for f in np.linspace(0, math.tau, 21)[:-1]]
        w.rod(pts, 25, 20, 33, team, normal=face, fill=0.94, closed=True)
    w.add(c, W.frame(face, up), (32, 32, 46), W.BLUE, W.SHIELDED)


def cushion(w, d, i):
    """A pincushion like a tomato, in eight lobes, stuck full of pins with round heads."""
    c = d * (FLOOR + 104)
    u, v = W.tangent_pair(d)
    w.part = "cushion"
    rows = 7
    for a in range(rows):
        la = math.radians(-66 + 22 * a)
        for b in range(24):
            if abs(la) > 0.9 and b % 2:
                continue
            f = math.tau * (b + 0.5) / 24
            wide = 2 if abs(la) > 0.9 else 1
            f += (wide - 1) * math.tau / 48
            r = 140 * math.cos(la) * (0.90 + 0.10 * abs(math.cos(4 * (f + math.pi / 8)))) + 6
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(c + o * r + d * 100 * math.sin(la), W.unit(o * math.cos(la) + d * 1.4 * math.sin(la)), W.unit(d * math.cos(la) - o * 1.4 * math.sin(la)), (math.tau * r / 24 * wide * 0.92, 12, 46), GOLD)
    w.part = "leaf"
    for k in range(5):
        f = math.tau * k / 5
        o = u * math.cos(f) + v * math.sin(f)
        w.plate(c + d * 112 + o * 46, d - o * 0.2, o, (26, 9, 74), JADE)
    for k in range(9):
        f = k * W.GOLDEN + i
        la = 0.35 + 0.11 * (k % 6)
        a = W.unit((u * math.cos(f) + v * math.sin(f)) * math.cos(la) + d * math.sin(la))
        root = c + a * 138
        w.part = "pin"
        w.rod([root, root + a * 118], 9, 9, 58, W.BLUE, normal=W.tangent_pair(a)[0], fill=0.96)
        for q in (-1, 0, 1):                                   # a round head, in three slices
            w.add(root + a * (134 + 14 * q), W.frame(a), (34 - 12 * abs(q), 34 - 12 * abs(q), 12), (JADE, RUBY)[k % 2])


def thimble(w, d, face, team):
    """A thimble lying on its side, dimpled, with nobody's finger in it."""
    a = W.unit(face + d * 0.42)
    w.part = "thimble"
    foot = d * (FLOOR + 118) + a * 105
    turned(w, foot, -a, [(0, 116), (18, 116), (22, 104), (150, 86), (196, 66), (214, 26)], lambda t, f: W.BLUE if t < 0.09 else team, course=37, pane=41, thick=12)


def pin(w, c, up, face, team):
    """A safety pin, open: a spring at one end, a cap at the other, and the point standing clear."""
    side = np.cross(up, face)
    w.part = "safety pin"
    w.ring(c - up * 150, face, 25, 14, 20, 8, team, fill=0.93)
    w.rod([c - up * 132 + side * 32, c + up * 118 + side * 32], 20, 20, 50, team, normal=face, fill=0.96)
    w.rod([c - up * 136 - side * 34, c - up * 40 - side * 76, c + up * 92 - side * 136], 18, 18, 50, team, normal=face, fill=0.96)
    w.rod([c + up * 128 + side * 42, c + up * 166 + side * 22, c + up * 166 - side * 14, c + up * 128 - side * 34], 40, 27, 40, W.BLUE, normal=face, fill=0.95)


def tape(w):
    """The tape measure, let go: a band that winds one and a half times round the box, marked off all the way."""
    w.part = "tape"
    pts = []
    for t in np.linspace(0, 1, 500):
        f = math.tau * 1.5 * t
        pts.append(at(0.62 * math.sin(f * 1.35 + 0.6), f) * (700 + 70 * math.sin(2.2 * f)))
    P = W.resample(np.array(pts), 38)
    for i in range(1, len(P) - 1):
        go = W.unit(P[i + 1] - P[i - 1])
        n = W.unit(P[i] - go * float(P[i] @ go))
        n = W.unit(n + np.cross(go, n) * 0.7 * math.sin(i / 9))
        side = np.cross(go, n)
        w.plate(P[i], n, go, (74, 8, 34), RUBY)
        long = 40 if i % 5 == 0 else 20
        w.plate(P[i] + n * 9 + side * (37 - long / 2), n, go, (long, 6, 7), W.BLUE)


def zipper(w, m, f, team):
    """A zip in the lining, undone half way: two rows of teeth that part, the slider, and its tab."""
    go = line(m, f)
    side = np.cross(m, go)
    w.part = "zip"
    for s in np.linspace(-0.30, 0.34, 25):
        gap = lens(s)
        for e in (-1, 1):
            d = W.unit(m + go * math.tan(s) + side * e * (gap + 0.021))
            w.plate(d * (WALL - 18), d, side, (15, 26, 44), team)
            d = W.unit(m + go * math.tan(s) + side * e * (gap + 0.058))
            w.plate(d * (WALL - 6), d, go, (30, 10, 28), W.BLUE)
    d = W.unit(m + go * math.tan(0.135))
    w.plate(d * (WALL - 42), d, go, (86, 18, 62), W.BLUE)
    w.rod([d * (WALL - 58), d * (WALL - 96) - go * 34, d * (WALL - 104) - go * 122], 40, 12, 46, W.BLUE, normal=d, fill=0.94)


def lens(s):
    """Half the width of a zip's opening, s along it."""
    return 0.155 * math.sqrt(max(0.0, 1 - ((s + 0.09) / 0.21) ** 2)) if s < 0.12 else 0.0


def undone(d, more=0.0):
    """Is this in the opening of a zip, or under its teeth?"""
    for m, f in ZIPS:
        go = line(m, f)
        z = float(d @ m)
        if z > 0.8:
            s, x = math.atan2(float(d @ go), z), abs(float(d @ np.cross(m, go)) / z)
            if -0.33 - more < s < 0.37 + more and x < lens(s) + 0.085 + more:
                return True
    return False


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


REELS = choose(8, 0.62, lambda d: True, 500)
CUSHIONS = choose(4, 1.0, lambda d: all(angle(d, r) > 0.62 for r in REELS), 1500)
THIMBLES = choose(6, 0.60, lambda d: all(angle(d, r) > 0.52 for r in REELS) and all(angle(d, c) > 0.62 for c in CUSHIONS), 1900)
ZIPS = [(d, 1.3 * i) for i, d in enumerate(choose(5, 1.05, lambda d: abs(d @ AXIS) < 0.85, 300))]
NEEDLES = choose(6, 0.80, lambda d: all(angle(d, m) > 0.40 for m, _ in ZIPS), 800)
HANG = choose(13, 0.43, lambda d: all(angle(d, m) > 0.34 for m, _ in ZIPS) and all(angle(d, n) > 0.44 for n in NEEDLES), 1300)
SNIPS = choose(4, 0.95, lambda d: all(angle(d, m) > 0.40 for m, _ in ZIPS) and all(angle(d, n) > 0.44 for n in NEEDLES) and all(angle(d, h) > 0.40 for h in HANG), 1700)


def build(w):
    for i, (m, f) in enumerate(ZIPS):
        zipper(w, m, f, (GOLD, JADE, RUBY)[i % 3])
    for i, d in enumerate(SNIPS):
        scissors(w, d * 860, line(d, i * 1.2), W.unit(d + 0.25 * line(d, i * 1.2)), GOLD)
    for i, d in enumerate(HANG):
        if i % 3 == 2:
            pin(w, d * 900, line(d, i * 0.9), d, JADE)
        else:
            button(w, d * 900, W.unit(d + 0.75 * line(d, i * 1.7)), (JADE, RUBY)[i % 3])
    for i, d in enumerate(CUSHIONS):
        cushion(w, d, i)
    for i, d in enumerate(REELS):
        reel(w, d, (GOLD, JADE)[i % 2] if i < len(NEEDLES) else RUBY, (214, 262)[i % 2])
    for i, d in enumerate(THIMBLES):
        thimble(w, d, line(d, i * 1.5), (JADE, RUBY)[i % 2])
    for i, d in enumerate(NEEDLES):                            # each is threaded from the nearest reel nobody has used yet
        go = line(d, i * 1.1)
        eye_at = d * 880 - go * 150
        needle(w, eye_at, d * 960 + go * 290)
        r = REELS[i]
        strand(w, r * (FLOOR + 292) + line(r, 1.0) * 60, eye_at - go * 6, 60, (GOLD, JADE)[i % 2])
    tape(w)
    w.part = "lining"                                          # quilted: a diamond of four panes, and a stud where they meet
    rows = 24
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 146)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if undone(d):
                continue
            e = W.unit(np.cross(AXIS, d))
            up = np.cross(d, e)
            x, y = math.tau * math.cos(la) * WALL / n, math.pi / rows * WALL
            for s in (-1, 1):                                  # each pane leans, so the lining looks padded
                w.plate(d * (WALL + 6) + up * s * y * 0.25, d - up * s * 0.22, e, (y * 0.46, 12, x * 0.93), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in REELS + CUSHIONS + THIMBLES) > 0.36]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(220) if not undone(x, 0.08) and all(angle(x, s) > 0.26 for s in SNIPS + HANG)][:36]:
        w.sow(d * (WALL - 12), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(CUSHIONS[1], 1.3, 740, 480, 640, 0),
    "button": eye(HANG[0] * 640, HANG[0] * 900, line(HANG[0], 0.0), 84),
    "scissors": eye(SNIPS[3] * 540, SNIPS[3] * 860, line(SNIPS[3], 3.6), 90),
    "needle": eye(NEEDLES[1] * 560, NEEDLES[1] * 900 + line(NEEDLES[1], 1.1) * 60, line(NEEDLES[1], 2.67), 94),
    "cushion": front(CUSHIONS[0], 0.0, 690, 360, 590, 0),
    "zip": eye(ZIPS[0][0] * 720, ZIPS[0][0] * 1110, line(ZIPS[0][0], 0.0), 84),
}
PARTS = {"nucleus": "Bells", "cytoplasm": ("Nurseryfloor", "clumps"), "sky": "Seamstress"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "StarMoss", "element": "Charge", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "Morel", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.1},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Space"), ("Silkmoth", "Charge"), ("Weaver", "Time"), ("Beetle", "Mass"), ("Isopod", "Time"))]
HIVES = []
