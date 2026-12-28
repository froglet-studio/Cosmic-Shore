"""A cactus forest at night, which is when it opens.

Columns with their arms up, pleated so they can swell; between them thin ocotillo wands with a flame at each tip,
barrels, and pads grown out of pads. Everything keeps its distance, as things do that share very little water.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "saguaro"
SEED = 181
NAME = "Night Cactus"
DESCRIPTION = "Pleated cactus columns lift their arms in the dark and flower at the tips. Slalom the columns, loop an arm, and slip through the crooks between the wands."
ORIGIN = {
    "maker": "living plants that store what little they get, spaced by how far their roots reach, flowering only at night",
    "today": "flora space their seeds by a fixed distance; a plant's body never swells or thins with what it has eaten",
    "needs": "a plant whose pleats fill out as it takes in mass, and whose flowers open only while no vessel is near",
}
GIANTS = T.spread(20, 41, jitter=0.4)
BETWEEN = T.spread(60, 43, jitter=0.6)
BETWEEN = np.array([d for d in BETWEEN if (GIANTS @ d).max() < math.cos(0.20)])


def column(w, path, r, n, dom, k, tip=True):
    """A pleated stem: ribs standing proud with furrows between, closed over at the top, flowers round the crown."""
    w.part = "pleat"
    T.stem(w, path, lambda t: r * (0.80 + 0.28 * math.sin(math.pi * min(1, 0.18 + 0.72 * t))) * (1 if t < 0.93 else 0.86), n, 37, lambda q, i: dom if i % 2 or (q * 3 + i + k) % 9 else W.BLUE, thick=6.5, furrow=0.26, fill=0.92, long=0.92)
    top, g = np.asarray(path[-1]), W.unit(np.asarray(path[-1]) - path[-2])
    w.part = "crown"
    for i in range(6):
        o = T.round_about(g, i * math.tau / 6)
        w.plate(top + g * 5 + o * r * 0.42, W.unit(g + o * 0.7), W.unit(o - g * 0.7), (r * 0.42, 4, r * 0.52), dom)
    if tip:
        w.part = "flower"
        for i in range(5):
            o = T.round_about(g, i * math.tau / 5 + 0.4)
            e = W.unit(o * 0.75 + g)
            c = top + e * (r * 0.75 + 8)
            for j in range(5):
                q = W.unit(e * 0.55 + T.round_about(e, j * math.tau / 5))
                w.plate(c + q * 8.5, W.unit(e - q * 0.5), q, (7.5, 2, 12), W.BLUE)
            w.add(c, W.frame(e, o), (5, 5, 7), dom)


def giant(w, d, k, dom):
    H = (520, 400, 590, 330)[k % 4]
    r = 25 + H * 0.022
    lean = T.round_about(d, k)
    p = lambda t: d * (T.FLOOR + 2 + H * t) + lean * 13 * math.sin(3 * t + k)
    column(w, [p(t) for t in np.linspace(0, 1, 16)], r, 12, dom, k)
    arms = (3, 2, 4, 1)[k % 4]
    for j in range(arms):
        o = T.round_about(d, j * math.tau / arms + k * 1.3)
        z = 0.36 + 0.11 * ((j * 2 + k) % 3)
        out = 76 + 12 * (j % 2)
        rise = H * (0.44 - 0.07 * j)
        c = p(z)
        bend = [c + o * (r * 0.9 + out * math.sin(a)) + d * out * 0.75 * (1 - math.cos(a)) for a in np.linspace(0, math.pi / 2, 7)]
        path = bend + [bend[-1] + d * rise * t + o * 6 * math.sin(3 * t) for t in np.linspace(0.12, 1, 9)]
        column(w, path, r * 0.68, 8, dom, k + j, tip=j % 2 == 0)
    w.part = "skirt"                                               # the shallow roots, wide as the plant is tall
    for j in range(8):
        o = T.round_about(d, j * math.tau / 8 + k)
        s = np.cross(d, o)
        w.rod([T.ground(d, W.unit(o + s * 0.35 * math.sin(4 * t + j)), r * 1.2 + 96 * t, 3 + 9 * (1 - t) ** 2) for t in np.linspace(0, 1, 6)], 7, 5, 22, dom if j % 3 else W.BLUE, normal=W.unit, taper=lambda t: 1.2 - 0.8 * t)
    o = T.round_about(d, k * 1.3 + 0.9)
    w.sow(p(0.70) + o * (r + 8), W.unit(o + d * 0.3), W.CLIMB)
    b = T.ground(d, o, 84, 2)
    w.sow(b, b, W.BED)


def ocotillo(w, d, k, dom):
    """A fan of wands from one point, leaves in pairs up each, a flame of flowers at the tip."""
    foot = d * (T.FLOOR + 2)
    for i in range(9):
        o = T.round_about(d, i * W.GOLDEN + k)
        a = 0.22 + 0.10 * (i % 4)
        L = 250 - 14 * (i % 5)
        p = lambda t: foot + d * L * t * (1 - 0.18 * a * t) + o * (6 + L * a * t * (0.7 + 0.6 * t)) + np.cross(d, o) * 7 * math.sin(7 * t + i)
        w.part = "wand"
        q = W.resample([p(t) for t in np.linspace(0, 1, 14)], 36)
        w.rod(q, 5, 5, 36, dom, taper=lambda t: 1.3 - 0.6 * t)
        w.part = "flame"
        g = W.unit(q[-1] - q[-2])
        for j in range(6):
            s = T.round_about(g, j * 2.4)
            e = W.unit(g + s * (0.55 - 0.07 * j))
            w.plate(q[-1] + g * 6 * j + e * 12, np.cross(e, s + 0.01), e, (6, 2.4, 19 - 1.6 * j), W.BLUE if j % 2 else dom)


def barrel(w, d, k, dom):
    w.part = "barrel"
    r = 36
    for row in range(5):
        z, q = 10 + 17 * row, r * math.sin(math.pi * (0.24 + 0.145 * row))
        for i in range(12):
            o = T.round_about(d, i * math.tau / 12)
            f = W.unit(o + d * (row - 2) * 0.36)
            w.plate(d * (T.FLOOR + z) + o * q * (1 if i % 2 else 0.84), f, W.unit(d - o * (row - 2) * 0.36), (math.tau * q / 12 * 0.9, 5, 16), dom if i % 2 else W.BLUE)
    w.sow(d * (T.FLOOR + 96), d, W.BASKET)


def pear(w, d, k, dom):
    """Pads on the rims of pads."""
    w.part = "pad"

    def pad(at, up, face, size, depth, seed):
        s = np.cross(up, face)
        for row, (z, wide) in enumerate(((0.13, 0.42), (0.38, 0.86), (0.64, 0.92), (0.88, 0.58))):
            for m in (-1, 1):
                w.plate(at + up * size * z + s * m * size * wide * 0.205, face, up, (size * wide * 0.39, 8, size * 0.235), dom if (row + m + seed) % 5 else W.BLUE)
        if depth:
            for m in ((-1, 1) if depth > 1 else (1 if seed % 2 else -1,)):
                a = m * (0.62 + 0.12 * (seed % 3))
                g = W.unit(up * math.cos(a) + s * math.sin(a))
                pad(at + up * size * 0.55 + g * size * 0.50, g, W.unit(face * math.cos(0.7 * m) + np.cross(g, face) * math.sin(0.7 * m)), size * 0.84, depth - 1, seed * 2 + m + 1)
    for j in range(3):
        o = T.round_about(d, j * math.tau / 3 + k)
        pad(T.ground(d, o, 20, 3), W.unit(d + o * 0.45), np.cross(d, o), 64, 2, k + j)


def build(w):
    for k, d in enumerate(GIANTS):
        giant(w, d, k, W.TEAMS[k % 3])
    for k, d in enumerate(BETWEEN):
        dom = W.TEAMS[(k + 1) % 3]
        (ocotillo, pear, barrel)[k % 3](w, d, k, dom)
        b = T.ground(d, T.round_about(d, k * 1.1), 112, 2)
        w.sow(b, b, W.BED)


A = GIANTS[2]
UA, VA = W.tangent_pair(A)
C = BETWEEN[0]
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "arms": {"pos": (A * 760 + UA * 330).tolist(), "target": (A * 740).tolist(), "fov": 80},
    "floor": {"pos": (W.unit(C + T.round_about(C, 1) * .55) * 540).tolist(), "target": (W.unit(C - T.round_about(C, 1) * .1) * 560).tolist(), "fov": 88},
    "tips": {"pos": (A * 1130 + VA * 130).tolist(), "target": (A * 940).tolist(), "fov": 78},
}
PARTS = {"nucleus": "Anddonotbreathein", "membrane": "Cactushotel", "cytoplasm": ("Mirage", "even"), "sky": "Saguaro"}
FLORA = [
    {"species": "RockJasmine", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.5},
    {"species": "Rosette", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.5},
    {"species": "Lantern", "element": "Time", "count": 10, "cap": 14, "sites": W.BASKET, "scale": 0.8},
    {"species": "Spire", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.3},
    {"species": "Llareta", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BarnOwl", "Time"), ("Hummingbird", "Space"), ("Gecko", "Mass"), ("Silkmoth", "Time"), ("Rootvole", "Time"), ("Weaver", "Charge"))]
HIVES = [("Bee Hive", "Time")]
