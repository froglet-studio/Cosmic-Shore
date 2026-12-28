"""Coconut palms that lean across one another, two and two, so that every pair is a gate and the gates make a road.

A palm on a shore grows out over the light on the water before it turns up. Here each leans toward a partner, the two
trunks cross, and the crowns open past the crossing like two firework shells. Eleven gates stand on one road that winds
once round the core and closes.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "palmgates"
SEED = 439
NAME = "Palm Gates"
DESCRIPTION = "Coconut palms lean across each other in pairs, and every pair is a gate. Follow the road of gates round the core, or climb a ringed trunk and burst out through the crown."
ORIGIN = {
    "maker": "living palms on a shore, each leaning out for light and finding another there",
    "today": "every plant grows straight up from where it stands",
    "needs": "a stem that leans toward the brightest open lane, so palms planted by a racing line grow over it",
}
N = 11
AXIS = W.unit(np.array([0.35, 0.80, 0.48]))
UA, VA = W.tangent_pair(AXIS)


def road(a):
    """The way through the gates: once round, high on one side and low on the other, twice."""
    b = 0.52 * math.sin(2 * a)
    return W.unit((UA * math.cos(a) + VA * math.sin(a)) * math.cos(b) + AXIS * math.sin(b))


def frond(w, c, out, up, L, dom, k, droop=0.85):
    """A feather: a rib that arches over, and leaflets both sides that hang from it, each folded to the light."""
    s = np.cross(out, up)
    p = lambda t: c + out * L * (t - 0.10 * t * t) + up * L * (0.52 * t - droop * t * t)
    n = 7
    w.part = "rib"
    w.rod([p(t) for t in np.linspace(0, 1, n + 1)], 8, 7, L / n * 1.06, dom, normal=lambda q: up, taper=lambda t: 1.25 - 0.8 * t)
    w.part = "leaflet"
    m = 9
    for i in range(m):
        t = 0.16 + 0.82 * i / (m - 1)
        g = W.unit(p(min(1, t + 0.03)) - p(t - 0.03))
        u = W.unit(up - g * np.dot(up, g))
        l = L * 0.42 * math.sin(0.35 + 2.45 * t)
        for q in (-1, 1):
            h = W.unit(s * q + g * 0.62 - u * 0.42)
            f = W.unit(u + s * q * 0.35)
            w.plate(p(t) + h * (5 + l / 2), f, h, (L * 0.062, 3, l), W.BLUE if (i * 2 + (q > 0) + k) % 19 == 0 else dom)


def palm(w, foot, over, lean, H, dom, k, bend=1.0):
    """Out along `over` first, then up: a trunk of leaf scars, a crown, and nuts."""
    d = foot
    p = lambda t: d * (T.FLOOR + 4 + H * (0.62 * t + 0.38 * t ** 2.4)) + over * lean * math.sin(t * math.pi / 2) ** 1.15
    bark = T.after(dom)
    pts = [p(t) for t in np.linspace(0, 1, 26)]
    w.part = "trunk"
    r = lambda t: 15 + 5 * (1 - t) + 17 * math.exp(-t * 13) + (2.4 if int(t * 34) % 2 else 0)
    T.stem(w, pts, r, 6, 25, bark, thick=6, stagger=0.5, long=0.80)
    top, g = pts[-1], W.unit(pts[-1] - pts[-2])
    for i in range(13):                                         # young fronds stand, old ones hang
        t = i / 13
        o = T.round_about(g, i * 2.39996 + k)
        out = W.unit(o * (0.45 + 0.75 * t) + g * (1.0 - 1.15 * t))
        up = W.unit(g + o * (-0.5 + 0.6 * t))
        up = W.unit(up - out * np.dot(up, out))
        frond(w, top + g * 12 + o * 13, out, up, 208 - 34 * (1 - t), dom, k + i, 0.62 + 0.42 * t)
    w.part = "nut"
    for i in range(6):
        o = T.round_about(g, i * math.tau / 6 + k)
        c = top - g * 26 + o * 31
        for j in range(4):
            h = T.round_about(d, j * math.tau / 4 + i)
            w.plate(c + h * 9, h, d, (15, 6, 24), T.after(dom, 2))
    w.sow(top - g * 62 + T.round_about(g, 1.0) * 20, -d, W.LEDGE)
    w.sow(pts[9] + d * 21, d, W.LEDGE)


GATES = [road(i * math.tau / N) for i in range(N)]
WAYS = [W.unit(road(i * math.tau / N + 0.02) - road(i * math.tau / N - 0.02)) for i in range(N)]


def build(w):
    for i, (d, go) in enumerate(zip(GATES, WAYS)):
        s = W.unit(np.cross(go, d))
        for q in (-1, 1):
            k = i * 2 + (q > 0)
            foot = W.unit(d + s * q * 0.33 + go * q * 0.075)
            over = W.unit(-s * q - foot * np.dot(-s * q, foot))
            H = 470 + 60 * math.sin(k * 2.2)
            palm(w, foot, over, 300, H, W.TEAMS[(i + (q > 0)) % 3], k)
    free = [d for d in T.spread(34, 15, jitter=0.4) if max(float(d @ g) for g in GATES) < math.cos(0.55)]
    for k, d in enumerate(free[:5]):                            # strays that found no partner, and stand up straight
        palm(w, d, T.round_about(d, k * 2.0), 90, 560 - 40 * (k % 3), W.TEAMS[k % 3], 30 + k)
    w.part = "drift"                                            # fallen fronds and husks beside the road
    for i in range(36):
        a = (i + 0.5) * math.tau / 36
        d = road(a)
        go = W.unit(road(a + 0.02) - road(a - 0.02))
        s = np.cross(go, d) * (1 if i % 2 else -1)
        c = T.ground(d, s, 92 + 26 * (i % 3), 6)
        e = W.unit(c)
        h = W.unit(go + s * 0.6 * math.sin(i * 1.7))
        dom = W.TEAMS[i % 3]
        w.plate(c, e, h, (7, 6, 118), dom)
        for j in range(6):
            for q in (-1, 1):
                x = np.cross(e, h) * q
                w.plate(c + h * (j - 2.5) * 19 + x * 23 + h * 8, e + x * 0.18, x + h * 0.5, (11, 3, 40 - 3 * abs(j - 2)), dom)
        b = T.ground(d, s, 170 + 90 * (i % 4) / 3, 2)
        w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, leaflet=W.TEAMS[0], trunk=W.TEAMS[1], rib=W.TEAMS[2], nut=W.TEAMS[2], drift=W.TEAMS[2])


D0, G0 = GATES[0], WAYS[0]
S0 = np.cross(G0, D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "gate": {"pos": (D0 * 610 - G0 * 360 + S0 * 40).tolist(), "target": (D0 * 640).tolist(), "fov": 92},
    "crown": {"pos": (D0 * 1120 - G0 * 120).tolist(), "target": (D0 * 700 + S0 * 100).tolist(), "fov": 88},
    "road": {"pos": (road(-0.35) * 720).tolist(), "target": (road(0.55) * 640).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Savings", "membrane": "Sandcastles", "cytoplasm": ("Tropical", "fountain"), "sky": "Nothingtoday"}
FLORA = [
    {"species": "Heliconia", "element": "Charge", "count": 20, "cap": 28, "sites": W.BED, "scale": 1.1},
    {"species": "BirdOfParadise", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "Monstera", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Rafflesia", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Time"), ("Toucan", "Mass"), ("Gecko", "Time"), ("Gecko", "Charge"), ("Hummingbird", "Space"), ("Butterfly", "Time"), ("Flittermouse", "Charge"))]
HIVES = [("Bee Hive", "Time")]
