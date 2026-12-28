"""A city of bacteria on the core: towers with round heads, built by things with no hands, no plan and nobody in charge.

One bacterium is easy to wash away. A few thousand hold on to one another, make a glue, and build: stalks with heads like mushrooms, water let through
between them, and a hole in the roof of any tower that has done well enough to send its young out to begin another.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "biofilm"
SEED = 1129
NAME = "Safety in Numbers"
DESCRIPTION = "A city with nobody in charge. Ten thousand bacteria have glued themselves together into towers with round heads and streets of water between. Fly the streets, go up inside a stalk that has hollowed itself out, and burst from the roof with the swimmers who are leaving to start another town."
ORIGIN = {
    "maker": "many small creatures that each hold on to the next, and glue the gaps",
    "today": "a creature builds with its own body and nobody else's (ECOSYSTEM 41.3.3)",
    "needs": "building together: a thing made by a crowd that no one of them could make, and that outlives any of them",
}
FIRST, OTHER, GLUE = W.TEAMS
UP = W.unit([0.22, 0.95, 0.20])
LENS = W.unit(np.array([0.70, 0.36, 0.62]))


def lying(w, c, along, out, R, L, dom):
    """One bacterium packed in among others: only the side that shows, a ridged back and two rounded ends."""
    along = W.unit(along - out * (along @ out))
    s = np.cross(along, out)
    w.plate(c + out * R * 0.92, out, along, (R * 1.02, R * 0.34, L * 0.66), dom)
    for m in (-1, 1):
        w.plate(c + s * m * R * 0.86 + out * R * 0.36, W.unit(s * m + out * 0.55), along, (R * 1.0, R * 0.30, L * 0.64), dom)
        w.plate(c + along * m * L * 0.42 + out * R * 0.44, W.unit(along * m + out * 0.8), s, (R * 1.0, R * 0.30, R * 1.45), dom)


def germ(w, c, along, out, R, L, dom, sides=6, tail=0.0, k=0):
    """One bacterium: a capsule of two hoops and a cap at each end."""
    along = W.unit(along - out * (along @ out)) if tail == 0 else W.unit(along)
    out = W.unit(out - along * (out @ along))
    s = np.cross(along, out)
    for j in range(sides):
        a = math.tau * (j + 0.5) / sides
        o = out * math.cos(a) + s * math.sin(a)
        w.plate(c + o * R, o, along, (R * 1.04, R * 0.30, L * 0.60), dom)
        for m in (-1, 1):
            if j % 2 == (m > 0) or sides < 6:
                w.plate(c + o * R * 0.60 + along * m * L * 0.40, W.unit(o + along * m * 1.1), W.unit(along * m - o * 0.9), (R * 0.92, R * 0.28, R * 0.92), dom)
    if tail:
        P, x = [], 0
        for t in np.linspace(0, 1, 18):
            a = 13 * t + k
            P.append(c - along * (L * 0.62 + tail * t) + (out * math.cos(a) + s * math.sin(a)) * R * 0.75 * min(1, 4 * t))
        part, w.part = w.part, "tail"
        w.rod(np.array(P), 8, 8, 24, W.BLUE, fill=0.95, taper=lambda t: 1.1 - 0.5 * t)
        w.part = part


def towers():
    """(way out, height of the middle of the head, its radius, hollow or not). The heads crowd up to one another but never touch."""
    rng = np.random.default_rng(SEED)
    out = []
    for i, d in enumerate(W.fibonacci(17)):
        d = W.unit(d + 0.10 * rng.normal(size=3))
        big = (1.0, 0.62, 0.82, 0.5)[i % 4]
        out.append((d, 640 + 230 * big + 40 * rng.uniform(-1, 1), 70 + 96 * big, big > 0.7))
    return out


TOWERS = towers()
GREAT = max(range(17), key=lambda i: TOWERS[i][2] + 130 * (TOWERS[i][0] @ LENS > 0.2) * (TOWERS[i][0] @ LENS < 0.85))


def tower(w, i):
    d, H, R, hollow = TOWERS[i]
    x, y = W.tangent_pair(d)
    dom = OTHER if i % 3 == 1 else FIRST
    top = 0.80 if hollow else 2.0
    neck = 0.36 * R + 12
    G = 18 + 4 * (R > 130)
    # the head: bacteria lying side by side over a ball, like seeds on a berry, standing a little proud at the brow
    n = int(4 * math.pi * R * R / (G * 2.35 * G * 4.6))
    w.part = "head"
    for k, e in enumerate(W.fibonacci(n)):
        z = -e[2]
        o = x * e[0] + y * e[1] + d * z
        if z > top or (z < 0 and math.hypot(e[0], e[1]) * R < neck + G * 1.6):
            continue
        p = d * H + o * R * (1.0 if z > -0.1 else 1 - 0.18 * (-z - 0.1))
        turn = np.cross(d, o) + d * 0.8 * math.sin(2.4 * k) + 0.35 * W.unit(np.cross(o, x))
        lying(w, p, turn, o, G, G * 4.0, dom)
    if hollow:                                                               # the hole in the roof, glued open
        w.part = "glue"
        r = R * math.sqrt(1 - top * top)
        for q, (rr, wide) in enumerate(((r + 4, 26), (r + 17, 18))):
            w.ring(d * (H + R * top + 10 - 12 * q), d, rr, wide, 10, max(int(math.tau * rr / 30), 8), GLUE, face="out", fill=0.94)
    # the stalk: standing bacteria, course on course, with hoops of glue between
    h, c = 452.0, 0
    while h < H - R * 0.86:
        t = (h - 452) / max(H - R - 452, 1)
        r = neck * (1.0 + 1.0 * (1 - t) ** 3 + 0.25 * t ** 3)
        m = max(int(math.tau * r / (G * 2.55)), 5)
        w.part = "stalk"
        for j in range(m):
            a = math.tau * (j + 0.5 * (c % 2)) / m
            o = x * math.cos(a) + y * math.sin(a)
            lying(w, d * (h + G * 2) + o * r, d, o, G, G * 4.0, dom)
        w.part = "glue"
        w.ring(d * (h + G * 4.6), d, r, 9, 20, max(int(math.tau * r / 34), 8), GLUE, face="out", fill=0.94)
        h += G * 5.2
        c += 1
    return neck


def ground(w):
    """The first comers, lying flat on the core, and the glue they laid: a net with a pool of water in every mesh."""
    feet = [(t[0], (0.36 * t[2] + 12) * 2 + 26) for t in TOWERS]
    w.part = "settler"
    for k, e in enumerate(W.fibonacci(170)):
        p = e * 440
        if any(np.linalg.norm(p - f * 440) < r for f, r in feet):
            continue
        a, b = W.tangent_pair(e)
        q = 2.4 * k
        lying(w, p - e * 6, a * math.cos(q) + b * math.sin(q), e, 15, 56, OTHER if k % 4 == 0 else FIRST)


def strands(w):
    """Ropes of glue from head to head, sagging, each with a few who are crossing."""
    w.part = "rope"
    done = set()
    for i, (d, H, R, _) in enumerate(TOWERS):
        near = sorted((np.linalg.norm(d * H - e * h) - R - r, j) for j, (e, h, r, _) in enumerate(TOWERS) if j != i)[:3]
        for far, j in near:
            key = (min(i, j), max(i, j))
            if key in done or far < 60:
                continue
            done.add(key)
            e, h, r, _ = TOWERS[j]
            u = W.unit(e * h - d * H)
            for s in (-1, 1):
                v = W.unit(np.cross(u, d)) * s
                a, b = d * H + W.unit(u + v * 0.5) * (R + 24), e * h + W.unit(v * 0.5 - u) * (r + 24)
                L = np.linalg.norm(b - a)
                P = np.array([a + (b - a) * t - W.unit(a + b) * (0.28 + 0.08 * s) * L * 4 * t * (1 - t) for t in np.linspace(0, 1, 24)])
                P = np.array([p if np.linalg.norm(p) > 480 else W.unit(p) * 480 for p in P])
                w.rod(P, 15, 11, 30, GLUE, normal=W.unit, taper=lambda t: 0.55 + 2.4 * (t - 0.5) ** 2 * 2, fill=0.94)


def leaving(w):
    """Out of every open roof goes a file of young ones with tails, fanning apart as they find the water."""
    w.part = "swimmer"
    for i, (d, H, R, hollow) in enumerate(TOWERS):
        if not hollow:
            continue
        x, y = W.tangent_pair(d)
        for k in range(9):
            t = (k + 0.4) / 9
            a = 2.4 * k + i
            o = x * math.cos(a) + y * math.sin(a)
            p = d * (H + R * 0.3 + (R * 0.9 + 130) * t) + o * (10 + 250 * t ** 1.6)
            r = np.linalg.norm(p)
            p = p / r * min(r, 1105 - 20 * (k % 3))
            if p @ LENS > 0.93 * np.linalg.norm(p):
                continue
            germ(w, p, d * (1 - t) + o * (0.2 + 1.1 * t) + 0.25 * np.cross(d, o), np.cross(d, o), 13, 48, GLUE if k % 3 == 0 else (OTHER if i % 3 == 1 else FIRST), sides=5, tail=120, k=k)
    e = setting.Empty(w, LENS, 420)
    for k, p in enumerate(e.places(18, 90, 290)):
        q = W.unit(p)
        germ(w, p, np.cross(UP, p) / 900 + 0.5 * math.sin(k) * q + 0.4 * UP * math.cos(2.1 * k), q, 15, 58, (FIRST, OTHER, GLUE)[k % 3], sides=6, tail=150, k=k)


def build(w):
    ground(w)
    for i in range(len(TOWERS)):
        tower(w, i)
    strands(w)
    leaving(w)
    for i, e in enumerate(W.fibonacci(30)):
        w.sow(e * 480, e, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "glue", "rope", "head", "stalk")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


G0 = TOWERS[GREAT]
SIDE = W.unit(np.cross(G0[0], UP))
SHOTS = {
    "whole": eye(LENS * 1165, np.zeros(3), 100),
    "street": eye(W.unit(LENS + 0.5 * SIDE) * 700, W.unit(LENS - 0.6 * SIDE) * 560, 100, LENS),
    "roof": eye(W.unit(G0[0] + 0.32 * SIDE) * 1130, G0[0] * (G0[1] - 60), 88, SIDE),
    "inside": eye(G0[0] * 480, G0[0] * 900, 104, SIDE),
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Livingcell", "cytoplasm": ("Culture", "streams"), "sky": "Downtown"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Halimeda", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Time"), ("Penguin", "Charge"), ("Rotifer", "Mass"), ("Paramecium", "Space"))]
HIVES = []
