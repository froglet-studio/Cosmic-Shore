"""Walking palms: each stands on a cone of stilts, puts a new one down on the lit side, and lets the old ones rot.

They do not really walk, the botanists say. The trail of dead feet behind each one says otherwise. The trunk never touches
the ground at all, so there is a tent of roots under every tree, and all the trees are heading the same way round.
"""
import math

import numpy as np

import land
import detail
import world as W
import wood as T

KEY = "walkingpalms"
SEED = 643
NAME = "Walking Palms"
DESCRIPTION = "Palms standing on tall cones of stilt roots, their trunks clear of the ground, all walking the same way round the core. Fly between the legs, tent after tent, under broad notched fronds."
ORIGIN = {
    "maker": "living palms, which put a new leg down where the light is and abandon the one behind",
    "today": "a plant dies where it was sown",
    "needs": "a plant whose foot moves a leg at a time, toward the nearest crystal",
}
N = 21
AXIS = W.unit(np.array([-0.35, 0.85, 0.40]))


def heading(d):
    return W.unit(np.cross(AXIS, d) + 0.35 * d * 0)


def frond(w, p, d, o, L, dom, k):
    """A rachis arched over, with broad wedges cut off square and toothed, drooping from it like washing."""
    s = np.cross(d, o)
    at = lambda t: p + o * L * math.sin(1.35 * t) * 0.95 + d * L * (0.46 * math.sin(2.1 * t) - 0.52 * t * t)
    w.part = "rachis"
    w.rod([at(t) for t in np.linspace(0.02, 1, 12)], 9, 8, 34, dom, normal=d, taper=lambda t: 1.3 - 0.8 * t)
    w.part = "wedge"
    for j in range(8):
        t = 0.16 + 0.112 * j
        g = W.unit(at(min(1, t + 0.03)) - at(t - 0.03))
        c = at(t)
        up = W.unit(np.cross(s, g))
        up = up if up @ d > 0 else -up
        l = L * 0.30 * (1 - 0.45 * abs(t - 0.5) ** 1.2 * 2)
        for q in (-1, 1):
            h = W.unit(s * q + g * 0.42 - up * 0.45)
            n = W.unit(np.cross(h, g) * q)
            f = np.cross(n, h)
            f = f if f @ g > 0 else -f
            pitch = L * 0.112 * 0.80
            for v, (z, m) in enumerate(((0.94, 0), (1.12, 1))):  # the wedge: two fingers side by side, the front one longer
                w.plate(c + h * (7 + l * z * 0.5) + f * pitch * (m - 0.5) * 0.5, n, W.unit(h + f * (m - 0.5) * 0.05), (pitch * 0.45, 4, l * z), dom)


def build(w):
    feet = T.spread(N, 643, jitter=0.45)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        go = heading(d)
        s = np.cross(d, go)
        tall = (250, 180, 330)[(i * 2) % 3 if i % 5 else 0]
        hip = 170 + 34 * math.sin(i * 2.1)
        lean = 0.10 + 0.06 * math.sin(i * 1.3)
        axis = lambda t: d * (T.FLOOR + hip + tall * t) + go * tall * lean * math.sin(1.9 * t) * 1.6
        w.part = "leg"
        n = 13
        for j in range(n):
            a = j * math.tau / n + 0.2 * math.sin(j * 2.7 + i)
            o = go * math.cos(a) + s * math.sin(a)
            t0 = 0.02 + 0.20 * ((j * 5) % n) / n                # some leave the trunk higher than others
            reach_ = 104 + 28 * math.cos(a) + 12 * math.sin(j * 1.9)
            p = axis(t0) + o * 15
            e = T.ground(d, o, reach_ * (1 + t0), 8)
            new = math.cos(a) > 0.80 and (i + j) % 2 == 0       # not down yet
            if new:
                e = p + (e - p) * 0.66
            pts = [p + (e - p) * t + o * 30 * math.sin(math.pi * t) * (1 - 0.4 * t) + d * 10 * math.sin(math.pi * t) for t in np.linspace(0, 1, 14)]
            tip = T.after(dom)
            w.rod(pts, 13, 13, 30, (lambda k, m, new=new, tip=tip, dom=dom: tip if new and k >= m - 2 else dom), normal=o, taper=lambda t: 1.0 + 0.25 * t)
            q = W.resample(pts, 30)
            for z in range(1, len(q) - 1, 1):                   # prickles all the way down
                v = W.unit(o * (1 if z % 2 else -0.6) + np.cross(o, d) * (0.8 if z % 3 else -0.8))
                w.part = "prickle"
                w.plate(q[z] + v * 13.5, d, v, (4.5, 4.5, 11), dom)
                w.part = "leg"
        w.part = "trunk"
        T.stem(w, [axis(t) for t in np.linspace(-0.06, 1, 16)], lambda t: 17 - 4 * t, 6, 27, dom, thick=6, stagger=0.0, fill=0.93, long=0.84)
        top, g = axis(1), W.unit(axis(1) - axis(0.95))
        w.part = "shaft"                                        # the smooth green sleeve, and what hangs below it
        T.stem(w, [top + g * z for z in (2, 30, 62)], lambda t: 21 - 8 * t, 6, 32, T.after(dom, 2), thick=5)
        for z in range(3):
            o = T.round_about(g, z * math.tau / 3 + i)
            w.part = "fruit"
            for v in range(4):
                c = top - g * (8 + 19 * v) + o * (32 + 9 * v)
                for u in (-1, 1):
                    w.plate(c + np.cross(g, o) * u * (8 + 2 * v), o, g, (11, 11, 14), T.after(dom))
        head = top + g * 60
        for z in range(6):
            o = T.round_about(g, z * math.tau / 6 + i * 0.7)
            rise = 0.5 if z % 2 else 0.0
            frond(w, head, W.unit(g + o * rise * 0.2), W.unit(o + g * rise), 212 + 18 * math.sin(z * 2 + i), T.after(dom, 2), z)
        w.part = "trail"                                        # the feet it has left behind, shorter the older
        for z in range(1, 6):
            for q in (-1, 1):
                b = T.ground(d, W.unit(-go * (96 + 34 * z) + s * q * (26 + 5 * z)), 100 + 36 * z, 4)
                h = W.unit(W.unit(b) + go * 0.5)
                L = 74 - 11 * z
                w.rod([b + h * (13 + (L - 13) * t) for t in (0, 0.5, 1)], 12, 11, 24, dom, normal=go)
        for z in (0.9, 2.6, 4.4):
            b = T.ground(d, go * math.cos(z) + s * math.sin(z), 168, 2)
            w.sow(b, b, W.BED)
        w.sow(axis(0.5) - s * 20, -s, W.LEDGE) if i % 2 else None
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, leg=W.TEAMS[2], wedge=W.TEAMS[0], rachis=W.TEAMS[0], trunk=W.TEAMS[1], shaft=W.TEAMS[1], fruit=W.TEAMS[1], trail=W.TEAMS[1], prickle=W.TEAMS[1])
    land.first(w, "prickle")


D0 = T.spread(N, 643, jitter=0.45)[6]
G0 = heading(D0)
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "legs": {"pos": (D0 * 500 - G0 * 270 + S0 * 40).tolist(), "target": (D0 * 560).tolist(), "fov": 90},
    "tent": {"pos": (D0 * 460 - G0 * 30).tolist(), "target": (D0 * 560 + G0 * 90 + S0 * 30).tolist(), "fov": 98},
    "side": {"pos": (D0 * 760 + S0 * 480).tolist(), "target": (D0 * 730).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Palms", "membrane": "Walkingtown", "cytoplasm": ("Tropical", "clumps"), "sky": "Waders"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Rafflesia", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "AirPlant", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Charge"), ("Toucan", "Space"), ("Crab", "Mass"), ("Crab", "Time"), ("FrilledLizard", "Charge"), ("Hummingbird", "Time"), ("Cicada", "Time"))]
HIVES = [("Bee Hive", "Time")]
