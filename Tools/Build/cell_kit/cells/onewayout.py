"""Twelve flowers on a sheet of jelly, and not one of them is a flower. Every petal is a whole animal lying on its back.

Each has a mouth of its own at the outer end. What it breathes in goes through the slits in its sides and down its length, and seven of them share one
way out, the hole in the middle. The sheet they lie in is alive too: its blood runs in pipes between the stars and beats at the edges in blind bulbs.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onewayout"
SEED = 821
NAME = "One Way Out"
DESCRIPTION = "Twelve flowers, and not one of them is a flower. Every petal is a whole animal with a mouth of its own, and seven at a time they share one door. Dive in at any mouth, run the length of the body, and come out where they all come out."
ORIGIN = {
    "maker": "small animals that bud from one another and never quite let go, until they are a ring round one door",
    "today": "a colony's members here stay apart; each has its own crystal and its own way",
    "needs": "members that open into one another, so a pilot who goes in at one comes out through all of them",
}
R = 740.0
PETALS = 7


def go(p):
    return np.asarray(p, float)


def stars():
    g = (1 + 5 ** 0.5) / 2
    v = np.array([[0, a, b * g] for a in (1, -1) for b in (1, -1)], float)
    v = W.unit(np.concatenate([v, v[:, [1, 2, 0]], v[:, [2, 0, 1]]]))
    f = W.frame([0.42, -0.72, 0.55], [0.80, 0.60, 0.17])           # one star looks straight at the first shot
    spin = W.frame(v[0], np.cross(v[0], [1, 0.2, 0.1]))
    return (f @ spin.T @ v.T).T


STARS = stars()


def colours():
    """Three teams, four stars each, and never two of a colour side by side where it can be helped."""
    out = [-1] * 12
    for i in range(12):
        near = [out[j] for j in range(12) if j != i and out[j] >= 0 and STARS[i] @ STARS[j] > 0.3]
        out[i] = min(range(3), key=lambda c: (near.count(c) + 3 * (out.count(c) >= 4), out.count(c)))
    return out


TEAM = colours()


def spot(d, u, v, rho, a, up=0.0):
    """rho along the sheet from the middle of a star, at angle a."""
    th = rho / R
    e = d * math.cos(th) + (u * math.cos(a) + v * math.sin(a)) * math.sin(th)
    return e * (R + up)


def girth(s):
    """A body from the shared door (0) to its far end (1)."""
    return 40 + 46 * math.sin(math.pi * min(1, s * 1.04) ** 1.35) ** 0.9 if s < 0.93 else 36


NEAR, FAR = 122.0, 366.0


def petal(w, d, u, v, a, team, k):
    rows, m = 8, 9
    for i in range(rows):
        s = (i + 0.5) / rows
        rho = NEAR + (FAR - NEAR) * s
        c = spot(d, u, v, rho, a, 14)
        t = W.unit(spot(d, u, v, rho + 4, a) - spot(d, u, v, rho - 4, a))
        o = W.unit(c - t * (c @ t))
        x = np.cross(t, o)
        g = girth(s)
        for j in range(m):
            e = math.tau * (j + 0.5 * (i % 2)) / m
            n = o * math.cos(e) + x * math.sin(e)
            if i in (6, 7) and math.cos(e) > 0.60:                    # where the mouth comes in
                continue
            if i in (2, 3, 4) and math.cos(e) < -0.72:                # and a gap below, over the core
                continue
            w.part = "body"
            w.plate(go(c + n * g), go(n), go(t), (math.tau * g / m * 0.92, 9, (FAR - NEAR) / rows * 0.90), W.BLUE if i % 2 == 0 and j == 0 or i == 3 and abs(math.cos(e)) < 0.4 else team)
    c = spot(d, u, v, FAR + 16, a, 14)                                 # the blunt end
    t = W.unit(c - spot(d, u, v, FAR - 10, a, 14))
    o = W.unit(c - t * (c @ t))
    w.part = "body"
    for j in range(5):
        e = math.tau * j / 5
        n = o * math.cos(e) + np.cross(t, o) * math.sin(e)
        w.plate(go(c + n * 21), go(t + n * 0.5), go(n), (24, 9, 34), team)
    c = spot(d, u, v, NEAR + (FAR - NEAR) * 0.87, a)                   # the mouth, a short pipe with a scalloped lip
    o = W.unit(c)
    x, y = W.tangent_pair(o)
    for q in range(2):
        g = (42, 54)[q]
        for j in range(9):
            e = math.tau * (j + 0.5 * (q % 2)) / 9
            n = x * math.cos(e) + y * math.sin(e)
            w.part = "mouth"
            w.plate(go(o * (R + 66 + 22 * q) + n * g), go(n - o * (0, 1.6)[q]), go(o + n * (0, 1.6)[q]), (math.tau * g / 9 * 0.90, 8, (26, 34)[q]), W.BLUE if q == 1 else team)
    if k % 3 == 1:
        p = spot(d, u, v, FAR + 44, a, 24)
        w.sow(go(p), go(W.unit(p)), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 3 % 4])


def door(w, d, u, v, team):
    """The hole in the middle, which goes right through: a chimney above and a flared skirt below."""
    for q, (h, g) in enumerate(((78, 92), (48, 80), (-62, 90), (-96, 110), (-128, 140))):
        m = 14
        for j in range(m):
            e = math.tau * (j + 0.5 * (q % 2)) / m
            n = u * math.cos(e) + v * math.sin(e)
            w.part = "door"
            slope = (0.5, 0.2, -0.4, -0.7, -1.0)[q]
            w.plate(go(d * (R + h) + n * g), go(n - d * slope), go(d + n * slope), (math.tau * g / m * 0.92, 9, 36), W.BLUE if q == 0 else team)


def sheet(w):
    """The jelly between the stars, and its blood: pipes along the seams, with a blind bulb wherever three stars meet."""
    dots = STARS
    for i, d in enumerate(W.fibonacci(1500)):
        near = np.sort(dots @ d)[::-1]
        if math.acos(min(1, near[0])) * R < 446 or i % 9 == 4:
            continue
        if math.acos(min(1, near[1])) * R - math.acos(min(1, near[0])) * R < 34:
            continue
        w.part = "jelly"
        w.plate(go(d * (R - 26)), go(d), go(W.tangent_pair(d)[0]), (44, 7, 44), W.BLUE)
    n = 0
    for i in range(12):
        for j in range(i):
            if STARS[i] @ STARS[j] < 0.3:
                continue
            mid = W.unit(STARS[i] + STARS[j])
            along = W.unit(np.cross(STARS[i], STARS[j]))
            tone = next(c for c in range(3) if c not in (TEAM[i], TEAM[j]))
            ends = 0.335
            pts = [W.unit(mid * math.cos(s) + along * math.sin(s)) * (R + 26 + 10 * math.cos(s * 9)) for s in np.linspace(-ends, ends, 20)]
            w.part = "vessel"
            w.rod([go(p) for p in pts], 24, 20, 36, W.TEAMS[tone], normal=W.unit, taper=lambda s: 1.0 + 0.5 * abs(2 * s - 1))
            n += 1
    for a in range(12):
        for b in range(a):
            for c in range(b):
                if min(STARS[a] @ STARS[b], STARS[b] @ STARS[c], STARS[a] @ STARS[c]) < 0.3:
                    continue
                d = W.unit(STARS[a] + STARS[b] + STARS[c])
                for g in W.fibonacci(20):
                    w.part = "bulb"
                    w.plate(go(d * (R + 40) + g * 48), go(g), go(np.cross(g, d + 0.01)), (23, 9, 23), W.TEAMS[(a + b + c) % 3])


def build(w):
    k = 0
    for i, d in enumerate(STARS):
        u, v = W.tangent_pair(d)
        team = W.TEAMS[TEAM[i]]
        door(w, d, u, v, team)
        for q in range(PETALS):
            petal(w, d, u, v, math.tau * q / PETALS + i, team, k)
            k += 1
    sheet(w)
    land.first(w, "body", "mouth", "door", "vessel", "bulb", "jelly")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


_d = STARS[0]
_u, _v = W.tangent_pair(_d)
SHOTS = {
    "whole": eye(_d * 1165 + _u * 60, _d * 300, 104),
    "star": eye(spot(_d, _u, _v, 430, 0.5, 300), _d * 720, 88, _d),
    "body": eye(spot(_d, _u, _v, 372, 0, 14), spot(_d, _u, _v, 160, 0, 14), 104, _d),
    "door": eye(_d * 600 + _u * 60, _d * 1000, 104, _v),
    "under": eye(_d * 520 + _u * 260, _d * 760 - _u * 160, 106, _v),
}
PARTS = {"nucleus": "Butterflybush", "membrane": "Labyrinths", "cytoplasm": ("Copepod", "streams"), "sky": "Settled"}
FLORA = [
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.3},
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Angelfish", "Mass"), ("SeaSpider", "Space"), ("Crab", "Time"), ("Polliwog", "Charge"))]
HIVES = []
