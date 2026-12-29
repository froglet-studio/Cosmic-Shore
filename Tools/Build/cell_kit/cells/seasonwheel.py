"""A wood growing on the rim of a wheel round the core, in blossom on one side, green at the top, orange down the other side and bare at the bottom, all at once.

It depends where you stand.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "seasonwheel"
SEED = 4273
NAME = "It Is Always October over There"
DESCRIPTION = "You can walk to it. That is what nobody told her. She said, I do like the spring, it is a shame that it goes. And he said, it does not go anywhere. It is over there. And you go along past the last of the snow, and there is a bit of mud, and there it is, it is going on, it has been going on the whole time, there is blossom coming down and there is a man asleep in it. And if you keep walking it is hot, and you have to carry your coat. And if you keep walking it is conkers. So some people move, and some people stay where they are and wait for it to come round. And it does not come round. They only think that it does. And there is one lady who has lived in the third week of October for sixty-one years, and she has got the kettle on. Fly in between the blossom, round the light, along over the tops through the whole year, and out where it is snowing. Bring a coat. Bring a coat and a hat to sit on."
ORIGIN = {
    "maker": "somebody who could not choose",
    "today": "a flora is in all four of them at once",
    "needs": "a flora that has its leaves on at the front and off at the back",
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
    X = -S; ax = W.unit(G + 0.34 * U - 0.22 * S); e2 = W.unit(U - ax * (U @ ax)); e1 = np.cross(e2, ax); R = 606; NB = 118
    o_ = lambda a: e1 * math.cos(a) + e2 * math.sin(a); t_ = lambda a: -e1 * math.sin(a) + e2 * math.cos(a)
    yr = lambda a: (a / math.tau + 0.125) % 1                    # 0 spring, a quarter summer, a half autumn, three quarters winter
    def turf(i, j):
        q = 4 * yr(math.tau * (i + 0.5) / NB) + 0.42 * math.sin(2.7 * j + i * 0.9); return (leaf_, leaf_, subject, leaf_)[int(q) % 4] if (i + 2 * j) % 3 or 1 < q % 4 < 2 else subject
    w.part = "great turf"; T.sheet(w, lambda u, v: o_(u) * (R + 34 - 26 * (v / 150) ** 2) + ax * v, np.linspace(0, math.tau, NB + 1), np.linspace(-150, 150, 8), turf, thick=13)
    w.part = "great earth"; T.sheet(w, lambda u, v: o_(u) * (R - 34 + 44 * abs(v / 150) ** 2.4 + 9 * math.sin(9 * u + v / 40)) + ax * v, np.linspace(0, math.tau, NB - 3), np.linspace(-146, 146, 7), lambda i, j: subject, thick=12)
    for i in range(38):                                         # it is going on the whole time
        a = math.tau * (i + 0.5 + 0.24 * math.sin(3.3 * i)) / 38; q = 4 * yr(a); sn = int(q); fr = q - sn; z = (-78, 60, 4)[i % 3] + 14 * math.sin(5 * i); o, t = o_(a), t_(a); b = o * (R + 30) + ax * z; H = 172 + 46 * ((i * 0.7549) % 1); lean = W.unit(o + 0.12 * t * math.sin(4 * i))
        w.part = "trunks"; T.stem(w, W.resample([b, b + lean * H * 0.5, b + lean * H], 34), lambda u: 19 - 7 * u, 5, 34, second, thick=11); c = b + lean * (H + 44); Rc = 82
        if sn == 3 or sn == 2 and fr > 0.72 or sn == 0 and fr < 0.14:          # and it is snowing
            for k in range(8):
                v = math.tau * k / 8 + i; s = ax * math.cos(v) + t * math.sin(v); f = b + lean * H * (0.62 + 0.05 * k); m = f + s * 56 + lean * 44; e = f + s * 84 + lean * 108
                if np.linalg.norm(e) < 1085:
                    rod_([f, m, e], 14, 13, second, "bare boughs", 34); w.part = "snow"; w.plate((f + m) / 2 + lean * 14, lean, W.unit(m - f), (17, 11, 48), leaf_)
            for k in range(5):
                v = 2.4 * k + i; w.part = "snow"; p = c + (ax * math.cos(v) + t * math.sin(v)) * (30 + 22 * k) + lean * (40 + 26 * (k % 3)); w.plate(p, W.unit(lean + 0.5 * t), ax, (17, 10, 17), leaf_) if np.linalg.norm(p) < 1095 else None
        else:
            col = (second if fr > 0.62 and i % 2 else subject, leaf_, subject)[sn] if sn else second
            for k, e in enumerate(W.fibonacci(58)):
                e = np.asarray(e); p = c + (e[0] * ax + e[1] * lean + e[2] * t) * Rc * (1 + 0.12 * math.sin(5 * k)); n = W.unit(p - c)
                if sn == 2 and (k * 0.7549) % 1 < fr * 0.8 or np.linalg.norm(p) > 1096:
                    continue
                w.part = "blossom" if sn == 0 else "leaves"; w.plate(p, W.unit(n + (0.5 if sn == 0 else 0.25) * T.round_about(n, 2.1 * k)), T.round_about(n, k), (30, 11, 34) if sn else (28, 11, 28), col)
            if sn in (0, 2):
                for k in range(7):                              # coming down
                    p = b + o * (30 + 120 * ((k * 0.7549 + 0.31 * i) % 1)) + t * (44 * math.sin(3 * k + i)) + ax * (-90 if z > 0 else 90) * (0.5 + 0.5 * ((k * 0.57) % 1)); w.part = "falling"; w.plate(p, W.unit(o + t * math.sin(k)), ax, (18, 9, 20), col)
    for a, Q, tn, col in ((0.12, 0.62, 1, leaf_), (3.36, 0.62, -1, leaf_), (1.55, 0.62, 1, subject), (4.72, 0.62, 1, subject)):          # some people walk
        o, t = o_(a), t_(a); person(o * (R + 42 + 176 * Q) + ax * 118, o, t * tn, Q, (((-80, 30, 40), (-70, -20, 76)), ((80, 30, -40), (72, -20, -70))), (((-28, -84, 40), (-28, -166, 50)), ((28, -88, -26), (28, -168, -62))), col, tn > 0, second, leaf_, second, "walkers")
    for i in range(9):
        a = math.tau * i / 9 + 0.3; w.sow(o_(a) * (R + 40) - ax * 128, o_(a), W.BED)
    first(w, "walkers face", "walkers hat", "walkers hands", "walkers boots", "walkers arms", "walkers legs", "walkers body", "blossom", "leaves", "falling", "snow", "bare boughs", "trunks", "great turf", "great earth")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, 40, 1096).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 240, 780).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 700, 860).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -560, 820).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Gorillatower", "membrane": "Baretrees", "cytoplasm": ("Sundayclub", "disc"), "sky": "Hasallday"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Siskin", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Midge", "Charge"), ("Moth", "Space"), ("Siskin", "Mass"))]
HIVES = []
