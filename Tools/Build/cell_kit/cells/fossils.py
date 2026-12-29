"""A cave dug through old sea beds, with everything that ever lay down in them still in the wall."""
import math

import numpy as np

import quilt as Q
import detail
import world as W

KEY = "fossils"
SEED = 83
NAME = "Bone Beds"
DESCRIPTION = "Every wall of this cave was once the floor of a sea, and what lay down there is still in it. Sea lizards, ammonites, ferns and one great skull stand out of the rock. Fly inside the rib cages, and follow the footprints round the core to see who was here last."
ORIGIN = {
    "maker": "living fauna and flora that died, sank and turned to stone, laid bare when water cut the cave",
    "today": "a fallen giant already leaves its body standing (Docs/ECOSYSTEM.md); nothing buries it, so the world lays these",
    "needs": "fallen bodies that sink into the ground of an old cell and come out again when something digs there",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1098.0
AXIS = W.unit(np.array([-0.35, 0.86, 0.37]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


MOUTHS = [(at(1.05, 0.3), 0.24), (at(-1.10, 2.2), 0.25), (at(0.02, 4.0), 0.22), (at(0.10, 1.2), 0.20), (at(-0.25, 5.6), 0.2)]


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def curve(pts, closed=False, fine=8):
    p = np.array(pts, float)
    p = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, fine, endpoint=False):
            out.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.array(out if closed else out + [p[-2]])


class Slab:
    """A patch of wall to set a fossil in: (x, y) in units along the wall from its middle, and how far it stands out."""

    def __init__(self, w, c, turn, team):
        self.w, self.c, self.team = w, c, team
        run = np.cross(AXIS, c)
        run = W.unit(run) if np.linalg.norm(run) > 0.1 else W.tangent_pair(c)[0]
        up = np.cross(c, run)
        self.a, self.b = run * math.cos(turn) + up * math.sin(turn), up * math.cos(turn) - run * math.sin(turn)

    def at(self, x, y, out=20.0):
        return W.unit(self.c * WALL + self.a * x + self.b * y) * (WALL - out)

    def bone(self, pts, width, high=16, step=None, team=None, taper=None, out=20.0):
        P = [self.at(x, y, out) for x, y in pts]
        self.w.rod(P, width, high, step or width * 1.9, self.team if team is None else team, normal=lambda m: -W.unit(m), taper=taper, fill=0.92)

    def knob(self, x, y, wide, long, turn=0.0, team=None, high=18, out=22.0):
        go = self.a * math.cos(turn) + self.b * math.sin(turn)
        self.w.plate(self.at(x, y, out), -self.c, go, (wide, high, long), self.team if team is None else team)


def ammonite(s, R):
    """A coiled shell seen flat: one rib after another, each a little smaller, down three turns to the middle."""
    a, r = 0.0, R
    while r > R * 0.085:
        inner = r * math.exp(-0.17 * math.tau)
        half = (r - inner) / 2
        m = (r + inner) / 2
        gap = max(0.13, 25 / r)
        s.w.plate(s.at(m * math.cos(a), m * math.sin(a), 14 + half * 0.34), -s.c, s.a * math.cos(a) + s.b * math.sin(a), (r * gap * 0.74, 14 + half * 0.35, half * 1.8), s.team)
        a += gap
        r = R * math.exp(-0.17 * a)
    s.bone([(1.02 * R * math.exp(-0.17 * t) * math.cos(t), 1.02 * R * math.exp(-0.17 * t) * math.sin(t)) for t in np.linspace(0, math.tau, 60)], 17, 20, 38, W.BLUE)


def swimmer(s, L):
    """A long-necked sea lizard from above: a string of vertebrae, ribs, and four paddles of small round bones."""
    spine = curve([(-0.52, 0.10), (-0.36, 0.0), (-0.16, 0.01), (0.04, 0.03), (0.20, 0.0), (0.34, 0.06), (0.46, 0.17), (0.50, 0.29)]) * L
    P = W.resample(np.c_[spine, np.zeros(len(spine))], L / 30)[:, :2]
    for k in range(len(P) - 1):
        g = P[k + 1] - P[k]
        t = k / (len(P) - 1)
        wide = L * (0.018 + 0.026 * math.exp(-((t - 0.42) / 0.2) ** 2))
        s.knob(*(P[k] + g / 2), wide, np.linalg.norm(g) * 0.82, math.atan2(g[1], g[0]), high=22)
        if 0.22 < t < 0.62 and k % 1 == 0:
            n = np.array([-g[1], g[0]]) / np.linalg.norm(g)
            f = g / np.linalg.norm(g)
            far = L * 0.135 * math.sin(math.pi * (t - 0.18) / 0.48)
            for e in (-1, 1):
                s.bone(curve([P[k] + n * e * L * 0.018, P[k] + n * e * far * 0.6 - f * far * 0.08, P[k] + n * e * far - f * far * 0.42]), L * 0.0125, 14, L * 0.036, taper=lambda t: 1.1 - 0.4 * t)
    for t, long in ((0.24, 0.20), (0.62, 0.25)):
        k = int(t * (len(P) - 1))
        g = W.unit(np.r_[P[k + 1] - P[k], 0])[:2]
        n = np.array([-g[1], g[0]])
        for e in (-1, 1):
            root, way = P[k] + n * e * L * 0.05, W.unit(np.r_[n * e - g * 0.75, 0])[:2]
            side = np.array([-way[1], way[0]])
            s.bone([root, root + way * long * L * 0.32], L * 0.030, 18, L * 0.05)
            for row in range(7):
                q = 0.36 + 0.64 * row / 7
                for c in range(-1, 2):
                    if row == 6 and c:
                        continue
                    s.knob(*(root + way * long * L * q + side * c * L * 0.026 * (1 - 0.55 * q)), L * 0.021 * (1.25 - 0.6 * q), long * L * 0.080, math.atan2(way[1], way[0]), high=14)
    h, g = P[-1], P[-1] - P[-3]
    g = g / np.linalg.norm(g)
    n = np.array([-g[1], g[0]])
    s.bone([h + n * L * 0.028, h + n * L * 0.022 + g * L * 0.05, h + g * L * 0.105, h - n * L * 0.022 + g * L * 0.05, h - n * L * 0.028], L * 0.018, 22, L * 0.03)


def fish(s, L):
    """A bony fish: spine, a spine up and down from every bone, a plated head, a forked tail."""
    top = lambda x: 0.17 * math.sin(math.pi * min(1, (x + 0.5) / 0.92)) ** 0.7 if x < 0.42 else 0.02
    s.bone([(x * L, 0) for x in (-0.38, 0.22)], L * 0.018, 20, L * 0.030)
    for x in np.arange(-0.34, 0.20, 0.040):
        for e in (-1, 1):
            h = top(x) * (0.92 if e > 0 else 0.86)
            s.bone(curve([(x * L, e * L * 0.012), ((x - 0.02) * L, e * h * 0.6 * L), ((x - 0.065) * L, e * h * L)]), L * 0.011, 13, L * 0.036)
    s.bone(curve([(0.21, 0.15), (0.33, 0.135), (0.43, 0.06), (0.47, 0.0), (0.42, -0.06), (0.32, -0.13), (0.21, -0.14), (0.25, 0)], True) * L, L * 0.020, 20, L * 0.036)
    s.bone([(0.345 * L + 0.030 * L * math.cos(t), 0.04 * L + 0.030 * L * math.sin(t)) for t in np.linspace(0, math.tau, 13)], L * 0.012, 24, L * 0.018, W.BLUE)
    for e in (-1, 1):
        for k in range(5):
            s.bone([(-0.38 * L, 0), ((-0.50 - 0.012 * k) * L, e * (0.03 + 0.038 * k) * L)], L * 0.011, 13, L * 0.035)
    s.bone(curve([(0.10, 0.17), (0.0, 0.25), (-0.12, 0.23), (-0.2, 0.15)]) * L, L * 0.014, 14, L * 0.034)


def fern(s, L):
    stem = curve([(-0.5, -0.10), (-0.2, 0.0), (0.15, 0.03), (0.5, -0.06)]) * L
    s.bone(stem, L * 0.018, 16, L * 0.045, taper=lambda t: 1.1 - 0.7 * t)
    P = W.resample(np.c_[stem, np.zeros(len(stem))], L / 21)[:, :2]
    for k in range(2, len(P) - 1):
        g = P[k + 1] - P[k]
        g = g / np.linalg.norm(g)
        n = np.array([-g[1], g[0]])
        t = k / len(P)
        long = L * 0.21 * math.sin(math.pi * min(1.0, 0.16 + 0.86 * t)) ** 0.8
        for e in (-1, 1):
            s.bone(curve([P[k], P[k] + (n * e + g * 0.35) * long * 0.55, P[k] + (n * e + g * 0.75) * long]), L * 0.024, 11, L * 0.036, taper=lambda t: 1.1 - 0.75 * t)


def flyer(s, L):
    """One with feathers, its neck thrown back and its wings open, as they are always found."""
    s.bone(curve([(-0.04, -0.12), (0.0, 0.0), (0.02, 0.10), (-0.02, 0.19), (-0.09, 0.22)]) * L, L * 0.026, 22, L * 0.032)
    s.bone(curve([(-0.09, 0.25), (-0.15, 0.235), (-0.215, 0.18), (-0.14, 0.19)], True) * L, L * 0.015, 20, L * 0.026)
    tail = curve([(-0.04, -0.12), (-0.02, -0.28), (0.04, -0.46)]) * L
    s.bone(tail, L * 0.016, 18, L * 0.030)
    for k in range(4, len(tail), 2):
        for e in (-1, 1):
            s.bone([tail[k], tail[k] + np.array([e * 0.075, -0.07]) * L], L * 0.014, 10, L * 0.05)
    for e in (-1, 1):
        arm = curve([(0.01 * e, 0.07), (0.12 * e, 0.0), (0.20 * e, 0.13), (0.33 * e, 0.17)]) * L
        s.bone(arm, L * 0.020, 20, L * 0.032)
        for k in range(12):
            t = k / 11
            r = arm[int(6 + t * (len(arm) - 7))]
            f = math.radians(-100 + 92 * t)
            s.bone([r, r + np.array([e * math.cos(f), math.sin(f)]) * L * (0.17 + 0.09 * t)], L * 0.018, 10, L * 0.052, taper=lambda q: 1.1 - 0.4 * q)
        s.bone(curve([(-0.03, -0.10), (0.06 * e, -0.17), (0.05 * e, -0.27), (0.11 * e, -0.31)]) * L, L * 0.015, 18, L * 0.034)


def within(x, y, poly):
    a, b = poly, np.roll(poly, -1, 0)
    cross = (a[:, 1] > y) != (b[:, 1] > y)
    at_x = a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1])
    return bool((cross & (x < at_x)).sum() % 2)


def skull(s, L):
    """The great one, side on: solid bone, the holes that lightened it left open, and the jaws agape."""
    head = np.array([(-0.46, 0.06), (-0.47, 0.24), (-0.40, 0.33), (-0.25, 0.36), (-0.14, 0.40), (-0.05, 0.35), (0.12, 0.34), (0.30, 0.31), (0.43, 0.23), (0.49, 0.12), (0.47, 0.05), (0.25, 0.06), (0.02, 0.09), (-0.14, 0.06), (-0.24, -0.02), (-0.34, -0.06)])
    jaw = np.array([(-0.42, -0.10), (-0.30, -0.11), (-0.12, -0.13), (0.08, -0.20), (0.26, -0.27), (0.40, -0.31), (0.42, -0.38), (0.32, -0.42), (0.10, -0.38), (-0.14, -0.31), (-0.34, -0.25), (-0.44, -0.18)])
    holes = [((-0.19, 0.25), (0.055, 0.070)), ((0.06, 0.215), (0.095, 0.060)), ((0.36, 0.20), (0.038, 0.030)), ((-0.35, 0.16), (0.042, 0.085)), ((-0.20, -0.20), (0.055, 0.026))]
    step = 0.042
    for line in (head, jaw):
        poly = curve(line, True)
        s.bone(poly * L, L * 0.026, 26, L * 0.046)
        for i in np.arange(-0.5, 0.5, step):
            for j in np.arange(-0.46, 0.44, step):
                near = np.linalg.norm(poly - (i, j), axis=1).min()
                if near > 0.030 and within(i, j, poly) and all(math.hypot((i - x) / (a + 0.026), (j - y) / (b + 0.026)) > 1 for (x, y), (a, b) in holes):
                    s.knob(i * L, j * L, step * L * 0.9, step * L * 0.9, high=12)
    for (x, y), (a, b) in holes:
        s.bone([(L * (x + a * math.cos(t)), L * (y + b * math.sin(t))) for t in np.linspace(0, math.tau, 19)], L * 0.016, 30, L * 0.026, W.BLUE)
    tooth = W.TEAMS[(W.TEAMS.index(s.team) + 1) % 3]
    for k in range(11):
        x, big = 0.455 - 0.050 * k, (0.8, 1.0, 1.15, 1.2, 1.15, 1.05, 0.95, 0.85, 0.75, 0.65, 0.55)[k]
        s.bone([(x * L, 0.05 * L), ((x - 0.022) * L, (0.05 - 0.105 * big) * L)], L * 0.036, 22, L * 0.036, tooth, taper=lambda t: 1.15 - 0.85 * t)
        s.bone([((x - 0.055) * L, (-0.305 + 0.0195 * k) * L), ((x - 0.070) * L, (-0.305 + 0.0195 * k + 0.080 * big) * L)], L * 0.032, 22, L * 0.03, tooth, taper=lambda t: 1.15 - 0.85 * t)


KINDS = {"skull": (skull, 0.52), "swimmer": (swimmer, 0.50), "fish": (fish, 0.50), "fern": (fern, 0.47), "flyer": (flyer, 0.45), "ammonite": (ammonite, 1.05)}
ORDER = [("skull", 900), ("swimmer", 1080), ("swimmer", 980), ("flyer", 780), ("ammonite", 290), ("swimmer", 900), ("fish", 700), ("flyer", 660), ("ammonite", 240), ("ammonite", 250), ("fern", 640), ("fish", 620), ("fern", 600), ("flyer", 560)] + [
    ("ammonite", 170), ("fish", 440), ("fern", 440), ("ammonite", 130), ("fern", 380), ("fish", 360), ("ammonite", 105)] * 3


def beds():
    """[(kind, size, middle, turn, team)]: the great ones first, each clear of the rest and of the ways in."""
    rng = np.random.default_rng(SEED)
    out = []
    for kind, size in ORDER:
        ang = KINDS[kind][1] * size / WALL
        for _ in range(700):
            c = W.unit(rng.normal(size=3))
            if any(angle(c, m) < a + ang * 0.95 + 0.03 for m, a in MOUTHS) or any(angle(c, d) < ang + 0.09 for d, *_ in CAGES) or any(angle(c, o[2]) < 0.90 * (ang + o[5]) for o in out):
                continue
            near = [o[4] for o in sorted(out, key=lambda o: -(o[2] @ c))[:3]]
            team = min(range(3), key=lambda t: (near.count(t), sum(o[1] for o in out if o[4] == t)))
            out.append((kind, size, c, rng.uniform(-0.5, 0.5) + (math.pi if rng.random() < 0.5 else 0), team, ang))
            break
    return out


CAGES = [(at(0.42, 2.0), 0.9), (at(-0.50, 3.4), -0.4), (at(0.62, 5.0), 0.2), (at(-0.42, 0.5), 1.3), (at(-1.25, 5.2), 0.6)]
BEDS = beds()


def cage(w, c, turn, team):
    """A rib cage wide enough to fly: a back bone lying in the wall, and hoops of rib curving out of it into the open."""
    s = Slab(w, c, turn, team)
    for k in range(15):
        x = -390 + 780 * k / 14
        p = s.at(x, 0, 34)
        up = -W.unit(p)
        side = np.cross(up, s.a)
        w.plate(p, up, s.a, (52, 44, 49), W.BLUE)
        w.plate(p + up * 40, side, up, (44, 14, 46), team)
        if k % 2 or not 0 < k < 14:
            continue
        big = math.sin(math.pi * (k + 1.5) / 17) ** 0.7
        for e in (-1, 1):
            P = [p + up * (178 * big * (1 - math.cos(t))) + side * e * (28 + 158 * big * math.sin(t)) + s.a * 34 * t for t in np.linspace(0.05, 2.62, 26)]
            w.rod(P, 34, 17, 47, team, normal=s.a, taper=lambda t: 1.15 - 0.6 * t, fill=0.93)


def track(t):
    """Where the walker went: once round the core and a bit, wandering."""
    a = np.asarray(t) * math.tau
    return W.unit(np.stack([np.cos(a), np.sin(a), 0.75 * np.sin(2 * a + 0.4) + 0.2 * np.sin(5 * a)], -1) @ W.frame([0.2, 0.5, 0.8], [0.9, 0.1, 0.3]).T)


def build(w):
    w.part = "fossil"
    for kind, size, c, turn, team, _ in BEDS:
        KINDS[kind][0](Slab(w, c, turn, W.TEAMS[team]), size)
    w.part = "cage"
    for k, (c, turn) in enumerate(CAGES):
        cage(w, c, turn, W.TEAMS[k % 3])
    w.part = "mouth"
    for m, a in MOUTHS:
        u, v = W.tangent_pair(m)
        n = int(math.tau * math.sin(a) * WALL / 48)
        for k in range(n):
            f = math.tau * k / n
            d = W.unit(m * math.cos(a) + (u * math.cos(f) + v * math.sin(f)) * math.sin(a))
            w.plate(d * WALL, d, np.cross(d, m), (30, 32, 43), W.BLUE)
    w.part = "bed"                                             # the beds of the old sea, one on another: every third stands proud
    rows = 48
    for a in range(rows):
        lat = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(lat) * WALL / 92)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            d = at(lat, f)
            if any(angle(d, m) < r + 0.05 for m, r in MOUTHS):
                continue
            w.plate(d * (WALL + (4 if a % 3 == 0 else 20)), d, W.unit(np.cross(AXIS, d)), (64, 9, math.tau * math.cos(lat) * WALL / n * 0.94), W.BLUE)
    w.part = "print"                                           # three toes and a heel, left and right, all the way round
    steps = 58
    for k in range(steps):
        t = (k + 0.5) / steps
        p, q = track(t), track(t + 0.002)
        go = W.unit(q - p - p * ((q - p) @ p))
        side = np.cross(p, go) * (1 if k % 2 else -1)
        c = W.unit(p + side * 0.062) * 446
        for f, long in ((-0.55, 34), (0.0, 44), (0.55, 34)):
            g = go * math.cos(f) + side * math.sin(f)
            w.plate(c + g * (long * 0.5 + 8), p, g, (13, 12, long), W.TEAMS[2 if k % 12 < 6 else 1])
        w.plate(c - go * 10, p, go, (22, 12, 24), W.TEAMS[2 if k % 12 < 6 else 1])
    walk = track(np.linspace(0, 1, 400, endpoint=False))
    w.part = "mud"                                             # ripple marks, broken where something walked
    for d in W.fibonacci(1150):
        off = math.acos(float(np.clip((walk @ d).max(), -1, 1)))
        if off < 0.15:
            continue
        w.plate(d * (446 + 5 * math.sin(d @ AXIS * 40 + 2 * math.sin(d @ _x * 5))), d, W.unit(np.cross(AXIS + 0.3 * _x * math.sin(d @ _y * 5), d)), (21, 6, 38), W.BLUE if math.sin(d @ AXIS * 40 + 2 * math.sin(d @ _x * 5)) > -0.2 else JADE)
    w.part = "pillar"                                          # what the diggers left standing, bed on bed
    for k, d in enumerate(PILLARS):
        u, v = W.tangent_pair(d)
        for a, r in enumerate(np.arange(446, 1062, 44.0)):
            half = 62 + 34 * abs((r - 740) / 320) ** 2 + (13 if a % 3 == 0 else 0)
            n = max(7, int(round(math.tau * half / 58)))
            for b in range(n):
                f = math.tau * (b + 0.5 * (a % 2)) / n
                o = u * math.cos(f) + v * math.sin(f)
                w.plate(d * r + o * half, o, d, (math.tau * half / n * 0.92, 10, 40), W.BLUE if a % 3 == 0 else W.TEAMS[(k + a // 3) % 3])
    ground = [d for d in W.fibonacci(240) if math.acos(float(np.clip((walk @ d).max(), -1, 1))) > 0.2]
    for k, j in enumerate(Q.spaced(np.array(ground) * 440, 115)):
        w.sow(ground[j] * 446, ground[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(420) if all(angle(x, o[2]) > o[5] + 0.03 for o in BEDS) and all(angle(x, m) > a + 0.1 for m, a in MOUTHS) and all(angle(x, c) > 0.4 for c, _ in CAGES)][:40]:
        w.sow(d * (WALL - 12), -d, W.WATER)
    Q.open_lane(w, STARTS, 100)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, fossil=W.TEAMS[2], print=W.TEAMS[2], pillar=W.TEAMS[1], mud=W.TEAMS[1], cage=W.TEAMS[0])


def pillars():
    out = []
    free = lambda d: min(min(angle(d, m) - a for m, a in MOUTHS) - 0.13, min(angle(d, o[2]) - o[5] for o in BEDS if o[1] > 230 or o[0] != "ammonite" and o[1] > 500) - 0.04, min(angle(d, c) for c, _ in CAGES) - 0.45)
    for d in sorted(W.fibonacci(1200), key=free, reverse=True):
        if free(d) > 0 and len(out) < 7 and all(angle(d, p) > 0.6 for p in out):
            out.append(d)
    return out


PILLARS = pillars()
STARTS = ((9, 700, 0),)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def face(k, back=540, fov=84):
    kind, size, c, turn, *_ = BEDS[k]
    s = Slab(None, c, turn, 0)
    return eye(c * back - s.b * 60, c * 1090, s.b, fov)


_c, _t = CAGES[0]
_s = Slab(None, _c, _t, 0)
SHOTS = {
    "whole": {"azimuth": 15, "elevation": -28, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "skull": face(0),
    "swimmer": face(1, 480, 88),
    "cage": eye(_s.at(-560, 0, 190), _s.at(300, 0, 170), -_c, 84),
}
PARTS = {"nucleus": "Dinohall", "cytoplasm": ("Bone", "clumps"), "sky": "Skylights"}
FLORA = [
    {"species": "MapLichen", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.5},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.3},
    {"species": "CaveFlower", "element": "Space", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.7},
    {"species": "StarMoss", "element": "Charge", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "RootCurtain", "element": "Mass", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BoneSnake", "Time"), ("BoneSnake", "Charge"), ("Centipede", "Mass"), ("Flittermouse", "Time"), ("Isopod", "Space"), ("Ammon", "Mass"))]
HIVES = []
