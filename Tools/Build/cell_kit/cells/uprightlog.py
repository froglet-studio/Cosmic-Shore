"""A dead tree that has been floating about in a lake inside a mountain for a hundred and twenty years, standing up. The top of it is all splinters, and the core is sitting in them like an egg in an eggcup. It goes wherever it likes.

Once they tied it up, and it snowed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "uprightlog"
SEED = 5153
NAME = "Do Not Tie Him Up"
DESCRIPTION = "Nobody knows why he stands up. Logs do not. He ought to have rolled over on his side a hundred and twenty years ago and got on with it, like everybody else. He is about as tall as a house, and nearly all of him is underneath, and there is a bit on the top that sticks out and is quite white, and people have stood on it. And he goes about. You see him by the island in the morning and you think, oh, there he is, and you have your sandwiches, and he is over by the rocks. Against the wind, sometimes. They wrote it all down one summer. He did sixty miles. Then some people came with a little submarine, and they did not want to bump into him, so they tied him up. It was only for the week. And the sky went black, and it blew, and it snowed, and this was in August. And one of them looked at the others, and he rowed out, and he did not say anything, and he undid the knot. And the sun came out. Fly in over the edge of the mountain, down to the water, once round the light in between the splinters, and out along his wake. Say good morning to him. Leave the rope in the boat."
ORIGIN = {
    "maker": "a landslide, and then a long think",
    "today": "a flora is going round with him, and does not ask where",
    "needs": "a flora was there in August, and is never going to touch a rope again",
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
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    def hut(b, n, x, L):                                        # and one cottage, with the lamp lit
        z = np.cross(n, x); w.part = "cottage"
        for s in (-1, 1):
            for i in range(2):
                w.plate(b + x * s * L * 0.42 + z * L * 0.36 * (i - 0.5) * 2 * 0.62 + n * L * 0.26, x, n, (L * 0.42, 11, L * 0.46), leaf_); w.plate(b + z * s * L * 0.46 + x * L * 0.40 * (i - 0.5) + n * L * 0.26, z, n, (L * 0.36, 11, L * 0.46), leaf_)
            w.part = "cottage roof"
            for i in range(3):
                w.plate(b + z * s * L * 0.30 + x * L * 0.36 * (i - 1) + n * L * 0.70, W.unit(z * s * 0.7 + n * 0.72), W.unit(n * 0.7 - z * s * 0.72), (L * 0.34, 12, L * 0.80), second)
            w.part = "cottage"
        w.part = "cottage roof"; w.plate(b + x * L * 0.3 + n * L * 1.10, x, n, (L * 0.16, L * 0.16, L * 0.4), second)
    X = -S; at = lambda x, y, z=0: X * x + U * y + G * z
    o = lambda a: X * math.cos(a) + G * math.sin(a); lake = -470
    ny, na = 15, 30
    for j in range(ny):                                         # nearly all of him is underneath
        y = -1010 + (590) * (j + 0.5) / ny; f = (y + 1010) / 590
        for i in range(na):
            a = math.tau * (i + 0.5 * (j % 2)) / na; R = 175 + 215 * f ** 0.8 + 9 * math.sin(6 * a); p = at(0, y) + o(a) * R
            if 440 < np.linalg.norm(p) < 1112 and (i % 5 or j % 4 < 3):
                w.part = "great log"; w.plate(p, W.unit(o(a) - U * 0.34), U, (30 + 42 * f, 13, 37), subject)
    for k in range(21):                                         # and the top of it is all splinters
        a = math.tau * k / 21; H = 90 + 330 * (0.5 + 0.5 * math.sin(2.7 * k + 1)) ** 1.6 * 1.25 * (1 - 0.55 * max(0, math.sin(a)) ** 2); lean = 0.10 * math.sin(3 * k); s0 = [at(0, -430) + o(a) * 392, at(0, -230) + o(a + lean * 0.4) * 468, at(0, H * 0.35) + o(a + lean) * 508, at(0, H) + o(a + lean * 1.4) * (520 + 26 * math.sin(k))]; s0 = W.resample(s0, 34); m = len(s0)
        for i in range(m - 1):
            c = (s0[i] + s0[i + 1]) / 2; d = W.unit(s0[i + 1] - s0[i]); wd = 96 * (1 - (i / m) ** 1.6) + 9; nn = W.unit(o(a + lean)); nn = W.unit(nn - d * (nn @ d))
            if np.linalg.norm(c) > 440:
                w.part = "great splinters"; w.plate(c, nn, d, (wd, 15, 38), subject)
    for j in range(8):                                          # the lake
        R = 500 + 74 * j; n = int(R * math.tau / 84)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; y = lake + 13 * math.cos(j * 1.9) * (1 - j / 9); p = at(0, y) + o(a) * R; wake = abs(((a - 5.4 + math.pi) % math.tau) - math.pi) < 0.10 + 0.02 * j
            if np.linalg.norm(p) < 1112 and (i * 3 + j * 5) % 9:
                w.part = "great lake"; w.plate(p, W.unit(U + o(a) * 0.22 * math.sin(j * 1.9)), np.cross(U, o(a)), (52 if not wake else 30, 9, 72), leaf_ if not wake else subject)
    rim = lambda a: 120 + 150 * math.sin(2 * a + 0.7) + 60 * math.sin(5 * a) - 190 * max(0, math.sin(a)) ** 3
    for i in range(54):                                         # inside a mountain
        a = math.tau * i / 54; top = rim(a) if math.sin(a) < 0.52 else (lake + 70 if math.sin(a) < 0.72 else -999)
        for j in range(12):
            y = lake + 26 + 62 * j; p = at(0, y) + o(a + 0.03 * (j % 2)) * (930 + 34 * math.sin(4 * a + j) + 5 * j)
            if y < top and np.linalg.norm(p) < 1116:
                w.part = "great mountain"; w.plate(p, W.unit(-o(a) + 0.4 * U * (j % 2) + 0.3 * math.sin(3 * i + j) * np.cross(U, o(a))), U, (80, 17, 54), second if (j + i // 9) % 5 else leaf_)
    for k in range(26):                                         # with some pines round the top of it
        a = math.tau * k / 26 + 0.1; y0 = min(rim(a) + 8, 420); g = at(0, y0) + o(a) * 925
        if y0 > lake + 150 and math.sin(a) < 0.5 and np.linalg.norm(g + U * 190) < 1112:
            rod_([g - U * 20, g + U * 40], 18, 18, second, "great pines", 30)
            for m in range(4):
                for i in range(6):
                    b = math.tau * (i + 0.5 * (m % 2)) / 6; dd = o(b); w.part = "great pines"; w.plate(g + U * (54 + 38 * m) + dd * (44 - 11 * m), W.unit(dd * 0.75 + U * 0.6), W.unit(np.cross(U, dd)), (40, 11, 48 - 10 * m), leaf_)
    c = at(330, lake + 34, 800); f = W.unit(-X * 0.75 - G * 0.5); sd = np.cross(U, f)          # leave the rope in the boat
    for i in range(9):
        v = (i - 4) / 4.0; hw = 58 * math.sqrt(max(0.02, 1 - v * v * 0.92))
        for e in (-1, 1):
            w.part = "small boat"; w.plate(c + f * 118 * v + sd * e * hw, W.unit(sd * e - 0.4 * U + f * v * 0.6), W.unit(f - sd * e * v * 0.6), (46, 11, 30), second)
        w.plate(c + f * 118 * v - U * 22, U, sd, (28, 10, hw * 1.7), second)
    for k, v in enumerate((-46, 50)):
        q = c + f * v + U * 48; ff = f if k == 0 else -f; solid(q, (sd, U, ff), (30, 44, 25), 22, (21, 12, 22), lambda e: (subject, leaf_)[k], "small people"); h = q + U * 74; solid(h, (sd, U, ff), (24, 25, 24), 15, (18, 11, 18), lambda e: (leaf_, subject)[k], "small people")
        for e in (-1, 1):
            rod_([q + U * 20 + sd * e * 30, q + sd * e * 50 + ff * 26, q - U * 8 + sd * e * 56 + ff * 56], 14, 14, (subject, leaf_)[k], "small people", 30)
    for e in (-1, 1):
        rod_([c - f * 10 + sd * e * 40 + U * 40, c - f * 40 + sd * e * 110 + U * 20, c - f * 60 + sd * e * 178 - U * 14], 11, 11, second, "small oars", 36)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); d = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(d * 1130, d, W.BED)
    first(w, "small boat", "small people", "small oars")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 40, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-500, 330, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(300, 840, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -660, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Baskets", "membrane": "Seacliff", "cytoplasm": ("Snowflake", "even"), "sky": "Headstones"}
FLORA = [
    {"species": "Snowdrop", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Lupin", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Time"), ("Dragonfly", "Space"), ("Otter", "Mass"), ("Firefly", "Charge"), ("Owl", "Space"), ("Fox", "Time"))]
HIVES = []
