"""A flood stacked the forest like matches: whole trunks lie across one another, and the river ran out from under them.

Each trunk is a hollow or a solid log with its broken ends and a plate of roots still on one of them. They rest on each
other at every angle, so the way through is always there and never straight.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "logjam"
SEED = 281
NAME = "Logjam"
DESCRIPTION = "A flood piled whole trees round the core and left them there. Duck under one trunk, bank over the next, and take the hollow ones end to end at full speed."
ORIGIN = {
    "maker": "dead trees, felled and carried by a current that has since stopped",
    "today": "Medusae and Pulses move things, but nothing dead is carried by them or comes to rest against anything",
    "needs": "a current that carries dead wood until it lodges, each log held by the two it lies on",
}


def lay():
    """Logs one at a time, each near the next of 54 even directions, clear of every log before it but resting by one or two."""
    rng = np.random.default_rng(7)
    logs, ways, tries = [], T.spread(54, 9), 0
    for k in range(20000):
        if len(logs) == 54:
            break
        tries += 1
        R = (52, 33, 41, 27)[len(logs) % 4]
        L = (430, 520, 380, 470)[len(logs) % 4] * rng.uniform(0.85, 1.1)
        d = W.unit(ways[(len(logs) * 23) % 54] + rng.normal(size=3) * (0.10 + tries * 0.0012))
        far = rng.uniform(450 + R, 1010)
        g = W.unit(T.round_about(d, rng.uniform(0, math.tau)) + d * rng.normal() * 0.42)
        a, b = d * far - g * L / 2, d * far + g * L / 2
        S = np.linspace(a, b, 24)
        r = np.linalg.norm(S, axis=1)
        if r.min() < 446 + R or r.max() > 1130 - R:
            continue
        gaps = [min(np.linalg.norm(S[:, None] - Q[None], axis=2).min() - R - q, 999) for Q, q in ((l[4], l[2]) for l in logs)]
        if gaps and min(gaps) < 14:
            continue
        near = sum(x < 60 for x in gaps)
        if len(logs) > 14 and near < (2 if tries < 160 else 1 if tries < 320 else 0):
            continue
        logs.append((a, b, R, d, S))
        tries = 0
    return logs


LOGS = lay()


def log(w, a, b, R, d, k, dom):
    g = W.unit(b - a)
    L = np.linalg.norm(b - a)
    side = np.cross(g, d)
    hollow = k % 4 == 0
    other = W.TEAMS[(W.TEAMS.index(dom) + 1) % 3]
    pts = [a + (b - a) * t + side * 9 * math.sin(3 * t + k) for t in np.linspace(0, 1, 14)]
    scar = (k * 1.7) % math.tau
    w.part = "bark"
    n = max(7, round(R / 4.6))
    T.stem(w, pts, lambda t: R * (1.10 - 0.22 * t), n, 34, lambda j, i: W.BLUE if (i * 5 + j * 3 + k) % 21 == 0 else dom, thick=7 if hollow else 9, twist=0.6 * math.sin(k), stagger=0.5, furrow=0.10,
           skip=lambda t, q, j, i: abs((q - scar - 1.5 * t + math.pi) % math.tau - math.pi) < 0.42 and 0.2 < t < 0.75)
    w.part = "end"
    x, y = W.tangent_pair(g)
    if hollow:                                                  # a broken rim of splinters round the way in
        for m, e in ((-1, pts[0]), (1, pts[-1])):
            for i in range(n):
                q = (i + 0.5) * math.tau / n
                o = x * math.cos(q) + y * math.sin(q)
                h = 16 + 24 * ((i * 7 + k) % 5) / 4
                w.plate(e + g * m * (6 + h / 2) + o * R * (1.10 if m < 0 else 0.88), o, g, (R * 0.42, 5, h), other)
    else:                                                       # the rings of a sawn face
        for m, e in ((-1, pts[0]), (1, pts[-1])):
            f = 1.0 if m < 0 else 0.80
            for r, c in ((R * f * 0.78, 12), (R * f * 0.42, 7)):
                w.ring(e + g * m * 3, g, r, R * 0.24, 4, c, W.BLUE if r < R * 0.5 else other, face="axis")
    if k % 3 == 1:                                              # the plate of roots, torn out with the tree
        w.part = "root"
        for i in range(11):
            q = i * math.tau / 11 + k
            o = x * math.cos(q) + y * math.sin(q)
            p = [pts[0] - g * (16 + 34 * u - 40 * u * u) + o * (R * 0.7 + 84 * u) + np.cross(g, o) * 22 * math.sin(3 * u + i) * u for u in np.linspace(0, 1, 8)]
            w.rod(p, 10, 9, 22, dom if i % 3 else other, taper=lambda u: 1.25 - 0.9 * u)
    w.part = "stub"
    for i in range(5):
        t = 0.18 + 0.16 * i
        q = scar + math.pi + 1.3 * math.sin(i * 2.2 + k)
        o = x * math.cos(q) + y * math.sin(q)
        h = 24 + 30 * ((i * 3 + k) % 4) / 3
        c = pts[int(t * 13)] + o * R * 1.1
        w.rod([c + (o + g * 0.4) * h * u for u in (0.1, 0.55, 1.0)], 11, 10, 20, dom, taper=lambda u: 1.1 - 0.35 * u)
        if i % 2 == 0:
            w.sow(c + np.cross(g, o) * 18, o, W.BED if i else W.CLIMB)
    up = d - g * np.dot(d, g)
    for t in (0.3, 0.7):
        w.sow(a + (b - a) * t + W.unit(up) * (R * 1.12 + 6), W.unit(up), W.BED)
    if k % 2:
        T.sapling(w, a + (b - a) * 0.5 + W.unit(up) * (R * 1.12 + 8), 62, other, whorls=3, spread_=26)
    w.sow(a + (b - a) * 0.5 - W.unit(up) * (R * 1.12 + 6), -W.unit(up), W.LEDGE)


def build(w):
    for k, (a, b, R, d, _s) in enumerate(LOGS):
        log(w, a, b, R, d, k, W.TEAMS[(k // 4 + k) % 3])


A0, B0, _r, D0, _s = LOGS[0]
G0 = W.unit(B0 - A0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "hollow": {"pos": (A0 - G0 * 90).tolist(), "target": B0.tolist(), "fov": 88},
    "under": {"pos": (W.unit(D0 + G0 * 0.8) * 560).tolist(), "target": (W.unit(D0 - G0 * 0.5) * 640).tolist(), "fov": 92},
    "over": {"pos": (W.unit(D0 + G0 * 0.3) * 1090).tolist(), "target": (D0 * 640 - G0 * 120).tolist(), "fov": 82},
}
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Roundandup", "cytoplasm": ("Treeline", "streams"), "sky": "Stagline"}
FLORA = [
    {"species": "ShelfStair", "element": "Time", "count": 12, "cap": 16, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TreeFern", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Space", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.3},
    {"species": "Morel", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "GlowThreads", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Gecko", "Space"), ("Weaver", "Charge"), ("Heron", "Time"), ("Rootvole", "Mass"))]
HIVES = [("Bee Hive", "Charge")]
