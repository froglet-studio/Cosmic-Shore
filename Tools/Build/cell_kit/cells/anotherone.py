"""The night shift. There is no day shift.
"""
import math

import numpy as np

import land
import world as W

KEY = "anotherone"
SEED = 2129
NAME = "It Is Making Another One"
DESCRIPTION = "Twenty machines stand along a belt that goes all the way round, each doing one small thing very well. Follow it and watch the work grow, from a plate to a post, a shoulder, an elbow, a wrist and a claw, until you see what it is that they are making. The finished ones have got down and are standing about on the core, stretching. Nobody told them they could do that."
ORIGIN = {
    "maker": "the machine before it",
    "today": "things here grow or are laid, and either way somebody was needed",
    "needs": "one of them, once, and then nobody at all",
}
RW = 1010.0                                                      # the belt runs on the inside of a hoop, so all of it can be seen
G0 = 452.0
H = W.frame([0.22, 0.93, 0.28], [0.95, -0.24, 0.05])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
SIDE = 205.0


def at(e, lat=0.0, h=0.0):
    """(place, up, the way the belt runs, across). Up is toward the core."""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (RW - h) + Y * lat, -g, Z * math.cos(e) - X * math.sin(e), Y


def drum(w, c, axis, r, long_, hue, n=8):
    a, b = W.tangent_pair(axis)
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + o * r, o, axis, (math.tau * r / n * 0.92, 6, long_), hue)


def link(w, p, q, side, wide, hue, trim):
    """A box girder from joint to joint, open down the middle."""
    v = W.unit(q - p)
    m = np.cross(v, side)
    L = np.linalg.norm(q - p)
    for z in (-1, 1):
        for i in range(3):
            w.plate(p + v * L * (0.14 + 0.72 * (i + 0.5) / 3) + side * z * wide * 0.5, side, v, (wide * (0.95 - 0.12 * i), 7, L * 0.72 / 3 * 0.94), hue)
    for i in range(3):
        for z in (-1, 1):
            w.plate(p + v * L * (0.22 + 0.28 * i) + m * z * wide * 0.42, m, side, (12, 7, wide * 0.86), trim)


def machine(w, p, u, f, lift, bend, tip, K=1.0, hue=None, trim=None, stage=8, grip=0.5):
    """One of them. f is the way it reaches; the angles are the shoulder's lean, the elbow's and the wrist's, from straight up."""
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    dirn = lambda a: u * math.cos(a) + f * math.sin(a)
    if stage >= 1:
        for i in range(8):
            q = math.tau * (i + 0.5) / 8
            o = s * math.cos(q) + f * math.sin(q)
            w.plate(p + o * 33 * K + u * 7 * K, u, o, (44 * K, 12 * K, 40 * K), trim)
    if stage >= 2:
        drum(w, p + u * 33 * K, u, 34 * K, 38 * K, hue)
    if stage >= 3:
        for z in (-1, 1):                                        # two cheeks to hold the shoulder
            w.plate(p + u * 78 * K + s * z * 32 * K, s, u, (48 * K, 9 * K, 56 * K), hue)
    j0 = p + u * 92 * K
    j1 = j0 + dirn(lift) * 132 * K
    j2 = j1 + dirn(bend) * 112 * K
    j3 = j2 + dirn(tip) * 34 * K
    if stage >= 4:
        drum(w, j0, s, 17 * K, 46 * K, trim, 6)
        link(w, j0, j1, s, 38 * K, hue, trim)
    if stage >= 5:
        drum(w, j1, s, 19 * K, 48 * K, trim, 6)
    if stage >= 6:
        link(w, j1, j2, s, 28 * K, hue, trim)
    if stage >= 7:
        drum(w, j2, s, 14 * K, 34 * K, trim, 6)
        w.plate((j2 + j3) / 2 + dirn(tip) * 6 * K, s, dirn(tip), (22 * K, 22 * K, 20 * K), hue)
    if stage >= 8:
        d, m = dirn(tip), dirn(tip + math.pi / 2)
        for z in (-1, 1):
            a = j3 + m * z * 7 * K
            b = a + (d * 0.75 + m * z * (0.45 + grip)) * 27 * K
            c = b + (d - m * z * grip * 0.9) * 27 * K
            for q0, q1 in ((a, b), (b, c)):
                w.plate((q0 + q1) / 2, s, q1 - q0, (12 * K, 15 * K, np.linalg.norm(q1 - q0) * 0.95), trim)
    return j3 + dirn(tip) * 40 * K


def spark(w, c, u, k):
    w.part = "spark"
    for i, d in enumerate(W.fibonacci(15)):
        w.plate(c + d * (15 + 9 * (i % 3)), W.tangent_pair(d)[0], d, (5, 5, 24 + 10 * (i % 3)), W.TEAMS[2])


STATIONS = 10


def line(w):
    for k in range(STATIONS):
        e = math.tau * k / STATIONS
        stage = min(8, k)                                        # nothing, then a plate, a post, and so on to the claw
        p, u, f, s = at(e, 0, 16)
        w.part = "work"
        if stage:
            lift, bend, tip = (0.0, 0.25, 0.5) if k < 9 else (-0.35, 0.9, 1.9)
            machine(w, p, u, f, lift, bend, tip, 1.05, W.TEAMS[1], W.TEAMS[2], stage)
        goal = 30 + (0, 20, 60, 100, 180, 235, 300, 360, 390, 400)[k] * 0.78
        for z in (-1, 1):
            q, u, f, s = at(e + 0.03 * z, z * SIDE, 4)
            w.part = "machine"
            far = max(0.0, min(1.0, (goal - 40) / 300))          # reach low for the plate and high for the claw
            lift = -0.55 + 0.45 * far + 0.12 * math.sin(3 * k + z)
            bend = 2.05 - 0.75 * far + 0.10 * math.cos(2 * k)
            end = machine(w, q, u, -s * z + f * 0.22 * math.sin(5 * k + 2 * z), lift, bend, bend + 0.45, 1.22, W.TEAMS[0], W.BLUE, 8, 0.25 + 0.3 * (k % 2))
            if (k + (z > 0)) % 3 == 0:
                spark(w, end, u, k)
    w.part = "belt"
    n = 132
    for i in range(n):
        for z in (-1, 0, 1):
            p, u, f, s = at(math.tau * i / n, 62 * z, 0)
            w.plate(p, u, s, (math.tau * RW / n * 0.84, 9, 58), W.TEAMS[2] if i % 6 == 0 else W.BLUE)
    w.part = "rail"
    n = 90
    for i in range(n):
        for z in (-1, 1):
            p, u, f, s = at(math.tau * (i + 0.5) / n, 106 * z, 13)
            w.plate(p, s, f, (24, 9, math.tau * RW / n * 0.93), W.TEAMS[1] if i % 3 else W.BLUE)
            if i % 2 == 0:
                p, u, f, s = at(math.tau * i / n, 78 * z, -22)       # the rollers underneath
                w.plate(p, u, s, (20, 20, 50), W.BLUE)
    w.part = "floor"                                             # and the yellow line you must not cross
    n = 72
    for i in range(n):
        for z in (-1, 1):
            for j in range(3):
                p, u, f, s = at(math.tau * (i + 0.5 * (j % 2)) / n, z * (142 + 58 * j), -6)
                hue = W.TEAMS[2] if j == 0 and i % 2 else W.BLUE
                w.plate(p, u, f, (54, 8, math.tau * RW / n * 0.92), hue)
                if j == 2 and i % 3 == 0:
                    w.sow(p + u * 7, u, (W.BED, W.CLIMB, W.LEDGE)[(i // 3 + (z > 0)) % 3])


def loose(w):
    """The ones who have finished, on the core. Every one has found something to do with its arm."""
    w.part = "finished"
    poses = ((0.0, 0.0, 0.0), (-0.5, 0.7, 1.6), (0.5, -0.5, -0.2), (1.2, 2.0, 2.6), (-0.3, -0.9, -1.5), (0.3, 1.5, 0.2), (0.0, 1.3, 2.7))
    for i, d in enumerate(W.fibonacci(18)):
        a, b = W.tangent_pair(d)
        e = 2.4 * i
        machine(w, d * G0, d, a * math.cos(e) + b * math.sin(e), *poses[i % 7], 0.92 if i % 5 else 0.72, W.TEAMS[1], W.TEAMS[2], 8, 0.4 + 0.5 * (i % 2))
    w.part = "shop"                                              # the floor they are standing on, swept
    m = 38
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 46))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.90, 8, math.tau * r / n * 0.90), W.TEAMS[0] if (i + j) % 9 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 19 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    line(w)
    loose(w)
    land.first(w, "work", "machine", "finished", "spark", "rail", "belt", "floor", "shop")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


def along(k, back=0.55, h=330, lat=0.0, th=150, fov=92):
    e = math.tau * k / STATIONS
    p, u, _, _ = at(e - back, lat, h)
    return look(p, at(e, 0, th)[0], fov, u)


SHOTS = {
    "whole": look(Y * 960 + X * 420, Y * 60 - X * 60, 84, Z),
    "start": along(2),
    "middle": along(5, 0.5, 380, 60),
    "claw": along(8, 0.5, 300, -90, 210),
    "over": look(at(5.0, 300, 330)[0], at(5.75, 0, 150)[0], 92, at(5.3)[1]),
    "finished": look(W.unit(Y + X * 0.25) * 1000, W.unit(Y + X * 0.05) * 540, 72, Z),
}
PARTS = {"nucleus": "Druse", "membrane": "Itgoesonlikethat", "cytoplasm": ("Midnight", "streams"), "sky": "Windowopen"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Firefly", "Charge", 6), ("Dragonfly", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
