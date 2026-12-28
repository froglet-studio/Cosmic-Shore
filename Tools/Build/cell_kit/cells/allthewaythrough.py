"""Sunlight getting out of the sun: a hundred thousand years of being bumped from one thing to the next, a crooked thread from the middle to the top, and then eight minutes straight to a window.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allthewaythrough"
SEED = 2666
NAME = "It Went In at Bedtime and It Is Still Coming Out"
DESCRIPTION = "It was made in the middle, and it set off. It got about as far as the width of your finger and something bumped it, and it set off again, some other way. It has been doing that for a hundred thousand years. It has been back past where it started more times than it can count. There were mammoths when it was half way. And then one day there was nothing in front of it. Nothing at all, just black, and it could go as fast as it liked. Eight minutes. It came in at a window and landed on a cat."
ORIGIN = {
    "maker": "the middle of the sun, before there were any people to look at it",
    "today": "a Tuesday, about ten in the morning, on a cat",
    "needs": "to keep setting off again",
}
SUN, BUMPS, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
OUT = W.unit([-0.60, -0.42, -0.68])                                          # where it got out at last
OPEN = W.unit([-0.10, 0.30, -0.95])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def walk():
    """Where it went: a step, and a bump, and a step, some other way, and a little farther out than in, taking one year with another."""
    rng = np.random.default_rng(11)
    p = W.unit([0.7, 0.5, -0.5]) * 470
    pts = [p]
    n = 46
    for i in range(n):
        want = 470 + 330 * (i / n) + 60 * math.sin(i * 0.5)
        for _ in range(60):
            q = p + W.unit(rng.normal(size=3)) * (190 + 90 * rng.random()) + OUT * 34 * (i / n) * 2
            r = np.linalg.norm(q)
            mid = np.linalg.norm((p + q) / 2)
            if 452 < mid and 455 < r and abs(r - want) < 90 and r < 850:
                break
        else:
            q = W.unit(p + W.unit(rng.normal(size=3)) * 120) * want
        p = q
        pts.append(p)
    pts += [W.unit(p + (OUT * 800 - p) * t) * (np.linalg.norm(p) + (850 - np.linalg.norm(p)) * t) for t in (0.33, 0.67, 1.0)]
    return pts


def thread(w):
    pts = walk()
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = b - a
        long = np.linalg.norm(d)
        if long < 40 or np.linalg.norm((a + b) / 2) < 440:
            continue
        o = W.unit((a + b) / 2)
        w.part = "thread"
        w.plate((a + b) / 2, o - W.unit(d) * (o @ W.unit(d)), d, (36, 24, long - 66), LIGHT)
        if np.linalg.norm(b) > 480:
            ball(w, b, 38, BUMPS, "bumps", 12, 13)


def surface(w):
    """The top of the sun: a skin of bright grains, boiling, each with a dark line round it, and a hole in it where you can look down."""
    seeds = W.fibonacci(230)
    for i, d in enumerate(seeds):
        d = W.unit(d + 0.035 * np.array([math.sin(i * 2.1), math.cos(i * 1.3), math.sin(i * 3.7)]))
        if d @ OPEN > 0.30 or d @ OUT > 0.955:
            continue
        a, b = W.tangent_pair(d)
        turn = i * 0.9
        w.part = "grains"
        w.plate(d * (946 + 16 * math.sin(i * 1.7)), d, a * math.cos(turn) + b * math.sin(turn), (158, 7, 158), SUN if i % 5 else W.BLUE)
    for k, f in enumerate((0.5, 1.9, 3.3, 4.6, 5.6)):                        # it lets off steam at the edges
        a, b = W.tangent_pair(OPEN)
        o = a * math.cos(f) + b * math.sin(f)
        s = np.cross(OPEN, o)
        pts = [W.unit(o + s * 0.17 * math.cos(t)) * (955 + 118 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]
        w.part = "loops"
        w.rod(pts, 24, 20, 40, BUMPS, normal=OPEN)


def window(w):
    """And then eight minutes, straight, and a window, and a cat."""
    c = OUT * 1035
    look = W.unit([0.35, -0.10, -1.0])
    side = W.unit(np.cross(UP, look))
    up = np.cross(look, side)
    for m in range(4):
        w.part = "ray"
        w.plate(OUT * (872 + 38 * m), np.cross(OUT, side), OUT, (25, 17, 34), LIGHT)
    for sx in (-1, 0, 1):
        w.part = "window"
        w.plate(c + side * 74 * sx, look, up, (13, 17, 172), W.BLUE)
    for sy in (-1, 0, 1):
        w.plate(c + up * 80 * sy + look * 4, look, side, (13, 17, 160), W.BLUE)
    w.part = "sill"
    w.plate(c - up * 90 + look * 18, up, side, (50, 13, 180), BUMPS)
    cat = c - up * 64 + look * 26
    w.part = "cat"
    w.plate(cat, up, side, (40, 32, 92), LIGHT)
    w.plate(cat + side * 62 + up * 13, up, side, (34, 32, 34), LIGHT)
    for e in (-1, 1):
        w.plate(cat + side * 62 + up * 36 + look * 10 * e, side, up, (9, 9, 14), LIGHT)
    w.rod([cat - side * (50 + 20 * t) - up * 34 * t + look * 14 * math.sin(3 * t) for t in np.linspace(0, 2.2, 6)], 10, 10, 20, LIGHT)


def build(w):
    window(w)
    thread(w)
    surface(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cat", "window", "sill", "ray", "thread", "bumps", "loops", "grains")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-230, 260, -1110], [-40, -30, 0], 112),
    "window": eye([-960, -560, -1180], [-560, -400, -640], 84),
    "down the hole": eye([120, 420, -860], [0, 0, 0], 100),
    "outside": eye([900, 660, 420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Dodgems", "membrane": "Whereistherestofme", "cytoplasm": ("Sunnyspell", "layers"), "sky": "Andhowdidthatmakeyoufeel"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 4), ("Firefly", "Charge", 5), ("Moth", "Space", 3), ("Hippo", "Mass", 2))]
HIVES = []
