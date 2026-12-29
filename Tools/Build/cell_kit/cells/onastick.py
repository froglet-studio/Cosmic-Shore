"""Candy floss being spun: the core is the hot head going round, sugar flies out of it as threads, and a paper stick is winding them up.

There is almost no sugar in it. Each thread is thinner than a hair and sets while it is still in the air.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onastick"
SEED = 1663
NAME = "It Was Bigger Than Me"
DESCRIPTION = "It is one spoonful. That is all it is, one spoonful of sugar, and it is bigger than your head. The core is the hot part, going round faster than you can see, and the sugar gets out through the holes in it and is glass before it has gone a hand's width. The man has a paper stick, and he has done this ten thousand times, and he is not even looking. Go round with the threads, let the stick catch you and wind in with them. Do not let it touch your hair. It will be all gone in a minute, and nobody will know where."
ORIGIN = {
    "maker": "a man at a fair, and a spoonful of sugar",
    "today": "it is about half as big as it is going to be",
    "needs": "a core that throws out thread, and something to wind it on",
}
THREAD, FLOSS, PAN = W.TEAMS
AX = W.unit([0.20, 0.95, 0.24])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)


def at(a, r, h):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


STICK = -0.55                                                                # where round the pan the stick is


def threads(w):
    """Long curved lines, leaving the head all one way and lagging behind it, in four thin sheets."""
    rng = np.random.default_rng(SEED)
    for sheet in range(4):
        for k in range(26):
            a0 = math.tau * (k + 0.25 * sheet) / 26 + rng.normal() * 0.03
            h0 = (-150, -50, 50, 150)[sheet]
            rise = rng.uniform(-70, 90)
            L = [at(a0 - 1.25 * t ** 0.8, 455 + 480 * t, h0 * (1 + 0.5 * t) + rise * t * t + 20 * math.sin(6 * t + k)) for t in np.linspace(0, rng.uniform(0.72, 1.0), 34)]
            P = W.resample(np.array(L), 62)
            for i in range(len(P) - 1):
                p = (P[i] + P[i + 1]) / 2
                g = W.unit(P[i + 1] - P[i])
                w.part = "thread"
                w.plate(p, W.unit(AX - g * float(AX @ g)), g, (17, 13, 57), W.BLUE if (k + sheet) % 4 == 0 else THREAD)


def pan(w):
    """The bowl that it all happens in: a floor under, and a wall that leans out, with its near side lower."""
    for i, (r, h) in enumerate(((560, -470), (650, -455), (740, -430), (830, -390), (905, -330), (960, -255), (1000, -170), (1025, -80))):
        n = int(math.tau * r / 92)
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = at(a, 1.0, 0.0)
            if i > 5 and float(o[2]) > 0.1:
                continue
            tilt = min(1.25, 0.10 + 0.17 * i)
            nn = W.unit(AX * math.cos(tilt) - o * math.sin(tilt))
            p = at(a, r, h)
            if 450 < np.linalg.norm(p) < 1130:
                w.part = "pan"
                w.plate(p, nn, np.cross(AX, o), (80, 14, 84), PAN if (i + j // 4) % 3 else W.BLUE)


def stick(w):
    """The stick, and what it has got so far: a cloud made of loops, bigger at the top, soft at the edge."""
    c = at(STICK, 800, 130)
    up = W.unit(AX + at(STICK, 1.0, 0) * 0.22)
    u, v = W.tangent_pair(up)
    P = [c + up * h for h in np.linspace(-420, 210, 14)]
    w.part = "stick"
    for i in range(len(P) - 1):
        p = (P[i] + P[i + 1]) / 2
        if 450 < np.linalg.norm(p) < 1120:
            w.ring(p, up, 24 + i * 1.2, 11, 45, 6, W.BLUE if i % 2 else PAN)
    rng = np.random.default_rng(SEED + 1)
    for k in range(64):                                                      # loops round the stick, no two the same
        h = rng.uniform(-150, 270)
        t = (h + 150) / 420
        R = (90 + 170 * math.sin(math.pi * min(1, 0.12 + 0.80 * t)) ** 0.8) * rng.uniform(0.62, 1.05)
        n = W.unit(up + (u * rng.normal() + v * rng.normal()) * 0.34)
        a, b = W.tangent_pair(n)
        cc = c + up * h + (u * rng.normal() + v * rng.normal()) * 14
        m = max(9, int(math.tau * R / 54))
        f0, span = rng.uniform(0, math.tau), rng.uniform(0.62, 0.95)
        for j in range(int(m * span)):
            f = f0 + math.tau * j / m
            o = a * math.cos(f) + b * math.sin(f)
            p = cc + o * R + n * 12 * math.sin(3 * f + k)
            if 450 < np.linalg.norm(p) < 1140:
                w.part = "floss"
                w.plate(p, o, np.cross(n, o), (30, 17, math.tau * R / m * 0.9), W.BLUE if k % 5 == 0 else FLOSS)


def wisps(w):
    """Bits that got away: curls hanging in the air over the pan."""
    rng = np.random.default_rng(SEED + 2)
    for k in range(34):
        a, r, h = rng.uniform(0, math.tau), rng.uniform(300, 820), rng.uniform(420, 860)
        c = at(a, r, h)
        if not 520 < np.linalg.norm(c) < 1020:
            continue
        n = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(n)
        R = rng.uniform(40, 90)
        L = [c + (u * math.cos(t) + v * math.sin(t)) * R * (1 - 0.10 * t) + n * 16 * t for t in np.linspace(0, 7.5, 40)]
        w.part = "wisp"
        w.rod(L, 14, 11, 34, FLOSS if k % 3 else W.BLUE)


def build(w):
    stick(w)
    threads(w)
    pan(w)
    wisps(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stick", "floss", "thread", "pan", "wisp")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 1, 0)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(STICK + 1.35, 900, 640), at(STICK, 160, 0), 108),
    "stick": eye(at(STICK - 0.65, 960, 300), at(STICK, 700, 140), 104),
    "above": eye(AX * 1130 + S * 60, [0, 0, 0], 112, -T),
    "inthethreads": eye(at(2.2, 1010, 40), at(1.2, 300, 0), 104),
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Throughtheeye", "cytoplasm": ("Promenade", "streams"), "sky": "Backbymorning"}
FLORA = [
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Horsefly", "Charge", 4), ("Kangaroo", "Mass", 1), ("Samara", "Space", 4), ("Lacewing", "Time", 4))]
HIVES = []
