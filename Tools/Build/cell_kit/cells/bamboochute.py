"""Bamboo pipes on pivots coming down in a turn and a half round the core, each one filling up till it tips and pours into the next, and a stone at the bottom for the last one to knock on.

It was to frighten the deer.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bamboochute"
SEED = 4327
NAME = "Any Minute Now It Will Go Tock"
DESCRIPTION = "It fills up. That is all it does. It fills up, and it fills up, and you watch it, and nothing happens, and you think, it is broken. And you look at your shoe. And it goes, tock. And you missed it. And so you watch it again, you watch it properly this time, you do not blink. It fills up. And there is a frog, and you only look at the frog for one second. Tock. It was put there to frighten the deer, so that they would not eat the lettuces. And the deer were frightened, in the spring of 1640. And now they come for the company. And the man who made it used to sit just there, on that stone, and somebody said, do you not get tired of it. And he said, of what. Fly in under the first drip, round the light, down from pipe to pipe, and out over the stone. And do not look at the frog."
ORIGIN = {
    "maker": "one stalk with the end cut off, and nothing to do until it goes",
    "today": "a flora waits for it",
    "needs": "a flora that jumps every single time, and has been there since 1640",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


def build(w):
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, up, along."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def line(pts, step, wide, thick, dom, tag):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], step)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                w.plate(m, W.unit(m), W.unit(b - a), (wide, thick, np.linalg.norm(b - a) * 0.93), dom)
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    o_ = lambda a: S * math.cos(a) + G * math.sin(a); t_ = lambda a: -S * math.sin(a) + G * math.cos(a); N = 10; A0, DA = 2.05, 0.93; R = 806; Y0, DY = 440, 88
    tilt = [0.30, 0.10, -0.34, 0.26, 0.12, -0.30, 0.28, 0.06, -0.32, -0.26]          # up at the lip while it fills, down when it goes
    lips = []
    for k in range(N):
        a = A0 + DA * k; o, t = o_(a), t_(a); y = Y0 - DY * k; c = o * R + U * y; d = W.unit(t + U * tilt[k]); up = np.cross(o, d); up = up if up @ U > 0 else -up; La, Lb = 232, 262; q = [c - d * La, c + d * Lb]; lips.append((c + d * (Lb + 14), c - d * La))
        for i in range(12):
            z = -La + (La + Lb) * (i + 0.5) / 12; r = 50
            for j in range(8):
                v = math.tau * (j + 0.5) / 8; e = o * math.cos(v) + up * math.sin(v)
                if i > 8 and math.sin(v) > 0.34 - 0.55 * (i - 9):
                    continue                                    # the end is cut off slantwise, like a pen
                w.part = "great pipes"; w.plate(c + d * z + e * r, e, d, (math.tau * r / 8 * 0.9, 14, (La + Lb) / 12 * 0.92), subject)
        for z in (-La + 6, -60, 96):
            for j in range(8):
                v = math.tau * (j + 0.5) / 8; e = o * math.cos(v) + up * math.sin(v)
                if z < 90 or math.sin(v) < 0.6:
                    w.part = "great joints"; w.plate(c + d * z + e * 68, e, d, (50, 14, 20), second)
        for s in (-1, 1):                                       # a tall cane each side to swing between
            b = c + o * 104 * s - d * 6; top = min(1090, math.sqrt(1090 ** 2 - (R + 104 * s) ** 2)); y0 = land(b @ S, b @ G) + 14; run = [P(b @ S, yy, b @ G) + t * 16 * math.sin(yy / 170 + k) for yy in np.arange(y0, min(top - 20, y + 330), 40)]
            cn = leaf_ if s > 0 else second; w.part = "great canes"; T.stem(w, run, lambda v: 21, 5, 40, cn, thick=9)
            for m in range(4, len(run) - 1, 5):
                w.part = "cane joints"; [w.plate(run[m] + (S * math.cos(v) + G * math.sin(v)) * 34, S * math.cos(v) + G * math.sin(v), U, (28, 12, 13), second if s > 0 else leaf_) for v in np.arange(0.3, 6.2, math.tau / 5)]
            tp = run[-1]
            for m in range(7):
                v = 2.4 * m + k; e = S * math.cos(v) + G * math.sin(v); p = tp - U * 26 * (m % 4)
                if np.linalg.norm(p + e * 90) < 1090:
                    w.part = "cane leaves"; [w.plate(p + e * (38 + 44 * z) - U * (6 + 16 * z * z), W.unit(U + 0.5 * z * e), W.unit(e - 0.45 * z * U), (22 - 6 * z, 9, 44), leaf_) for z in range(2)]
        rod_([c - o * 100, c - o * 66], 18, 17, second, "great pivots", 30); rod_([c + o * 66, c + o * 100], 18, 17, second, "great pivots", 30)
    for k in range(N):                                          # it pours into the next
        a = lips[k][0]; nx = lips[k + 1][1] + U * 86 if k + 1 < N else None
        if k == 0:
            s0 = lips[0][1] + U * 330; rod_([s0, s0 - U * 120, s0 - U * 236], 24, 22, leaf_, "water", 32)
        if nx is not None and tilt[k] < 0.0:
            m = (a + nx) / 2 + U * 26; rod_([a, m, nx], 34, 22, leaf_, "water", 30)
            for z in range(7):
                e = np.asarray(W.fibonacci(7)[z]); w.part = "splashes"; w.plate(nx + e * 52 + U * 20, W.unit(e), T.round_about(W.unit(e), z), (13, 10, 24), leaf_)
        elif nx is not None:                                    # nothing happens, only a drip
            for z in range(4):
                p = a + (nx - a) * (z + 0.6) / 4.2 - U * 6 * z; w.part = "water"; w.plate(p, o_(A0 + DA * k), U, (14, 13, 24), leaf_)
    ae = A0 + DA * (N - 1); st = lips[-1][0] - U * 74; solid(st, (o_(ae), U, t_(ae)), (96, 52, 84), 66, (40, 16, 40), second, "great stone")          # tock
    for k in range(4):
        r = 74 + 40 * k; w.part = "tock"; [w.plate(lips[-1][0] + U * (24 + 12 * k) + (o_(ae) * math.cos(v) + (U * 0.8 + t_(ae) * 0.6) * math.sin(v)) * r, t_(ae), W.unit(-o_(ae) * math.sin(v) + U * math.cos(v)), (12, 10, 30), subject) for v in np.arange(0.35, 2.9, 44 / r) if np.linalg.norm(lips[-1][0]) + r * 0.4 < 1080]
    a = A0 + DA * 7; o, t = o_(a), t_(a); d = W.unit(t + U * tilt[7]); f = o * R + U * (Y0 - DY * 7) - d * 120 + U * 104       # and you only look at the frog for one second
    solid(f, (o, U, t), (44, 32, 46), 40, (24, 13, 24), leaf_, "great frog")
    for s in (-1, 1):
        solid(f + t * 30 + o * 24 * s + U * 34, (o, U, t), (15, 15, 15), 10, (14, 10, 14), leaf_, "great frog"); w.part = "frog eyes"; w.plate(f + t * 49 + o * 24 * s + U * 38, t, o, (15, 9, 9), subject); w.part = "great frog"; w.plate(f - t * 22 + o * 54 * s - U * 8, o, W.unit(t + 0.5 * U), (24, 16, 62), leaf_); w.plate(f + t * 40 + o * 34 * s - U * 26, t, U, (15, 14, 34), leaf_)
    w.part = "frog eyes"; w.plate(f + t * 55 + U * 2, t, o, (9, 9, 48), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "frog eyes", "great frog", "tock", "water", "splashes", "great pivots", "great joints", "cane joints", "great pipes", "great stone", "great canes", "cane leaves")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 40, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-840, 200, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 840, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(360, -420, 920).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Racingcar", "membrane": "Riceterraces", "cytoplasm": ("Horology", "fountain"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "NestFern", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Butterfly", "Space"), ("Midge", "Time"))]
HIVES = []
