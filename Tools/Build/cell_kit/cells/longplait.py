"""A round stone tower with no door in the middle of a wood, a big window with the core lit up in it, and one enormous plait coming out of the window, twice round the tower and down to somebody holding the end.

There is a queue.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "longplait"
SEED = 3911
NAME = "There Is No Need to Shout"
DESCRIPTION = "She has got it all organised. She has got a hook. It goes round the hook first, so it does not pull, because the first one just went up it like a rope, in boots, and she had to have a lie down. And it takes four hours to wash, and it takes three days to dry, and she has to hang it out of the window, and people see it and they think it is an invitation. And they stand down there and they shout. And she says, there is no need to shout, it is hair, it is not a telephone. And she can do a plait with three, and she can do one with five, and she can do a thing with nine that she is not going to show anybody. And he has been very nice, this one. He took his boots off. He has brought a ladder. And she looked at the ladder, and she looked at the hair, and she thought, well, that would have saved us all a lot of trouble. Fly in at the window, round the light, out along the plait, twice round, and down. He has put the kettle on."
ORIGIN = {
    "maker": "a witch with a grudge about some salad, and eighteen years of nobody saying it might want a trim",
    "today": "a flora climbs up a tower",
    "needs": "a flora that is let down from one, and washed on Tuesdays",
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
    R0 = lambda y: 505 + 60 * max(0, (-300 - y) / 260) ** 1.4 + 34 * max(0, (y - 380) / 90)
    w.part = "great stones"; fa = math.pi / 2
    for j in range(23):
        y = -575 + 46 * j; r = R0(y); m = int(math.tau * r / 92)
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m; dg = abs((a - fa + math.pi) % math.tau - math.pi); p = P(math.cos(a) * r, y, math.sin(a) * r)
            if dg < 0.60 and y < 60 and y > -300 or dg < 0.60 * math.sqrt(max(0, 1 - ((y - 60) / 270) ** 2)) and y >= 60 or not ok(p) or p @ U < land(p @ S, p @ G) + 10:
                continue
            if math.sin(12.9 * i + 7.3 * j) > 0.90:
                continue
            w.plate(p, P(math.cos(a), 0, math.sin(a)), np.cross(U, P(math.cos(a), 0, math.sin(a))), (42, 9 + 4 * ((i * 7 + j) % 3), math.tau * r / m * 0.93), leaf_)
    for i in range(27):                                         # a big window
        t = i / 26; a = fa + 0.66 * (-1 if t < 0.32 else 1 if t > 0.68 else math.sin((t - 0.5) / 0.18 * math.pi / 2)); y = -300 + 380 * min(1, t / 0.32, (1 - t) / 0.32) + (270 * math.cos((t - 0.5) / 0.18 * math.pi / 2) if 0.32 <= t <= 0.68 else 0); p = P(math.cos(a) * 545, y, math.sin(a) * 545); w.part = "great window"; o = P(math.cos(a), 0, math.sin(a))
        w.plate(p, o, U if t < 0.32 or t > 0.68 else W.unit(np.cross(o, W.unit(p - P(0, 60, 545)))), (44, 34, 46), second)
    for a in np.linspace(fa - 0.70, fa + 0.70, 13):
        w.part = "great sill"; o = P(math.cos(a), 0, math.sin(a)); w.plate(o * 566 + U * -322, U, np.cross(U, o), (100, 26, 60), second)
    for k in range(9):                                          # a hat for a tower
        y = 508 + 56 * k; r = 590 * (1 - k / 9.2) + 12; m = max(5, int(math.tau * r / 76))
        for i in range(m):
            a = math.tau * (i + 0.5 * (k % 2)) / m; o = P(math.cos(a), 0, math.sin(a)); p = o * r + U * y; w.part = "great tiles"
            if np.linalg.norm(p) < 1098 and ok(p):
                w.plate(p, W.unit(o * 0.66 + U * 0.75), W.unit(U * 0.66 - o * 0.75), (math.tau * r / m * 0.90, 11, 78), leaf_ if (i + k) % 5 else second)
    hook = P(math.cos(fa - 0.30) * 640, -270, math.sin(fa - 0.30) * 640); pts = [P(-40, -100, 560), P(30, -215, 610), hook]                # it goes round the hook first
    th0 = fa - 0.30
    for v in np.linspace(0.02, 1, 90):
        a = th0 - 2 * math.tau * v * 0.93; y = -262 + 0 * v; y = -262 - 215 * v if v > 0 else -262
        y = (-262 + 560 * math.sin(math.pi * min(1, v / 0.55)) ** 0.9 * 1.0) if v < 0.275 else (298 - 790 * ((v - 0.275) / 0.725) ** 1.15); dg = abs((a - fa + math.pi) % math.tau - math.pi); r = R0(y) + 88 + (0 if dg > 0.7 else 0)
        pts.append(P(math.cos(a) * r, y, math.sin(a) * r))
    last = pts[-1]; pts += [P(-330, land(-330, 720) + 96, 720), P(-180, land(-180, 800) + 120, 800)]
    pts = W.resample(pts, 40); p_, tt, x_, y_ = T.frames(np.array(pts)); w.part = "great plait"
    for i in range(len(pts) - 1):                               # she can do a plait with three
        c = (pts[i] + pts[i + 1]) / 2; d = W.unit(pts[i + 1] - pts[i]); o = W.unit(P(c @ S, 0, c @ G)); o = W.unit(o - d * (o @ d)); x = np.cross(o, d)
        for m in range(3):
            ph = math.tau * (i / 5.0 + m / 3); q = c + x * 50 * math.sin(ph) + o * 24 * math.sin(2 * ph)
            dr = W.unit(d + x * 0.95 * math.cos(ph))
            if ok(q) and np.linalg.norm(q) < 1098:
                w.plate(q, W.unit(o + 0.3 * x * math.sin(ph)), dr, (46, 26, 56), subject if m != 1 else second)
    e = pts[-1]; w.part = "great ribbon"
    for s in (-1, 1):
        w.plate(e + S * s * 46 + U * 20, G, W.unit(S * s + U * 0.5), (44, 15, 74), leaf_); w.plate(e + S * s * 26 - U * 46, G, W.unit(-U + S * s * 0.4), (24, 13, 66), leaf_)
    # she has got a comb
    c = P(110, -210, 545); hd = c + U * 150 + G * 22; f = W.unit(G - 0.35 * U - 0.2 * S); x = W.unit(np.cross(U, f)); u = np.cross(f, x)
    solid(c + U * 20, (x, U, np.cross(x, U)), (70, 100, 48), 54, (36, 16, 38), second, "great lady"); solid(hd, (x, u, f), (52, 60, 52), 52, (28, 14, 28), leaf_, "great face"); solid(hd - f * 6 + u * 8, (x, u, f), (64, 68, 60), 56, (32, 15, 32), subject, "great hair", keep=lambda q: q[2] < 0.45)
    w.part = "great eyes"
    for s in (-1, 1):
        w.plate(hd + f * 58 + x * s * 20 + u * 6, f, u, (13, 12, 17), subject)
    w.plate(hd + f * 58 - u * 24, f, x, (9, 12, 28), subject)
    rod_([c + x * 60 + U * 80, c + x * 140 + U * 30 + G * 40, c + x * 170 + U * 110 + G * 60], 28, 26, second, "great arms", 32); rod_([hd - x * 40 + u * 20, P(30, -40, 610), P(-40, -100, 580)], 60, 40, subject, "great hair", 36)
    # there is a queue
    for q, (s_, g_, k) in enumerate(((-110, 800, 1.0), (-330, 830, 0.95), (-520, 780, 1.02), (-690, 690, 0.92))):
        gy = land(s_, g_) + 12; b = P(s_, gy, g_); f = W.unit(P(-0.1, 0, -1) if q == 0 else P(0.8, 0, -0.5)); x = np.cross(U, f); dm = leaf_ if q % 2 == 0 else second
        for s in (-1, 1):
            rod_([b + x * s * 20 * k, b + x * s * 17 * k + U * 80 * k], 24, 22, second if dm is leaf_ else leaf_, "great queue", 32)
        solid(b + U * 128 * k, (x, U, f), (44 * k, 62 * k, 32 * k), 36, (29, 14, 30), dm, "great queue"); solid(b + U * 222 * k, (x, U, f), (32 * k, 36 * k, 32 * k), 30, (21, 12, 21), second if dm is leaf_ else leaf_, "great queue"); w.part = "great queue hats"
        w.plate(b + U * 262 * k, U, f, (56, 14, 56), subject); w.plate(b + U * 284 * k, G, W.unit(U + 0.5 * x), (13, 12, 50), subject)
    for x in (-34, 34):                                         # he has brought a ladder
        rod_([P(-640 + x, land(-640, 600) + 20, 600), P(-590 + x, 130, 500)], 18, 17, leaf_, "great ladder", 44)
    for v in np.linspace(0.06, 0.94, 12):
        w.part = "great ladder"; w.plate(P(-640 + 50 * v, land(-640, 600) + 20 + (110 - land(-640, 600)) * v, 600 - 100 * v), G, S, (15, 14, 56), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great face", "great ribbon", "great plait", "great hair", "great lady", "great arms", "great queue hats", "great queue", "great window")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, 60, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 190, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(520, 620, 720).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(250, -300, 1030).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Swifts", "membrane": "Shehasletitgrow", "cytoplasm": ("Petal", "even"), "sky": "Errantry"}
FLORA = [
    {"species": "NestFern", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Time"), ("Wisp", "Space"))]
HIVES = []
