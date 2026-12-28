"""A sea of sand blown right round the core: nine great ridges that run from pole to pole, and crescents on the march between them.

One wind circles the core. Every ridge climbs slowly on the side the wind comes from, in long ripples that follow its brink, and drops
steeply on the other, combed straight down where the sand has slid. The brinks swing from side to side, rise into summits and sink into
passes, and at the wind's two still poles all nine wind together into a star. A pilot runs a street between two ridges, skims up a back
in the ripples, drops off the brink through the smoke, or dives through a pit where sand drains to the core.
"""
import math

import numpy as np

import world as W

KEY = "dunes"
SEED = 83
NAME = "Dunes"
DESCRIPTION = "A sea of sand blown right round the core. Run the streets between great ridges, skim up a back and drop off the brink through blowing sand, or climb to a pole where every ridge meets in a star."
ORIGIN = {
    "maker": "small builders that carry loose prisms downwind and set each one in the lee of the last, so heaps rise, slump and march",
    "today": "builder colonies carry loose prisms home and lay them into walls round a nest (BUILDERS_AND_THIEVES 2.4, 3)",
    "needs": "a builder with no nest, that lays what it carries wherever another prism shelters the spot, and takes from the side that has no shelter",
}
FLOOR = 560.0                     # the streets between the ridges
PIT = 92.0                        # a pit's mouth, across half
TALL = 0.54                       # a crescent's height, as a share of its reach
AXIS = W.unit([0.25, 0.9, 0.35])
U, V = W.tangent_pair(AXIS)
RIDGES = 9
BRINK = 0.70                      # where across a ridge its brink stands, 0 to 1 downwind
END = 1.50                        # how near the poles the ridges are drawn


def spot(p, b):
    """The direction at p ridges round the world and b up it: the ridges swing together, and wind up towards the poles."""
    q = math.tau * p / RIDGES
    a = q + 0.17 * math.sin(3.1 * b + 2 * q) + 0.075 * math.sin(6.7 * b - 3 * q) + 1.15 * math.copysign((abs(b) / (math.pi / 2)) ** 3.5, b)
    return AXIS * math.sin(b) + (U * math.cos(a) + V * math.sin(a)) * math.cos(b)


def height(p, b):
    k, t = math.floor(p) % RIDGES, p % 1
    tall = (165 + 85 * math.sin(2.6 * b + 2.2 * k) + 26 * math.sin(6.1 * b + k)) * math.cos(b) ** 0.55
    rise = 0.5 - 0.5 * math.cos(math.pi * (t / BRINK) ** 0.95) if t < BRINK else (1 - (t - BRINK) / (1 - BRINK)) ** 1.25
    return FLOOR + 300 * (abs(b) / (math.pi / 2)) ** 7 + tall * rise


def sand(p, b):
    return spot(p, b) * height(p, b)


def lie(p, b):
    c = sand(p, b)
    n = W.unit(np.cross(sand(p + 0.012, b) - c, sand(p, b + 0.006) - c))
    return c, n if n @ c > 0 else -n


def wind(d):
    """The way the wind blows: round the axis, across every ridge."""
    d = np.asarray(d)
    return W.unit(np.cross(AXIS, d))


class Place:
    """Flat ground round a direction, laid on the sphere: at(x, y, h) is x units downwind, y across, h above the streets."""

    def __init__(self, d, x):
        self.d, self.x = W.unit(d), W.unit(x - W.unit(d) * (W.unit(d) @ x))
        self.y = np.cross(self.d, self.x)

    def at(self, x, y, h=0.0):
        far = math.hypot(x, y)
        if far < 1e-6:
            return self.d * (FLOOR + h)
        a = far / FLOOR
        return (self.d * math.cos(a) + (self.x * x + self.y * y) / far * math.sin(a)) * (FLOOR + h)


def outline(s):
    """A crescent seen from above, by v (-1 one horn, 1 the other): where its brink is, its toe, and how tall it stands."""
    return (lambda v: -0.12 * s + 1.05 * s * abs(v) ** 2.3, lambda v: -1.35 * s + 2.28 * s * abs(v) ** 2.0,
            lambda v: TALL * s * max(0.0, 1 - abs(v) ** 2.2) ** 0.85)


def crescent(p, s):
    """The surfaces of a crescent s units from its middle to a horn: back(u, v) from toe to brink, lee(u, v) from brink to foot."""
    brink, toe, tall = outline(s)

    def back(u, v):
        x = toe(v) + (brink(v) - toe(v)) * u
        return p.at(x, v * s * (1 - 0.10 * u), tall(v) * (0.5 - 0.5 * math.cos(math.pi * u ** 0.92)) * (1.0 + 0.06 * math.sin(math.pi * u)))

    def lee(u, v):
        h = tall(v)
        return p.at(brink(v) + (0.10 + 0.80 * u) * h * (1 - 0.25 * u), v * s * (0.90 + 0.04 * u), h * (1 - u) ** 1.15)
    return back, lee


def pane(w, f, u, v, du, dv, wide, thick, along, dom, floor=5.0):
    """One prism on f at (u, v), long across the wind (along='v') or down the slope (along='u')."""
    lo, hi, left, right = max(0.0, u - du), min(1.0, u + du), max(-1.0, v - dv), min(1.0, v + dv)
    a, b = f(hi, v) - f(lo, v), f(u, right) - f(u, left)
    n = np.cross(a, b)
    c = f(u, v)
    n = n if n @ c > 0 else -n
    run = b if along == "v" else a
    long = np.linalg.norm(run)
    room = np.linalg.norm(n) / max(long, 1e-6)            # what is left across it, however the lines slant
    if min(long, room) >= floor:
        w.plate(c, n, run, (min(wide, room * 0.78), thick, long * 0.86), dom)


def dune(w, d, s, dom, smoke):
    p = Place(d, wind(d))
    back, lee = crescent(p, s)
    w.part = "crest"
    n = max(10, round(2.7 * s / 30))
    edge = [back(1.0, v) for v in np.sin(np.linspace(-math.pi / 2, math.pi / 2, 4 * n)) * 0.985]
    w.rod([q + W.unit(q) * 5 for q in edge], 12, 6, 30, W.BLUE, normal=W.unit, fill=0.9)
    w.part = "back"
    rows = max(5, round(1.23 * s / 27))
    for i in range(rows):
        u = (i + 0.35) / rows
        wide = np.linalg.norm(back(u, 0.98) - back(u, 0)) + 0.6 * s
        m = max(6, round(2 * wide / 46))
        for j in range(m):
            v = -1 + 2 * (j + 0.5) / m
            ripple = 0.35 / rows * math.sin(9 * v + i * 0.7)
            pane(w, back, min(0.97, max(0.02, u + ripple)), v, 0.5 / rows, 1 / m, 17, 4, "v", dom)
    w.part = "lee"
    m = max(12, round(2.5 * s / 20))
    rows = max(2, round(0.8 * s / 50))
    for i in range(rows):
        for j in range(m):
            v = (-1 + 2 * (j + 0.5) / m) * 0.93
            pane(w, lee, (i + 0.55) / rows * 0.97, v, 0.45 / rows, 1 / m, 9, 3, "u", W.BLUE if (i + j // 3) % 4 else dom)
    if smoke:
        w.part = "smoke"
        for j in range(-6, 7):
            v = j / 9.0
            q = back(1.0, v)
            for k in range(7):
                far = 26 + 34 * k + 5 * k * k
                at = q + p.x * far + W.unit(q) * (16 + 0.34 * far + 14 * math.sin(k * 0.9 + j * 1.3)) + p.y * 8 * math.sin(k + j)
                w.plate(at, W.unit(q), p.x + W.unit(q) * 0.3, (4.5 - 0.4 * k, 3, 24 - 2 * k), dom if (j + k) % 3 else W.BLUE)
    for v in (-0.5, -0.2, 0.15, 0.45):
        q = back(0.97, v)
        w.sow(q + W.unit(q) * 8, W.unit(q), W.LEDGE)
    q = p.at(0.85 * s, 0)
    w.sow(q, W.unit(q), W.CLIMB)
    for y in (-0.42, 0.42):
        q = p.at(0.95 * s, y * s)
        w.sow(q, W.unit(q), W.BED)


PITS = [spot(k + 0.02, b) for k, b in ((0, 0.42), (1, -0.55), (3, 0.10), (4, 0.72), (6, -0.25), (7, 0.55))]
MARCH = [(k + 0.04, b, s) for k, b, s in ((0, -0.35, 74), (1, 0.25, 82), (2, -0.10, 88), (2, 0.55, 66), (3, -0.62, 72), (4, -0.05, 84), (5, 0.35, 88),
                                           (5, -0.42, 78), (6, 0.52, 74), (7, -0.12, 86), (8, 0.22, 88), (8, -0.52, 74))]


def open_ground(c, far=16.0):
    """False over a pit."""
    d = W.unit(c)
    return all(math.acos(min(1.0, float(d @ q))) * FLOOR > PIT + far for q in PITS)


def ridges(w):
    lanes = 14
    for k in range(RIDGES):
        own, shade = W.TEAMS[k % 3], W.TEAMS[(k + 2) % 3]
        w.part = "back"
        for i in range(lanes):                                  # the long ripples of the back: fewer of them where the ridges close in
            t = BRINK * (i + 0.55) / lanes
            least = (0.0, 0.56, 0.30, 0.56)[(i + 2) % 4]
            step = 48 / FLOOR
            for j, b in enumerate(np.arange(-END, END, step)):
                if math.cos(b) < least or (math.cos(b) < 0.10 and i % 4):
                    continue
                c, n = lie(k + t, b)
                if height(k + t, b) < FLOOR + 30 and not open_ground(c):
                    continue
                go = sand(k + t, b + step / 2) - sand(k + t, b - step / 2)
                pitch = np.linalg.norm(sand(k + t + BRINK / lanes / 2, b) - sand(k + t - BRINK / lanes / 2, b)) * (1 if math.cos(b) > 0.56 else 2 if math.cos(b) > 0.30 else 4)
                lean = W.unit(n + 0.30 * np.cross(go / np.linalg.norm(go), n) * (1 if i % 2 else -1))
                w.plate(c, lean, go, (min(27, pitch * 0.74), 5, np.linalg.norm(go) * 0.90), own)
                if (i * 5 + j * 3 + k) % 29 == 0:
                    w.sow(c + n * 5, n, W.BED if i < 5 else W.LEDGE)
        w.part = "slide"
        b = -END
        while b < END:                                          # the steep side, combed downhill
            wide = 25.0
            for row in range(3):
                t0, t1 = (BRINK + 0.012 + (0.96 - BRINK) * (row + e) / 3 for e in (0.04, 0.96))
                p, q = sand(k + t0, b), sand(k + t1, b)
                _c, n = lie(k + (t0 + t1) / 2, b)
                if row < 2 or open_ground(q):
                    w.plate((p + q) / 2, n, q - p, (wide * 0.72, 4, np.linalg.norm(q - p) * 0.94), shade)
            b += wide / height(k + BRINK, b)
        w.part = "brink"
        pts = [sand(k + BRINK, b) for b in np.linspace(-END, END, 260)]
        w.rod([q + W.unit(q) * 6 for q in pts], 15, 9, 33, W.BLUE, normal=W.unit)
        smoke(w, k, own)


def smoke(w, k, dom):
    """Sand blown off the summits: long streaks that lift and thin out downwind."""
    w.part = "smoke"
    for j, b in enumerate(np.linspace(-1.05, 1.05, 34)):
        top = height(k + BRINK, b)
        if top < FLOOR + 185:
            continue
        q = sand(k + BRINK, b)
        g, up = wind(q / top), q / top
        for i in range(6):
            far = 30 + 36 * i + 5 * i * i
            at = q + g * far + up * (14 + 0.30 * far + 13 * math.sin(i * 0.9 + j * 1.3)) + np.cross(g, up) * 8 * math.sin(i + j)
            w.plate(at, up, g + up * 0.3, (6 - 0.6 * i, 3, 27 - 2 * i), dom if (j + i) % 3 else W.BLUE)


def pit(w, d, k):
    """A funnel where sand drains to the core, as an antlion digs it: rings of plates, steep, with a clear throat."""
    w.part = "pit"
    u, v = W.tangent_pair(d)
    rows = 6
    for i in range(rows):
        t = i / (rows - 1)
        r = 52 + (PIT - 52) * (1 - t) ** 1.7
        h = FLOOR - 4 - (FLOOR - 452) * t
        n = round(math.tau * r / 25)
        for j in range(n):
            a = (j + 0.5 * (i % 2)) * math.tau / n + 0.25 * i
            o = u * math.cos(a) + v * math.sin(a)
            slope = W.unit(d + o * 0.42 * (1 - t))
            w.plate(d * h + o * r, W.unit(o - d * 0.42 * (1 - t)), slope, (19, 3, 26), W.TEAMS[k % 3] if (i + j // 2) % 3 else W.BLUE)


def build(w):
    ridges(w)
    for k, d in enumerate(PITS):
        pit(w, d, k)
    for i, (p, b, s) in enumerate(MARCH):
        dune(w, spot(p, b), s, W.TEAMS[(int(p) + 2) % 3], False)


def view(p, b, up, q, c, up2, fov=84):
    a = sand(p, b)
    a = a + W.unit(a) * up
    t = sand(q, c)
    return {"pos": a.tolist(), "target": (t + W.unit(t) * up2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


def over(k):
    """Above a pit, looking down its throat at the core."""
    d = PITS[k]
    u, _v = W.tangent_pair(d)
    return {"pos": (d * 780 + u * 150).tolist(), "target": (d * 500).tolist(), "fov": 74, "up": u.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 900, "distance": 0.90, "centreOrigin": True, "fov": 48},
    "star": {"azimuth": 34, "elevation": 65, "radius": 900, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "street": view(2.02, -0.62, 170, 2.06, 0.10, 60, 88),
    "brink": view(4.50, -0.42, 95, 4.72, 0.20, 10, 90),
    "pit": over(2),
}
PARTS = {"nucleus": "Dandelionclock", "membrane": "Couldyouturnitdown", "cytoplasm": ("Underarock", "streams"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.7},
    {"species": "PricklyPear", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "JoshuaTree", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Welwitschia", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Sidewinder", "Time"), ("Jerboa", "Mass"), ("Plowsnout", "Space"), ("Fennec", "Time"), ("Scarab", "Mass"), ("Cobra", "Charge"), ("Swift", "Space"))]
HIVES = []
