"""One endless animal, wound four times round the core from pole to pole.

A siphonophore is a string of small bodies that live as one: a float at the head, a double row of swimming bells, then
fifteen thousand units of stem that carry the same few parts over and over, each repeat a little larger than the last: a
leaf-shaped bract, a feeding mouth, and a long tentacle hung with stinging threads. The coil never comes near itself.
A fleet of its smallest cousins, by-the-wind sailors, is becalmed inside it, every sail set the same way to the wind.
"""
import math

import numpy as np

import detail as D
import world as W
from lineup import Seat, surface

KEY = "siphonophore"
SEED = 107
NAME = "Siphonophore"
DESCRIPTION = "One endless animal is wound round the core. Chase it from the float to the last mouth, and keep off the threads, which still sting."
ORIGIN = {
    "maker": "one giant siphonophore, fished out crystal by crystal, that died in the feeding coil it had thrown round the core",
    "today": "a living Siphonophore circles outside, and a giant's whole body stays standing, stings live (ECOSYSTEM 26.11)",
    "needs": "one that comes inside and feeds in a coil, so the next body is laid beside the last",
}
AX = W.unit(np.array([0.42, 1.0, -0.22]))
U, V = W.tangent_pair(AX)
TURNS = 3.6


def path(t):
    """t = 0 at the float, 1 at the last mouth: a line of even pitch over the sphere, that rises and sinks as it goes."""
    lat = 0.30 + (math.pi - 0.62) * t
    lon = TURNS * math.tau * (t - 0.09 * math.sin(math.tau * t) / math.tau)
    r = 835 + 70 * math.sin(lon * 1.5 + 0.8) * math.sin(math.pi * t)
    lat += 0.055 * math.sin(lon * 2.5)
    return (AX * math.cos(lat) + (U * math.cos(lon) + V * math.sin(lon)) * math.sin(lat)) * r


LINE = W.resample([path(t) for t in np.linspace(0, 1, 6000)], 4.0)
LENGTH = 4.0 * (len(LINE) - 1)


def at(s):
    """The stem `s` units behind the float: point, along (toward the tail), out (away from the core), across."""
    i = min(max(s / LENGTH * (len(LINE) - 1), 2), len(LINE) - 3)
    j = int(i)
    p = LINE[j] + (LINE[j + 1] - LINE[j]) * (i - j)
    z = W.unit(LINE[j + 2] - LINE[j - 2])
    o = W.unit(p - z * (p @ z))
    return p, z, o, np.cross(z, o)


def bell(w, c, axis, R, H, dom, lip, n=10, rows=4):
    """A swimming bell: a cup of panes with an open mouth and a pale lip."""
    q = Seat(c, axis)
    cup = lambda a, b: q.polar(R * math.sin(0.16 * math.pi + 0.40 * math.pi * b) ** 0.8, a * math.tau, H * b)
    surface(w, cup, n, rows, lambda i, j: lip if j == rows - 1 else dom, 2.2, 0.84)


def bract(w, c, axis, face, L, wide, dom, vein):
    """A leaf that shields the parts under it: a midrib and two halves folded along it."""
    side = np.cross(face, axis)
    w.rod([c + axis * L * t + face * (0.20 * L * t * t) for t in np.linspace(0, 1, 6)], 5, 3.5, L / 5, vein, normal=face, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        def leaf(u, v, m=m):
            b = wide * math.sin(math.pi * (0.10 + 0.90 * v)) ** 0.8
            return c + axis * (L * v) + side * m * (4.5 + b * u) + face * (0.20 * L * v * v - 0.30 * b * u)
        surface(w, leaf, 2, 4, dom, 2.0, 0.84)


def sailor(w, d, wind, size, dom):
    """An oval float with a ringed deck, a stiff sail set across it, and a fringe under the rim."""
    side = np.cross(d, wind)
    set_ = W.unit(wind + side * 0.75)
    off = np.cross(d, set_)
    c = d * (438 + size * 0.24)
    w.part = "sailor"
    for k in range(10):
        a = k * math.tau / 10
        o = set_ * math.cos(a) * 1.0 + off * math.sin(a) * 0.70
        t = W.unit(-set_ * math.sin(a) + off * math.cos(a) * 0.70)
        w.plate(c + o * size * 0.78, W.unit(d + W.unit(o) * 0.35), t, (size * 0.30, 3, size * 0.44), W.BLUE)
    for x, tall in ((-0.40, 0.46), (0.0, 0.72), (0.40, 0.46)):
        w.plate(c + set_ * size * x + d * size * tall * 0.60, off, d, (size * 0.36, 2.6, size * tall), dom)


def fleet(w, rng):
    room = D.Room(w)
    wind = D.wander(23, 0.9)
    n = 0
    for d in D.scatter(rng, 120, 0.19, tries=9000):
        size = 30 + 22 * rng.random()
        if n < 62 and room.free(d * 452, size * 0.8, size * 0.9):
            sailor(w, d, wind(d), size, W.TEAMS[n % 3])
            n += 1


def build(w):
    p, z, o, x = at(0)
    # the float: a gas-filled bulb that leads the way
    w.part = "float"
    q = Seat(p - z * 8, -z)
    surface(w, lambda u, v: q.polar(50 * math.sin(math.pi * (0.06 + 0.90 * v)) ** 0.72, u * math.tau, 128 * v), 14, 9,
            lambda i, j: W.BLUE if j in (2, 6) else W.TEAMS[(j // 3) % 3], 3, 0.86)
    w.part = "stem"
    dom_at = lambda s: W.TEAMS[int(s // 640) % 3]
    n = int(LENGTH // 21)
    for k in range(n):
        s = (k + 0.5) * LENGTH / n
        if s < 14:
            continue
        p, z, o, x = at(s)
        g = 0.75 + 0.5 * s / LENGTH
        w.plate(p, o, z, (9 * g, 9 * g, 21 * 0.86), W.BLUE)
    # the bells: two rows, left and right, each pair a little turned, growing back from the float
    w.part = "bell"
    s = 78.0
    k = 0
    while s < 1500:
        p, z, o, x = at(s)
        g = min(1.0, 0.45 + s / 900)
        for m in (-1, 1):
            a = 0.22 * math.sin(k * 0.8)
            d = x * m * math.cos(a) + o * math.sin(a)
            bell(w, p + d * (14 + 10 * g), W.unit(d + z * 0.55), 42 * g, 82 * g, W.TEAMS[k % 3], W.BLUE)
        s += 94 * g
        k += 1
    # the long stem: the same few parts, over and over, each repeat a little bigger. A shield of leaves on the core's side,
    # mouths to left and right in turn, and every tentacle hung outward, so the whole coil trails one long curtain
    s, k = 1590.0, 0
    while s < LENGTH - 60:
        p, z, o, x = at(s)
        g = 0.70 + 0.56 * (s / LENGTH)
        dom, other = W.TEAMS[(k // 6) % 3], W.TEAMS[(k // 6 + 1) % 3]
        side = 1 if k % 2 else -1
        w.part = "bract"
        d = W.unit(-o + x * side * 0.85)
        bract(w, p + d * 12 * g, W.unit(d * 0.62 + z * 0.80), d, 84 * g, 25 * g, dom, W.BLUE)
        w.part = "mouth"
        e = W.unit(x * -side + o * 0.35)
        c, ax = p + e * 12 * g, W.unit(e - z * 0.25)
        for j in range(3):
            w.ring(c + ax * (15 + 20 * j) * g, ax, (7 + 4.6 * j + (6 if j == 2 else 0)) * g, 13 * g, 3, 6 if j < 2 else 8,
                   W.BLUE if j == 2 else dom, fill=0.78)
        w.part = "tentacle"
        T = (205 + 26 * math.sin(k * 0.55)) * g
        line = [p + o * (12 * g + T * t) + z * (24 * g * math.sin(t * 4.6 - k * 0.42) * t + 66 * g * t * t)
                + x * (15 * g * math.sin(t * 5.0 + k * 0.42) * t) for t in np.linspace(0, 1, 26)]
        w.rod(line, 4.6, 4.2, 23, other if k % 6 == 5 else dom, taper=lambda t: 1.3 - 0.6 * t, fill=0.84)
        w.part = "thread"
        for j in range(5, 25, 4):
            aa = W.unit(line[j + 1] - line[j - 1])
            b = W.unit(np.cross(aa, z)) * (1 if (j // 4) % 2 else -1)
            L = 30 * g * (1.1 - 0.5 * j / 25)
            w.rod([line[j] + b * 5, line[j] + b * (5 + L)], 3.0, 3.0, L / 2 + 1, W.BLUE, lambda q, nn: W.DANGER if q == nn - 1 else W.PLAIN, fill=0.84)
        if k % 2 == 0:
            w.sow(p - o * 18, -o, W.WATER)
        if k % 3 == 1:
            w.sow(c + ax * 78 * g, ax, W.LEDGE)
        if k % 5 == 2:
            w.sow(p + o * 16 + z * 40 * g, o, W.BED)
        s += 104 * g
        k += 1
    for j in range(8):
        p, z, o, x = at(150 + 170 * j)
        w.sow(p + o * 16, o, W.CLIMB)
        w.sow(p - o * 16, -o, W.BASKET)
    fleet(w, np.random.default_rng(SEED))
    swim, cover, feed = W.TEAMS
    D.paint(w, bell=swim, float=swim, sailor=swim, bract=cover, mouth=feed, tentacle=feed)      # one colour to each kind of member


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1050, "distance": 0.94, "centreOrigin": True, "fov": 48},
    "head": {"pos": [900, 1150, 500], "target": [330, 760, 150], "fov": 62},
    "fleet": {"pos": [430, 330, 120], "target": [-60, 420, -200], "fov": 84},
    "along": {"pos": [1150, 200, 520], "target": [500, 60, 700], "fov": 72},
    "coil": {"azimuth": 120, "elevation": -20, "radius": 1050, "distance": 0.55, "centreOrigin": True, "fov": 62},
}
PARTS = {"nucleus": "Chromatin", "membrane": "Filings", "cytoplasm": ("Helix", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.WATER, "scale": 0.8},
    {"species": "VeilLantern", "element": "Space", "count": 14, "cap": 20, "sites": W.WATER, "scale": 3.5},
    {"species": "Coral", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.1},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "PixieCup", "element": "Mass", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 1.8},
    {"species": "GiantKelp", "element": "Time", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 3.5},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salp", "Time"), ("Lantern", "Space"), ("Nettle", "Charge"), ("Copepod", "Time"), ("Glasscud", "Mass"), ("Plume", "Space"))]
COLONIES = [{"colony": "siphonophore", "head": (-0.6, 0.35, -0.8), "axis": (-0.3, 0.92, 0.25)}]
HIVES = []
