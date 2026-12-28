"""A tea bag in hot water, from inside: a pillow of paper mesh on a string, curled leaves tumbling in it, and the colour going out through the holes and down.

Nothing is pushing it. Brown water is a little heavier than clear, so it falls out of the bag in ropes and rolls up at the bottom.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "howlong"
SEED = 1657
NAME = "Do You Take Milk"
DESCRIPTION = "They have come to tell you something, and first they have put the kettle on. You are in the bag. It is not brown yet. The leaves were rolled up tight on a hillside a very long way off, and they are letting go now, one after another, and each one that does lets out a bit of that hillside. It goes through the paper and falls away in ropes. Nobody has said anything. Go out through the mesh with the colour and follow it down, and by the time you are back up the string it will be ready, and they will have to say it."
ORIGIN = {
    "maker": "a hillside, a paper mill, and somebody who did not know how to begin",
    "today": "it has been in for one minute",
    "needs": "a bag that holds the leaves and lets out what they know",
}
BAG, TEA, LEAF = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = np.array([1.0, 0.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])
HW, HH = 760.0, 690.0


def skin(u, v, s):
    """The bag is two sheets shut along their edges: u across and v up, both from -1 to 1; s says which sheet."""
    fat = (max(0.0, 1 - u ** 4) * max(0.0, 1 - v ** 4)) ** 0.55
    return np.array([HW * u * (1 - 0.06 * v * v), HH * v - 40 * (1 - u * u), s * (14 + 560 * fat)])


def bag(w):
    """Threads crossing threads, with a square hole between every four; a band of crimping round the edge; a tear in front."""
    n = 11
    def out(p):                                                             # the way in: a round place on the near side left open
        return p[2] > 0 and math.hypot(p[0] - 60, p[1] + 10) < 400
    for s in (-1, 1):
        for way in (0, 1):
            for i in range(-n, n + 1):
                a = i / (n + 0.6)
                P = np.array([skin(a, b, s) if way else skin(b, a, s) for b in np.linspace(-0.985, 0.985, 60)])
                L = W.resample(P, 72)
                for k in range(len(L) - 1):
                    p = (L[k] + L[k + 1]) / 2
                    if out(p) or not 440 < np.linalg.norm(p) < 1130:
                        continue
                    g = W.unit(L[k + 1] - L[k])
                    o = W.unit(np.array([p[0] / 3, p[1] / 3, p[2] + s * 60]))
                    q = W.unit(o - g * float(o @ g))
                    w.part = "thread"
                    w.plate(p + q * (9 if way else -9), q, g, (19, 11, 66), BAG if way else W.BLUE)
    for i in range(96):                                                      # the crimp
        t = i / 96 * 4
        k, f = int(t), 2 * (t % 1) - 1
        u, v = ((f, 1), (1, -f), (-f, -1), (-1, f))[k]
        p = skin(u, v, 0)
        g = X if k % 2 == 0 else UP
        o = UP if k % 2 == 0 else X
        p = p + o * (v if k % 2 == 0 else u) * 34
        if np.linalg.norm(p) < 1140:
            w.part = "crimp"
            w.plate(p, W.unit(Z + g * (0.5 if i % 2 else -0.5)), o, (52, 13, 84), BAG if i % 2 else W.BLUE)
    P = [np.array([26 * math.sin(t * 9) * t, 720 + 360 * t, 120 * t * t]) for t in np.linspace(0, 1, 24)]
    w.part = "string"
    w.rod(P, 15, 15, 46, W.BLUE)


def curled(w, c, ax, up, n, R, turns, dom):
    """One leaf, rolled the way that they roll them, and half undone."""
    side = np.cross(ax, up)
    for i in range(n):
        a = turns * math.tau * i / n
        r = R * (0.30 + 0.70 * i / n)
        o = up * math.cos(a) + side * math.sin(a)
        t = np.cross(ax, o)
        for q in (-1, 0, 1):
            wide = 60 * (1 - 0.30 * abs(q)) * (0.7 + 0.5 * math.sin(math.pi * (i + 1) / (n + 1)))
            p = c + o * r + ax * q * 60
            if 440 < np.linalg.norm(p) < 1000:
                w.part = "leaf"
                w.plate(p, o, t, (wide * 0.94, 17, max(30, turns * math.tau * r / n * 0.98)), W.BLUE if q == 0 and i % 3 == 1 else dom)


def leaves(w):
    rng = np.random.default_rng(SEED)
    put = []
    for d in W.fibonacci(240):
        p = np.array([d[0] * 560, d[1] * 520, d[2] * 455])
        R = rng.uniform(62, 112)
        if np.linalg.norm(p) < 455 + R * 0.5 or (p[2] > 330 and math.hypot(p[0] - 60, p[1]) < 330):
            continue
        if any(np.linalg.norm(p - q) < 0.95 * (R + r) for q, r in put):
            continue
        put.append((p, R))
        ax = W.unit(rng.normal(size=3))
        curled(w, p, ax, W.tangent_pair(ax)[0], int(9 + R / 12), R, rng.uniform(0.75, 1.6), LEAF)


def ropes(w):
    """The colour: ropes that leave through the holes, fall, spread, and roll up into rings at the bottom of the cup."""
    for k in range(17):
        a = math.tau * k / 17 + 0.2
        c = np.array([math.cos(a) * 610, 0.0, math.sin(a) * 600])
        if c[2] > 0 and abs(c[0]) < 330:                                     # not across the way in
            continue
        y0 = 240 - 150 * (k * 5 % 4) / 3
        end = -520 - 130 * (k * 7 % 5) / 4
        P = []
        for t in np.linspace(0, 1, 50):
            r = 1 + 0.42 * t
            P.append(np.array([c[0] * r + 44 * math.sin(7 * t + k), y0 + (end - y0) * t, c[2] * r + 44 * math.cos(6 * t + k)]))
        for s in range(2):
            Q = [p + (X * math.cos(9 * i / 50 + s * math.pi) + Z * math.sin(9 * i / 50 + s * math.pi)) * (16 + 26 * i / 50) for i, p in enumerate(P)]
            L = W.resample(np.array(Q), 60)
            for i in range(len(L) - 1):
                p = (L[i] + L[i + 1]) / 2
                if 450 < np.linalg.norm(p) < 1130:
                    g = W.unit(L[i + 1] - L[i])
                    o = W.unit(np.array([p[0], 0, p[2]]))
                    w.part = "rope"
                    w.plate(p, W.unit(o - g * float(o @ g)), g, (30, 17, 56), TEA if s else (TEA if i % 4 else W.BLUE))
        for R in (46, 84):
            p = P[-1] - UP * (20 - R * 0.3)
            if np.linalg.norm(p) + R < 1130:
                w.part = "roll"
                w.ring(p, W.unit(UP + X * 0.2 * math.sin(k)), R, 16, 28, int(R / 4.4), TEA)


def build(w):
    leaves(w)
    bag(w)
    ropes(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "leaf", "thread", "crimp", "rope", "roll", "string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 30, 1165], [20, 0, 0], 114),
    "corner": eye([900, 420, 640], [0, -20, 0], 108),
    "inside": eye([420, 330, 260], [-300, -160, 60], 104),
    "under": eye([-420, -900, 480], [0, -80, 0], 108),
}
PARTS = {"nucleus": "Teapot", "membrane": "Shallibemother", "cytoplasm": ("Teatime", "streams"), "sky": "Whoareyou"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bamboo", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Elephant", "Mass", 1), ("Leopard", "Charge", 1), ("Ladybird", "Time", 4), ("Crane", "Space", 3))]
HIVES = []
