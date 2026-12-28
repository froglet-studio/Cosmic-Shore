"""A log lifted up in two hands, and everybody who lives underneath it caught in the light of the core, woodlice, a centipede, worms, a slug, a beetle and a newt who is still asleep.

Nobody is ready for visitors.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "underthelog"
SEED = 3881
NAME = "Put It Back How You Found It"
DESCRIPTION = "It is dark, and it is damp, and it has been like that for eleven years, and everybody likes it. And then the roof goes. All in one go, no warning. And it is day. And the woodlice all go in different directions, and then they all go in the other direction, and one of them has shut himself. And the worm goes in backwards. And the centipede, who is not frightened of anybody, has gone right round and is under the same leaf. And there is a newt, and he has opened one eye, and he has looked at it, and he has closed it again. And there is a face up there. It is an enormous face, and it says, oh. It says, oh, look at you all. And nobody says anything. And the face says sorry. And it comes back down ever so slowly, one end first, so that everybody can get their feet in. Fly in under the roof, round the light, along with the woodlice, and out by the newt. And mind the slug. She was here first."
ORIGIN = {
    "maker": "one oak that fell over in a storm, eleven wet winters, and somebody of six with cold hands",
    "today": "a flora is finished when it falls down",
    "needs": "a flora that fell down and turned into a street",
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
    ax = W.unit(P(1, 0.10, 0.03)); L0 = 660; mid_ = P(0, 684, -40); up = W.unit(U - ax * (U @ ax)); fr = W.unit(np.cross(ax, up)); fr = fr if fr @ G > 0 else -fr
    pt = lambda v, a, r: mid_ + ax * v + (up * math.cos(a) + fr * math.sin(a)) * r
    rr = lambda v, a: 172 + 10 * math.sin(3 * a + v / 160) + 7 * math.sin(v / 70) + (16 if abs(v) > 590 else 0)
    n = 26; w.part = "great log"
    for i in range(n):
        a = math.tau * i / n; v = -L0 + 21 * (i % 3)
        while v < L0 - 40:
            L = 62 + 22 * math.sin(2.9 * i + v); p = pt(v + L / 2, a, rr(v, a) + (12 if i % 2 else 0)); und = math.cos(a) < -0.35
            if ok(p) and np.linalg.norm(p) < 1098 and math.sin(1.7 * i + 0.013 * v) < 0.93:
                w.plate(p, up * math.cos(a) + fr * math.sin(a), ax, (math.tau * 172 / n * 0.86, 15, L), second if und else leaf_)
            v += L + 7
    for s in (-1, 1):                                           # eleven wet winters
        for r in (36, 78, 120, 158):
            m = int(math.tau * r / 40)
            for i in range(m):
                a = math.tau * (i + 0.5) / m; p = pt(s * (L0 - 16 - 0.12 * r), a, r); w.part = "great log ends"
                if np.linalg.norm(p) < 1100:
                    w.plate(p, ax, up * -math.sin(a) + fr * math.cos(a), (28, 12, 34), subject if r in (36, 120) else second)
    for i in range(16):                                         # moss, and the threads that hold it all together
        v = -560 + 1120 * ((i * 0.7549) % 1); p = pt(v, 0.9 * math.sin(2.1 * i), 206); w.part = "great moss"; w.plate(p, W.unit(p - (mid_ + ax * v)), ax, (74, 16, 96), leaf_)
        q = pt(-600 + 1200 * ((i * 0.5698) % 1), math.pi + 0.7 * math.sin(3.3 * i), 192)
        rod_([q, q - U * (40 + 50 * ((i * 0.7549) % 1)) + S * 20 * math.sin(i)], 9, 9, second, "threads", 30)
    for s in (-1, 1):                                           # somebody of six with cold hands
        c = pt(470 * s, math.pi / 2 + 0.75, 232)
        for m in range(4):
            v = 470 * s + 78 * (m - 1.5); w.part = "great fingers"
            T.stem(w, W.resample([pt(v, math.pi / 2 + a, 212 - 6 * abs(a)) for a in (1.0, 0.55, 0.10, -0.35, -0.75)], 27), lambda t: 31 - 6 * t, 7, 27, subject, thick=14); q = pt(v, math.pi / 2 - 0.86, 216)
            w.plate(q, W.unit(q - (mid_ + ax * v)), ax, (30, 13, 34), second)
        rod_([c + fr * 26, c + fr * 90 - U * 120 + ax * 40 * s, c + fr * 170 - U * 300 + ax * 60 * s], 118, 92, leaf_, "great sleeves", 40)
        rod_([c + fr * 8 - U * 6 - ax * 90 * s, c + fr * 34 - U * 40 - ax * 20 * s], 60, 44, subject, "great thumbs", 34)
    def lie(s_, g_, h=0.0):
        return P(s_, land(s_, g_) + h, g_)
    def louse(s_, g_, th, k, dom, shut=False):                  # they all go in different directions
        c = lie(s_, g_, 34 * k); u = W.unit(c * -0.15 + U); f = T.round_about(u, th); x = np.cross(u, f); w.part = "great woodlice"
        for m in range(9):
            z = (m - 4) / 4.6; wd = 74 * k * math.sqrt(max(0.08, 1 - z * z * 0.86))
            for j in range(5):
                b = (j - 2) * 0.60; e = u * math.cos(b) + x * math.sin(b); p = c + f * z * 110 * k + x * math.sin(b) * wd + u * (math.cos(b) * 52 * k - 22 * k) * math.sqrt(max(0.1, 1 - z * z * 0.7))
                if ok(p):
                    w.plate(p, W.unit(e + f * z * 0.4), f, (wd * 0.55, 17, 24 * k), dom if m % 2 or dom is not subject else subject)
        for q_ in (-1, 1):
            rod_([c + f * 104 * k + x * 24 * k * q_, c + f * 150 * k + x * 58 * k * q_ + u * 14 * k, c + f * 182 * k + x * 50 * k * q_ - u * 6 * k], 16, 14, leaf_, "great feelers", 26)
            for m in range(6):
                z = (m - 2.5) * 34 * k; rod_([c + x * 70 * k * q_ + f * z - u * 4 * k, c + x * 104 * k * q_ + f * z * 1.1 - u * 28 * k], 18, 16, second, "great little legs", 34)
    for i, (s_, g_, th, k, dm) in enumerate(((-250, 520, 0.5, 2.1, subject), (300, 480, 2.6, 1.9, subject), (610, 240, 4.4, 1.7, subject), (-640, 130, 3.7, 2.0, subject), (120, 800, 5.4, 1.6, subject), (-470, -560, 1.2, 2.0, subject), (520, -520, 0.2, 1.8, subject))):
        louse(s_, g_, th, k, dm)
    run = [lie(620 * math.cos(b) * 1.10, 620 * math.sin(b) * 1.10, 40 + 6 * math.sin(6 * b)) + P(math.cos(b), 0, math.sin(b)) * 46 * math.sin(7 * b) for b in np.linspace(0.15, -2.5, 60)]; run = W.resample(run, 46)     # who is not frightened of anybody
    for i, (a, b) in enumerate(zip(run, run[1:])):
        c = (a + b) / 2; f = W.unit(b - a); x = np.cross(U, f); w.part = "great centipede"
        if ok(c):
            w.plate(c, U, f, (84, 34, 40), second)
            for q_ in (-1, 1):
                rod_([c + x * q_ * 46, c + x * q_ * 100 + f * 28 * math.sin(1.3 * i) + U * 16, c + x * q_ * 150 + f * 46 * math.sin(1.3 * i) - U * 26], 16, 14, second, "great centipede legs", 38)
    for q_ in (-1, 1):
        f = W.unit(run[0] - run[1]); x = np.cross(U, f); rod_([run[0] + x * q_ * 14, run[0] + f * 80 + x * q_ * 60 + U * 20, run[0] + f * 150 + x * q_ * 76], 12, 11, second, "great centipede legs", 30)
    for s0, g0, th in ((-60, 640, 0.3), (380, 760, 2.4)):       # the worm goes in backwards
        pts = [lie(s0 + 46 * v * math.cos(th) + 40 * math.sin(1.4 * v) * math.sin(th), g0 + 46 * v * math.sin(th) + 40 * math.sin(1.4 * v) * math.cos(th), 52) for v in range(7)]; w.part = "great worms"
        if all(ok(p) for p in pts):
            T.stem(w, W.resample(pts, 26), lambda t: 36 * (0.55 + math.sin(math.pi * min(1, t * 0.9 + 0.1)) * 0.5), 8, 26, lambda k, i: second if 4 < k < 7 else subject, thick=12)
    c = lie(-540, 700, 64); f = W.unit(P(0.8, 0, 0.5)); x = np.cross(U, f); solid(c, (x, U, f), (76, 64, 200), 100, (38, 18, 42), leaf_, "great slug")     # she was here first
    for q_ in (-1, 1):
        rod_([c + f * 180 + x * 26 * q_ + U * 26, c + f * 216 + x * 50 * q_ + U * 130], 20, 19, leaf_, "great slug", 26); w.part = "great slug"; w.plate(c + f * 220 + x * 52 * q_ + U * 156, f, U, (34, 28, 34), subject)
    b0 = 0.62; pts = [lie(s_, g_, 44) for s_, g_ in ((760, 640), (690, 560), (650, 460), (680, 350), (760, 290), (840, 330))]; pts = W.resample(pts, 32); w.part = "great newt"     # he has opened one eye
    T.stem(w, pts, lambda t: 13 + 44 * math.sin(math.pi * min(1, 0.22 + t * 0.86)) ** 1.5 if t > 0.12 else 40, 9, 32, second, thick=15)
    f = W.unit(pts[0] - pts[1]); x = np.cross(U, f); hd = pts[0] + f * 26; solid(hd, (x, U, f), (46, 32, 52), 42, (25, 14, 26), second, "great newt")
    for q_ in (-1, 1):
        w.part = "great newt eyes"; w.plate(hd + U * 30 + x * 26 * q_ + f * 10, U, f, (20, 16, 20 if q_ > 0 else 8), subject)
        for m in (3, 9):
            p = pts[m]; e = np.cross(U, W.unit(pts[m] - pts[m + 1])); rod_([p + e * q_ * 40, p + e * q_ * 92 + f * 22, p + e * q_ * 112 + f * 50 - U * 22], 17, 15, second, "great newt legs", 28)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great newt eyes", "great newt legs", "great newt", "great slug", "great worms", "great feelers", "great little legs", "great woodlice", "great centipede", "great centipede legs", "great fingers", "great thumbs", "great log ends")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 440, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-730, 240, 770).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 120, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-120, -60, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Totempole", "membrane": "Upperiscope", "cytoplasm": ("Understorey", "even"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"), ("Moth", "Space"), ("Wisp", "Time"))]
HIVES = []
