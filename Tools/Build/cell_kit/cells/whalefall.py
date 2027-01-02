"""The skeleton of a giant, curled once round the core where it died.

It lies in rippled ooze, among the loose bones of others, under a slow fall of snow.

A skull with open jaws, a spine of vertebrae each with its spine and two wings, twenty-six pairs of ribs that make a hall
to fly, two hands of finger bones, and a tail that thins to nothing. What grows and feeds here lives off it.
"""
import math

import numpy as np

import detail as D
import world as W
from lineup import surface

KEY = "whalefall"
SEED = 79
NAME = "Whale Fall"
DESCRIPTION = "A giant's skeleton is curled round the core. Race through its jaws, down the hall of ribs, and out along the tail over the rippled ooze."
ORIGIN = {
    "maker": "a giant whose crystals were all taken at once, so its limbs withered and its hard mass stayed",
    "today": "a joust leaves every body prism standing as food (ECOSYSTEM 26.2), a giant's whole body too (26.11)",
    "needs": "a giant that swims inside a cell with a skeleton to leave; the Big whale has at most ten crystals",
}
N = 74
SPAN = 0.90 * math.tau
AX = W.unit(np.array([0.22, 1.0, -0.30]))
U, V = W.tangent_pair(AX)


def spine(t):
    """t = 0 behind the skull, 1 at the tail's end: point, outward, along (towards the tail), across."""
    def p(t):
        a = 0.16 + t * SPAN * (1 - 0.06 * t)
        lat = 0.20 * math.sin(a * 2 + 0.6)
        return (U * math.cos(a) + V * math.sin(a)) * math.cos(lat) + AX * math.sin(lat)
    R = 985 - 120 * t ** 2
    along = W.unit(p(t + 1e-3) - p(t - 1e-3))
    out = W.unit(p(t))
    out = W.unit(out - along * (out @ along))
    return p(t) * R, out, along, np.cross(along, out)


def size(t):
    return (0.42 + 0.58 * math.sin(math.pi * min(1, t * 1.35 + 0.18)) ** 0.8) * (1 - 0.72 * max(0, t - 0.35) / 0.65)


def body(w):
    ribs = range(3, 29)
    for i in range(N):
        t = i / (N - 1)
        c, out, along, across = spine(t)
        f = size(t)
        dom, cage = W.TEAMS[0], W.TEAMS[2 if i < 14 else 1]     # the backbone one colour, the hall of ribs two: gold in front, violet behind
        w.part = "vertebra"
        gap = np.linalg.norm(spine(min(1, t + 0.5 / N))[0] - spine(max(0, t - 0.5 / N))[0])
        w.add(c, W.frame(along, out), (40 * f + 6, 36 * f + 6, gap * 0.66), W.BLUE)
        w.part = "process"
        H = 92 * f
        w.rod([c + out * (20 * f + 6) + along * 0.0, c + out * (20 * f + 6 + H) + along * 0.42 * H], 17 * f + 3, 7 * f + 2, 19, dom,
              normal=across, taper=lambda q: 1.15 - 0.5 * q)
        for m in (-1, 1):
            w.rod([c + across * m * (22 * f + 6), c + across * m * (22 * f + 6 + 62 * f) + along * 0.25 * 62 * f - out * 10 * f],
                  17 * f + 3, 6 * f + 2, 17, dom, normal=out, taper=lambda q: 1.1 - 0.5 * q)
        if i % 2 == 0:
            w.sow(c + out * (H + 30 * f + 12), out, W.LEDGE)
        if i % 2:
            w.sow(c - out * (22 * f + 10), -out, W.WATER)
        if i in ribs:
            k = (i - 3) / 25
            w.part = "rib"
            L = 330 * math.sin(math.pi * (0.20 + 0.72 * k)) ** 0.75
            for m in (-1, 1):
                pts = []
                for q in np.linspace(0, 1, 26):
                    a = 0.30 + 2.42 * q
                    pts.append(c - out * (L * 0.62 * (1 - math.cos(a)) - 6) + across * m * (30 * f + 0.80 * L * math.sin(a)) + along * 0.34 * L * q)
                w.rod(pts, 19, 8, 25, cage, normal=lambda p, c=c, o=out, L=L: W.unit(p - (c - o * L * 0.6)), taper=lambda q: 1.15 - 0.72 * q)
                if i % 3 == 0:
                    w.sow(pts[9] + W.unit(pts[9] - (c - out * L * 0.6)) * 14, W.unit(pts[9] - (c - out * L * 0.6)), W.BED)
                if i % 3 == 1:
                    w.sow(pts[12] - W.unit(pts[12] - (c - out * L * 0.6)) * 14, -W.unit(pts[12] - (c - out * L * 0.6)), W.BASKET)
    skull(w)
    for m in (-1, 1):
        hand(w, m)


def skull(w):
    c, out, along, across = spine(0.0)
    fwd = -along
    p = lambda x, y, z: c + across * x + out * y + fwd * z
    w.part = "skull"

    def dome(u, v):
        a = (u - 0.5) * math.pi * 1.15
        wide = 150 * math.sin(math.pi * (0.22 + 0.70 * v)) ** 0.8
        return p(wide * math.sin(a), 0.78 * wide * math.cos(a) - 30, 26 + 250 * v)
    socket = lambda i, j: math.hypot((min(i, 15 - i) - 1.8) / 1.7, (j - 6.5) / 2.0) < 1
    surface(w, dome, 16, 15, lambda i, j: W.BLUE if 1 <= math.hypot((min(i, 15 - i) - 1.8) / 1.7, (j - 6.5) / 2.0) < 1.75 else W.TEAMS[0],
            4, 0.86, skip=socket)
    w.part = "jaw"
    for m in (-1, 1):
        upper = [p(m * (128 * (1 - s) ** 0.6 + 7), 2 - 34 * s + 52 * math.sin(s * math.pi), 215 + 260 * s) for s in np.linspace(0, 1, 24)]
        lower = [p(m * (165 * (1 - s) ** 0.55 + 8), -112 - 58 * math.sin(s * 2.0), 20 + 440 * s) for s in np.linspace(0, 1, 32)]
        w.rod(upper, 22, 14, 19, W.TEAMS[0], normal=out, taper=lambda q: 1.15 - 0.6 * q)
        w.rod(lower, 24, 13, 20, W.TEAMS[0], normal=across, taper=lambda q: 1.15 - 0.6 * q)
        w.part = "baleen"
        for s in np.linspace(0.06, 0.90, 24):
            top = p(m * (128 * (1 - s) ** 0.6 + 7), -14 - 34 * s + 52 * math.sin(s * math.pi), 215 + 260 * s)
            w.rod([top, top - out * (92 - 52 * s) + across * m * 7], 3, 9, 26, W.BLUE, normal=fwd)
        w.part = "jaw"
    for s in (0.3, 0.6, 0.85):
        w.sow(dome(0.5, s) + out * 10, out, W.LEDGE)


def hand(w, m):
    c, out, along, across = spine(4.5 / N)
    w.part = "hand"
    root = c + across * m * 205 - out * 95
    ax, ay = W.unit(across * m * 0.85 + along * 0.62 - out * 0.15), W.unit(along - across * m * 0.45)
    w.rod([root, root + ax * 74], 34, 22, 36, W.BLUE, normal=out)
    for k in range(4):
        a = (k - 1.2) * 0.24
        d = W.unit(ax * math.cos(a) + ay * math.sin(a))
        L = (205, 250, 205, 130)[k]
        pts = [root + ax * 84 + d * L * q + ay * 26 * q * q + ay * (k - 1.5) * 13 for q in np.linspace(0, 1, 12)]
        w.rod(pts, 16, 10, 31, W.TEAMS[2], normal=out, taper=lambda q: 1.15 - 0.55 * q, fill=0.8)


def ooze(w):
    """The sea floor on the core: ripples the current drew, every one a low ridge steep on one side, broken round each bone."""
    w.part = "ooze"
    field = D.wander(5, 1.5)
    for n, line in enumerate(D.streams(field, 0.055, step=0.036, longest=34, shortest=6, seed=4)):
        dom = W.BLUE if n % 5 else W.TEAMS[n // 5 % 3]              # quiet ground, so the bones stay the loud thing
        m = len(line) - 1
        for k in range(m):
            a, b = line[k], line[k + 1]
            mid = W.unit(a + b)
            tall = 1 + 0.5 * math.sin(k * 0.45 + n)
            side = np.cross(mid, W.unit(b - a))
            fade = math.sin(math.pi * (k + 0.5) / m) ** 0.5
            w.plate(mid * (430 + 4 * tall), W.unit(mid + side * 0.55), b - a, (9 * fade + 3, 2.4, 432 * np.linalg.norm(b - a) * 0.84), dom)


def loose_bones(w, rng):
    """Ribs and joints of older falls, standing in the ooze where the great one does not lie."""
    out = D.scatter(rng, 26, 0.30)
    for n, d in enumerate(out):
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        x = u * math.cos(a) + v * math.sin(a)
        y = np.cross(d, x)
        dom = W.TEAMS[n % 3]
        if n % 3 < 2:                                    # a pair of ribs, a gate to slip through
            w.part = "loose rib"
            L = rng.uniform(120, 215)
            for m in (-1, 1):
                if m > 0 and n % 4 == 1:
                    continue                             # its fellow is gone
                pts = [d * (424 + L * 1.05 * math.sin(1.75 * q)) + x * m * (L * 0.62 * math.cos(1.45 * q) + 8) + y * 0.22 * L * q for q in np.linspace(0, 1, 16)]
                w.rod(pts, 15, 7, 17, dom, normal=lambda p, x=x, m=m: x * m, taper=lambda q: 1.2 - 0.75 * q)
            w.sow(d * 426, d, W.CLIMB)
        else:                                            # a run of joints, half sunk
            w.part = "loose joint"
            for k in range(7):
                q = W.unit(d + x * (k - 3) * 0.085)
                w.add(q * (436 + 5 * math.sin(k * 1.9)), W.frame(x + d * 0.2 * math.sin(k), q), (26 - 2 * k, 22 - 2 * k, 24 - 2 * k), W.BLUE)
                w.rod([q * 452, q * (452 + 40 - 4 * k) + x * 12], 9, 4, 14, dom, normal=y, taper=lambda s: 1.1 - 0.5 * s)
            w.sow(W.unit(d + x * 0.36) * 426, W.unit(d + x * 0.36), W.CLIMB)


def bone_worms(w):
    """The flowers of a whale fall: red plumes on thin stalks, rooted in the bone they eat."""
    w.part = "bone worm"
    for i in range(1, N, 2):
        t = i / (N - 1)
        c, out, along, across = spine(t)
        f = size(t)
        for m in (-1, 1):
            root = c + across * m * (22 * f + 8 + 34 * f) + out * (4 * f + 6)
            up = W.unit(out + across * m * 0.5 + along * 0.3 * math.sin(i))
            L = 26 + 12 * math.sin(i * 1.7 + m)
            w.rod([root, root + up * L * 0.5, root + up * L + along * 5], 2.6, 2.6, 13, W.BLUE)
            u, v = W.tangent_pair(up)
            for k in range(5):
                o = u * math.cos(k * math.tau / 5) + v * math.sin(k * math.tau / 5)
                w.plate(root + up * (L + 11) + along * 5 + o * 8, np.cross(o, up), W.unit(up + o * 0.8), (4.5, 1.6, 17), W.TEAMS[(i // 2 + (m > 0)) % 3])


def snow(w, rng):
    """Marine snow: what falls from the light, in strings, tumbling."""
    w.part = "snow"

    def flake(at, up, k, i):
        g = 2.5 + 4.5 * rng.random() ** 3
        w.add(at, W.frame(rng.normal(size=3), up), (g, 1.6, g * 1.7), W.BLUE if (i + k) % 3 else W.TEAMS[i % 3])
    D.falls(w, D.Room(w), rng, 210, flake)


def build(w):
    body(w)
    rng = np.random.default_rng(SEED)
    loose_bones(w, rng)
    bone_worms(w)
    ooze(w)
    snow(w, rng)


SHOTS = {
    "whole": {"azimuth": 204, "elevation": 34, "radius": 1010, "distance": 0.90, "centreOrigin": True, "fov": 48},
    "skull": {"pos": [-919, -531, -997], "target": [-748, 100, -610], "fov": 62},
    "hall": {"pos": [-766, 304, -132], "target": [-293, 133, 737], "fov": 84},
    "side": {"pos": [-1337, -392, 430], "target": [-688, 298, 498], "fov": 66},
}
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Museum", "cytoplasm": ("Tideline", "layers"), "sky": "Headstones"}
FLORA = [
    {"species": "Rosette", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.5},
    {"species": "PixieCup", "element": "Mass", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 1.8},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 16, "sites": W.LEDGE, "scale": 0.9},
    {"species": "MossCampion", "element": "Charge", "count": 10, "cap": 16, "sites": W.BED, "scale": 2.0},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 10, "sites": W.BED, "scale": 1.2},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.WATER, "scale": 0.8},
    {"species": "VeilLantern", "element": "Space", "count": 14, "cap": 20, "sites": W.BASKET, "scale": 3.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Whale", "Space"), ("Plume", "Time"), ("Spore", "Time"), ("Glasscud", "Mass"), ("Beetle", "Charge"), ("Copepod", "Time"),
    ("Nettle", "Time"))]
HIVES = []
