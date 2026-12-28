"""An engine that ran out of line.

They took up the rails behind it for scrap and meant to come back for the rest. The jungle needed nine years.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "laststop"
SEED = 1409
NAME = "The Last Stop"
DESCRIPTION = "The line was never finished, and this is where it stopped. A tree has the funnel, roots have the wheels, and the core sits in the boiler where the fire used to be. Go in by the smokebox door, down the length of the boiler, out through the cab, and back underneath between the driving wheels."
ORIGIN = {
    "maker": "a railway company, with other people's money",
    "today": "whatever moves in the HyperSea is hungry, and it stops when it starves",
    "needs": "a dead fauna so heavy that a wood can stand on it",
}
U = W.unit(np.array([0.05, 0.99, -0.12]))
G = W.unit(np.array([0.66, 0.0, 0.75]) - U * (np.array([0.66, 0.0, 0.75]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



R = 474.0


def barrel(a, g, r=0.0):
    """`a` from the right side (S) over the top (pi/2)."""
    return P((R + r) * math.cos(a), (R + r) * math.sin(a), g)


def disc(w, c, r, n, dom, rim, spokes, thick=26, out=1):
    w.ring(c, S, r, 40, thick, n, rim, face="axis", fill=0.94)
    w.ring(c + S * out * 10, S, r - 44, 34, thick, int(n * 0.85), dom, face="axis", fill=0.94)
    for k in range(spokes):
        o = T.round_about(S, k * math.tau / spokes)
        w.rod([c + o * t for t in np.linspace(46, r - 66, max(2, int((r - 100) / 42)))], 26, 18, 42, dom, normal=lambda p: S)
    T.turned(w, c - S * 26, S * out, lambda v: (44 - 20 * v, 70 * v), 9, 3, rim, thick=10)


def build(w):
    leafy, iron, brass = W.TEAMS
    an = np.linspace(0, math.tau, 45)
    gs = np.linspace(-300, 690, 23)
    hole = lambda a, g: ((a - 0.42) / 0.40) ** 2 + ((g - 130) / 190) ** 2 < 1 + 0.3 * math.sin(7 * a + g / 45) or ((a - 2.75) / 0.22) ** 2 + ((g + 60) / 110) ** 2 < 1
    H = lambda i, j: hole((an[i] + an[i + 1]) / 2, (gs[j] + gs[j + 1]) / 2)
    rim = lambda i, j: any(H((i + p) % 44, min(21, max(0, j + q))) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    w.part = "boiler"
    T.sheet(w, barrel, an, gs, lambda i, j: brass if rim(i, j) or j in (0, 7, 14) else iron, thick=13, fill=0.96, skip=H)
    # the smokebox: a ring face and a round door standing open
    w.part = "face"
    for r in (452, 392, 336):
        w.ring(P(0, 0, 716 - (452 - r) * 0.2), G, r, 52, 15, int(math.tau * r / 56), brass if r == 392 else iron, face="axis", fill=0.94)
    for k in range(20):
        o = S * math.cos(k * math.pi / 10) + U * math.sin(k * math.pi / 10)
        w.plate(P(0, 0, 732) + o * 440, G, o, (22, 18, 22), brass)
    w.part = "door"
    hinge = P(-330, 0, 735)
    x = W.unit(-S * 0.85 + G * 0.52)
    c = hinge + x * 188
    n = W.unit(np.cross(U, x))
    for r in (178, 128, 78):
        m = max(8, int(math.tau * r / 52))
        for k in range(m):
            o = x * math.cos(k * math.tau / m) + U * math.sin(k * math.tau / m)
            w.plate(c + o * r + n * (178 - r) * 0.12, n, np.cross(n, o), (50, 13, math.tau * r / m * 0.93), brass if r == 178 else iron)
    # funnel, domes, bell, lamp
    w.part = "funnel"
    T.turned(w, P(0, 455, 540), U, lambda v: (float(np.interp(v, [0, .08, .2, .72, .9, 1], [160, 120, 96, 120, 176, 168])), 400 * v), 16, 9, lambda i, j: brass if j in (0, 7) else iron, thick=13)
    w.part = "dome"
    T.turned(w, P(0, 462, 180), U, lambda v: (float(np.interp(v, [0, .1, .5, .8, 1], [156, 118, 116, 84, 14])), 210 * v), 14, 7, brass, thick=12)
    T.turned(w, P(0, 462, -130), U, lambda v: (float(np.interp(v, [0, .15, .6, 1], [104, 84, 78, 12])), 130 * v), 12, 5, lambda i, j: brass if j == 0 else iron, thick=12)
    w.part = "lamp"
    c = P(0, 545, 745)
    T.turned(w, c - G * 60, G, lambda v: (float(np.interp(v, [0, .2, .8, 1], [40, 84, 96, 100])), 140 * v), 13, 4, lambda i, j: brass if j == 3 else iron, thick=11)
    for r, m in ((0, 1), (36, 6), (72, 11)):
        for k in range(m):
            o = T.round_about(G, k * math.tau / m)
            w.plate(c + G * 76 + o * r, G, o, (31, 9, 31), brass)
    # the cab
    w.part = "cab"
    for z in (-1, 1):
        T.sheet(w, lambda g, v: P(z * 488, v, g), np.linspace(-800, -330, 10), np.linspace(-470, 520, 19), lambda i, j: brass if j in (0, 8) or i in (0, 8) else iron, thick=14, skip=lambda i, j: 2 <= i <= 6 and 10 <= j <= 15)
    T.sheet(w, lambda s, v: P(s, v, -326), np.linspace(-470, 470, 17), np.linspace(-470, 560, 19), iron, thick=14, skip=lambda i, j: math.hypot(-470 + 58.75 * (i + .5), -470 + 57.2 * (j + .5)) < 500)
    T.sheet(w, lambda a, g: P(560 * math.sin(a), 500 + 150 * (math.cos(a) - 0.45) / 0.55, g), np.linspace(-1.10, 1.10, 15), np.linspace(-830, -290, 11), lambda i, j: brass if j in (0, 9) else iron, thick=14, skip=lambda i, j: (i * 5 + j * 7) % 19 == 0)
    # running boards, cylinders, wheels, rods
    w.part = "board"
    for z in (-1, 1):
        T.sheet(w, lambda g, q: P(z * (430 + 120 * q), -330, g), np.linspace(-300, 800, 21), np.linspace(0, 1, 3), brass, thick=17)
        T.turned(w, P(z * 500, -520, 560), G, lambda v: (float(np.interp(v, [0, .06, .94, 1], [40, 100, 100, 40])), 230 * v), 12, 6, lambda i, j: brass if j in (1, 4) else iron, thick=12)
    w.part = "wheel"
    for z in (-1, 1):
        for g in (330, -90, -510):
            disc(w, P(z * 470, -600, g), 196, 26, iron, brass, 10, out=z)
        w.part = "rod"
        w.rod([P(z * 520, -650 + 0 * g, g) for g in np.linspace(-540, 360, 19)], 52, 24, 50, brass, normal=lambda p: S)
        w.rod([P(z * 545, -560 - 90 * t, 560 - 640 * t) for t in np.linspace(0, 1, 13)], 34, 20, 52, brass, normal=lambda p: S)
        w.part = "wheel"
    w.part = "catcher"
    for k in range(-6, 7):
        a, b = P(k * 62, -420, 800), P(k * 40, -700, 930 - 26 * abs(k))
        w.rod([a + (b - a) * t for t in np.linspace(0, 1, 7)], 26, 24, 48, brass)
    w.rod([P(s, -410, 812) for s in np.linspace(-430, 430, 18)], 60, 34, 50, iron)
    # the end of the line
    w.part = "track"
    for z in (-1, 1):
        w.rod([P(z * 440, -815, g) for g in np.linspace(-660, 700, 28)], 30, 34, 50, brass)
    for k in range(13):
        g = -640 + 108 * k
        if k in (4, 9):
            continue
        for s in np.linspace(-420, 420, 9):
            w.plate(P(s, -852 + 10 * math.sin(k * 2.0), g), U, S, (60, 30, 100), iron)
    # the tree in the funnel: roots down the boiler like hands, a trunk, a flat crown
    w.part = "root"
    for k in range(9):
        a0 = math.pi / 2 + (k - 4) * 0.30
        g0 = 540 + 60 * math.sin(k * 2.3)
        g1 = 540 - 760 * ((k * 0.7549) % 1) + 120
        z = 1 if k >= 4.5 else -1
        f = lambda t: barrel(math.pi / 2 + (a0 - math.pi / 2) * 0.5 + z * (0.12 + 2.0 * t) * (0.9 + 0.2 * math.sin(k)), g0 + (g1 - g0) * t ** 0.8 + 40 * math.sin(6 * t + k), 40 + 10 * math.sin(9 * t))
        top = [P(0, 850, 540) + (f(0) - P(0, 850, 540)) * t + W.unit(f(0) - P(0, 660, 540)) * 90 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
        pts = W.resample(inside(top[:-1] + [f(t) for t in np.linspace(0, 1, 40)], 1120), 46)
        w.rod(pts, 44, 34, 46, leafy, taper=lambda t: 1.3 - 0.95 * t)
    w.part = "tree"
    base = P(0, 840, 540)
    for k in range(11):
        o = T.round_about(U, k * W.GOLDEN)
        L = 300 + 90 * math.sin(k * 1.9)
        pts = inside([base + o * L * t + U * (170 * math.sin(math.pi * 0.6 * t) - 90 * t * t) for t in np.linspace(0, 1, 14)], 1115)
        if len(pts) < 5:
            continue
        w.rod(pts, 26, 22, L / 13, leafy, taper=lambda t: 1.3 - 0.8 * t)
        for q in range(4, len(pts)):
            for m in range(3):
                h = W.unit(T.round_about(U, k + q * 1.3 + m * 2.09) + U * (0.15 - 0.5 * (m == 2)))
                T.leaf(w, pts[q] + h * 16, h, W.unit(U - h * (U @ h)), 88, 50, leafy, fold=0.25, thick=10)
    # creepers off the cab roof and boards, big leaves at the wheels, moss along the boiler
    w.part = "creeper"
    for k in range(26):
        z = 1 if k % 2 else -1
        g = -800 + 60 * k * (1 if k < 9 else 0) + (0 if k < 9 else -300 + 66 * (k - 9) + 800)
        p = P(z * 560, 480, g) if k < 9 else P(z * 560, -350, g)
        L = 230 + 150 * abs(math.sin(k * 1.7))
        pts = [p - U * L * t + S * z * 26 * math.sin(3 * t + k) + G * 20 * math.sin(5 * t + k) for t in np.linspace(0, 1, 9)]
        pts = inside(pts, 1120)
        if len(pts) < 4:
            continue
        w.rod(pts, 13, 13, L / 8, leafy)
        for q in range(1, len(pts)):
            h = W.unit(G * (-1) ** q + S * z * 0.5 - U * 0.4)
            T.leaf(w, pts[q] + h * 10, h, S * z, 62, 44, leafy, fold=0.25, thick=10)
    w.part = "moss"
    ma, mg = np.linspace(0.85, 2.30, 17), np.linspace(-280, 460, 17)
    T.sheet(w, lambda a, g: barrel(a, g, 26), ma, mg, leafy, thick=17, skip=lambda i, j: math.sin(ma[i] * 6 + mg[j] / 80) + math.sin(mg[j] / 47) + 0.5 * math.sin(i * 2.3 + j * 1.7) < 0.55 or abs(mg[j] - 180) < 170 and abs(ma[i] - 1.57) < 0.4 or hole(ma[i], mg[j]) or abs(mg[j] + 130) < 120 and abs(ma[i] - 1.57) < 0.3)
    w.part = "fern"
    for k in range(44):
        a = k * W.GOLDEN
        r = 640 + 190 * ((k * 0.7549) % 1)
        foot = P(r * math.cos(a), -790, r * math.sin(a))
        if abs(foot @ S) < 560 and abs(foot @ G) < 740 or any(np.linalg.norm(foot + U * 100 - np.array(s["pos"])) < 320 for s in SHOTS.values()):
            continue
        for q in range(7):
            o = T.round_about(U, q * math.tau / 7 + k)
            pts = [foot + o * 190 * t + U * (210 * t - 150 * t * t) for t in np.linspace(0, 1, 6)]
            for m in range(5):
                d = W.unit(pts[m + 1] - pts[m])
                n_ = W.unit(np.cross(d, np.cross(U, d)))
                w.plate((pts[m] + pts[m + 1]) / 2, n_, d, (58 - 9 * m, 10, 42), leafy)
        if k % 5 == 0:
            w.sow(foot + U * 10, U, W.BED)
    w.part = "bird"
    for c, go in ((P(0, 700, 180) + U * 40, G + S * 0.4), (P(300, 690, -560), S + G * 0.3), (P(-420, 800, 100), W.unit(G - S * 0.5))):
        go = W.unit(go)
        bird(w, c, go, U, 150, brass, iron, 0.5 if c @ U > 750 else -0.4)
    for d in T.spread(14, 113, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(640, 190, 930).tolist(), "target": P(0, -20, 60).tolist(), "fov": 114},
    "front": {"pos": P(290, 40, 1110).tolist(), "target": P(-30, 0, 400).tolist(), "fov": 108},
    "wheels": {"pos": P(1000, -480, -240).tolist(), "target": P(300, -380, 60).tolist(), "fov": 106},
    "cab": {"pos": P(-420, 160, -1050).tolist(), "target": P(20, 60, -300).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Traffic", "membrane": "Crewoftwelve", "cytoplasm": ("Sprig", "layers"), "sky": "Nighttrain"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FallFern", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Gecko", "Charge"), ("TreeFrog", "Mass"), ("Beetle", "Mass"), ("Hummingbird", "Space"), ("Wisp", "Space"))]
HIVES = []
