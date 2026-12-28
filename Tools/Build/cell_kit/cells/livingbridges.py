"""Bridges that were planted: fig roots led across a ravine by hand, a finger's length a week, until they took hold.

A fig drops roots from its boughs wherever it can. Lead one across a gap along a split trunk and it will root on the far
side, thicken, and carry people for five hundred years, stronger each year. So here every fig is joined to its
neighbours, often twice, one bridge over another, and the decks are paved with stones the roots have swallowed.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "livingbridges"
SEED = 541
NAME = "Living Bridges"
DESCRIPTION = "Fig trees on stilts of root, joined by bridges they grew themselves, one storey over another. Race along the decks, or fly below through the hanging roots."
ORIGIN = {
    "maker": "living fig trees, and hands that led their roots across and then waited a lifetime",
    "today": "Strangler Figs grow down and close; no root in the game crosses a gap",
    "needs": "a root that a pilot can lead by flying slowly from one tree to the next, and that stays",
}
TREES = T.spread(11, 163, jitter=0.35)
LINKS = sorted({(min(k, int(j)), max(k, int(j))) for k in range(11) for j in np.argsort(-(TREES @ TREES[k]))[1:4]})
DOMS = T.share([1 + 0.002 * k for k in range(11)])


def seat(k, h):
    return TREES[k] * (T.FLOOR + h)


def fig(w, k):
    d, dom = TREES[k], DOMS[k]
    H = 420 + 40 * math.sin(k * 2.1)
    w.part = "trunk"                                            # not one trunk but nine roots wound together
    for i in range(9):
        a0 = i * math.tau / 9
        q = 1 if i % 3 else -1
        r = lambda t: 34 + 9 * (i % 2) + 74 * math.exp(-t * 8) - 8 * t
        pts = [d * (T.FLOOR + 6 + H * t) + T.round_about(d, a0 + k + q * 1.9 * t) * r(t) for t in np.linspace(0, 1, 18)]
        w.rod(pts, 18, 15, 33, dom, normal=lambda p: W.unit(p - d * np.dot(p, d)), fill=0.94, taper=lambda t: 1.15 - 0.4 * t)
    top = d * (T.FLOOR + H)
    rng = np.random.default_rng(1900 + k)
    goals = [top + (T.round_about(d, a) * math.sqrt(u) * 215 + d * (70 + 135 * (1 - u) + 26 * rng.random())) for a, u in zip(rng.uniform(0, math.tau, 60), rng.random(60))]
    crown = T.reach(rng, [top - d * 30, top], goals, 36, kill=0.9)
    w.part = "bough"
    T.limbs(w, crown, lambda l: 6.5 + 4.4 * math.sqrt(l), dom)
    w.part = "leaf"
    for i, (p, g) in enumerate(T.ends(crown)):
        for z in range(4):
            o = W.unit(T.round_about(d, z * math.tau / 4 + i) + g * 0.35)
            w.plate(p + o * 25, W.unit(d + o * 0.25), o, (27, 4, 42), W.BLUE if (i * 4 + z + k) % 43 == 0 else T.after(dom))
    for i in range(5):                                          # roots still on their way down, with brushes at the ends
        o = T.round_about(d, i * math.tau / 5 + k * 1.3)
        L = 170 + 130 * ((i * 0.618 + k * 0.4) % 1)
        a = top + o * (112 + 22 * (i % 2)) + d * 62
        w.part = "hanger"
        w.rod([a - d * L * t + o * 10 * math.sin(4 * t + i) for t in np.linspace(0, 1, 7)], 8, 8, 32, dom, normal=o)
        for z in range(4):
            g = W.unit(T.round_about(d, z * math.tau / 4 + i) * 0.5 - d)
            w.plate(a - d * (L + 16) + o * 10 * math.sin(4 + i) + g * 9, o, g, (4, 4, 30), dom)
    for i in range(4):
        b = T.ground(d, T.round_about(d, i * math.tau / 4 + k), 196, 2)
        w.sow(b, b, W.BED)


def bridge(w, a, b, k, h0, h1, dom):
    """A deck of stones on two cables of plaited root, with a rail each side and roots knotted up to it."""
    p0, p1 = seat(a, h0), seat(b, h1)
    ang = math.acos(np.clip(TREES[a] @ TREES[b], -1, 1))
    L = ang * (T.FLOOR + (h0 + h1) / 2)

    def mid(t):
        e = W.unit(TREES[a] * math.sin((1 - t) * ang) + TREES[b] * math.sin(t * ang))
        return e * (T.FLOOR + h0 + (h1 - h0) * t - 46 * math.sin(math.pi * t))

    u0, u1 = 48 / L, 1 - 48 / L
    ts = np.linspace(u0, u1, max(6, round(L / 27)) + 1)
    pts = np.array([mid(t) for t in ts])
    n = len(pts) - 1
    w.part = "deck"
    for i in range(n):
        c, g = (pts[i] + pts[i + 1]) / 2, W.unit(pts[i + 1] - pts[i])
        up = W.unit(c)
        s = W.unit(np.cross(g, up))
        for q in (-0.5, 0.5):
            w.add(c + s * q * 26 + up * 1.5 * math.sin(i * 2.1 + q), W.frame(g, up + s * 0.12 * math.sin(i * 1.7 + q * 3)), (23, 7, 22), T.after(dom, 2))
    for q in (-1, 1):
        for z in range(2):                                      # two roots plaited along each edge, and two along each rail
            w.part = "cable"
            line = [mid(t) for t in np.linspace(u0, u1, n * 2)]
            out = []
            for i, c in enumerate(line):
                up = W.unit(c)
                g = W.unit(line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)])
                s = W.unit(np.cross(g, up))
                ph = i * 0.42 + z * math.pi
                out.append((c + s * q * (35 + 7 * math.cos(ph)) + up * (-4 + 7 * math.sin(ph)), c + s * q * (47 + 5 * math.cos(ph)) + up * (56 + 6 * math.sin(ph) + 34 * abs(2 * i / len(line) - 1) ** 4)))
            w.rod([x for x, _y in out], 10, 9, 28, dom, normal=W.unit, fill=0.94)
            w.rod([y for _x, y in out], 7.5, 7, 28, dom, normal=W.unit, fill=0.94)
        w.part = "knot"
        for i in range(1, n, 2):                                # uprights, crossed
            up = W.unit(pts[i])
            g = W.unit(pts[i + 1] - pts[i - 1])
            s = W.unit(np.cross(g, up)) * q
            x = 1 if i % 4 == 1 else -1
            w.rod([pts[i] + s * 38 + g * x * -13, pts[i] + s * 48 + up * 52 + g * x * 13], 5, 5, 60, dom, normal=s)
        w.part = "hanger"
        for i in range(3, n - 2, 5):                            # and below, roots that let go of the deck and hang
            up = W.unit(pts[i])
            l = 46 + 38 * ((i * 0.618 + k) % 1)
            s = W.unit(np.cross(pts[i + 1] - pts[i - 1], up)) * q
            w.rod([pts[i] + s * 30 - up * (12 + l * t) + s * 9 * t * t for t in np.linspace(0, 1, 4)], 5, 5, 26, dom, normal=s, taper=lambda t: 1.2 - 0.7 * t)
    m = pts[n // 2]
    w.sow(m - W.unit(m) * 16, -W.unit(m), W.LEDGE)


def build(w):
    for k in range(len(TREES)):
        fig(w, k)
    for i, (a, b) in enumerate(LINKS):
        h = 130 + 95 * ((i * 0.618) % 1)
        bridge(w, a, b, i, h, h + 34 * math.sin(i * 2.3), DOMS[a])
        if i % 2 == 0:
            bridge(w, a, b, i + 50, h + 128, h + 142, DOMS[b])
    w.part = "rock"                                             # boulders in the ravine
    for i, d in enumerate(T.spread(60, 21, jitter=0.6)):
        if (TREES @ d).max() > math.cos(0.17):
            continue
        for j in range(5):
            g = T.round_about(d, j * math.tau / 5 + i)
            z = 20 + 6 * math.sin(i * 1.9)
            w.plate(d * (T.FLOOR + 14) + g * z, W.unit(g + d * 0.6), np.cross(d, g), (28, 9, z * 1.1), W.TEAMS[i % 3])
        w.plate(d * (T.FLOOR + 30), d, T.round_about(d, i), (26, 8, 26), W.TEAMS[i % 3])
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, trunk=W.TEAMS[1], bough=W.TEAMS[0], rock=W.TEAMS[1], cable=W.TEAMS[2], knot=W.TEAMS[2], deck=W.TEAMS[2], hanger=W.TEAMS[2], leaf=W.TEAMS[0])


A0, B0 = LINKS[0]
M0 = W.unit(TREES[A0] + TREES[B0])
G0 = W.unit(TREES[B0] - TREES[A0])
S0 = np.cross(M0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "span": {"pos": (M0 * 700 + S0 * 330).tolist(), "target": (M0 * 610).tolist(), "fov": 92},
    "deck": {"pos": (W.unit(TREES[A0] * 0.75 + TREES[B0] * 0.25) * 640).tolist(), "target": (W.unit(TREES[A0] * 0.1 + TREES[B0]) * 600).tolist(), "fov": 94},
    "over": {"pos": (M0 * 1120 - G0 * 100).tolist(), "target": (M0 * 560).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Ropebridge", "membrane": "Towpath", "cytoplasm": ("Gull", "arches"), "sky": "Stillwater"}
FLORA = [
    {"species": "TreeFern", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.7},
    {"species": "Monstera", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.7},
    {"species": "Heliconia", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Elephant", "Mass"), ("Swallow", "Time"), ("Swallow", "Charge"), ("Butterfly", "Time"), ("Draco", "Space"), ("Gecko", "Time"), ("Cicada", "Charge"))]
HIVES = [("Bee Hive", "Time")]
