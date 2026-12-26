"""Teasels in autumn: combs on sticks, with a crown of long bracts round each and a pond at every joint.

The flowers open in a ring round the middle of the head, and the ring splits and travels both ways, up and down, till it
runs off the ends. Then the head dries into a comb good enough to raise the nap on cloth, and goldfinches come for it.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "teasels"
SEED = 877
NAME = "Teasels"
DESCRIPTION = "Egg shaped heads bristling with hooks, ringed by bracts that curve up like the bars of a crown. Fly inside the crown, round the comb, and dip in the ponds that the leaves hold at every joint."
ORIGIN = {
    "maker": "a living plant armed from top to bottom, and drowned flies to feed it",
    "today": "danger prisms sit where they were put",
    "needs": "a band of flowers that opens in the middle of a thing and travels to both its ends",
}
N = 9


def comb(w, c, up, R, H, dom, band, k, n, m):
    """The head: an egg of cells, one hook to a cell, a belt or two in flower; hollow, with a door."""
    x, y = W.tangent_pair(up)
    f = lambda a, v: c + (x * math.cos(a) + y * math.sin(a)) * R * math.sin(math.pi * (0.07 + 0.88 * v)) ** 0.62 * (1 - 0.18 * v) + up * H * (v - 0.5)
    belt = {(k * 2) % m, (m - 1 - k * 2) % m} if m > 8 else {m // 2}
    door = lambda i, j: m > 8 and (i % (n // 2)) in (0, 1, 2) and 2 <= j <= 5
    w.part = "comb"
    T.sheet(w, f, [math.tau * i / n for i in range(n + 1)], [j / m for j in range(m + 1)], lambda i, j: band if j in belt else dom, skip=door, thick=7, fill=0.90)
    w.part = "hook"
    for j in range(m):
        for i in range(n):
            if door(i, j) or (m <= 8 and (i + j) % 2):
                continue
            a, v = math.tau * (i + 0.5) / n, (j + 0.5) / m
            o = x * math.cos(a) + y * math.sin(a)
            g = W.unit(o + up * (0.25 + 0.5 * v))
            L = R * (0.36 if j not in belt else 0.22)
            w.add(f(a, v) + g * (L * 0.5 + 6), W.frame(g, up), (6 if j not in belt else 13, 6, L), band if j in belt else dom)


def crown(w, c, up, R, H, dom, n, k):
    """The bracts: long, narrow, curved up and in round the comb, each of its own length."""
    x, y = W.tangent_pair(up)
    w.part = "bract"
    for i in range(n):
        a = i * math.tau / n + k
        o = x * math.cos(a) + y * math.sin(a)
        L = H * (1.55 if i % 2 else 1.15)
        e = lambda t: c - up * H * 0.52 + o * R * (0.30 + 1.75 * math.sin(1.95 * t)) + up * L * (0.95 * t ** 1.5 - 0.10 * math.sin(3 * t))
        w.rod([e(t) for t in np.linspace(0.06, 1, 10)], 15, 8, R * 0.55, dom, normal=lambda p: W.unit((p - c) - up * ((p - c) @ up)), taper=lambda t: 1.25 - 0.85 * t)


def build(w):
    feet = T.spread(N, 877, jitter=0.3)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        head, bloom = T.after(dom), T.after(dom, 2)
        lean = T.round_about(d, i * 2.0)
        H = 375 + 60 * math.sin(i * 1.9)
        at = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 34 * t * t
        w.part = "stalk"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 14)], lambda t: 23 - 8 * t + 8 * math.exp(-9 * t), 6, 34, dom, thick=8, furrow=0.22)
        w.part = "thorn"
        for j in range(16):
            t = 0.08 + 0.055 * j
            o = T.round_about(d, j * W.GOLDEN)
            w.add(at(t) + o * (46 - 12 * t), W.frame(W.unit(o - d * 0.5), d), (6, 6, 22), dom)
        up = W.unit(d + lean * 0.12)
        R, L = 78, 240
        c = at(1.0) + up * (L * 0.5 + 8)
        comb(w, c, up, R, L, head, bloom, i % 4, 16, 12)
        crown(w, c, up, R, L, dom, 9, i)
        for j in range(2):                                      # side heads on long arms from the joint
            o = T.round_about(d, i * 2.0 + 1.2 + j * math.pi)
            p = at(0.52)
            e = lambda t: p + o * 235 * t ** 0.8 + d * (150 + 50 * j) * t ** 1.9
            w.part = "stalk"
            T.stem(w, [e(t) for t in np.linspace(0.05, 1, 9)], lambda t: 11, 5, 32, dom, thick=6, stagger=0.5)
            u = W.unit(d + o * 0.25)
            comb(w, e(1.0) + u * 66, u, 44, 125, head, bloom, j, 10, 8)
            crown(w, e(1.0) + u * 66, u, 44, 125, dom, 6, j)
        for z, t in enumerate((0.12, 0.52)):                    # leaves joined in pairs round the stalk, holding rain
            s = T.round_about(d, i * 2.0 + 1.2 + math.pi / 2 * (1 + z))
            m = np.cross(d, s)
            p = at(t)
            A, B = (300, 96) if z == 0 else (205, 74)
            w.part = "leaf"
            for q in (-1, 1):
                T.sheet(w, lambda u, v: p + s * q * (10 + A * v) + m * (u - 0.5) * B * (0.95 - 0.62 * v ** 2) + d * (A * (0.34 * v - 0.26 * v ** 3) + B * 0.42 * (2 * u - 1) ** 2 * (1.1 - v)), np.linspace(0, 1, 5), np.linspace(0, 1, 7), dom, thick=6)
            w.part = "pond"
            for k in range(6):
                o = T.round_about(d, k * math.tau / 6)
                w.plate(p + o * 42 + d * 58, d, o, (30, 4, 22), W.BLUE)
        for j in range(4):
            b = T.ground(d, T.round_about(d, i + j * math.pi / 2), 138, 2)
            w.sow(b, b, W.BED)


D0 = T.spread(N, 877, jitter=0.3)[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "comb": {"pos": (D0 * 960 + X0 * 400).tolist(), "target": (D0 * 930).tolist(), "fov": 78},
    "crown": {"pos": (D0 * 1130 + X0 * 190 + Y0 * 60).tolist(), "target": (D0 * 880).tolist(), "fov": 94},
    "plant": {"pos": (D0 * 620 - Y0 * 520).tolist(), "target": (D0 * 780).tolist(), "fov": 94},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Brambles", "cytoplasm": ("Hedgerow", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "Marram", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Time", "count": 10, "cap": 15, "sites": W.BED, "scale": 1.0},
    {"species": "Thistledown", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Groundsel", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Charge"), ("Swallow", "Mass"), ("Hare", "Space"), ("Owl", "Time"), ("Butterfly", "Charge"), ("Ladybird", "Space"), ("Rootvole", "Time"))]
HIVES = [("Bee Hive", "Mass")]
