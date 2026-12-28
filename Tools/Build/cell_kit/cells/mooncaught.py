"""A great bare tree in winter with the core caught in its branches on the way up, and a man on a ladder with a broom.

It was going to be the moon.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "mooncaught"
SEED = 4129
NAME = "It Was Only Going Up"
DESCRIPTION = "It comes up over there every night, and it goes over the top of the wood, and it goes down over there. And nobody has ever given it a thought. And tonight it did not go quite high enough. And there was a sort of a creak. And it is not hurt. It is only stuck. It has got a branch under one arm, and it has got a branch down the back, and it has gone a bit quiet. And there are some stars in there as well, look, that were following it. And the tide is standing about on the beach with nothing to do. And everybody has come out in their nightclothes, and somebody has said, do not pull. And there is a man with a ladder, and he has got a broom. And he is going to give it one good push, on three. And the owl says, on three, or after three. Fly in through the gap in the branches, round the light, along the biggest bough, and out by the ladder. Mind the stars. They are only resting."
ORIGIN = {
    "maker": "a clear night, and somebody who was not looking where it was going",
    "today": "a flora puts out a hand",
    "needs": "a flora that caught something once, and does not know who to give it back to",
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
    def person(hip, up, f, Q, arms, legs, hat, mouth, body, skin, trous, tag, hatkind=0):
        """arms, legs: pairs of (across, up, along) from the hip, in the person's own frame, before Q."""
        up = W.unit(up); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); at = lambda v: hip + (x * v[0] + up * v[1] + f * v[2]) * Q
        solid(at((0, 66, 0)), (x, up, f), (54 * Q, 86 * Q, 42 * Q), 44, (31 * Q, 26, 33 * Q), body, tag + " body")
        c = at((0, 198, 8)); solid(c, (x, up, f), (46 * Q, 50 * Q, 46 * Q), 44, (26 * Q, 15, 27 * Q), skin, tag + " head")
        w.part = tag + " hat"
        if hatkind == 0:
            solid(c + up * 14 * Q, (x, up, f), (57 * Q, 60 * Q, 57 * Q), 44, (33 * Q, 16, 33 * Q), hat, tag + " hat", keep=lambda e: e[1] > 0.32)
        else:
            for m in range(12):
                b = math.tau * m / 12; o = x * math.cos(b) + f * math.sin(b); w.part = tag + " hat"; w.plate(c + up * 40 * Q + o * 74 * Q, up, o, (34 * Q, 15, 50 * Q), hat); w.plate(c + up * 72 * Q + o * 42 * Q, o, up, (20 * Q, 15, 46 * Q), hat)
        w.part = tag + " face"
        for s in (-1, 1):
            w.plate(c + f * 54 * Q + x * s * 17 * Q + up * 6 * Q, f, up, (15 * Q, 14, 18 * Q), hat)
        w.plate(c + f * 54 * Q - up * 20 * Q, f, up, (24 * Q, 14, (24 if mouth else 9) * Q), hat)
        for s, (el, hd) in zip((-1, 1), arms):
            rod_([at((52 * s, 122, 0)), at(el), at(hd)], 27 * Q, 25 * Q, body, tag + " arms", 40); w.part = tag + " hands"; w.plate(at(hd) + W.unit(at(hd) - at(el)) * 22 * Q, f, up, (32 * Q, 30, 34 * Q), skin)
        for s, (kn, ft) in zip((-1, 1), legs):
            rod_([at((30 * s, -4, 0)), at(kn), at(ft)], 34 * Q, 31 * Q, trous, tag + " legs", 42); d = W.unit(at(ft) - at(kn)); w.part = tag + " boots"; w.plate(at(ft) + d * 16 + f * 22 * Q, d, f, (34 * Q, 30, 66 * Q), hat)
        return at
    tb = P(-690, land(-690, 150) + 22, 150); fork = P(-610, -40, 130); trunk = W.resample([tb, tb + U * 170 + S * 26, tb + U * 340 - S * 10, fork], 47); w.part = "great trunk"; T.stem(w, trunk, lambda t: 104 - 34 * t, 12, 47, second, thick=12, furrow=0.12)
    for m in range(8):
        v = math.tau * m / 8; o = P(math.cos(v), 0, math.sin(v)); rod_([tb + U * 130 + o * 96, tb + U * 44 + o * 190, tb + U * 10 + o * 290], 42, 38, second, "great roots", 48)
    n0 = W.unit(fork); tips = []; e1 = T.round_about(n0, 0.0); e2 = np.cross(n0, e1)
    for m in range(7):                                          # it has got a branch under one arm
        v = math.tau * (m + 0.5) / 7; d = e1 * math.cos(v) + e2 * math.sin(v); far = 2.55 - 0.35 * (m % 3); wob = 0.20 * (-1) ** m; line = []
        for t in np.linspace(0, 1, 34):
            a = far * t; dd = W.unit(d + np.cross(n0, d) * wob * math.sin(2.2 * math.pi * t)); r = 588 + 70 * math.sin(math.pi * t * 1.6 + m) * t + 60 * (1 - t); line.append((n0 * math.cos(a) + dd * math.sin(a)) * r)
        run = [p for p in W.resample(line, 45) if ok(p) and p @ U > land(p @ S, p @ G) + 70]
        if len(run) < 5:
            continue
        w.part = "great boughs"; n = len(run); T.stem(w, run[1:], lambda t: 50 - 34 * t, 7, 50, second, thick=11)
        for k in range(3, n - 1, 3):                            # and it has got a branch down the back
            o = W.unit(run[k]); fd = W.unit(run[k + 1] - run[k - 1]); sd = np.cross(o, fd) * (1 if (k // 3) % 2 else -1); t = k / n; L = 360 * (1 - 0.45 * t); q0 = run[k] + o * (56 - 38 * t) * 0.6; q = [q0, q0 + W.unit(o * 0.5 + sd * 0.7 + fd * 0.5) * L * 0.45, q0 + W.unit(o * 0.7 + sd * 0.6 + fd * 0.6) * L]
            if np.linalg.norm(q[2]) > 1080 or q[2] @ U < land(q[2] @ S, q[2] @ G) + 60:
                continue
            rod_(q, 18, 17, second, "great branches", 42); tips.append(q[2])
            for s in (-1, 1):
                g = W.unit(np.cross(o, sd + fd)); a_, b_ = q[1], q[1] + W.unit(o * 0.7 + g * s) * L * 0.42; rod_([a_, (a_ + b_) / 2 + o * 8, b_], 13, 13, second, "great twigs", 36)
                c_ = b_ + W.unit(o + g * s * 0.2 + fd * 0.8) * L * 0.2; rod_([b_, c_], 11, 11, second, "great twigs", 32)
    def star(c, n, k, tag):                                     # that were following it
        x = T.round_about(n, 0.7); y = np.cross(n, x)
        for j in range(5):
            v = math.tau * j / 5; d = x * math.cos(v) + y * math.sin(v); w.part = tag
            for h, wd in ((0.36, 0.40), (0.70, 0.25), (0.98, 0.12)):
                w.plate(c + d * k * h, n, d, (max(11, k * wd), k * 0.27, k * 0.30), subject)
    got = []; tips = [p for p in tips if not (p @ G > 200 and math.hypot(p @ S, p @ U) < 360)]
    for i, p in enumerate(sorted(tips, key=lambda p: -(p @ G))):
        o = W.unit(p); c = p + o * 46
        if np.linalg.norm(c) < 1020 and all(np.linalg.norm(c - q) > 225 for q in got) and len(got) < 22:
            got.append(c); star(c, W.unit(o * 0.5 + W.unit(P(-60, 90, 1096) - c)), 78 + 14 * (i % 3), "great stars")
    foot = P(420, land(420, 830) + 24, 830); head = P(455, 330, 560); d = W.unit(head - foot); x = W.unit(np.cross(U, d)); nn = np.cross(d, x)      # and there is a man with a ladder
    for s in (-1, 1):
        rod_([foot + x * s * 62, head + x * s * 48], 24, 22, leaf_, "great ladder", 46)
    L = np.linalg.norm(head - foot); [rod_([foot + d * v - x * 50, foot + d * v + x * 50], 17, 16, leaf_, "great ladder", 50) for v in np.arange(46, L - 20, 62)]
    nn = nn if nn @ (S * 0.3 + G) > 0 else -nn; Q = 1.15; hp = foot + d * L * 0.70 + nn * 84; f = W.unit(P(-hp @ S, 0, -hp @ G)); at = person(hp, U, f, Q, (((-90, 150, 40), (-110, 230, 110)), ((92, 110, 60), (60, 150, 130))), (((-34, -70, 40), (-34, -160, 20)), ((34, -96, 30), (34, -176, 10))), leaf_, True, subject, subject, leaf_, "great man")
    b0 = hp + f * 40 * Q + U * 90 * Q; b1 = b0 + W.unit(P(-0.80, 0.42, -0.35)) * 250; b1 = b1 if np.linalg.norm(b1) > 540 else b1 * 540 / np.linalg.norm(b1); rod_([b0, b1], 17, 17, leaf_, "great broom", 44); bd = W.unit(b1 - b0); bx = T.round_about(bd, 0.3); by = np.cross(bd, bx)
    for m in range(9):
        v = math.tau * m / 9; o = bx * math.cos(v) + by * math.sin(v); rod_([b1 + o * 18, b1 + o * 40 + bd * 82], 20, 17, subject, "great broom", 42)
    for i, (s_, g_) in enumerate(((60, 900), (-170, 860), (230, 960), (-330, 760))):               # everybody has come out in their nightclothes
        y = land(s_, g_) + 20; q = (0.80, 0.62, 0.44, 0.74)[i]; h = P(s_, y + 176 * q, g_); f = W.unit(P(-s_ * 0.4, 0, -g_)); up_ = i % 2; person(h, W.unit(U - 0.15 * f), f, q, (((-94, 60, 10), (-100, -20, 20)), ((92, 150, 30), (120, 240, 60)) if up_ else ((92, 60, 10), (100, -20, 20))), (((-28, -88, 6), (-30, -172, 0)), ((28, -88, 6), (30, -172, 0))), subject if up_ else second, True, subject if up_ else second, subject if up_ else second, second, f"great crowd {i}")
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great man face", "great man hat", "great man hands", "great man boots", "great man arms", "great man legs", "great man body", "great broom", "great stars", "great ladder")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 90, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-890, 200, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 790, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(230, -330, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Witches", "cytoplasm": ("Bedtime", "even"), "sky": "Moonring"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Flittermouse", "Time"), ("Moth", "Space"))]
HIVES = []
