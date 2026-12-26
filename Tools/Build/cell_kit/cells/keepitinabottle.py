"""A grain of star sand, with the core in it: a shell one living cell built, round, with six arms, and a slice out of it to show the rooms.

On a few beaches in the south of Japan the sand is made of these. They grow on seaweed, and the arms are how they hold on.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "keepitinabottle"
SEED = 1871
NAME = "Not a Star, Strictly"
DESCRIPTION = "They sell it in little bottles with a cork in. Every grain has five arms, or six, or seven, and people on their honeymoon say that it is the children of the pole star and the southern cross, and that a snake got them. It is a shell. One single cell made it, one room at a time, wound round and round itself, and put arms on it to hold on to the seaweed in a swell. Then it moved out, and the sea rolled it up here, with a few thousand million others. The core is the first room. Go in by the slice that is missing, or up an arm, which is hollow. You will be in somebody's shoe by the evening."
ORIGIN = {
    "maker": "one cell, which was no bigger than this full stop",
    "today": "somebody is on their knees with a wet finger, looking for a perfect one",
    "needs": "a road that winds in through a hundred small rooms to the first of them",
}
ROOM, SEA, STAR = W.TEAMS
AX = W.unit([0.22, 0.34, 0.91])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
ARMS = [math.radians(a) for a in (92, 150, 207, 268, 329, 32)]


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def sliced(d):
    """The part of the ball that is gone: a wedge between two arms, towards the first view."""
    x, y, z = float(d @ S), float(d @ T), float(d @ AX)
    a = math.atan2(y, x) % math.tau
    return z > 0.05 and math.radians(38) < a < math.radians(146) or z > 0.80


def ball(w):
    """The outside: small domes in a net, thicker where the arms come out. Inside it, two more shells of rooms with their walls."""
    for q, (R, size) in enumerate(((672, 74), (576, 70), (492, 66))):
        count = int(4 * math.pi * R * R / (size * size) * 0.88)
        for k, d in enumerate(W.fibonacci(count)):
            if sliced(d) or (q == 0 and any(float(d @ (S * math.cos(a) + T * math.sin(a))) > 0.962 for a in ARMS)):
                continue
            u, v = W.tangent_pair(d)
            f = k * 2.39996
            w.part = "skin" if q == 0 else "room"
            w.plate(d * R, d, u * math.cos(f) + v * math.sin(f), (size * 0.80, 9 if q == 0 else 7, size * 0.80), (W.BLUE if k % 3 == 0 else STAR) if q == 0 else (W.BLUE if k % 4 == 0 else ROOM))
            if q and k % 4 == 0:
                w.part = "wall"
                w.plate(d * (R + 47), u * math.cos(f) + v * math.sin(f), d, (size * 0.8, 7, 62), W.BLUE if k % 9 == 0 else ROOM)


def arm(w, c, o, base, tip, long, colour, big=True):
    """An arm: a blunt cone with ribs running up it and a round end."""
    u, v = W.tangent_pair(o)
    rows = int(long / (58 if big else 26))
    for i in range(rows):
        t = (i + 0.5) / rows
        r = tip + (base - tip) * (1 - t) ** 0.8
        if t > 0.86:
            r *= math.sqrt(max(0.1, 1 - ((t - 0.86) / 0.15) ** 2))
        m = 12 if big else 5
        for j in range(m):
            a = math.tau * j / m + 0.25 * t
            d = u * math.cos(a) + v * math.sin(a)
            rib = j % 2 == 0
            p = c + o * (t * long) + d * r * (1.07 if rib and big else 1.0)
            if ok(p):
                w.part = "arm" if big else "small"
                w.plate(p, W.unit(d + o * 0.25), o, (math.tau * r / m * 0.90, 7 if big else 15, long / rows * 0.92), W.BLUE if big and rib and i % 3 else colour)


def others(w):
    """The rest of the beach: small stars at every tilt, and grains that are only sand, thick below and thin above."""
    rng = np.random.default_rng(SEED)
    put = []
    for k in range(4000):
        if len(put) > 32:
            break
        c = np.array([rng.uniform(-1050, 1050), rng.uniform(-1050, -330), rng.uniform(-1050, 1050)])
        if not 760 < np.linalg.norm(c) < 1050 or any(np.linalg.norm(c - q) < 215 for q in put):
            continue
        if min(float(c @ (S * math.cos(a) + T * math.sin(a))) / np.linalg.norm(c) for a in ARMS) > 2 or any(float(c @ (S * math.cos(a) + T * math.sin(a))) / np.linalg.norm(c) > 0.955 for a in ARMS):
            continue
        put.append(c)
    for k, c in enumerate(put):
        ax = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(ax)
        R = rng.uniform(30, 44)
        col = SEA if k % 3 else W.BLUE
        for d in W.fibonacci(14):
            if ok(c + d * R):
                w.part = "small"
                w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * 0.76, 22, R * 0.76), col)
        n = int(rng.integers(5, 8))
        for j in range(n):
            a = math.tau * j / n + rng.normal() * 0.08
            arm(w, c + (u * math.cos(a) + v * math.sin(a)) * R * 1.12, u * math.cos(a) + v * math.sin(a), R * 0.44, R * 0.14, R * 1.75, col, big=False)


def build(w):
    for a in ARMS:
        o = W.unit(S * math.cos(a) + T * math.sin(a))
        arm(w, o * 664, o, 172, 62, 470, STAR)
    ball(w)
    others(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "arm", "skin", "room", "wall", "small")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 1140 + UP * 40, UP * 0, 116),
    "slice": eye(AX * 760 + T * 620, T * 120, 104),
    "beach": eye(np.array([420.0, -260.0, 1000.0]), np.array([-120.0, -560.0, 0.0]), 106),
    "behind": eye(-AX * 1060 + UP * 420, UP * 0, 112),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Bottles", "cytoplasm": ("Eelgrass", "even"), "sky": "Pleats"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Cuttlefish", "Mass", 1), ("Crab", "Charge", 3), ("Seahorse", "Time", 3), ("Angelfish", "Space", 4))]
HIVES = []
