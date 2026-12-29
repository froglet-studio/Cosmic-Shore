"""One ghost pipe, a pale scaly stem bent right over like a street lamp and its one white bell hung down round the core, in a crowd of others all looking at the floor.

It has no green in it anywhere. It has people for that.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "ghostpipe"
SEED = 2903
NAME = "It Does Not Need the Light On"
DESCRIPTION = "It is a flower, and it is white, and that is all it is. The stalk is white. The leaves are white, what there are of them. It has never made its own dinner in its life. It comes up in the darkest part of the wood where nothing else will, a whole family of them at once, and they all stand there with their heads down as if somebody had just asked who broke the window. It is all right. A mushroom brings it things. The mushroom gets them off a tree. The tree has not been told. Fly in up under the bell, round the core, out between any two of the petals, and please, close the door quietly behind you."
ORIGIN = {
    "maker": "a very dark wood, a tree, and a mushroom that cannot say no",
    "today": "a flora feeds on the light and the water of its own site",
    "needs": "a flora that lives off another through a third, and pales as it does",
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


def pipe(w, c, k, d, x, base, pale, edge, big=True, n=5):
    """One bell round `c` hanging along `d`: broad petals that do not quite meet, each dark at the lip. `base` is where the stem comes from."""
    y = np.cross(d, x)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1106 and clear(p, 190)) if big else (lambda p: np.linalg.norm(p) < 1106)
    part = w.part
    for q in range(n):
        a = math.tau * (q + 0.5) / n
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(d, o)
        def f(v, t):                                            # from the crown, over the shoulder and down to a flared lip
            h = -640 + 1130 * t
            r = 610 * math.sin(math.pi / 2 * min(1, 0.20 + 2.2 * t)) ** 0.8 + 130 * max(0, t - 0.70) / 0.30
            g = (math.pi / n) * (0.90 - 0.16 * t) * v
            cur = 1 - 0.05 * v * v
            return c + (d * h + (o * math.cos(g) + s * math.sin(g)) * r * cur) * k
        nu, nt = (13, 25) if big else (3, 7)
        us, vs = np.linspace(-1, 1, nu), np.linspace(0, 1, nt)
        w.part = part + " petals"
        T.sheet(w, f, us, vs, (lambda i, j: edge if j >= nt - 3 or i in (0, nu - 2) and j > 9 else pale) if big else (lambda i, j: edge if j >= nt - 2 else pale), thick=13 if big else 11,
                skip=lambda i, j, f=f: not ok(f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)))
    w.part = part


def hook(w, foot, crown, d, r, pale, edge, big=True):
    """The stem: up from the ground, over, and down into the crown of the bell, with scales up it."""
    lift = np.linalg.norm(crown - foot)
    pts = [foot, foot + U * lift * 0.45, foot * 0.5 + crown * 0.5 + U * lift * 0.42, crown - d * lift * 0.22 + U * lift * 0.03, crown]
    p = np.asarray(pts); t = np.linspace(0, 1, 36)
    # a smooth curve through the hands of it
    b = [(1 - t) ** 4, 4 * t * (1 - t) ** 3, 6 * t ** 2 * (1 - t) ** 2, 4 * t ** 3 * (1 - t), t ** 4]
    line = sum(np.outer(b[i], p[i]) for i in range(5))
    line = [q for q in W.resample(line, 34 if big else 36) if (np.linalg.norm(q) < 1106 and (not big or (np.linalg.norm(q) > 500 and clear(q, 260))))]
    if len(line) < 4:
        return
    part = w.part
    w.part = part + " stems"
    if big:
        T.stem(w, line, lambda t: r * (1 - 0.25 * t), 10, 33, pale, thick=13)
    else:
        w.rod(line, r * 1.5, r * 1.4, 35, pale)
    w.part = part + " scales"
    for i in range(3, len(line) - 2, 3 if big else 4):
        t_ = W.unit(line[i + 1] - line[i])
        o = T.round_about(t_, 2.4 * i)
        w_ = r * 1.9 if big else 30
        q0 = line[i] + o * (r + (16 if big else 8))
        if np.linalg.norm(q0 + t_ * w_ * 1.5 + o * w_ * 0.4) < 1106:
            T.leaf(w, q0, W.unit(t_ + 0.35 * o), o, w_ * 1.7, w_, edge if big else pale, fold=0.25, thick=11)
    w.part = part


def build(w):
    leaf_, edge, pale = W.TEAMS
    d = W.unit(-U * 0.90 + G * 0.40 + S * 0.10)                # looking at the floor, and a little at you
    x = W.unit(G - d * (G @ d))
    w.part = "great"
    pipe(w, U * 0, 1.0, d, x, None, pale, edge)
    foot = P(-60, land(-60, -760), -760)
    hook(w, foot, -d * 660, d, 74, pale, edge)
    w.part = "small"                                            # who broke the window
    for q, (s, g, h) in enumerate(((-520, 560, 300), (-330, 680, 230), (560, 540, 290), (380, 690, 220), (-820, 180, 420), (-900, -60, 330), (840, 160, 430), (910, -90, 340), (-640, -480, 560), (650, -500, 540), (-420, -760, 520), (430, -770, 500), (-760, 420, 260), (780, 390, 270))):
        b = P(s, land(s, g), g)
        c = b + U * h + W.unit(G + S * math.sin(2 * q)) * 40
        if not clear(c, 290) or np.linalg.norm(c) < 640 or np.linalg.norm(b) > 1090:
            continue
        d2 = W.unit(-U + 0.45 * W.unit(G * math.cos(q) + S * math.sin(2.1 * q)))
        x2 = T.round_about(d2, q)
        pipe(w, c, 0.105, d2, x2, None, pale, edge, big=False)
        hook(w, b, c - d2 * 68, d2, 11, pale, edge, big=False)
    w.part = "mushrooms"                                        # which bring it things
    for q, (s, g, R) in enumerate(((-250, 480, 60), (-190, 590, 42), (330, 470, 56), (220, 560, 40), (-690, 60, 74), (700, 20, 76), (-60, 760, 44))):
        b = P(s, land(s, g), g)
        c = b + U * R * 1.5
        if not clear(c, 250) or np.linalg.norm(c) < 520:
            continue
        w.rod([b, b + U * R * 0.8, c], R * 0.36, R * 0.34, R * 0.7, edge)
        T.turned(w, c + U * R * 0.75, -U, lambda v: (R * (0.10 + 0.95 * math.sin(math.pi / 2 * v)), R * 0.75 * v ** 1.6), 12, 4, edge, thick=11)
    w.part = "threads"                                          # and the post, under the leaves, from the tree to the mushroom to the pipe
    for q in range(16):
        a = math.tau * q / 16 + 0.2
        pts = []
        for i in range(16):
            r = 950 - 34 * i
            b = a + 0.30 * math.sin(0.5 * i + 2 * q)
            s, g = r * math.cos(b), r * math.sin(b)
            pts.append(P(s, land(s, g) + 26, g))
        pts = [p for p in W.resample(pts, 34) if 470 < np.linalg.norm(p) < 1100 and clear(p, 220)]
        if len(pts) > 4:
            w.rod(pts, 13, 10, 33, edge)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, edge, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(90, 60, 1110).tolist(), "target": P(0, 90, 0).tolist(), "fov": 122},
    "side": {"pos": P(1040, 240, 440).tolist(), "target": P(0, 110, 0).tolist(), "fov": 120},
    "above": {"pos": P(-700, 780, 400).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -400, 980).tolist(), "target": P(0, 110, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Haunted", "membrane": "Bigjelly", "cytoplasm": ("Haunting", "layers"), "sky": "Streetlamps"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Mass"), ("Wisp", "Space"), ("Beetle", "Time"), ("Ant", "Mass"), ("Butterfly", "Charge"), ("Ant", "Space"))]
HIVES = []
