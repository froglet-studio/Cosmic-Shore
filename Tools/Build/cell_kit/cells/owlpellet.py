"""One owl pellet pulled apart round the core, a grey felt ball of fur with everything that would not go down still in it, two small skulls, ribs, jaws, and one shiny beetle case.

It is very neatly packed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "owlpellet"
SEED = 3847
NAME = "He Did Not Want Those Bits"
DESCRIPTION = "He has it whole. He does not chew, he has not got anything to chew with. And it goes down, and there is a sort of a meeting, and everything that is any use goes one way. And everything else gets rolled up. The fur goes round the outside so it does not scratch. And in the middle he puts all the little bones, and he does not break one. And about ten o'clock in the morning he gets a look on his face. Like somebody about to make a speech. And then he feels much better. And we did it at school, on newspaper, with a pin. And you go very gently. And I found a leg. And then I found all of the other bits, and I laid them out in the right order on a piece of black card, and I had got the whole of somebody. He was about as long as my thumb. And I had not been expecting to feel like that about it. And I gave him a name. Fly in through the fur, round the light, between the ribs, and out by the skull. Go gently. It is everything that was left."
ORIGIN = {
    "maker": "a barn owl, a field vole, and about nine hours",
    "today": "a flora leaves its bones standing up in the field",
    "needs": "a flora of fur, grown in the dark round the part that mattered",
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
    front = W.unit(G * 0.94 + S * 0.26 + U * 0.14); el = lambda d: 1 + 0.30 * abs(d @ S) ** 1.6 - 0.06 * abs(d @ U)
    gone = lambda d: d @ front > 0.56 + 0.08 * math.sin(5 * math.atan2(d @ U, d @ S) + 1)
    flow = lambda d: W.unit(np.cross(d, W.unit(S + 0.55 * U * math.sin(3 * d[1]) + 0.55 * G * math.cos(2.5 * d[0]))) + 0.001 * U)
    w.part = "great felt"                                       # so it does not scratch
    n = 1250
    for i, d in enumerate(W.fibonacci(n)):
        d = np.asarray(d); r = (566 + 26 * math.sin(4.3 * d[0] + 2) * math.sin(5.1 * d[1])) * el(d)
        if gone(d):
            continue
        f_ = W.unit(flow(d) + 0.5 * T.round_about(d, 2.4 * i) * math.sin(i)); f_ = W.unit(f_ - d * (f_ @ d))
        for lay in range(2):
            p = d * (r + 34 * lay) + f_ * 16 * lay; h = W.unit(f_ + d * (0.10 + 0.32 * lay))
            if ok(p):
                w.plate(p, W.unit(d - h * (d @ h)), h, (21 - 7 * lay, 4, 78), leaf_ if (i + lay) % 3 else second)
    w.part = "great wisps"                                      # where it has been pulled
    x0, y0 = W.tangent_pair(front)
    for i in range(110):
        b = i * W.GOLDEN; d = W.unit(front * 0.56 + (x0 * math.cos(b) + y0 * math.sin(b)) * 0.83); r = 590 * el(d); h = W.unit(front * 0.7 + d * 0.5 + 0.7 * T.round_about(front, 3.1 * i)); L = 90 + 90 * ((i * 0.7549) % 1)
        run = [d * r + h * L * t - U * 26 * t * t for t in np.linspace(0, 1, 5)]
        if all(ok(p) for p in run) and clear(run[-1], 200):
            w.rod(run, 11, 8, L / 4.2, second)
    def skull(c, f, up, k, tag):
        """Long front teeth, and very big for where it has been."""
        f = W.unit(f); up = W.unit(up - f * (up @ f)); x = np.cross(up, f)
        solid(c, (x, up, f), (74 * k, 64 * k, 96 * k), int(140 * k), (32, 22, 32), subject, tag, keep=lambda e: not (abs(abs(e[0]) - 0.62) < 0.30 and abs(e[1] - 0.30) < 0.34 and abs(e[2] - 0.45) < 0.34))
        for m in range(6):                                      # the nose
            r = (52 - 5.5 * m) * k; z = (96 + 25 * m) * k; w.part = tag
            for i in range(8):
                b = math.tau * (i + 0.5) / 8; h = x * math.cos(b) + up * math.sin(b)
                w.plate(c + f * z + h * r * (1.0 if h @ up > -0.5 else 0.8) - up * (10 + 2 * m) * k, h, f, (math.tau * r / 8 * 0.86, 13, 23 * k), subject)
        for s in (-1, 1):
            w.part = tag + " sockets"; e = c + x * s * 58 * k + up * 20 * k + f * 44 * k; w.plate(e, W.unit(x * s + 0.4 * f), up, (34 * k, 9, 34 * k), leaf_)
            w.part = tag + " teeth"
            for m in range(4):
                w.plate(c + f * (246 + 9 * m - 5 * m * m) * k - up * (22 + 24 * m) * k + x * s * 11 * k, x, W.unit(-up + f * (0.35 - 0.32 * m)), (16 * k, 18 * k, 26 * k), second)
            for m in range(4):
                w.plate(c + f * (70 + 27 * m) * k + x * s * 33 * k - up * 58 * k, x, f, (17 * k, 22 * k, 22 * k), second)
            run = W.resample([c + x * s * 82 * k + f * 6 * k - up * 14 * k, c + x * s * 104 * k + f * 62 * k - up * 26 * k, c + x * s * 62 * k + f * 128 * k - up * 18 * k], 25); w.part = tag + " cheeks"
            for a, b in zip(run, run[1:]):
                w.plate((a + b) / 2, x, W.unit(b - a), (15, 13, 24), subject)
    skull(P(-520, 370, 560), P(0.55, -0.30, 0.78), P(0.15, 1, 0.2), 1.12, "great skull")
    skull(P(600, -190, 560), P(-0.70, 0.05, 0.72), P(-0.3, 0.9, 0.3), 0.92, "great other skull")
    def bone(a, b, r, tag, knob=1.7):
        run = [p for p in W.resample([a, (a + b) / 2 + T.round_about(W.unit(b - a), a @ S) * 14, b], 28)]; w.part = tag
        if all(ok(p) for p in run):
            T.stem(w, run, lambda t: r * (1 + (knob - 1) * (2 * t - 1) ** 4), 7, 28, subject, thick=24)
    for a, b, r in ((P(-80, 700, 420), P(300, 640, 470), 22), (P(-700, -120, 460), P(-520, -400, 520), 20), (P(330, 420, 690), P(560, 250, 590), 17), (P(120, -640, 480), P(-180, -590, 560), 21), (P(690, 210, 350), P(760, -50, 330), 15), (P(-260, 590, 580), P(-140, 420, 740), 14)):
        bone(a, b, r, "great bones")
    sp = lambda t: P(-250 + 560 * t, -470 - 70 * math.sin(math.pi * t), 700 - 60 * t)      # the whole of somebody
    run = W.resample([sp(t) for t in np.linspace(0, 1, 30)], 38)
    for i, (a, b) in enumerate(zip(run, run[1:])):
        c, d = (a + b) / 2, W.unit(b - a); up = W.unit(U - d * (U @ d)); x = np.cross(d, up)
        if not ok(c) or not clear(c, 180):
            continue
        w.part = "great spine"; w.plate(c, up, d, (42, 38, 31), subject); w.plate(c + up * 27, x, W.unit(up - 0.4 * d), (17, 10, 27), subject)
        if 2 < i < 11:
            for s in (-1, 1):                                   # between the ribs
                L = 118 * math.sin(math.pi * (i - 1.2) / 10.5) + 34; pr = c + x * s * 19
                for m in range(1, 6):
                    v = 0.52 * m; q = c + x * s * (19 + L * math.sin(v) * 0.72) + up * L * (1 - math.cos(v)) * 0.60; w.part = "great ribs"
                    if ok((pr + q) / 2):
                        w.plate((pr + q) / 2, d, W.unit(q - pr), (12, 11, np.linalg.norm(q - pr) * 0.92), subject)
                    pr = q
    for q, (c, f, up) in enumerate(((P(-330, -330, 760), P(0.8, 0.1, 0.5), P(0, 1, 0.3)), (P(420, 620, 420), P(-0.7, 0.4, 0.5), P(0.3, 0.8, 0.5)), (P(690, 380, 380), P(-0.2, 0.9, 0.3), P(0.8, 0.1, 0.5)))):
        f = W.unit(f); up = W.unit(up - f * (up @ f)); x = np.cross(up, f); w.part = "great jaws"
        pts = W.resample([c, c + f * 70 - up * 16, c + f * 134 - up * 4, c + f * 176 + up * 40], 26)
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            if ok((a + b) / 2):
                w.plate((a + b) / 2, x, W.unit(b - a), (30 - 2 * i, 14, 25), subject)
        for m in range(3):
            w.plate(c + f * (38 + 26 * m) + up * 16, x, up, (20, 16, 24), second)
        w.plate(c - f * 8 + up * 28, x, W.unit(up - 0.3 * f), (36, 13, 52), subject)
    c = P(-690, -30, 620); n_ = W.unit(c); d = W.unit(U - n_ * (U @ n_)); x = np.cross(n_, d)                     # one shiny beetle case
    solid(c, (x, n_, d), (52, 34, 82), 74, (24, 13, 25), second, "great beetle", keep=lambda e: e[1] > -0.2 and abs(e[0]) > 0.07)
    w.part = "strands"
    for i in range(90):
        a, r = i * W.GOLDEN, 420 + 520 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); p = P(s, land(s, g_) + 32, g_)
        if ok(p) and clear(p, 230):
            w.plate(p, U, T.round_about(U, 2.3 * i), (13, 6, 62), leaf_ if i % 3 else subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great skull sockets", "great skull teeth", "great skull", "great other skull sockets", "great other skull teeth", "great other skull", "great beetle", "great bones", "great jaws", "great spine", "great ribs")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-330, 230, 1040).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(60, 120, 1100).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -330, 1015).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Vampire", "membrane": "Bats", "cytoplasm": ("Dig", "even"), "sky": "Twittwoisfour"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Moth", "Space"), ("Beetle", "Mass"), ("Flittermouse", "Space"), ("Wisp", "Charge"), ("Midge", "Time"))]
HIVES = []
