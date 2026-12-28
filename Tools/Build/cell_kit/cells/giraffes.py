"""Two giraffes with their necks wound round each other, and the core between.

Each neck climbs most of the way round the core, so there is always one going up in front and one behind. At the top the two heads
come together. The patches are real ones: every patch keeps its own middle and the pale lines run where two are equally near.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "giraffes"
SEED = 191
NAME = "Two Long Necks"
DESCRIPTION = "Two giraffes have wound their necks round the core and each other. Ride one neck up in a spiral, cross to the other on the way, and come out between the two heads."
PARTS = {"nucleus": "Longneck", "membrane": "Twobytwo", "cytoplasm": ("Treetops", "even"), "sky": "Rightoverleft"}
ORIGIN = {
    "maker": "two living giraffes that reached for the core from opposite sides and met",
    "today": "creatures pass through one another's paths and never touch",
    "needs": "a courtship or a contest: two creatures that lock together for a while and then let go",
}
Y = W.unit(np.array([0.14, 0.98, 0.16]))
Z = W.unit(np.array([0.94, 0.0, 0.34]) - Y * (np.array([0.94, 0.0, 0.34]) @ Y))
X = np.cross(Y, Z)
PALE = W.TEAMS[0]
HIDE = (W.TEAMS[2], W.TEAMS[1])


def cyl(a, y, r):
    """A point at height y whose distance from the core is r, at the angle a round the pole."""
    q = math.sqrt(max(1.0, r * r - y * y))
    return (X * math.cos(a) + Z * math.sin(a)) * q + Y * y


def patches(rng, long, round_, size):
    """Middles of the patches on a neck unrolled flat, `long` by `round_`, closing round the back."""
    pts = []
    rows = int(long / size)
    cols = max(3, int(round(round_ / size)))
    for i in range(rows + 1):
        for k in range(cols):
            pts.append(((i + 0.5 + rng.uniform(-0.28, 0.28)) * long / rows, ((k + 0.5 * (i % 2) + rng.uniform(-0.25, 0.25)) / cols % 1) * round_))
    return np.array(pts)


def hide(P, x, y, round_, gap=36.0):
    """True inside a patch, False on the pale line between two."""
    dy = np.abs(P[:, 1] - y)
    dy = np.minimum(dy, round_ - dy)
    d = np.sort(np.hypot(P[:, 0] - x, dy))
    return d[1] - d[0] > gap


def spotted(w, body, rows, pane, team, rng, size, name, belly=9.0):
    L, C = body.length(60), math.tau * (body.wide(0.5) + body.tall(0.5)) / 2
    P = patches(rng, L, C, size)
    w.part = name
    body.lay(w, rows, pane, lambda s, f, i, k: HIDE[team] if abs(f) < belly and hide(P, s * L, (f + math.pi) / math.tau * C, C) else PALE, thick=13, stagger=0.5, fill=0.92)


def giraffe(w, m, rng):
    a0 = math.pi * m
    turn = 0.86 * math.tau
    neck = B.Body(lambda s: cyl(a0 + turn * s, -800 + 1560 * s + 40 * math.sin(math.tau * s), 720 + 70 * (1 - s) ** 2 + 95 * s ** 3),
                  [(0, 176), (0.2, 150), (0.6, 124), (0.9, 108), (1, 110)])
    spotted(w, neck, 104, 37, m, rng, 150, "neck")
    w.part = "mane"
    for i in range(52):
        s = 0.06 + 0.90 * i / 51
        c, z, o, b = neck.frame(s)
        w.plate(neck.at(s, 0, 25), b, o, (13, 60, 48), W.BLUE)
    # the head leaves the end of the neck and turns in to meet the other one
    end, z = neck.path(1.0), neck.frame(1.0)[1]
    other = -(end - Y * (end @ Y))
    look = W.unit(other + z * 260 + Y * 190)
    crown = W.unit(Y - look * (Y @ look))
    side = np.cross(crown, look)
    hc = end + z * 40 + Y * 60
    head = B.Body(lambda s: hc + look * (-110 + 420 * s) - crown * 60 * s * s, [(0, 78), (0.2, 124), (0.42, 116), (0.68, 74), (0.88, 72), (1, 34)],
                  [(0, 78), (0.2, 118), (0.42, 100), (0.68, 66), (0.88, 60), (1, 28)], back=crown)
    w.part = "head"
    head.lay(w, 13, 34, lambda s, f, i, k: PALE if abs(f) > 1.8 or s > 0.76 else HIDE[m], thick=12, stagger=0.5, fill=0.93)
    for q in (-1, 1):
        w.part = "eye"
        p, o = head.at(0.38, q * 1.08, 10), head.out(0.38, q * 1.08)
        w.ring(p + o * 7, o, 13, 26, 16, 6, W.BLUE, face="axis")
        for k in range(5):                               # long lashes
            g = W.unit(o + look * (0.9 - 0.45 * k) + crown * 0.7)
            w.plate(p + g * 40, W.unit(np.cross(g, look)), g, (7, 7, 30), W.BLUE)
        w.part = "horn"
        r = head.at(0.18, q * 0.34, 0)
        g = W.unit(crown + side * q * 0.22 - look * 0.25)
        w.rod([r + g * L for L in (0, 34, 68, 100)], 27, 27, 32, HIDE[m], normal=look)
        w.plate(r + g * 116, look, g, (44, 44, 30), W.BLUE)
        w.part = "ear"
        r = head.at(0.12, q * 1.05, 0)
        g = W.unit(side * q + crown * 0.25 - look * 0.35)
        w.rod([r + g * L for L in (6, 40, 76, 112, 142)], 58, 11, 34, PALE, normal=W.unit(look + crown * 0.4), taper=lambda t: 0.55 + 0.75 * math.sin(math.pi * min(1, max(0, 0.15 + 0.75 * t))))
        w.part = "nostril"
        w.plate(head.at(0.95, q * 0.7, 8), head.out(0.95, q * 0.7), look, (18, 9, 22), W.BLUE)
    # the body stands along the wall below, away from the other
    base, back = neck.path(0.0), -neck.frame(0.0)[1]
    b0 = a0 - 0.06
    trunk = B.Body(lambda s: cyl(b0 - 1.02 * s, -770 + 60 * s, 900 + 20 * math.sin(math.pi * s)), [(0, 150), (0.25, 196), (0.7, 188), (1, 104)], [(0, 150), (0.25, 192), (0.7, 176), (1, 100)])
    spotted(w, trunk, 27, 41, m, rng, 160, "flank")
    for j, (s, d) in enumerate(((0.16, 0.10), (0.26, 0.42), (0.84, -0.06), (0.93, 0.30))):
        hip = trunk.at(s, math.pi * 0.5 * (1 if j % 2 else -1), -60)
        u = W.unit(hip)
        go = W.unit(-Y - u * (-Y @ u) + (X * math.cos(b0) + Z * math.sin(b0)) * 0.12)
        P = [B.over(u, go, t * (0.62 + 0.03 * j), 880 + 190 * min(1, 2.4 * t)) + np.cross(u, go) * 46 * (d - 0.2) for t in np.linspace(0, 1, 7)]
        leg = B.Body(B.path(P, 40), [(0, 86), (0.25, 60), (0.48, 38), (0.55, 45), (0.65, 30), (0.92, 28), (1, 40)])
        w.part = "leg"
        leg.lay(w, 13, 34, lambda s, f, i, k: W.BLUE if s > 0.92 else (HIDE[m] if s < 0.5 and (i + k) % 3 else PALE), thick=11, stagger=0.5)
    r = trunk.path(1.0)
    w.part = "tail"
    P = [r + back * 0 + W.unit(r) * 30 - Y * L * 0.8 + W.unit(r) * 20 * math.sin(L / 60) for L in np.linspace(0, 170, 8)]
    P = [p if np.linalg.norm(p) < 1130 else W.unit(p) * 1130 for p in P]
    w.rod(P, 19, 19, 30, PALE, normal=X)
    w.rod([P[-1] - Y * L * 0.5 for L in (0, 30, 60)], 40, 30, 32, W.BLUE, normal=X)
    return neck


def savanna(w, necks):
    """Flat-topped thorn trees standing in from the wall, and the small birds that ride on giraffes."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 200, 0.24):
        if n >= 11 or max(d @ W.unit(X * 0.42 + Z * 0.90), d @ W.unit(-X * 0.42 - Z * 0.90)) > 0.60 or not rm.free(d * 890, 158, 10) or not rm.free(d * 1080, 70, 10):
            continue
        u, v = W.tangent_pair(d)
        H = rng.uniform(210, 280)
        team = HIDE[n % 2]
        w.part = "thorn tree"
        P = [d * (1140 - H * t) + u * 26 * math.sin(4 * t + n) for t in np.linspace(0, 1, 8)]
        w.rod(P, 38, 34, 40, W.BLUE, normal=u, taper=lambda t: 1.2 - 0.4 * t)
        for k in range(7):
            a = k * math.tau / 7 + n
            g = u * math.cos(a) + v * math.sin(a)
            w.rod([P[-2] + g * 116 * t - d * (H * 0.24) * math.sqrt(t) for t in np.linspace(0.05, 1, 5)], 16, 14, 34, W.BLUE, normal=d)
        top = P[-2] - d * (H * 0.24 + 14)
        for k in range(44):                              # the crown: one flat raft of leaves
            r, a = 24 * math.sqrt(k + 0.5), k * W.GOLDEN
            g = u * math.cos(a) + v * math.sin(a)
            w.plate(top + g * r + d * (r * r / 900) - d * 13 * (k % 2), -d + g * 0.2, g, (36, 11, 42), team)
        w.sow(top - d * 26, -d, W.LEDGE if n % 2 else W.BASKET)
        rm.see()
        n += 1
    w.part = "small bird"
    for j in range(22):
        nk = necks[j % 2]
        s = 0.07 + 0.86 * ((j * 0.618) % 1)
        f = (0.7, -0.8, 1.2, -1.3)[j % 4]
        c, z, o, b = nk.frame(s)
        up = nk.out(s, f)
        z = z if j % 3 else -z
        p = nk.at(s, f, 34)
        w.plate(p, up, z, (24, 26, 52), HIDE[1 - j % 2])
        w.plate(p + z * 30 + up * 15, up, z, (20, 20, 24), HIDE[1 - j % 2])
        w.plate(p + z * 50 + up * 13, up, z, (8, 8, 20), PALE)
        w.plate(p - z * 42 - up * 4, up, z, (15, 6, 38), W.BLUE)


def build(w):
    rng = np.random.default_rng(SEED + 1)
    necks = [giraffe(w, m, rng) for m in (0, 1)]
    savanna(w, necks)
    B.first(w, "eye", "horn", "ear", "nostril", "tail")
    B.plots(w, W.BED, 9, air=(430, 480))
    B.plots(w, W.CLIMB, 9, air=(430, 500))
    B.plots(w, W.BASKET, 5, air=(560, 1040))
    B.plots(w, W.LEDGE, 5, air=(700, 1080))
    B.plots(w, W.WATER, 9, air=(540, 1040))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (X * 490 + Z * 1050 + Y * 130).tolist(), "target": (Y * 30).tolist(), "fov": 106},
    "heads": {"pos": (X * 700 + Z * 560 + Y * 980).tolist(), "target": (Y * 760).tolist(), "fov": 90},
    "climb": {"pos": (Z * 1050 - X * 320 - Y * 340).tolist(), "target": (Y * 160).tolist(), "fov": 92},
    "other": {"pos": (-Z * 1050 - X * 470 + Y * 260).tolist(), "target": (-Y * 40).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Giraffe", "Time"), ("Giraffe", "Space"), ("Gazelle", "Time"), ("Cicada", "Charge"), ("Scarab", "Mass"), ("Swallow", "Space"))]
HIVES = []
