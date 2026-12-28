"""One fruit of the sausage tree let down on its rope with the core inside it, a long slit winding round it from bottom to top, and all the others hanging at their own heights.

There used to be a car here.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "sausagetree"
SEED = 2963
NAME = "Do Not Park Here"
DESCRIPTION = "It is a lovely tree. It is the only shade for miles. And there are these things hanging down out of it on long strings, dozens of them, as big as your leg, and they weigh as much as a small dog and nobody has ever said what they are for. You cannot eat them. The hippo eats them. They just hang there, turning a little, over the one nice flat place. And every year somebody drives up, and gets out, and says well this is perfect, and spreads a blanket. The tree does not do it on purpose. It gives it a lot of thought, though. Fly in at the slit and follow it round and up, past the core, out by the rope, and do not hang about underneath."
ORIGIN = {
    "maker": "a river bank, a night full of bats, and one flat shady place",
    "today": "a fauna is safe anywhere the prisms are not",
    "needs": "a flora that lets go of its heaviest prisms, one at a time, when something has rested beneath it too long",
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


def sausage(w, c, k, up, x, skin, band, big=True):
    """A long fruit hanging along `up`, with a slit winding round it when it is the great one."""
    y = np.cross(up, x)
    ok = (lambda p: 444 < np.linalg.norm(p) < 1108 and clear(p, 190)) if big else (lambda p: np.linalg.norm(p) < 1108)
    prof = lambda v: (515 * math.sin(math.pi * (0.02 + 0.96 * v)) ** 0.30, -950 + 1880 * v)
    na, nv = (34, 44) if big else (7, 8)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    bend = lambda h: x * 46 * math.cos(h / 520) + y * 30 * math.sin(h / 460)
    def f(a, v, m=1.0):
        r, h = prof(v)
        return c + ((x * math.cos(a) + y * math.sin(a)) * r * m + up * h + bend(h) * (1 if big else 2)) * k
    slit = lambda a, v: abs((a - 5.6 * (v - 0.46) + math.pi) % math.tau - math.pi) < 0.66 * math.sin(math.pi * min(1, max(0, v))) ** 0.3 and 0.06 < v < 0.95
    part = w.part
    w.part = part + " skin"
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    T.sheet(w, f, A, V, (lambda i, j: band if (j * 7 + i * 3) % 23 == 0 else skin) if big else (lambda i, j: skin), thick=16 if big else 12,
            skip=lambda i, j: (big and slit(mid(A, i), mid(V, j))) or not ok(f(mid(A, i), mid(V, j))))
    if big:
        w.part = part + " lips"                                 # both edges of the slit
        for z in (-1, 1):
            run = []
            for v in list(np.linspace(0.08, 0.93, 90)) + [None]:
                p = None if v is None else f(5.6 * (v - 0.46) + z * 0.71 * math.sin(math.pi * v) ** 0.3, v, 1.07)
                if p is not None and ok(p):
                    run.append(p)
                else:
                    if len(run) > 3:
                        w.rod(W.resample(run, 34), 34, 26, 33, band)
                    run = []
    w.part = part


def bell(w, c, k, d, x, dom, lip):
    """A flower of it, a crumpled cup held open to the bats."""
    y = np.cross(d, x)
    A, V = np.linspace(0, math.tau, 15), np.linspace(0, 1, 6)
    def f(a, v):
        r = (26 + 62 * v ** 0.7 + 34 * v ** 4 * (1 + 0.45 * math.cos(5 * a)))
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + d * 150 * v * (1 - 0.12 * v ** 3)) * k
    T.sheet(w, f, A, V, lambda i, j: lip if j == 4 else dom, thick=11, skip=lambda i, j: not 480 < np.linalg.norm(f(A[i], V[j])) < 1104)


def bat(w, c, d, up, L, dom):
    s = np.cross(d, up)
    T.turned(w, c - d * L * 0.3, d, lambda v: (L * 0.13 * math.sin(math.pi * (0.1 + 0.84 * v)), L * 0.62 * v), 6, 4, dom, thick=11)
    for m in (-1, 1):
        for q in range(3):                                      # three fingers of wing
            e = W.unit(s * m * (1 - 0.18 * q) - d * 0.48 * q + d * 0.25 + up * 0.35)
            T.leaf(w, c + s * m * L * 0.17 - d * L * 0.12 * (q - 1), e, up, L * (1.05 - 0.2 * q), L * 0.30, dom, fold=0.08, thick=10)
        w.plate(c + d * L * 0.40 + s * m * L * 0.09 + up * L * 0.17, d, up, (12, 10, L * 0.2), dom)


def build(w):
    leaf_, band, skin = W.TEAMS
    up = W.unit(U * 0.975 + S * 0.19 - G * 0.05)
    x = W.unit(G - up * (G @ up))
    w.part = "great"
    sausage(w, U * 0, 1.0, up, x, skin, band)
    w.part = "crown"                                            # boughs from the trunk behind, right over the top
    b = P(-250, land(-250, -790), -790)
    fork = P(-180, 420, -830)
    trunk = [p for p in W.resample([b, P(-280, -300, -850), P(-200, 60, -870), fork], 38) if 640 < np.linalg.norm(p) < 1090]
    T.stem(w, trunk, lambda t: 96 - 30 * t, 11, 37, band, thick=15, furrow=0.10)
    tips = [(-760, 640, 200), (-560, 760, 470), (-60, 1040, 60), (300, 860, 440), (700, 720, 180), (880, 480, -240), (-900, 420, -240), (420, 800, -520), (-420, 840, 520), (560, 640, 560), (980, 330, 60), (-960, 300, 90)]
    n, hung = 0, []
    for q, (s, u, g) in enumerate(tips):
        e = P(s, u, g)
        m = (fork + e) / 2
        m = W.unit(m) * max(np.linalg.norm(m) + 60, 830)
        path = [fork * (1 - t) ** 2 + 2 * m * t * (1 - t) + e * t * t for t in np.linspace(0.06, 1, 26)]
        path = [p for p in W.resample(path, 36) if 640 < np.linalg.norm(p) < 1085 and clear(p, 230)]
        if len(path) < 5:
            continue
        w.part = "boughs"
        T.stem(w, path, lambda t: 40 - 20 * t, 7, 35, band, thick=12)
        for i in range(3, len(path), 3):                        # leaves in threes, up
            p = path[i]
            t_ = W.unit(path[i] - path[i - 1])
            for z in (-1, 1):
                o = W.unit(np.cross(U, t_)) * z
                for v in (-0.5, 0.15, 0.8):
                    d = W.unit(o + v * t_ + 0.55 * U)
                    w.part = "leaves"
                    if np.linalg.norm(p + d * 190) < 1106 and clear(p, 270):
                        T.leaf(w, p + d * 44, d, W.unit(U - 0.3 * o), 138, 80, leaf_, fold=0.16, thick=11)
        for i in range(4, len(path), 3):                        # and the strings
            p = path[i] - U * 34
            n += 1
            L = 110 + 520 * ((0.618 * n) % 1)
            c = p - U * (L + 150)
            if not clear(c, 230) or not 690 < np.linalg.norm(c) < 1010 or min(np.linalg.norm(p - U * L * v) for v in (0.3, 0.6, 0.9)) < 600 or any(np.linalg.norm(c - e_) < 175 for e_ in hung):
                continue
            hung.append(c)
            w.part = "strings"
            w.rod(W.resample([p, c + U * 150], 50), 11, 11, 49, leaf_)
            if n % 3 == 0:
                w.part = "flowers"
                d = W.unit(U * 0.35 + c / 1000)
                bell(w, c + U * 100, 0.95, d, T.round_about(d, n), band, skin)
            else:
                w.part = "others"
                a2 = W.unit(U + 0.10 * T.round_about(U, 2.0 * n))
                sausage(w, c, 0.150, a2, T.round_about(a2, n), skin, skin, big=False)
    w.part = "rope"
    pts = [up * 935, up * 1010 - S * 20, up * 1090 - S * 60]
    pts = [p for p in W.resample(pts, 32) if np.linalg.norm(p) < 1100]
    T.stem(w, pts, lambda t: 40, 8, 31, leaf_, thick=13)
    w.part = "bats"
    for q, (s, u, g, L) in enumerate(((-620, 160, 640, 150), (610, -60, 680, 130), (330, 560, 700, 120), (-820, -160, 330, 130))):
        c = P(s, u, g)
        if clear(c, 270) and 600 < np.linalg.norm(c) < 1000:
            d = W.unit(S * (1 if q % 2 else -1) + 0.4 * U + 0.3 * G)
            bat(w, c, d, W.unit(U - d * (U @ d)), L, band)
    w.part = "fallen"                                           # over the one nice flat place
    for q, (s, g) in enumerate(((-420, 560), (440, 480), (120, 760), (-700, 260), (700, -160))):
        p = P(s, land(s, g) + 96, g)
        d = W.unit(T.round_about(U, 1.7 * q) + 0.10 * U)
        if clear(p, 260) and np.linalg.norm(p) > 640:
            sausage(w, p, 0.150, d, T.round_about(d, q), skin, skin, big=False)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, band, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(60, 40, 1115).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(1020, 220, 420).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
    "above": {"pos": P(-680, 560, 700).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -560, 880).tolist(), "target": P(0, 160, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Insidethefridge", "cytoplasm": ("Barb", "layers"), "sky": "Wishingwells"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Butterfly", "Time"), ("Wisp", "Mass"), ("Beetle", "Space"))]
HIVES = []
