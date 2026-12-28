"""Six great jellyfish in procession round the core, each following the tentacles of the next.

The six stand on the octahedron's corners and each trails its tentacles down the great circle towards the corner ahead
of the one behind it: +x, -y, +z, -x, +y, -z, a skew hexagon that closes. Every bell is open at the crown, so a pilot
can thread all six and ride the tentacles between them: one loop round the cell with no up anywhere on it.
Eight ephyrae (a jellyfish's young, an eight-armed star) stand on the cube's corners, and the plants grow there.
The core is their nursery: polyps stand all over it, each a stalk that pinches itself into a stack of saucers, the top one ready to go.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "medusae"
SEED = 61
NAME = "Medusae"
DESCRIPTION = "Six great jellyfish follow one another round the core. Thread their open crowns, ride their arms, and mind the tips of the tentacles."
ORIGIN = {
    "maker": "six giant drifters, each jousted for the crystal in its crown, whose bodies stayed where they stopped",
    "today": "a joust withers the limbs and leaves the body prisms standing (ECOSYSTEM 26.2), a giant's whole body too (26.11)",
    "needs": "a living drifter of this size and shape to hunt; the lion's mane is the nearest giant the game has",
}
ORBIT = 800.0            # the procession's radius
BELL = 225.0             # a great bell's radius
RIBS = 16
X, Y, Z = np.eye(3)
PROCESSION = [(X, W.JADE), (-Y, W.RUBY), (Z, W.GOLD), (-X, W.JADE), (Y, W.RUBY), (-Z, W.GOLD)]


def profile(t):
    """The bell's outline: (radius, height) in bell radii, t = 0 at the crown's opening, 1 at the margin."""
    a = math.radians(12 + 92 * t)
    r = math.sin(a) ** 0.82 * (1 + 0.10 * max(0, t - 0.8) / 0.2)
    return r, 0.92 * math.cos(a) + 0.05


def arc(at, back, along, side=0.0, lift=0.0):
    """A point `along` units behind the bell on its great circle, `side` across it and `lift` away from the core."""
    a = along / ORBIT
    out = at * math.cos(a) + back * math.sin(a)
    return out * (ORBIT + lift) + np.cross(at, back) * side


def medusa(w, at, back, dom):
    fwd = -back
    c = at * ORBIT
    u, v = at, np.cross(at, back)
    accent = W.BLUE

    def on(t, phi, push=0.0):
        r, h = profile(t)
        return c + fwd * (h * BELL) + (u * math.cos(phi) + v * math.sin(phi)) * (r * BELL + push)

    def normal(t, phi):
        e = 1e-3
        a, b = on(t + e, phi) - on(t - e, phi), on(t, phi + e) - on(t, phi - e)
        n = np.cross(a, b)
        return W.unit(n if n @ (on(t, phi) - c + back * 60) > 0 else -n)

    w.part = "rib"
    for k in range(RIBS):
        phi = 2 * math.pi * k / RIBS
        pts = [on(t, phi) for t in np.linspace(0, 1, 24)]
        w.rod(pts, 7, 4, 24, dom, normal=lambda p, q=phi: u * math.cos(q) + v * math.sin(q), fill=0.9,
              taper=lambda t: 0.55 + 0.6 * t)
    w.part = "crown"
    r0, h0 = profile(0)
    w.ring(c + fwd * (h0 * BELL + 7), fwd, r0 * BELL + 3, 7, 5, 16, accent, W.SHIELDED, fill=0.3)
    # the bell's skin: panes between the ribs, larger towards the margin, left open in a leaf-shaped window each
    w.part = "skin"
    rows = 11
    for j in range(rows):
        t = (j + 0.75) / (rows + 0.4)
        r, _ = profile(t)
        length = 0.92 * BELL * math.radians(92) / rows * 0.80
        across = 2 * math.pi * r * BELL / RIBS
        for k in range(RIBS):
            for m in (-1, 1):
                phi = 2 * math.pi * (k + 0.5 + m * 0.205) / RIBS
                width = across * 0.335
                if width < 5:
                    continue
                n = normal(t, phi)
                tang = W.unit(on(t + 0.01, phi) - on(t - 0.01, phi))
                w.plate(on(t, phi), n, tang, (width, 1.6, length), dom if j % 4 != 3 else accent)
    # the margin: a scalloped skirt, one lappet between each pair of ribs
    w.part = "margin"
    skirt = []
    for i in range(RIBS * 10):
        phi = 2 * math.pi * i / (RIBS * 10)
        dip = abs(math.sin(phi * RIBS / 2))
        skirt.append(on(1, phi, 9) + back * (14 + 22 * dip))
    w.rod(skirt, 9, 3, 17, dom, normal=lambda p: W.unit(p - c), closed=True, fill=0.82)
    # the four-leaved clover a moon jelly carries under its crown
    w.part = "clover"
    for k in range(4):
        phi = math.pi / 2 * (k + 0.5)
        o = u * math.cos(phi) + v * math.sin(phi)
        side = np.cross(fwd, o)
        base = c + fwd * (0.52 * BELL) + o * 76
        horse = [base + (o * math.cos(a) + side * math.sin(a)) * 40 for a in np.linspace(math.radians(150), math.radians(-150), 30)]
        w.rod(horse, 10, 5, 15, accent, W.PLAIN, normal=fwd, fill=0.85)
        w.sow(base - fwd * 6, back, W.BASKET)
    # four frilled arms down the middle: a ruffled ribbon wound about its own line
    w.part = "arm"
    for k in range(4):
        phi = math.pi / 2 * k
        n = 64
        for i in range(n):
            s = 20 + i * 10.25
            f = 1 - 0.72 * (i / n) ** 1.3
            swing = 34 * math.sin(s / 105 + k * 1.6) * (i / n)
            r = 30 + 22 * (i / n)
            q = phi + s / 300
            at_s = lambda s: arc(at, back, s - 0.30 * BELL, math.sin(q) * r + swing, math.cos(q) * r)
            p, a = at_s(s), W.unit(at_s(s + 4) - at_s(s - 4))
            tw = i * 0.215 + k
            e1, e2 = W.tangent_pair(a)
            wide = e1 * math.cos(tw) + e2 * math.sin(tw)
            ruffle = 1 + 0.28 * math.sin(i * 1.15)
            w.plate(p, np.cross(a, wide), a, (30 * f * ruffle, 1.8, 8.6), dom if i % 7 else accent)
    # the tentacles: long skimmable lines that breathe out behind the bell, the last of each a sting
    w.part = "tentacle"
    for k in range(RIBS):
        phi = 2 * math.pi * k / RIBS
        reach = 620 + 150 * math.cos(3 * phi + 0.6)
        pts = []
        for s in np.linspace(0, 1, 60):
            along = 0.10 * BELL + 26 + s * reach
            spread = BELL * (1.03 * (1 - s) ** 1.5 + 0.30 + 0.34 * s) / 1.33
            wave = 24 * s * math.sin(s * 9.5 - k * 0.79)
            q = phi + 0.55 * s
            pts.append(arc(at, back, along, math.sin(q) * (spread + wave), math.cos(q) * (spread + wave)))
        w.rod(pts, 4.6, 3.0, 25, lambda i, n, d=dom: d, lambda i, n: W.DANGER if i > n * 0.93 else W.PLAIN,
              normal=lambda p: W.unit(p), fill=0.80, taper=lambda t: 1.25 - 0.7 * t)


def ephyra(w, at, dom, radius=105.0):
    """An eight-armed star with a cleft at each tip, standing on the cube's corner, its face turned from the core."""
    c = at * 690
    u, v = W.tangent_pair(at)
    w.part = "ephyra"
    w.ring(c, at, 30, 9, 5, 16, dom)
    w.ring(c + at * 11, at, 17, 6, 4, 10, W.BLUE)
    for k in range(8):
        phi = math.pi / 4 * k
        o = u * math.cos(phi) + v * math.sin(phi)
        s = np.cross(at, o)
        cup = lambda r: c + o * r + at * (0.0032 * (r - 30) ** 2)
        w.rod([cup(r) for r in np.linspace(38, radius * 0.72, 8)], 16, 3, 12, dom, normal=at, taper=lambda t: 0.75 + 0.5 * t)
        for m in (-1, 1):
            w.rod([cup(r) + s * m * (5 + (r - radius * 0.72) * 0.42) for r in np.linspace(radius * 0.76, radius * 1.22, 8)],
                  9, 3, 11, dom, normal=at, taper=lambda t: 1.1 - 0.75 * t)
        w.sow(cup(radius * 0.70) + at * 4, at, W.BED)
        w.sow(cup(radius * 0.70) - at * 4, -at, W.WATER)
    w.sow(c + at * 8, at, W.CLIMB)


def polyp(w, d, lean, size, dom, turn):
    """A polyp budding young: a stalk and a stack of saucers, wider toward the top, whose rims are cut in eight like the ephyrae."""
    up = W.unit(d + lean * 0.30)
    u, v = W.tangent_pair(up)
    foot = d * 430
    w.part = "polyp"
    w.rod([foot, foot + up * size * 0.52], 6, 6, size * 0.18, W.BLUE, taper=lambda t: 1.4 - 0.6 * t)
    for j in range(4):
        c, r = foot + up * size * (0.56 + 0.20 * j), size * (0.17 + 0.055 * j)
        n = 8 if j == 3 else 6
        for k in range(n):
            a = turn + (k + 0.5 * (j % 2)) * math.tau / n
            o = u * math.cos(a) + v * math.sin(a)
            tilt = 0.45 if j < 3 else 0.9
            w.plate(c + o * r, W.unit(up - o * tilt), W.unit(o + up * tilt), (r * math.tau / n * 0.62, 2.8, size * (0.15 if j < 3 else 0.26)), W.BLUE if j == 1 else dom)


def nursery(w, rng):
    room = D.Room(w)
    sway = D.wander(61, 1.3)
    near = D.wander(7, 2.2)
    n = 0
    for d in D.scatter(rng, 150, 0.20):
        size = 66 + 40 * rng.random() + 16 * (near(d)[0] > 0.3)
        if n < 48 and room.free(d * 470, size * 0.42, 60) and room.free(d * (430 + size), size * 0.4, 60):
            polyp(w, d, sway(d), size, W.TEAMS[n % 3], n)
            n += 1


def build(w):
    for i, (at, dom) in enumerate(PROCESSION):
        behind = PROCESSION[(i + 1) % 6][0]
        medusa(w, at, behind, dom)
    k = 0
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1):
                ephyra(w, W.unit([a, b, c]), W.TEAMS[k % 3] if k < 6 else W.BLUE)
                k += 1
    nursery(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 38, "elevation": 24, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 48},
    "bell": {"pos": [1090, 420, 560], "target": [800, -60, 0], "fov": 62},
    "wake": {"pos": [560, -640, 330], "target": [800, 0, 0], "fov": 70},
    "through": {"pos": [815, 215, 10], "target": [560, -640, 0], "fov": 80},
    "garden": {"pos": [640, 250, 700], "target": [400, 420, 400], "fov": 66},
    "mouth": {"pos": [860, -430, 60], "target": [800, 60, 0], "fov": 78},
}

PARTS = {"nucleus": "Jellies", "membrane": "Krakenattack", "cytoplasm": ("Swarm", "clumps"), "sky": "Pleats"}
FLORA = [
    {"species": "BeardLichen", "element": "Time", "count": 9, "cap": 14, "sites": W.BASKET, "scale": 0.8},
    {"species": "GiantKelp", "element": "Space", "count": 7, "cap": 12, "sites": W.BASKET, "scale": 4.0},
    {"species": "Reed", "element": "Space", "count": 8, "cap": 14, "sites": W.WATER, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 10, "cap": 18, "sites": W.WATER, "scale": 5.0},
    {"species": "Coral", "element": "Charge", "count": 12, "cap": 20, "sites": W.BED, "scale": 1.3},
    {"species": "Lantern", "element": "Mass", "count": 12, "cap": 20, "sites": W.BED, "scale": 1.6},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Nettle", "Space"), ("Lantern", "Time"), ("Salp", "Time"), ("Wisp", "Charge"), ("Plume", "Mass"), ("Ray", "Space"),
    ("Glasscud", "Time"))]
HIVES = []
