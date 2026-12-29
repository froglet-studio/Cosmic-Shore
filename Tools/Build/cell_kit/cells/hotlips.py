"""One hot-lips plant, a pair of enormous red lips held out by two leaves with the core between them.

It is not kissing you.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "hotlips"
SEED = 3061
NAME = "It Is Not Kissing You"
DESCRIPTION = "They are not lips. They are two leaves that went red. The flower is a tiny white thing that comes up in the middle, and you would never have noticed it. But the plant is in the middle of a jungle, and it is very green in there, and everybody is busy, and it needs a hummingbird to stop. So it thought, what would make somebody stop. And it has made the most enormous pair of lips you ever saw, bright red, shiny, a bit apart. And it is quite a shy plant. It is mortified. The birds stop all right, they come round the corner at forty miles an hour and stop dead. Fly in over the lower one, round the core, out over the bow. No need to say anything."
ORIGIN = {
    "maker": "a dark wet jungle, a very small flower, and one bold idea",
    "today": "a flora waits for a fauna to come by",
    "needs": "a flora that shows two great red prisms when a pilot is near, and gets fed by whoever cannot help turning to look",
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


def lips(w, c, k, d, up, red, gloss, big=True):
    """Both of them, a bit apart."""
    s = np.cross(up, d)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    def fat(a):                                                 # nothing at the corners, most below
        q = abs(math.sin(a)) ** 0.75
        if math.sin(a) > 0:                                     # the bow
            return 40 + 255 * q * (1 - 0.34 * math.exp(-(math.cos(a) / 0.15) ** 2) + 0.12 * math.exp(-((abs(math.cos(a)) - 0.34) / 0.17) ** 2))
        return 40 + 330 * q
    def f(a, v):
        b = 285 - 30 * math.exp(-(math.cos(a) / 0.22) ** 2) * (math.sin(a) > 0)
        x_ = 830 * math.cos(a)
        mid = s * x_ + up * (b * math.sin(a) + 90 * abs(math.cos(a)) ** 3) + d * (470 - 0.00058 * x_ * x_)
        e = W.unit(s * math.cos(a) * 0.35 + up * math.sin(a) + 1e-6 * s)
        F = fat(a)
        t = math.pi * (-0.12 + 1.16 * v)
        return c + (mid + e * F * (0.5 - 0.5 * math.cos(t)) + d * F * 0.62 * math.sin(t)) * k
    na, nv = (72, 11) if big else (14, 3)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    mid_ = lambda B, i: (B[i] + B[i + 1]) / 2
    def tone(i, j):                                             # a shine on each
        a, v = mid_(A, i), mid_(V, j)
        x = math.cos(a)
        if math.sin(a) < 0:
            return gloss if 0.40 < v < 0.62 and (-0.52 < x < -0.16 or 0.02 < x < 0.12) else red
        return gloss if 0.45 < v < 0.64 and (-0.62 < x < -0.30 or 0.30 < x < 0.42) else red
    part = w.part
    w.part = part + " lips"
    T.sheet(w, f, A, V, tone if big else red, thick=15 if big else 11, skip=lambda i, j: not ok(f(mid_(A, i), mid_(V, j))))
    if big:
        w.part = part + " creases"                              # where the leaf still shows
        for i in range(0, 72, 3):
            a = A[i]
            if abs(math.sin(a)) < 0.35:
                continue
            run = [f(a, v) + W.unit(d + 0.2 * up * math.sin(a)) * 17 for v in np.linspace(0.18, 0.40, 4)]
            if all(ok(p) for p in run):
                w.rod(run, 11, 10, 34, gloss)
    w.part = part


def tiny(w, c, d, L, dom, eye):
    """The actual flower."""
    x = T.round_about(d, 0.0); y = np.cross(d, x)
    w.rod([c, c + d * L], 13, 12, L * 0.96, dom)
    for q in range(5):
        h = W.unit(x * math.cos(math.tau * q / 5) + y * math.sin(math.tau * q / 5) + 0.35 * d)
        T.leaf(w, c + d * L + h * 9, h, d, L * 0.62, L * 0.34, dom, fold=0.08, thick=10)
    w.plate(c + d * (L + 16), d, x, (15, 12, 15), eye)


def build(w):
    leaf_, white, red = W.TEAMS
    d = W.unit(G * 0.96 + U * 0.12 - S * 0.08)
    up = W.unit(U - d * (U @ d)); s = np.cross(up, d)
    w.part = "great"
    lips(w, U * 0, 1.0, d, up, red, white)
    w.part = "flowers"
    for q in range(11):                                         # nobody has noticed these
        a = math.tau * q / 11 + 0.2
        o = W.unit(up * math.sin(a) * 0.55 + s * math.cos(a) * 0.8 - d * 0.10)
        c = o * 478
        if clear(c, 260):
            tiny(w, c, W.unit(o + 0.3 * d), 84 + 16 * (q % 3), white, leaf_)
    w.part = "leaves"                                           # and these are what is holding it all up
    for z in (-1, 1):
        for m, (l0, h0, L, wd) in enumerate(((560, 150, 640, 420), (420, -420, 560, 360))):
            h = W.unit(s * z * 0.80 + up * (0.55 if m == 0 else -0.25) - d * 0.45)
            n = W.unit(d - h * (d @ h))
            y = np.cross(h, n)
            p = s * z * l0 * 0.75 + up * h0 - d * 420
            def f(v, t, p=p, h=h, n=n, y=y, L=L, wd=wd):
                g = wd * 0.5 * math.sin(math.pi * (0.04 + 0.94 * t)) ** 0.8
                return p + h * L * t + y * g * v + n * (0.18 * wd * v * v - 0.12 * L * t * t)
            us, vs = np.linspace(-1, 1, 10), np.linspace(0, 0.98, 15)
            T.sheet(w, f, us, vs, lambda i, j: white if i == 4 or (j % 3 == 0 and False) else leaf_, thick=13,
                    skip=lambda i, j, f=f: not 470 < np.linalg.norm(f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)) < 1100 or not clear(f(0, vs[j]), 330))
    w.part = "stem"
    pts = [-d * 500, -d * 690 - U * 120, P(80, -520, -700), P(120, land(120, -560), -560)]
    pts = [p for p in W.resample(pts, 33) if 490 < np.linalg.norm(p) < 1100]
    T.stem(w, pts, lambda t: 44 + 12 * t, 8, 32, leaf_, thick=12)
    w.part = "bushes"                                           # all of them at it, as far as you can see
    for q, (x, u, g, k) in enumerate(((-700, -330, 480, 0.15), (710, -330, 470, 0.15), (-880, 60, 200, 0.16), (890, 90, 160, 0.16), (-680, 520, -360, 0.18), (700, 520, -380, 0.18), (-420, -620, 560, 0.12), (430, -620, 550, 0.12), (-90, 880, -200, 0.17), (-800, -260, -420, 0.18), (800, -260, -440, 0.18))):
        c = P(x, u, g)
        if not clear(c, 300) or not 660 < np.linalg.norm(c) < 985:
            continue
        look = P(0, 120, 1000) if q % 3 else P(0, 0, 0)
        d2 = W.unit(look - c)
        u2 = W.unit(U + 0.22 * S * math.sin(2 * q)); u2 = W.unit(u2 - d2 * (u2 @ d2)); s2 = np.cross(u2, d2)
        lips(w, c, k, d2, u2, red, white, big=False)
        for z in (-1, 1):
            for m in (0, 1):
                h = W.unit(s2 * z + u2 * (0.6 if m else -0.35) - d2 * 0.4)
                b = c - d2 * 62 + h * 60
                if np.linalg.norm(b + h * 190) < 1102:
                    T.leaf(w, b, h, W.unit(d2 - h * (d2 @ h)), 190, 104, leaf_, fold=0.12, thick=11)
        foot = P(x * 0.95, max(land(x * 0.95, g * 0.95), u - 420), g * 0.95)
        run = [p for p in W.resample([c - d2 * 80, c - d2 * 110 - U * 90, foot], 54) if 560 < np.linalg.norm(p) < 1100]
        if len(run) > 2:
            w.rod(run, 15, 14, 52, leaf_)
    w.part = "birds"                                            # stopped dead
    for q, (x, u, g, L) in enumerate(((-330, 520, 700, 120), (420, 430, 720, 110), (-560, 150, 720, 100), (160, -640, 720, 110))):
        c = P(x, u, g)
        if clear(c, 240) and np.linalg.norm(c) < 1010:
            e = W.unit(-c + 100 * U)
            u2 = W.unit(U - e * (U @ e)); s2 = np.cross(e, u2)
            T.turned(w, c - e * L * 0.45, e, lambda v: (L * 0.18 * math.sin(math.pi * (0.08 + 0.86 * v)) ** 0.8, L * 0.9 * v), 8, 6, leaf_, thick=11)
            w.rod([c + e * L * 0.48, c + e * L * 1.0], 10, 10, L * 0.5, white)
            for m in (-1, 1):
                T.leaf(w, c + s2 * m * L * 0.17 + u2 * L * 0.12, W.unit(s2 * m + u2 * 0.9 - e * 0.2), e, L * 0.95, L * 0.30, white, fold=0.08, thick=10)
            T.leaf(w, c - e * L * 0.5, W.unit(-e - 0.6 * u2), u2, L * 0.5, L * 0.24, leaf_, fold=0.1, thick=10)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, white, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, 100, 1115).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 140, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 800, 730).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-250, -330, 1040).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Toaster", "membrane": "Canopy", "cytoplasm": ("Lovestruck", "even"), "sky": "Whoareyou"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Time"), ("Ant", "Space"), ("Wisp", "Space"))]
HIVES = []
