"""Eight dust devils on the cube's corners, turning against each other between the sand and a sky they stir.

Neighbours turn opposite ways, as cogs must, so the wind between any two of them blows one way. That one wind is drawn
three times: on the sand, where it scours looping tracks; in the funnels, where it climbs; and overhead, where the dust
spreads into whorls that run from each funnel to the next. A pilot rides up inside a funnel and out along the sky.
"""
import math

import numpy as np

import land
import world as W

KEY = "dustdevils"
SEED = 101
NAME = "Dust Devils"
DESCRIPTION = "Eight dust devils spin between the sand and the sky, each against its neighbours. Climb the eye of one, spill out into the whorls overhead, and follow the wind down the throat of the next."
ORIGIN = {
    "maker": "eight swarms of small fliers that circled as they climbed, each carrying a prism up and letting it go at the top",
    "today": "a flock moves as one body (the Murmurations cell), and builder colonies carry prisms (BUILDERS_AND_THIEVES 2.4)",
    "needs": "a flock that carries what it lifts: prisms taken up at its foot, held along its path and set down where its circle opens",
}
SAND, SKY = 447.0, 1092.0
CUBE = [W.unit([a, b, c]) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
SPIN = [1 if np.prod(d) > 0 else -1 for d in CUBE]              # one tetrahedron turns one way, the other back
BIG = [s > 0 for s in SPIN]
MIXED = 3                                                        # of four tall and four small, one each wears all three colours
TEAM = [MIXED, 0, 1, 0, 2, 1, 2, MIXED]
STREAMS = 11


def wind(d, soft=0.02):
    """The stream function of eight whirls on a sphere: the wind runs along the lines where it holds one value."""
    d = np.asarray(d)
    return sum((1.25 if b else 0.8) * s * np.log(1 + soft - d @ c) for c, s, b in zip(CUBE, SPIN, BIG)) + 0.10 * land.noise(SEED, 7.0)(d)


class Devil:
    def __init__(self, k):
        self.d, self.k, self.big, self.turn = CUBE[k], k, BIG[k], SPIN[k]
        self.u, self.v = W.tangent_pair(self.d)
        self.foot = SAND + 30
        self.tall = SKY - 26 - self.foot

    def spine(self, t):
        """A rope that leans and sways, held at the sand and at the sky."""
        a = 2.0 * t * math.pi + self.k * 1.9
        sway = 74 * math.sin(math.pi * t) ** 0.8 + 22 * math.sin(3 * math.pi * t)
        return self.d * (self.foot + self.tall * t) + (self.u * math.cos(a) + self.v * math.sin(a)) * sway

    def girth(self, t):
        g = 50 + 88 * t ** 1.3 + 155 * max(0, (t - 0.55) / 0.45) ** 2.6 + 42 * math.exp(-t / 0.035) + 6 * math.sin(26 * t)
        return g * (1.0 if self.big else 0.72)

    def p(self, t, a, out=1.0):
        c = self.spine(t)
        z = W.unit(self.spine(min(1, t + 0.01)) - self.spine(max(0, t - 0.01)))
        x = W.unit(self.u - z * (z @ self.u))
        return c + (x * math.cos(a) + np.cross(z, x) * math.sin(a)) * self.girth(t) * out

    def mid(self, c):
        return self.spine(min(1.0, max(0.0, (c @ self.d - self.foot) / self.tall)))


def funnel(w, q):
    own = lambda m: W.TEAMS[(m if TEAM[q.k] == MIXED else TEAM[q.k]) % 3]
    out = lambda c: c - q.mid(c)
    n = STREAMS if q.big else 9
    w.part = "wall"
    for m in range(n):                                    # streams of dust winding up, each begun and ended at its own height
        lo, hi = 0.02 + 0.05 * (m * 5 % 3), 0.985
        wound = 2.2 + 0.04 * math.sin(m * 2.4)
        pts = [q.p(t, q.turn * (wound * math.tau * t ** 0.75) + m * math.tau / n, 1.0 + 0.035 * math.sin(9 * t + m)) for t in np.linspace(lo, hi, 300)]
        dom = W.BLUE if m % 4 == 1 else own(m)
        w.rod(pts, 21, 4, 36, dom, normal=out, taper=lambda t: 0.44 + 0.76 * t, fill=0.82)
    w.part = "rope"
    for m in range(2):                                    # the rope at the heart, tight and fast, clear of the wall
        pts = [q.p(t, q.turn * 5.2 * math.tau * t ** 0.9 + m * math.pi, 0.30) for t in np.linspace(0.16, 0.90, 400)]
        w.rod(pts, 6, 4, 24, W.BLUE, normal=out)
    w.part = "skirt"
    for ring in range(3):                                 # sand flung up round the foot
        r, h = q.girth(0) * (1.28 + 0.40 * ring), 6 + 20 * ring + 6 * ring * ring
        count = round(math.tau * r / (30 + 6 * ring))
        for j in range(count):
            a = q.turn * (j * math.tau / count + 0.4 * ring)
            o = q.u * math.cos(a) + q.v * math.sin(a)
            go = (-q.u * math.sin(a) + q.v * math.cos(a)) * q.turn
            lift = h + 13 * math.sin(3 * a + ring)
            w.plate(q.d * (SAND + 14 + lift) + o * r, W.unit(o * 0.8 + q.d), go + q.d * 0.5 + o * 0.3, (13 - 2 * ring, 4, 25 - 3 * ring), own(j // 4) if (j + ring) % 3 else W.BLUE)
    if q.big:
        w.sow(q.spine(0.0) - q.d * 6, q.d, W.CLIMB)
    for a in np.arange(4) * math.tau / 4 + q.k:
        o = q.u * math.cos(a) + q.v * math.sin(a)
        c = W.unit(q.d * SAND + o * (200 if q.big else 160))
        w.sow(c * (SAND + 5), c, W.LEDGE)


def stir(w, r, levels, step, size, part, clear, fill=0.84):
    """The wind drawn at one height: bars along the lines it runs on, coloured by the whirl that turns them."""
    w.part = part
    V, _F = land.ball()
    f = wind(V)
    axes = np.array(CUBE)
    for j, at in enumerate(levels):
        for run in land.lines(f, at):
            n = round(land.span(run) * r / step)
            if n < 3:
                continue
            mid, go, L = land.even(run, n)
            for k in range(len(mid)):
                c = axes @ mid[k]
                near = int(np.argmax(c))
                away = math.acos(min(1.0, c[near])) * r
                if away < clear * (1.0 if BIG[near] else 0.76):
                    continue
                shade = (k // 9 + j) % 4
                w.plate(mid[k] * (r + 7 * math.sin(j * 2.1)), mid[k], go[k], (size[0], size[1], L[k] * r * fill),
                        W.BLUE if shade == 0 or away > 0.62 * r and shade < 3 else W.TEAMS[(TEAM[near] if TEAM[near] != MIXED else k // 9) % 3])
                if part == "dust":
                    continue
                if (k * 3 + j) % 23 == 0:
                    if part == "sky":
                        w.sow(mid[k] * (r - 14), -mid[k], W.WATER)
                    else:
                        w.sow(mid[k] * (r + 5), mid[k], W.BED if k % 2 else W.BASKET)


def build(w):
    for k in range(8):
        funnel(w, Devil(k))
    stir(w, SAND, np.linspace(-2.6, 2.6, 23), 38, (10, 3.5), "sand", 150)
    stir(w, SKY, np.linspace(-2.0, 2.0, 12), 56, (15, 4), "sky", 305)
    stir(w, 612, np.linspace(-1.9, 1.9, 9), 58, (8, 4), "dust", 175, 0.46)          # and the grit it carries between
    stir(w, 872, np.linspace(-1.7, 1.7, 8), 74, (9, 4), "dust", 250, 0.42)


def ride(k, t, a, out, t2, a2, out2, fov=80):
    q = Devil(k)
    e = q.p(t, a, out)
    return {"pos": e.tolist(), "target": q.p(t2, a2, out2).tolist(), "fov": fov, "up": q.d.tolist() if abs(t2 - t) < 0.4 else q.u.tolist()}


SHOTS = {
    "whole": {"azimuth": 186, "elevation": 20, "radius": 1100, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "foot": ride(7, 0.22, 0.6, 4.6, 0.36, 0, 0.0, 78),
    "eye": ride(7, 0.10, 0.8, 0.62, 0.95, 0, 0.0, 84),
    "sky": ride(7, 0.80, 1.4, 1.9, 0.86, 3.6, 2.6, 84),
}
PARTS = {"nucleus": "Windings", "membrane": "Veins", "cytoplasm": ("Grain", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 1.7},
    {"species": "RockJasmine", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 3.0},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "Thistledown", "element": "Time", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 1.3},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 16, "sites": W.WATER, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Dragonfly", "Space"), ("Spore", "Time"), ("FrilledLizard", "Charge"), ("Tern", "Mass"), ("Tumbleweed", "Space"), ("Jerboa", "Time"))]
HIVES = []
