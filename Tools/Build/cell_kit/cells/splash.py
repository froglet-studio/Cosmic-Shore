"""One splash in six moments, set round the core: the drop that falls, the first ring, the crown, the crown closing to a
dome, the jet that leaps from its floor, and the jet coming apart into beads.

The sea lies at 520 out. Every moment stands on its own ring of ripples, and the ripples of neighbours meet along the
lines between them. Rain thrown by one moment flies over to the next, so the order can be followed from the cockpit.
"""
import math

import numpy as np

import land
import world as W

KEY = "splash"
SEED = 127
NAME = "Splash"
DESCRIPTION = "One splash caught at six moments round the core. Follow the rain from the falling drop to the crown, slip through a tear in the closing dome, and circle the jet as it breaks into beads."
ORIGIN = {
    "maker": "a drop of loose prisms that fell on a sea of them, and froze as it flew",
    "today": "mass stays where it is laid and nothing in the cell falls (ECOSYSTEM 41.3.3)",
    "needs": "loose mass that takes a push and carries it on to its neighbours, then sets hard where it has got to",
}
X, Y, Z = np.eye(3)
SEA = 520.0
FINGERS = 18
SITES = (X, Y, Z, -X, -Y, -Z)                                     # each a quarter turn from the one before
CRATER = (70, 150, 185, 190, 200, 150)                            # where each one's ripples begin
SWING = (5, 13, 16, 18, 24, 21)                                   # and how high they stand there
# what turns round each axis: (away from the axis along the sea, height above it), from the floor up
RING = ((60, -72), (118, -58), (150, -10), (172, 40), (212, 92), (268, 128))
CROWN = ((60, -84), (128, -66), (166, -14), (178, 60), (194, 150), (226, 250), (282, 338))
DOME = ((60, -84), (130, -66), (172, -10), (196, 80), (196, 180), (160, 268), (98, 326), (44, 350))
BOWL = ((140, -46), (176, -16), (205, 30), (232, 40), (262, 12))
JET = ((112, -50), (74, -22), (52, 40), (44, 110), (30, 175), (37, 235), (31, 290), (15, 335))
FALLING = ((22, 236), (74, 256), (100, 312), (96, 372), (70, 440), (36, 505), (17, 560))


def along(P, t):
    """A smooth line through the points P, t in 0..1."""
    P = np.asarray(P, float)
    x = min(max(t, 0.0), 1.0) * (len(P) - 1)
    i = min(int(x), len(P) - 2)
    f = x - i
    a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
    return b + 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))


class Moment:
    def __init__(self, k):
        self.k, self.d = k, SITES[k]
        self.u, self.v = W.tangent_pair(self.d)
        self.own, self.other = W.TEAMS[k % 3], W.BLUE           # one colour to a moment: threads of a second team hid the shape

    def at(self, phi, far, h):
        a = far / SEA
        return (self.d * math.cos(a) + (self.u * math.cos(phi) + self.v * math.sin(phi)) * math.sin(a)) * (SEA + h)

    def skin(self, w, P, cols, colour, tall=34, top=lambda phi: 1.0, bottom=0.0, gone=lambda phi, t: False, thick=4):
        """A sheet turned round the axis along the line P: `cols` lines of panes, each running the way the water ran."""
        run = [self.at(0, *along(P, t)) for t in np.linspace(0, 1, 60)]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(run, axis=0), axis=1))]
        rows = max(3, round(s[-1] / tall))
        place = lambda q: float(np.interp(q * s[-1], s, np.linspace(0, 1, 60)))
        for i in range(cols):
            phi = math.tau * i / cols
            for j in range(rows):
                q = (j + 0.5 * (i % 2) + 0.25) / rows
                t = place(q)
                if t > top(phi) or t < bottom or gone(phi, t):
                    continue
                c, up = self.at(phi, *along(P, t)), self.at(phi, *along(P, min(1, t + 0.01))) - self.at(phi, *along(P, max(0, t - 0.01)))
                side = self.at(phi + 0.01, *along(P, t)) - self.at(phi - 0.01, *along(P, t))
                wide = np.linalg.norm(side) / 0.02 * math.tau / cols
                if wide < 5:
                    continue
                w.plate(c, np.cross(side, up), up, (wide * 0.84, thick, s[-1] / rows * 0.86), colour(i, t))


def drop(w, c, r, dom, stretch=1.0):
    """A bead: six panes for a small one, a shell of them for a large one."""
    up = W.unit(c)
    n = 6 if r < 17 else max(12, round(4 * math.pi * r * r / 20 ** 2))
    u, v = W.tangent_pair(up)
    D = (np.array((up, -up, u, -u, v, -v)) if n == 6 else W.fibonacci(n))
    side = 1.25 * r if n == 6 else 16.5
    for d in D:
        w.plate(np.asarray(c) + d * r + up * (d @ up) * r * (stretch - 1), d, up if abs(d @ up) < 0.9 else u, (side, 3.5, side), dom)


def fingers(w, m, P, reach, bead, rise=0.0, inward=False):
    """The rim drawn out into fingers, each with a bead on its end and smaller ones already thrown."""
    for i in range(FINGERS):
        phi = math.tau * i / FINGERS
        end, back = along(P, 1.0), along(P, 0.95)
        go = (end - back) / np.linalg.norm(end - back)
        L = reach * (0.7 + 0.5 * abs(math.sin(i * 2.3 + m.k)))
        fall = np.array((0.35, -0.45 + rise))
        path = [m.at(phi, *(end + go * L * x + fall * L * x * x)) for x in np.linspace(0.03, 1, 8)]
        w.part = "finger"
        w.rod(path, 12, 9, 19, W.BLUE, normal=m.d, taper=lambda x: 1.1 - 0.5 * x)
        r = bead * (0.8 + 0.4 * abs(math.sin(i * 1.3)))
        tip = m.at(phi, *(end + go * (L + r + 5) + fall * L))
        w.part = "bead"
        drop(w, tip, r, W.BLUE if i % 3 else m.own)
        far = end + go * (L + 1.2 * r) + fall * L
        way = go + 2 * fall
        for n in range(1, 4):
            q = far + way * (26 + 5 * n) * n + np.array((0, -3.0 * n * n))
            size = 11 - 2.4 * n
            c = m.at(phi + 0.02 * math.sin(i * 4 + n), *q)
            w.add(c, W.frame(way[0] * (m.at(phi, 60, 0) - m.at(phi, 0, 0)) + W.unit(c), m.d), (size, size, size * 1.5), W.BLUE if n % 2 else m.own)


def rain(w, a, b):
    """The drops one moment throws to the next: three arcs that a pilot can follow over."""
    w.part = "rain"
    for i, lift in enumerate((-0.13, 0.0, 0.13)):
        side = np.cross(a.d, b.d)
        for x in np.linspace(0.30, 0.74, 15):
            ang = x * math.pi / 2
            d = W.unit(a.d * math.cos(ang) + b.d * math.sin(ang) + side * lift * (0.6 + math.sin(math.pi * x)))
            r = SEA + 95 + 300 * (1 - ((x - 0.52) / 0.42) ** 2) + 26 * i
            go = W.unit(b.d * math.cos(ang) - a.d * math.sin(ang))
            size = 8 + 7 * abs(math.sin(9 * x + i))
            w.add(d * r, W.frame(go, d), (size, size * 0.8, size * 2.0), W.BLUE if round(x * 31) % 3 else a.own)


def swell(D):
    """The height of the sea at directions D: every moment's rings, added up."""
    D = np.atleast_2d(D)
    h = np.zeros(len(D))
    for k, s in enumerate(SITES):
        far = np.arccos(np.clip(D @ s, -1, 1)) * SEA
        q = np.maximum(far - CRATER[k], 0)
        h += SWING[k] * np.cos(q / 16.6) * np.exp(-q / 260) * (far > CRATER[k] - 20)
    return h


def sea(w, m):
    """Rings of panes from the crater's lip to the line where the neighbours' rings begin."""
    w.part = "sea"
    others = [s for s in SITES if s is not m.d]
    j = 0
    far = CRATER[m.k] + (70 if m.k == 4 else 26)
    while far < 520:
        a = far / SEA
        n = round(math.tau * SEA * math.sin(a) / 42)
        crest = math.cos((far - CRATER[m.k]) / 16.6)
        for i in range(n):
            phi = math.tau * (i + 0.5 * (j % 2)) / n
            d = W.unit(m.at(phi, far, 0))
            if max(d @ s for s in others) > d @ m.d - 0.028:
                continue
            h = float(swell(d)[0])
            slope = float(swell(W.unit(m.at(phi, far + 3, 0)))[0] - swell(W.unit(m.at(phi, far - 3, 0)))[0]) / 6
            out = W.unit(m.at(phi, far + 3, 0) - m.at(phi, far - 3, 0))
            up = W.unit(d - out * slope)
            w.plate(d * (SEA + h), up, np.cross(out, d), (17, 4, 42 * 0.86), m.own if crest > 0.55 else m.other if crest < -0.9 else W.BLUE)
            if (i * 7 + j * 3) % 23 == 0:
                w.sow(d * (SEA + h + 6), up, W.BED if (i + j) % 3 else W.BASKET)
        far += 26
        j += 1


def comb(m, every=4):
    """The colours of a crown: a white line up to every finger, its team between, the next team's thread beside it."""
    return lambda i, t: W.BLUE if i % every == 0 or t > 0.93 else m.other if i % every == 2 and t > 0.45 else m.own


def scallop(depth, cols=FINGERS):
    return lambda phi: 1 - depth * (0.5 - 0.5 * math.cos(cols * phi))


TEARS = ((0.25, 0.30, 0.16), (1.75, 0.24, -0.2), (3.3, 0.33, 0.2), (4.9, 0.26, -0.14))      # round, half as wide, lean


def torn(phi, t):
    """The dome's four doors: tears in the sheet, pointed at both ends, leaning the way it was pulled."""
    if not 0.26 < t < 0.84:
        return False
    x = (t - 0.55) / 0.29
    return any(abs((phi - p - lean * x + math.pi) % math.tau - math.pi) < wide * (1 - x * x) for p, wide, lean in TEARS)


def peaks(w, M):
    """Where the rings of three moments meet the sea is thrown up in a point, and a smaller one where only two do."""
    corners = [(W.unit([a, b, c]), 118, 40) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    edges = [(W.unit(a.d + b.d), 62, 26) for i, a in enumerate(M) for b in M[i + 1:] if abs(a.d @ b.d) < 0.5]
    for k, (d, tall, foot) in enumerate(corners + edges):
        w.part = "peak"
        u, v = W.tangent_pair(d)
        base = SEA + float(swell(d)[0]) + 8
        legs = 9 if tall > 100 else 6
        own = W.TEAMS[k % 3]
        for i in range(legs):
            a = math.tau * i / legs
            out = lambda x: d * (base + tall * x) + (u * math.cos(a + 0.9 * x) + v * math.sin(a + 0.9 * x)) * (foot * (1 - x) ** 1.7 + 7)
            w.rod([out(x) for x in np.linspace(0, 1, 8)], 12, 5, 21, W.BLUE if i % 3 == 0 else own, normal=lambda c: c - d * (c @ d), taper=lambda x: 1.25 - 0.8 * x)
        h = base + tall
        for r in ((13, 9, 6) if tall > 100 else (9, 6)):
            h += r + 12
            drop(w, d * h, r, W.BLUE if r != 9 else own)
            h += r


def build(w):
    M = [Moment(k) for k in range(6)]
    fall, first, crown, dome, jet, beads = M
    w.part = "drop"
    fall.skin(w, FALLING, 26, lambda i, t: W.BLUE if t > 0.84 or (i + 17 * t) % 13 < 3 else fall.other if (i + 17 * t) % 13 > 10.5 and t > 0.25 else fall.own, 26)
    for h, r in ((590, 11), (622, 7)):
        drop(w, fall.d * (SEA + h), r, W.BLUE)
    w.part = "dimple"
    for r, h in ((24, -8), (50, -4)):
        w.ring(fall.d * (SEA + h), fall.d, r, 17, 4, max(5, round(math.tau * r / 26)), fall.own, face="axis")
    w.part = "crown"
    first.skin(w, RING, 72, comb(first), 30, scallop(0.10))
    fingers(w, first, RING, 62, 10, 0.10)
    w.part = "crown"
    crown.skin(w, CROWN, 72, comb(crown), 34, scallop(0.13))
    fingers(w, crown, CROWN, 84, 14, 0.12)
    w.part = "crown"
    dome.skin(w, DOME, 72, comb(dome), 34, gone=torn)
    w.part = "mist"
    for i in range(46):                                              # what still falls inside it
        t = (i + 0.5) / 46
        c = dome.at(i * W.GOLDEN, 25 + 105 * w.rng.random(), -20 + 300 * t)
        size = 7 + 6 * w.rng.random()
        w.add(c, W.frame(dome.d, dome.u), (size, size, size * 1.7), W.BLUE if i % 3 else dome.own)
    w.part = "spout"
    for i in range(12):
        phi = math.tau * i / 12
        w.rod([dome.at(phi + 0.7 * x, 34 - 20 * x, 366 + 190 * x) for x in np.linspace(0, 1, 9)], 9, 6, 22, W.BLUE if i % 2 else dome.own, normal=dome.d, taper=lambda x: 1.1 - 0.6 * x)
    drop(w, dome.d * (SEA + 590), 18, W.BLUE)
    w.part = "jet"
    jet.skin(w, BOWL, 60, lambda i, t: W.BLUE if i % 5 == 0 or t > 0.8 else jet.other if i % 5 == 3 else jet.own, 32)
    jet.skin(w, JET, 24, lambda i, t: W.BLUE if (i + 15 * t) % 8 < 2 else jet.other if (i + 15 * t) % 8 > 7 else jet.own, 28, thick=5)
    drop(w, jet.d * (SEA + 412), 62, jet.own, 1.1)
    drop(w, jet.d * (SEA + 510), 20, W.BLUE)
    drop(w, jet.d * (SEA + 552), 11, jet.own)
    w.part = "thrown"
    for i in range(14):                                              # threads the jet flings off as it climbs
        phi, start = i * W.GOLDEN, 70 + 210 * (i % 7) / 6
        reach, lift = 90 + 60 * abs(math.sin(i * 1.7)), 70 + 50 * abs(math.sin(i * 2.9))
        path = [jet.at(phi + 0.5 * x, 58 + reach * x, start + 4 * lift * x * (0.62 - x) + 30 * x) for x in np.linspace(0, 1, 12)]
        w.rod(path[:8], 8, 6, 17, W.BLUE if i % 2 else jet.own, normal=jet.d, taper=lambda x: 1.2 - 0.6 * x)
        for x in path[9:]:
            drop(w, x, 7.5, W.BLUE if i % 2 else jet.own)
    w.part = "beads"
    beads.skin(w, ((60, -70), (120, -54)) + BOWL[1:4], 44, lambda i, t: W.BLUE if i % 4 == 0 else beads.own, 32)
    h = 18.0
    for i, r in enumerate((46, 13, 58, 16, 44, 11, 33, 9, 24, 14)):
        h += r
        drop(w, beads.d * (SEA + h), r, W.BLUE if r < 20 else beads.own if i % 4 else beads.other, 1.12 if r > 20 else 1.0)
        h += 1.12 * r + 7
    for i in range(30):                                              # the last of the rain, coming down round it
        phi, far = i * W.GOLDEN, 90 + 150 * w.rng.random()
        r = 6 + 9 * w.rng.random()
        drop(w, beads.at(phi, far, 70 + 330 * w.rng.random()), r, W.BLUE if i % 2 else beads.own)
    for a, b in zip(M, M[1:]):
        rain(w, a, b)
    peaks(w, M)
    for m in M:
        sea(w, m)
    for m, P, t in ((first, RING, 0.7), (crown, CROWN, 0.55), (crown, CROWN, 0.8), (dome, DOME, 0.4), (dome, DOME, 0.62), (jet, BOWL, 0.72)):
        for i in range(6):
            phi = math.tau * (i + 0.5) / 6
            c = m.at(phi, *along(P, t))
            n = np.cross(m.at(phi + 0.01, *along(P, t)) - c, m.at(phi, *along(P, t + 0.01)) - c)
            n = W.unit(n) if n @ (c - m.d * (c @ m.d)) > 0 else -W.unit(n)
            w.sow(c + n * 8, n, W.CLIMB if i % 2 else W.LEDGE)


def look(k, phi, far, h, h2, far2=0.0, fov=78):
    m = Moment(k)
    a = m.at(phi, far, h)
    return {"pos": a.tolist(), "target": m.at(phi + math.pi, far2, h2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 315, "elevation": 25, "radius": 980, "distance": 1.0, "centreOrigin": True, "fov": 48},
    "crown": look(2, 0.6, 470, 330, 130, fov=66),
    "dome": look(3, 0.45, 330, 200, 150, fov=78),
    "jet": look(4, 1.0, 300, 170, 230, fov=88),
    "beads": look(5, 0.4, 300, 240, 210, fov=84),
}
PARTS = {"nucleus": "Moonbase", "membrane": "Highdive", "cytoplasm": ("Backflip", "clumps"), "sky": "Veryloud"}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.3},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 0.9},
    {"species": "Snowflake", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Frond", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Space"), ("Ray", "Mass"), ("Salp", "Time"), ("Swift", "Charge"), ("Tern", "Time"), ("Nettle", "Space"))]
HIVES = []
