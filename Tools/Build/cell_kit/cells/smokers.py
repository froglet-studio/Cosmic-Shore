"""Chimneys on a floor of pillow lava, each pouring out a column of smoke that swells into cloud under the sky.

A chimney is hollow and flanged: wide lips stand out from it with teeth hanging under them. The smoke leaves
as a column of billows, its chimney's colour above and blue shade below, then leans over and trails away round the core. A pilot flies in by a breach at
a chimney's foot, up the flue, and out through the heart of the smoke.
"""
import math

import numpy as np

import land
import world as W

KEY = "smokers"
SEED = 137
NAME = "Black Smokers"
DESCRIPTION = "Chimneys on a floor of pillow lava, all smoking into one deep current. Slip in through a breach, climb the flue, and ride out along the hollow smoke as it leans over and streams away round the core."
ORIGIN = {
    "maker": "vents in the core that let out hot, laden water: what it carried set hard round the mouth, and the rest rose as smoke",
    "today": "a nucleus makes nothing of its own, and mass is only ever laid by something that lives (ECOSYSTEM 16)",
    "needs": "a vent: a place on the core that gives out loose prisms, which stick to standing ones close by and drift up where there are none",
}
FLOOR, CEILING = 438.0, 1108.0
AXIS = W.unit([0.15, 1.0, 0.25])                                  # the deep current runs round this
#        round the axis and up from its equator (radians), height, half width, team
GREAT = [(lon, lat, tall, wide, k % 3) for k, (lon, lat, tall, wide) in enumerate((
    (0.0, 0.10, 250, 54), (1.35, -0.62, 215, 50), (2.55, 0.42, 265, 56), (3.85, -0.22, 190, 48), (5.05, 0.75, 170, 48), (4.95, -0.85, 160, 46)))]


def direction(lon, lat):
    u, v = W.tangent_pair(AXIS)
    return (u * math.cos(lon) + v * math.sin(lon)) * math.cos(lat) + AXIS * math.sin(lat)


class Chimney:
    def __init__(self, k, d, tall, wide, team, great=True):
        self.k, self.d, self.tall, self.wide, self.great = k, W.unit(d), tall, wide, great
        self.own, self.other = W.TEAMS[team], W.TEAMS[(team + 1) % 3]
        self.u, self.v = W.tangent_pair(self.d)
        rng = np.random.default_rng(SEED * 100 + k)
        self.lean = (self.u * rng.normal() + self.v * rng.normal()) * 0.05 * tall
        self.foot = FLOOR + 22

    def axis(self, h):
        return self.d * (self.foot + h) + self.lean * math.sin(2.2 * h / self.tall + self.k)

    def radius(self, phi, h):
        t = h / self.tall
        lump = 0.10 * math.sin(3 * phi + 5 * t + self.k) + 0.07 * math.sin(5 * phi - 11 * t) + 0.08 * math.sin(17 * t + 2 * self.k)
        return self.wide * (1.0 - 0.30 * t + 0.75 * math.exp(-t / 0.10) + lump)

    def out(self, phi):
        return self.u * math.cos(phi) + self.v * math.sin(phi)

    def at(self, phi, h, off=0.0):
        return self.axis(h) + self.out(phi) * (self.radius(phi, h) + off)


def chimney(w, c):
    cols = max(8, round(math.tau * c.wide / 21))
    rows = max(3, round(c.tall / 29))
    door = c.k * 2.1
    for i in range(cols):
        phi = math.tau * i / cols
        for j in range(rows + (i * 7 + c.k) % 3):                        # the lip stands ragged
            h = (j + 0.5 * (i % 2) + 0.2) * c.tall / rows
            if c.great and h < 105 and abs((phi - door + math.pi) % math.tau - math.pi) < 0.62 * (1 - (h / 118) ** 3):
                continue                                                  # the breach at the foot
            p = c.at(phi, h)
            up, side = c.at(phi, h + 2) - c.at(phi, h - 2), c.at(phi + 0.03, h) - c.at(phi - 0.03, h)
            wide = np.linalg.norm(side) / 0.06 * math.tau / cols
            w.part = "stack"
            crust = math.sin(3 * phi + 0.03 * h + c.k) + 0.6 * math.sin(0.09 * h - 2 * phi)
            w.plate(p, np.cross(side, up), up, (wide * 0.82, 6, c.tall / rows * 0.86), W.BLUE if i % 4 == 0 or j == 0 else c.other if crust > 1.3 else c.own)
            if (i * 5 + j * 3 + c.k) % 11 == 0:
                n = W.unit(np.cross(side, up))
                n = n if n @ c.out(phi) > 0 else -n
                w.sow(p + n * 10, n, W.CLIMB)
    if not c.great:
        return
    for m, x in enumerate((0.36, 0.58, 0.80)):                            # the flanges: a lip of two rings, with teeth under it
        h, start, sweep = x * c.tall, c.k + 2.3 * m, 3.4 - 0.4 * m
        n = round(sweep * (c.wide + 34) / 23)
        for i in range(n):
            phi = start + sweep * (i + 0.5) / n
            fade = math.sin(math.pi * (i + 0.5) / n) ** 0.5
            w.part = "flange"
            for ring, (off, drop) in enumerate(((15, 0), (38, 5), (59, 13))):
                if off > 66 * fade:
                    continue
                r = c.radius(phi, h) + off
                w.plate(c.axis(h - drop) + c.out(phi) * r, c.d + 0.28 * c.out(phi), c.out(phi), (r * sweep / n * 0.84, 5, 20), W.BLUE if ring == 2 else c.own if (i + ring) % 5 else c.other)
            w.part = "tooth"
            L = 16 + 22 * abs(math.sin(i * 2.4 + m))
            off = 52 * fade
            w.plate(c.axis(h - 20 - L / 2) + c.out(phi) * (c.radius(phi, h) + off), c.out(phi), c.d, (6, 6, L), W.BLUE if i % 2 else c.own)
            if i % 4 == 2:
                w.sow(c.axis(h - 16) + c.out(phi) * (c.radius(phi, h) + 24), -c.d, W.WATER)
                w.sow(c.axis(h + 8) + c.out(phi) * (c.radius(phi, h) + 30), c.d, W.LEDGE)


class Plume:
    """The way one chimney's smoke goes: up out of the mouth, over, and away round the core on the current."""

    def __init__(self, c):
        self.c = c
        p, go = c.axis(c.tall) + c.d * 4, c.d
        self.P = [p]
        for i in range(400):
            up = W.unit(p)
            x = i * 3.0
            drift = W.unit(np.cross(AXIS, up))
            weave = 0.16 * math.sin(x / 95 + c.k) * np.cross(drift, up)
            room = (np.linalg.norm(p) - 985) / 60
            go = W.unit(go + 0.022 * drift + 0.010 * weave - up * (0.02 * max(0.0, (go @ up) - max(-0.15, -0.6 * room) if room > -3 else -1)))
            p = p + go * 3.0
            self.P.append(p)
        self.P = np.array(self.P)
        self.long = 3.0 * (len(self.P) - 1) * (0.62 + 0.3 * abs(math.sin(2.0 * c.k + 1)))

    def at(self, x):
        i = min(int(x / 3.0), len(self.P) - 2)
        return self.P[i], W.unit(self.P[i + 1] - self.P[i])

    def radius(self, x):
        """Half the width of the column, which opens as it goes."""
        return self.c.wide * 0.72 + 0.125 * x


def smoke(w, c):
    """Billows heaped round a hollow column, small at the mouth and huge down the current, where they part and fade."""
    w.part = "smoke"
    q = Plume(c)
    x, turn, k, puffs = 14.0, float(c.k), 0, []
    while x < q.long:
        R = q.radius(x)
        m, go = q.at(x)
        u = W.unit(np.cross(go, AXIS))
        v = np.cross(go, u)
        fade = max(0.0, x / q.long - 0.62) / 0.38                         # 0 while it holds together, 1 at its end
        n = 5
        for i in range(n):
            a = turn + math.tau * i / n + 0.25 * math.sin(3 * k + i)
            out = u * math.cos(a) + v * math.sin(a)
            if fade > 0.25 and (2 * i + k) % 5 < 2 * fade:
                continue
            r = R * (0.62 + 0.17 * math.sin(2.7 * i + 1.9 * k)) * (1 - 0.62 * fade)
            far = 0.60 * R * (1 + 0.9 * fade) + 0.12 * R * math.sin(4.1 * i + 2.3 * k)
            puffs.append((m + out * far + go * 0.3 * r * math.sin(4 * i + k), W.unit(out + 0.25 * go), r, k + i))
        x += 0.88 * R
        turn += math.pi / n
        k += 1
    C, R = np.array([p[0] for p in puffs]), np.array([p[2] for p in puffs])
    for j, (m, out, r, k) in enumerate(puffs):
        u, v = W.tangent_pair(out)
        for ring, (a, n) in enumerate(((0.0, 1), (0.52, 5), (1.02, 9), (1.52, 11))):
            for i in range(n):
                f = math.tau * (i + 0.5 * ring) / n
                way = u * math.cos(f) + v * math.sin(f)
                d = out * math.cos(a) + way * math.sin(a)
                p = m + d * r
                deep = np.linalg.norm(C - p, axis=1) - R
                deep[j] = 1e9
                if deep.min() < 0.06 * r:                                 # inside the billow beside it
                    continue
                bright = d @ W.unit(p)
                side = 0.44 * r
                w.plate(p, d, np.cross(out, way) if ring else u, (side * 0.84, 4, (math.tau * r * math.sin(a) / n * 0.80) if ring else side),
                        c.own if bright > -0.10 else W.BLUE if bright > -0.70 else c.other)
        if j > 25 and j % 9 == 0:
            w.sow(m + out * (r + 8), out, W.BASKET)


def wisp(w, c):
    """A lesser chimney's smoke: one thin ribbon that curls once and goes out."""
    w.part = "wisp"
    drift = W.unit(np.cross(AXIS, c.d))
    P = [c.axis(c.tall) + c.d * (14 + 150 * x) + drift * 95 * x ** 2 + c.out(5.5 * x + c.k) * 17 * math.sin(math.pi * x) for x in np.linspace(0, 1, 24)]
    w.rod(P, 15, 4, 20, lambda i, n: W.BLUE if i % 3 else c.own, normal=np.cross(drift, c.d), taper=lambda x: 0.7 + 1.1 * x * (1.3 - x))


def sparks(w, c):
    """What the smoke drops: motes that wind down round the column, a line to follow up."""
    w.part = "spark"
    n = 46
    s = Plume(c)

    def wind(x):
        m, go = s.at(x * s.long)
        u = W.unit(np.cross(go, AXIS))
        v = np.cross(go, u)
        a = c.k + 9.0 * x
        return m + (u * math.cos(a) + v * math.sin(a)) * (1.35 * s.radius(x * s.long) + 34)
    for i in range(n):
        x = (i + 0.5) / n
        p, q, phi = wind(x), wind(x + 0.01), 0.0
        size = 8 + 5 * abs(math.sin(i * 1.9))
        w.add(p, W.frame(q - p, c.out(phi)), (size, size * 0.6, size * 2.1), c.own if i % 3 else W.BLUE)


def pillows(w, stacks):
    """The floor: heaps of lava that swelled, set and cracked. Panes run round each pillow; its crack is blue."""
    rng = np.random.default_rng(SEED)
    P = W.unit(W.fibonacci(90) + 0.05 * rng.normal(size=(90, 3)))
    near = np.arccos(np.clip(P @ np.array([c.d for c in stacks]).T, -1, 1)) * FLOOR - np.array([1.55 * c.wide for c in stacks])
    for k, d in enumerate(P):
        room = near[k].min()
        if room < 12:
            continue
        others = np.delete(P, k, axis=0)
        own = W.TEAMS[int(rng.integers(3))]
        half = 0.5 * np.arccos(np.clip(np.sort(others @ d)[-3:].mean(), -1, 1)) * FLOOR * 1.08
        half = min(half, room)
        u, v = W.tangent_pair(d)
        turn = rng.uniform(0, math.pi)
        long, short = u * math.cos(turn) + v * math.sin(turn), v * math.cos(turn) - u * math.sin(turn)
        tall = 0.72 * half
        for j, a in enumerate((0.16, 0.44, 0.74, 1.05)):            # rings from the crown down to the seam
            n = 1 if j == 0 else max(5, round(math.tau * half * math.sin(a) / 30))
            w.part = "pillow" if j < 3 else "seam"
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                out = long * math.cos(f) * 1.06 + short * math.sin(f) * 0.96
                p = d * (FLOOR - 6 + tall * math.cos(a)) + (out * half * math.sin(a) if j else 0)
                up = d * math.cos(a) + out * 0.72 * math.sin(a)
                q = W.unit(p)
                if (others @ q).max() > d @ q:
                    continue
                crack = abs(math.sin(f + 0.8 * a + k)) < 0.20
                w.plate(p, up, np.cross(up, out), (0.29 * half * 0.76, 4, math.tau * half * math.sin(a) / n * 0.78 if j else 0.2 * half), W.BLUE if crack or j == 3 else own)
        if k % 2:
            w.sow(d * (FLOOR + tall + 2), d, W.BED if k % 4 == 1 else W.LEDGE)


def build(w):
    great = [Chimney(k, direction(g[0], g[1]), *g[2:]) for k, g in enumerate(GREAT)]
    small = []
    for c in great:
        for j in range(3):
            a = c.k + 2.2 * j
            far = (c.wide * 2.0 + 48 + 14 * j) / FLOOR
            tall = c.tall * (0.46 - 0.09 * j)
            small.append(Chimney(20 + 3 * c.k + j, c.d + c.out(a) * math.tan(far), tall, 21 + 0.03 * tall, (c.k + j) % 3, False))
    for c in great + small:
        chimney(w, c)
    pillows(w, great + small)
    for c in great:
        smoke(w, c)
    for c in small:
        wisp(w, c)
    for c in great:
        sparks(w, c)


def look(k, phi, far, h, h2, fov=80):
    c = Chimney(k, direction(*GREAT[k][:2]), *GREAT[k][2:])
    a = c.axis(min(h, c.tall)) + c.d * max(0, h - c.tall) + c.out(phi) * far
    return {"pos": a.tolist(), "target": (c.d * (c.foot + h2)).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 225, "elevation": -25, "radius": 1000, "distance": 1.08, "centreOrigin": True, "fov": 48},
    "field": look(0, 1.2, 420, 190, 230, 84),
    "flue": look(2, 0.0, 6, 40, 500, 96),
    "flange": look(5, 2.0, 230, 120, 190, 84),
}
PARTS = {"nucleus": "Pterosaurs", "membrane": "Fathoms", "cytoplasm": ("Cretaceous", "streams"), "sky": "Volcanoes"}
FLORA = [
    {"species": "TubeWorm", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Anemone", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.3},
    {"species": "Coral", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.3},
    {"species": "VenusBasket", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Tendril", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.6},
    {"species": "BeardLichen", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Charge"), ("Octopus", "Mass"), ("Salp", "Space"), ("Nettle", "Time"), ("Glasscud", "Mass"), ("Ray", "Space"))]
HIVES = []
