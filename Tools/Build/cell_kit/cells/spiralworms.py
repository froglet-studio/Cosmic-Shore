"""Christmas tree worms: sixteen pairs of spiral plumes standing out of one living coral head, the core.

A plume is a ramp of feathers wound up a cone, five turns from a wide foot to a point. Each worm shows two, and between
them is the lid it shuts its door with. The coral they are sunk in is a pavement of small cups.
"""
import math

import numpy as np

import bodies as B
import world as W

KEY = "spiralworms"
SEED = 24
NAME = "Spiral Worms"
DESCRIPTION = "Pairs of feathered spirals rise from the coral like a bright winter wood. Corkscrew down a plume from its tip to its foot, cross the coral, and climb the next."
PARTS = {"nucleus": "Chromatin", "membrane": "Cilia", "cytoplasm": ("Helix", "streams"),
         "sky": "Murk"}
ORIGIN = {
    "maker": "living worms that let the coral grow round their tubes; only the crowns they breathe with ever show",
    "today": "a rooted creature can open and close (the anemone's crown); none hides all at once when something passes",
    "needs": "a rooted worm that snaps into its tube when a pilot comes too near, and comes out slowly, tip first",
}
WORMS = 16


def plume(w, foot, up, lean, tall, wide, k, turnway):
    """A ramp of feathers round a stem: the feather's quill points out, its barbs lie along the ramp."""
    up = W.unit(up + lean)
    x, y = W.tangent_pair(up)
    own = k % 3
    turns = 5.2
    n = int(24 * turns)
    w.part = "plume"
    stem = [foot + up * tall * t for t in np.linspace(0, 1.02, 14)]
    w.rod(stem, 20, 20, 34, W.BLUE, normal=x, taper=lambda t: 1.3 - 0.95 * t)
    phase = 0.0
    for i in range(n):
        t = i / n
        R = wide * (1 - t) ** 0.85 + 13
        phase += min(0.52, 29.5 / R)
        if t > 0.985:
            break
        a = phase * turnway + k
        o = x * math.cos(a) + y * math.sin(a)
        e = (-x * math.sin(a) + y * math.cos(a)) * turnway
        c = foot + up * tall * (0.05 + 0.95 * t)
        m = max(1, int(round((R - 12) / 36)))
        for q in range(m):
            r0, r1 = 12 + (R - 12) * q / m, 12 + (R - 12) * (q + 1) / m
            r = (r0 + r1) / 2
            droop = -0.10 * r * (r / wide)
            w.plate(c + o * r + up * (droop + 0.16 * r), up - o * 0.22 + e * 0.25, o + up * 0.12, (22 * (0.55 + 0.45 * r / R), 3.5, (r1 - r0) * 0.88), W.TEAMS[(own + (1 if q == m - 1 and m > 1 else 0)) % 3] if i % 9 else W.BLUE)
        tip = c + o * (R + 9) + up * 0.09 * R
        if i % 2 == 0:
            w.plate(tip, e, up + o * 0.5, (4, 3, 20), W.BLUE if i % 4 else W.TEAMS[(own + 2) % 3])


def worm(w, d, k, tall, wide):
    u, v = W.tangent_pair(d)
    b = k * 1.9
    s = u * math.cos(b) + v * math.sin(b)
    f = np.cross(d, s)
    apart = wide * 1.10
    for m in (-1, 1):
        foot = W.unit(d * 440 + s * m * apart) * 446
        plume(w, foot, d, s * m * 0.16 + f * 0.05 * math.sin(k * 2), tall * (1 if m > 0 else 0.93), wide, k + (m > 0), m)
    w.part = "lid"                                               # the lid on its stalk, with two small antlers
    c = d * 446 + f * 34
    w.rod([c, c + d * 70 + f * 16, c + d * 118 + f * 44], 15, 11, 26, W.TEAMS[(k + 2) % 3], normal=s)
    top = c + d * 126 + f * 50
    for q in range(10):
        a = q * math.tau / 10
        o = s * math.cos(a) + W.unit(np.cross(s, d + f)) * math.sin(a)
        w.plate(top + o * 24, d + f, o, (13, 5, 26), W.BLUE if q % 2 else W.TEAMS[(k + 2) % 3])
    for m in (-1, 1):
        w.rod([top + s * m * 8, top + d * 26 + s * m * 22, top + d * 58 + s * m * 26], 6, 5, 21, W.TEAMS[k % 3], normal=f)
    w.part = "tube"                                              # the mouth of its tube in the coral
    for q in range(16):
        a = q * math.tau / 16
        o = u * math.cos(a) + v * math.sin(a)
        e = W.unit(d * 440 + o * 62)
        w.plate(e * 441, o - d * 0.3, np.cross(d, o), (26, 6, 21), W.TEAMS[(k + 1) % 3] if q % 4 else W.BLUE)
    w.sow(d * 424 + f * 90, d, W.BASKET)
    w.sow(d * (446 + tall + 44), d, W.LEDGE)


def coral(w, seats):
    """Cups packed over the core, seven walls and a star in each, their colour in slow drifts."""
    k = 0
    for i, d in enumerate(W.fibonacci(272)):
        if max(float(d @ s) for s, _t, _w in seats) > 0.984:
            continue
        x, y = W.tangent_pair(d)
        if i % 8 == 0:
            w.sow(d * 424, d, (W.BED, W.CLIMB)[i // 8 % 2])
            continue
        w.part = "cup"
        dom = W.TEAMS[int(3 + 1.5 * math.sin(2.7 * d[0] + 1) + 1.5 * math.sin(3.1 * d[1]) + 1.2 * math.cos(2.9 * d[2])) % 3]
        for q in range(7):
            a = q * math.tau / 7 + i
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(d * 431 + o * 21, o - d * 0.25, np.cross(d, o), (15, 4, 16), dom)
        w.add(d * 426, W.frame(d, x), (11, 11, 11), W.BLUE)
        k += 1


def bubbles(w):
    """Spawn drifting up from the coral in strings between the plumes."""
    w.part = "spawn"
    for k, d in enumerate(W.fibonacci(34)):
        x, y = W.tangent_pair(d)
        for i in range(9):
            r = 520 + 62 * i
            c = d * r + (x * math.sin(0.9 * i + k) + y * math.cos(0.7 * i + 2 * k)) * 26
            s = 9 + 6 * ((i * 5 + k) % 4) / 3
            w.add(c, W.frame(d + x * 0.4, y), (s, s, s), W.BLUE if (i + k) % 4 == 0 else W.TEAMS[(k + i // 3) % 3])


def build(w):
    seats = []
    for k, d in enumerate(W.fibonacci(WORMS)):
        tall = 430 + 190 * (0.5 + 0.5 * math.sin(k * 2.4))
        seats.append((d, tall, 74 + 26 * (0.5 + 0.5 * math.sin(k * 1.3 + 1))))
    for k, (d, tall, wide) in enumerate(seats):
        worm(w, d, k, tall, wide)
    bubbles(w)
    coral(w, seats)
    B.plots(w, W.BED, 6, ('cup',), apart=95)
    B.plots(w, W.CLIMB, 8, ('cup',), apart=95)


_d = W.fibonacci(WORMS)[7]
_u, _v = W.tangent_pair(_d)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 16, "radius": 1040, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "pair": {"pos": (_d * 960 + _u * 430 + _v * 250).tolist(), "target": (_d * 690).tolist(), "fov": 66},
    "wood": {"pos": (_d * 640 + _u * 290).tolist(), "target": (_d * 560 - _u * 420 - _v * 300).tolist(), "fov": 88},
    "down": {"pos": (_d * 1190 + _u * 200).tolist(), "target": (_d * 470).tolist(), "fov": 68},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Reed", "element": "Mass", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Clawfish", "Time"), ("Copepod", "Time"), ("Glasscud", "Time"), ("Shark", "Space"), ("Salp", "Mass"), ("Ray", "Time"))]
HIVES = []
