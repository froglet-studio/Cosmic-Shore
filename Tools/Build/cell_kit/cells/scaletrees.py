"""The coal forest: scale trees, which grew as bare poles, forked only at the very end, and died.

Every leaf that fell left a diamond on the bark, in two sets of spirals, so a trunk is a record of its own growth. The
young stand unforked with one brush of leaves on top; the old have forked in two, and in two again. Between them are
giant horsetails, jointed, a wheel of leaves at every joint.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "scaletrees"
SEED = 31
NAME = "Coal Forest"
DESCRIPTION = "Diamond barked scale trees and giant horsetails, the first tall forest there ever was. Spiral up the bark, then split your line where the crown forks in two."
ORIGIN = {
    "maker": "living plants with one plan: grow straight up, drop a leaf at every step, fork in two at the end, and die",
    "today": "phyllotactic flora set a leaf every golden angle and never drop one; a withered plant's body stays (ECOSYSTEM.md 26.2)",
    "needs": "a plant that sheds its lower leaves as it climbs and leaves a scar prism for each, so old stems wear their history",
}
ALL = T.spread(34, 8, jitter=0.8)
OLD, YOUNG, REEDS = ALL[:12], ALL[12:20], ALL[20:]


def bark(w, foot, axis, height, r0, r1, n, dom, turn):
    """Diamonds in two crossing sets of spirals; one spiral of them is neutral, the path of the last leaves."""
    u, v = W.tangent_pair(axis)
    w.part = "bark"
    z, k = 0.0, 0
    while z < height:
        t = z / height
        r = r0 + (r1 - r0) * t + r0 * 0.55 * math.exp(-t / 0.07)
        pitch = math.tau * r / n
        s = pitch * 0.62
        for i in range(n):
            a = turn + (i + 0.5 * (k % 2)) * math.tau / n
            o = u * math.cos(a) + v * math.sin(a)
            side = np.cross(axis, o)
            light = (2 * i + k + (k % 2)) % (2 * n) in (0, 1)
            w.plate(foot + axis * z + o * r, o, axis * 1.12 + side, (s, 5.5, s), W.BLUE if light else dom)
        z += pitch * 0.53
        k += 1


def brush(w, at, axis, n, L, dom, lean, wide=7.0):
    """A tuft of strap leaves, rising and bending over."""
    u, v = W.tangent_pair(axis)
    for i in range(n):
        a = i * W.GOLDEN
        o = u * math.cos(a) + v * math.sin(a)
        b = lean * (0.55 + 0.65 * i / n)
        p = lambda s: at + o * (5 + L * math.sin(b + 0.5 * s) * s) + axis * (L * math.cos(b + 0.7 * s) * s + 5)
        w.rod([p(s) for s in np.linspace(0, 1, 6)], wide, 2.0, L / 2 * 0.98, dom, normal=axis, taper=lambda s: 1.15 - 0.55 * s)


def fork(w, at, go, across, L, thick, left, dom, tips):
    """One limb, then two: each pair turned a quarter from the last."""
    end = at + go * L
    w.rod([at + go * 4, end], thick, thick * 0.9, max(16.0, L / 2), dom, normal=across, fill=0.9)
    if left == 0:
        tips.append((end, go))
        return
    turn = W.unit(np.cross(go, across))
    for m in (-1, 1):
        g = W.unit(go + across * m * 0.52)
        fork(w, end + across * m * thick * 0.42, g, W.unit(turn - g * np.dot(turn, g)), L * 0.80, thick * 0.74, left - 1, dom, tips)


def rhizomes(w, d, dom, r, k):
    """Roots that fork in two like the crown, pocked where rootlets were."""
    w.part = "root"
    for i in range(4):
        a = i * math.tau / 4 + k
        for m in (-1, 1):
            p = lambda s: T.ground(d, T.round_about(d, a + m * 0.34 * max(0, s - 0.3)) , r * 1.5 + 175 * s, 5 + 30 * (1 - s) ** 4)
            start = 0.0 if m < 0 else 0.36
            w.rod([p(s) for s in np.linspace(start, 1, 10)], 15, 11, 19, dom if m < 0 else W.BLUE, normal=W.unit, taper=lambda s: 1.15 - 0.5 * s)
            q = p(0.72) + np.cross(d, T.round_about(d, a)) * m * 26
            w.sow(W.unit(q) * (T.FLOOR + 2), q, W.BED)


def horsetail(w, d, height, r, dom, k):
    """A jointed stem: eight ribs a joint, a collar, and a wheel of leaves that shortens toward the top."""
    u, v = W.tangent_pair(d)
    lean = T.round_about(d, k * 1.7)
    joints = 9
    at = lambda t: d * (T.FLOOR + 8 + height * t) + lean * 34 * t * t
    for j in range(joints):
        t0, t1 = j / joints, (j + 1) / joints
        a, b = at(t0), at(t1)
        f = 1.0 - 0.62 * t0
        go = W.unit(b - a)
        w.part = "reed"
        for i in range(5):
            o = T.round_about(go, i * math.tau / 5 + j * 0.63)
            w.plate((a + b) / 2 + o * r * f, o, go, (r * f * 0.98, 3.5, np.linalg.norm(b - a) * 0.84), dom)
        w.part = "whorl"
        n = 10
        L = (30 + 62 * math.sin(math.pi * min(1, 0.22 + 0.86 * t1))) * (1 - 0.35 * t1)
        for i in range(n):
            o = T.round_about(go, i * math.tau / n + j * 0.29)
            g = W.unit(o + go * 0.62)
            w.plate(b + o * (r * f + 4) + g * L / 2, np.cross(g, np.cross(go, o)), g, (5.0, 2.2, L), W.BLUE if (i + j) % 4 == 0 else dom)
    w.sow(at(1.0) + d * 6, d, W.LEDGE)


def build(w):
    for k, d in enumerate(OLD):
        dom = W.TEAMS[k % 3]
        h = (400, 330, 440, 365)[k % 4]
        r = (40, 34, 44, 37)[k % 4]
        foot = d * (T.FLOOR + 14)
        bark(w, foot, d, h, r, r * 0.66, 8, dom, k)
        w.part = "fork"
        tips = []
        fork(w, foot + d * (h + 4), d, T.round_about(d, k * 1.3), 76, r * 0.80, 4, dom, tips)
        w.part = "leaf"
        for i, (p, g) in enumerate(tips):
            brush(w, p, g, 6, 50, dom, 0.85)
            if i % 3 == 0:                            # the cone it lived for
                w.plate(p + g * 26, np.cross(g, d + 0.01), g, (9, 9, 34), W.BLUE)
            if i % 8 == 4:
                w.sow(p - d * 20, d, W.WATER)
        rhizomes(w, d, dom, r, k)
        for z, a in ((0.45, 0.5), (0.75, 3.4)):
            o = T.round_about(d, a + k)
            w.sow(foot + d * h * z + o * (r + 12), W.unit(o + d * 0.5), W.CLIMB)
    for k, d in enumerate(YOUNG):
        dom = W.TEAMS[(k + 1) % 3]
        h = (300, 420, 230)[k % 3]
        foot = d * (T.FLOOR + 12)
        bark(w, foot, d, h, 27, 22, 6, dom, k)
        w.part = "leaf"
        for row in range(4):
            brush(w, foot + d * (h + 4 + 27 * row), d, 13 - 2 * row, 150 - 16 * row, dom, 1.15 - 0.27 * row, wide=8.5)
        rhizomes(w, d, dom, 24, k)
    for k, d in enumerate(REEDS):
        dom = W.TEAMS[(k + 2) % 3]
        for j in range(2):
            o = T.round_about(d, k + j * 2.6)
            horsetail(w, W.unit(d * T.FLOOR + o * (30 + 62 * j)), 420 - 130 * j - 25 * (k % 3), 17 - 4 * j, dom, k + j)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, bark=W.TEAMS[1], root=W.TEAMS[1], fork=W.TEAMS[0], leaf=W.TEAMS[0], reed=W.TEAMS[2], whorl=W.TEAMS[2])


D0 = OLD[2]
U0, V0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 40, "elevation": 22, "radius": 1130, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "bark": {"pos": (D0 * 700 + U0 * 230 + V0 * 60).tolist(), "target": (D0 * 800).tolist(), "fov": 82},
    "crown": {"pos": (D0 * 1010 + U0 * 170 + V0 * 190).tolist(), "target": (D0 * 960).tolist(), "fov": 74},
    "floor": {"pos": (W.unit(REEDS[0] + YOUNG[1] * .9) * 640).tolist(), "target": (W.unit(REEDS[0] + OLD[5] * .9 + YOUNG[1] * .2) * 640).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Marchers", "membrane": "Dinoswamp", "cytoplasm": ("Sprig", "pillars"), "sky": "Longnecks"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 26, "cap": 38, "sites": W.BED, "scale": 1.7},
    {"species": "Fiddlehead", "element": "Mass", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "Haircap", "element": "Space", "count": 20, "cap": 30, "sites": W.BED, "scale": 1.6},
    {"species": "Conifer", "element": "Time", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 1.3},
    {"species": "Earthstar", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.3},
    {"species": "Saxifrage", "element": "Charge", "count": 12, "cap": 18, "sites": W.CLIMB, "scale": 1.5},
    {"species": "Thistledown", "element": "Space", "count": 12, "cap": 18, "sites": W.LEDGE, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Space"), ("Dragonfly", "Charge"), ("Beetle", "Mass"), ("Plowsnout", "Time"), ("Weaver", "Time"), ("Heron", "Space"))]
HIVES = []
