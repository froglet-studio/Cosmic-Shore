"""A lady sitting on a chair in a wood at night, playing the cello, because there is a nightingale who joins in. There is a microphone in the bushes as big as she is, and the core is the moon. Everybody in the country is sitting next to a box, listening to a wood.

It went on for an hour, and then there was a rabbit.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cellowood"
SEED = 5514
NAME = "There Is Somebody in the Hedge Who Knows the Tune"
DESCRIPTION = "She only went out there because it was hot. She took a chair, and she sat under the trees, and she played something slow. And when she stopped, it did not stop. There was this bird. And she went up a bit, and he went up a bit. And she played a long one, and he did a twiddly one over the top. So she rang up the wireless, and she said, you have got to come and put this on. And they said, madam, it is a bird. They came with two lorries. They ran wires through the cabbages. And she sat in a ditch in her best frock and played for an hour, and there was nothing. There was a donkey. And everybody in England was in their slippers, leaning in. And it was a quarter to eleven, and there was fifteen minutes left, and he started. A million people. They took their boxes out into the garden so that the other ones could hear. He got letters. Fly in along the wire, under her elbow, up to the bough where he is, once round the light, and then be quiet. It is live."
ORIGIN = {
    "maker": "a cello, a hedge and a man from the wireless",
    "today": "a flora has been asked not to rustle",
    "needs": "a flora knows the second verse",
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
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    land = lambda x, z: -600 + 0.00012 * (x * x + z * z); GL = lambda x, z: at(x, land(x, z), z); xs = np.linspace(-900, 900, 23); zs = np.linspace(-780, 780, 20)
    w.part = "great glade"; T.sheet(w, GL, xs, zs, lambda i, j: second, thick=2.4, skip=lambda i, j: not ok(GL((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2)) or math.hypot((xs[i] + xs[i + 1]) / 2 / 900, (zs[j] + zs[j + 1]) / 2 / 780) > 1)
    hip = at(-560, -290, 380); f = W.unit(X * 0.55 + G * 0.84); sd = np.cross(U, f); Q = 1.75      # she took a chair
    person(hip, U, f, Q, (((-104, 84, 40), (-64, 40, 112)), ((104, 120, 40), (40, 190, 96))), (((-74, -16, 66), (-84, -112, 70)), ((74, -16, 66), (84, -112, 70))), second, 0, leaf_, subject, leaf_, "great lady")
    for s in (-1, 1): [rod_([hip + sd * s * 80 + f * e * 70 - U * 34, hip + sd * s * 84 + f * e * 74 - U * 240], 17, 16, second, "small chair", 44) for e in (-1, 1)]; rod_([hip + sd * s * 80 - f * 82 - U * 30, hip + sd * s * 80 - f * 96 + U * 230], 17, 16, second, "small chair", 44)
    [rod_([hip - sd * 80 - f * (86 + 4 * k) + U * (60 + 70 * k), hip + sd * 80 - f * (86 + 4 * k) + U * (60 + 70 * k)], 15, 15, second, "small chair", 40) for k in range(3)]
    ax = W.unit(U * 0.93 - f * 0.34 + sd * 0.10); c = hip + f * 196 - U * 40; fr = W.unit(f - ax * (f @ ax)); cs = np.cross(ax, fr)      # and there is the cello
    half = lambda u: 100 * (1 - 0.1 * u) * math.sqrt(max(0, 1 - (2 * u - 1) ** 4)) * (1 - 0.36 * math.exp(-((u - 0.55) / 0.13) ** 2)) + 6
    for i in range(12):
        u = (i + 0.5) / 12; h = half(u) * (1.10 - 0.30 * u)
        for s in (-1, 1):
            for k in range(2): w.part = "great cello"; w.plate(c + ax * (-170 + 300 * u) + cs * s * h * (0.25 + 0.5 * k) + fr * 34, fr, cs, (24, 12, h * 0.46), subject)
            w.plate(c + ax * (-170 + 300 * u) + cs * s * (h + 4), W.unit(cs * s), ax, (62, 11, 24), subject)
    rod_([c + ax * 60 + fr * 58, c + ax * 330 + fr * 40], 26, 20, second, "great cello neck", 38); solid(c + ax * 352 + fr * 40, (cs, ax, fr), (22, 28, 22), 14, (18, 11, 19), second, "great cello neck"); rod_([c - ax * 176, c - ax * 250], 11, 11, second, "great cello neck", 30)
    b0 = c + ax * 0 + fr * 84; bd = W.unit(-cs * 0.96 + U * 0.16); rod_([b0 - bd * 90, b0 + bd * 330], 12, 12, leaf_, "great bow", 42); rod_([b0 - bd * 90 + ax * 24, b0 + bd * 326 + ax * 24], 14, 13, second, "great bow", 42)
    m = at(500, -330, 420); n = W.unit(-X * 0.62 + G * 0.78); t = np.cross(U, n)      # the man from the wireless
    for r_, q in ((116, 22), (88, 17)): [w.plate(m + U * 90 + (t * math.cos(a) + U * math.sin(a)) * r_, n, -t * math.sin(a) + U * math.cos(a), (17, 18, math.tau * r_ / q * 0.9), subject) for a in np.arange(q) * math.tau / q if ok(m)]
    w.part = "great microphone"; solid(m + U * 90, (t, U, n), (54, 70, 34), 40, (23, 11, 25), leaf_, "great microphone"); [rod_([m + U * 90 + (t * math.cos(a) + U * math.sin(a)) * 60, m + U * 90 + (t * math.cos(a) + U * math.sin(a)) * 82], 8, 8, second, "great microphone", 22) for a in (0.785, 2.36, 3.93, 5.5)]; rod_([m - U * 30, m - U * 200], 20, 19, second, "great microphone", 40)
    rod_([m - U * 200, at(380, land(380, 620) + 20, 600), at(80, land(80, 660) + 20, 640), at(-240, land(240, 600) + 20, 600)], 17, 15, subject, "small wire", 42)
    i = 0
    for i, (x, z, y1, lean) in enumerate(((-860, 40, 420, 90), (-700, -380, 520, 60), (-330, -640, 560, 10), (120, -700, 560, -10), (560, -520, 520, -60), (840, -130, 440, -100), (850, 260, 330, -90), (-900, 330, 300, 80))):      # the wood
        b = GL(x, z) - U * 8; tp = at(x + lean, y1, z * 0.9); w.part = "great trunks"; T.stem(w, [b, at(x - lean * 0.2, -260, z), at(x + lean * 0.3, 80, z), tp], lambda t: 46 - 24 * t + 24 * math.exp(-t * 14), 9, 46, second, thick=1.9, furrow=0.1)
        crown([(tp + U * 10, 130), (tp + X * 110 - U * 50, 110), (tp - X * 110 - U * 40, 110), (tp + G * 110 - U * 40, 110)], 30, (46, 4, 60), leaf_, "great leaves")
    e = at(600, 330, 330); rod_([at(820, 200, 270), at(740, 270, 310), e, at(420, 350, 360)], 26, 24, second, "great bough", 40); q = e + U * 64 - X * 60; bf = W.unit(-X * 0.9 + G * 0.3); bs = np.cross(U, bf)      # there he is
    solid(q, (bs, U, bf), (44, 50, 74), 48, (28, 12, 32), subject, "great nightingale"); solid(q + bf * 66 + U * 56, (bs, U, bf), (32, 33, 34), 26, (22, 12, 24), subject, "great nightingale"); [rod_([q + bf * 96 + U * (62 + s * 6), q + bf * 140 + U * (74 + s * 17)], 10, 9, leaf_, "small beak", 24) for s in (-1, 1)]
    [w.plate(q - bf * (80 + 34 * k) + U * (4 - 4 * k), U, bf, (34, 12, 32), subject) for k in range(4)]; [w.plate(q + bf * 74 + U * 64 + bs * s * 33, bs * s, U, (12, 11, 12), leaf_) for s in (-1, 1)]
    for k in range(9):                                          # it is live
        u = (k + 0.5) / 9; p = at(-330 + 760 * u, 60 + 300 * u + 250 * math.sin(math.pi * u) + 40 * math.sin(5 * u * 3), 420 - 40 * u)
        if np.linalg.norm(p) < 520: p = p * 530 / np.linalg.norm(p)
        solid(p, (X, U, G), (20, 15, 13), 9, (17, 10, 18), subject, "small notes"); rod_([p + X * 18, p + X * 18 + U * 78], 8, 8, subject, "small notes", 26); w.plate(p + X * 34 + U * 66, G, W.unit(X - U * 0.6), (18, 9, 34), subject)
    for i in range(40): a = i * W.GOLDEN; r_ = 520 + 280 * ((i * 0.7549) % 1); x, z = r_ * math.cos(a), r_ * math.sin(a) * 0.9; b = GL(x, z); (ok(b) and z < 330) and pine(b, U, X, 130 + 90 * ((i * 0.381) % 1), 50, i, leaf_, second)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great cello", "great cello neck", "great bow", "great nightingale", "small notes", "small beak")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 60, 880).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(560, -240, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Grandpiano", "membrane": "Woodside", "cytoplasm": ("Recital", "even"), "sky": "Chessmen"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Time"), ("Hedgehog", "Mass"), ("Duskbat", "Charge"), ("Owl", "Space"), ("Mouse", "Time"), ("Beetle", "Mass"))]
HIVES = []
