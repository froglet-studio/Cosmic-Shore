"""Broken pots, mended with gold: every crack is filled and none of them hidden, so each pot now shows the one map no other pot has.

A crack is the line halfway between two blows. Each pot is dealt its sherds from a handful of points, and the gold runs wherever two sherds are
equally near. A few sherds were never found, and those are the ways in.
"""
import math

import numpy as np

import land
import world as W

KEY = "kintsugi"
SEED = 929
NAME = "Dearer for It"
DESCRIPTION = "Great pots that were dropped once and put back together with gold. Follow the bright seams, fly in through a sherd that was never found, and out by the mouth."
ORIGIN = {
    "maker": "shells that broke and healed, with the scar brighter than the shell",
    "today": "a broken prism is gone, and nothing marks where it was (ECOSYSTEM 35)",
    "needs": "a healing that leaves a mark",
}
H = W.frame([0.44, 0.52, 0.73], [0.9, -0.35, 0.0])
G0 = 456.0
GOLD = W.TEAMS[2]
SPOTS = [W.unit(H @ d) for d in W.fibonacci(9)]
# (radius at each tenth of the way up, how tall): moon jar, bottle, tea bowl, two-handled jar, tall vase
FORMS = {
    "moon": ([62, 108, 142, 162, 170, 168, 156, 132, 100, 74, 80], 330),
    "bottle": ([64, 112, 138, 142, 126, 96, 66, 46, 40, 46, 68], 400),
    "bowl": ([56, 66, 118, 154, 178, 192, 200, 205, 208, 210, 212], 210),
    "jar": ([58, 88, 118, 142, 156, 158, 144, 112, 82, 78, 96], 380),
    "vase": ([70, 84, 96, 106, 116, 124, 128, 122, 100, 82, 112], 430),
}
ORDER = ["moon", "bottle", "bowl", "jar", "vase", "bowl", "moon", "jar", "bottle"]


def pot(w, k):
    rng = np.random.default_rng(SEED + k)
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    tilt = 0.20 * math.sin(2.4 * k)
    u = W.unit(d * math.cos(tilt) + a * math.sin(tilt))
    x = W.unit(a - u * (a @ u))
    y = np.cross(u, x)
    prof, tall = FORMS[ORDER[k]]
    base = d * (G0 + 26)
    body, band = W.TEAMS[k % 2], W.TEAMS[(k + 1) % 2]

    def at(e, q):
        r = float(np.interp(q * 10, range(11), prof))
        return base + (x * math.cos(e) + y * math.sin(e)) * r + u * tall * q
    seeds = [(rng.uniform(0, math.tau), rng.uniform(0.06, 1.0)) for _ in range(13)]
    S = np.array([at(*s) for s in seeds])
    push = rng.uniform(-4, 5, len(S))
    lost = {int(np.argmin([abs(s[1] - 0.55) for s in seeds])), int(np.argmin([abs(s[1] - 0.8) for s in seeds]))}
    line = np.array([at(0, q) for q in np.linspace(0, 1, 101)])
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    rows = round(far[-1] / 34)
    for j in range(rows):
        q0, q1 = np.interp([(j) / rows * far[-1], (j + 1) / rows * far[-1]], far, np.linspace(0, 1, 101))
        qm = (q0 + q1) / 2
        r = float(np.interp(qm * 10, range(11), prof))
        n = max(8, round(math.tau * r / 34))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            c = at(e, qm)
            go = at(e, q1) - at(e, q0)
            t = y * math.cos(e) - x * math.sin(e)
            out = np.cross(t, go)
            out = out / np.linalg.norm(out)
            D = np.linalg.norm(S - c, axis=1)
            o = np.argsort(D)
            s0, s1 = int(o[0]), int(o[1])
            edge = (D[s1] ** 2 - D[s0] ** 2) / (2 * np.linalg.norm(S[s1] - S[s0]))
            if s0 in lost or edge < 9:
                continue
            w.part = "pot"
            ring = j in (rows // 3, rows // 3 + 1, rows - 1) if k % 3 != 1 else (i + j) % 6 < 2
            w.plate(c + out * push[s0], out, go, (math.tau * r / n * 0.86, 8, np.linalg.norm(go) * 0.92), band if ring and k % 3 == 1 else body if ring or k % 3 == 2 else W.BLUE)
    E, Q = np.meshgrid(np.linspace(0, math.tau, 260, endpoint=False), np.linspace(0.02, 0.985, 110))
    E, Q = E.ravel(), Q.ravel()
    r = np.interp(Q * 10, range(11), prof)
    P = base + (np.outer(np.cos(E), x) + np.outer(np.sin(E), y)) * r[:, None] + np.outer(tall * Q, u)
    D = np.linalg.norm(P[:, None] - S[None], axis=2)
    o = np.argsort(D, axis=1)[:, :2]
    d0, d1 = np.take_along_axis(D, o, 1).T
    near = (d1 ** 2 - d0 ** 2) / (2 * np.linalg.norm(S[o[:, 1]] - S[o[:, 0]], axis=1)) < 3.2
    w.part = "gold"                                              # the cracks, each one run of gold from fork to fork
    for i in range(len(S)):
        for j in range(i):
            if i in lost and j in lost:
                continue
            pts = P[near & (o.min(1) == j) & (o.max(1) == i)]
            if len(pts) < 5:
                continue
            m = pts.mean(0)
            g = np.linalg.svd(pts - m, full_matrices=False)[2][0]
            s = (pts - m) @ g
            cut = np.linspace(s.min(), s.max(), max(3, round((s.max() - s.min()) / 16)))
            run = [pts[(s >= lo - 1e-6) & (s <= hi + 1e-6)] for lo, hi in zip(cut[:-1], cut[1:])]
            run = [q.mean(0) for q in run if len(q)]
            if len(run) < 2:
                continue
            axis = lambda c: c - base - u * ((c - base) @ u)
            w.rod(np.array(run) + [W.unit(axis(q)) * 4 for q in run], 15, 12, 31, GOLD, normal=axis, fill=0.95)
    w.part = "gold"                                              # the lip, gilded
    w.rod([at(e, 1.0) + u * 6 for e in np.linspace(0, math.tau, 49)], 14, 11, 34, GOLD, normal=lambda _c: u, closed=False, fill=0.95)
    if ORDER[k] == "jar":
        w.part = "handle"
        for g in (0, math.pi):
            o = x * math.cos(g) + y * math.sin(g)
            w.rod([at(g, 0.90) + o * 12, at(g, 0.90) + o * 62 + u * 14, at(g, 0.76) + o * 72, at(g, 0.60) + o * 18], 24, 13, 38, body, normal=lambda _c, g=g: y * math.cos(g) - x * math.sin(g), fill=0.95)
    w.part = "foot"                                              # a turned stand
    for r, h in ((prof[0] + 16, 12), (prof[0] + 34, 0)):
        w.rod([d * (G0 + h) + (a * math.cos(e) + b * math.sin(e)) * r for e in np.linspace(0, math.tau, 33)], 13, 11, 34, W.BLUE, normal=lambda _c: d, fill=0.92)
    w.sow(at(0.3, 1.0) + u * 14, u, W.BASKET)
    return [(S[s], W.unit(S[s] - base - u * ((S[s] - base) @ u)), u, body) for s in lost]


def sherd(w, c, out, up, team, k):
    """A sherd nobody could find a place for: a curved piece with one gilded edge."""
    s = np.cross(up, out)
    w.part = "sherd"
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) > 3 or (i, j) in ((2, 1), (-1, -2)):
                continue
            p = c + s * i * 33 + up * j * 35 - out * (i * i * 4.5)
            w.plate(p, out + s * i * 0.27, up, (30, 8, 32), team if (i + j) % 3 else W.BLUE)
    w.part = "gold"
    w.rod([c + s * -86 + up * -50 - out * 22, c + s * -50 + up * -92 - out * 10, c + up * -78 + s * 12, c + s * 60 + up * -84 - out * 12, c + s * 92 + up * -20 - out * 26], 12, 11, 34, GOLD, normal=lambda _c: out, fill=0.93)


def great(w):
    """Sherds of a pot so large that this whole place was inside it. They still hang where its wall was."""
    C = [W.unit(H @ v) for v in ([0.2, 0.9, 0.4], [-0.95, 0.1, 0.3], [0.5, -0.8, 0.3], [0.7, 0.2, -0.7], [-0.4, -0.3, -0.87])]
    P = np.array(W.fibonacci(2300))
    R = land.noise(51, 5.0)(P)
    for k, c in enumerate(C):
        a, b = W.tangent_pair(c)
        ang = np.arccos(np.clip(P @ c, -1, 1))
        e = np.arctan2(P @ b, P @ a)
        lim = 0.36 + 0.055 * np.abs((e * 5 / math.tau + k * 0.3) % 1 - 0.5) * 4 - 0.05 + 0.02 * R
        for p, t, m in zip(P, ang, lim):
            if t > m:
                continue
            w.part = "great"
            g = W.unit(np.cross(p, H[:, 2]))
            stripe = int((p @ H[:, 2] + 1) * 26) % 5
            w.plate(p * 1085, p, g, (56, 8, 62), W.TEAMS[k % 2] if stripe == 0 else W.BLUE)
        rim = []
        for x in np.linspace(0, math.tau, 90):
            m = 0.36 + 0.055 * abs((((x + math.pi) % math.tau - math.pi) * 5 / math.tau + k * 0.3) % 1 - 0.5) * 4 - 0.02
            rim.append((c * math.cos(m) + (a * math.cos(x) + b * math.sin(x)) * math.sin(m)) * 1080)
        w.part = "rim"
        w.rod(rim, 22, 14, 56, GOLD, normal=lambda q: q, fill=0.94)


def ground(w):
    """The floor was a plate. It was mended too."""
    from scipy.spatial import SphericalVoronoi
    F = np.array([W.unit(d + 0.14 * np.array([math.sin(5 * i), math.cos(3 * i), math.sin(7 * i + 1)])) for i, d in enumerate(W.fibonacci(36))])
    V = SphericalVoronoi(F, 1.0, np.zeros(3))
    V.sort_vertices_of_regions()
    w.part = "seam"
    for i, j in {(min(p), max(p)) for reg in V.regions for p in zip(reg, reg[1:] + reg[:1])}:
        x = np.linspace(0.02, 0.98, 12)[:, None]
        w.rod(W.unit(V.vertices[i] * (1 - x) + V.vertices[j] * x) * (G0 + 2), 15, 13, 36, GOLD, normal=lambda c: c, fill=0.96)
    for i, p in enumerate(W.fibonacci(1150)):
        dots = F @ p
        o = np.argsort(-dots)
        k, k2 = int(o[0]), int(o[1])
        edge = (dots[k] - dots[k2]) / np.linalg.norm(F[k] - F[k2]) * G0
        if edge < 8:
            continue
        w.part = "floor"
        w.plate(p * (G0 - 8 + 3 * (k % 3)), p, W.unit(np.cross(p, H[:, 2]) + 1e-6), (32, 6, 36), W.TEAMS[k % 2] if k % 4 == 0 else W.BLUE)
        if i % 26 == 5:
            w.sow(p * G0, p, (W.BED, W.CLIMB, W.WATER)[i // 26 % 3])


def build(w):
    loose = []
    for k in range(len(SPOTS)):
        loose += pot(w, k)
    for i, (c, out, up, team) in enumerate(loose):
        at = c + out * (150 + 30 * math.sin(2 * i)) + W.unit(c) * (70 + 50 * math.cos(3 * i))
        sherd(w, at, out, W.unit(up + 0.5 * math.sin(i) * np.cross(up, out)), team, i)
    great(w)
    ground(w)
    land.first(w, "gold", "handle", "pot", "sherd", "rim", "foot", "seam", "great")


def by(k, p, q, r, tr, fov=86):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r + a * p + b * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "moon": by(0, 360, 160, 760, 650, 84),
    "bowl": by(2, 300, 180, 840, 560, 84),
    "vase": by(4, 200, 330, 800, 690, 86),
    "jar": by(3, 240, -330, 800, 680, 86),
}
PARTS = {"nucleus": "Potterswheel", "membrane": "Treasuremap", "cytoplasm": ("Sherd", "layers"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.7},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Lotus", "element": "Charge", "count": 3, "cap": 6, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 6), ("Hummingbird", "Charge", 5), ("Beetle", "Mass", 5), ("Crane", "Time", 4), ("Firefly", "Charge", 5))]
HIVES = []
