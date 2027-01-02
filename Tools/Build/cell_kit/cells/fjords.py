"""The ice cut the valleys, the ice went home, and the sea came in to see what it had done.

A river cuts a valley like a V. A glacier is a mile thick and does not go round things, so it leaves a U with walls you cannot stand on, and it
cuts below the level of the sea. The small ones that fed it could not cut so deep. Their valleys were left hanging, and their rivers have to jump.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fjords"
SEED = 1291
NAME = "What the Ice Left"
DESCRIPTION = "Long arms of the sea wind between mountains with sheer sides, banded in stone and capped with snow. Rivers fall from valleys hung halfway up the walls, small boats leave their wakes far below, and there is one good road, straight down the middle."
ORIGIN = {
    "maker": "a slow heavy grazer that went the same way for a hundred thousand years",
    "today": "ground here is a floor with things standing on it",
    "needs": "a floor that is mostly missing",
}
H = W.frame([0.29, 0.72, 0.63], [0.9, -0.3, -0.1])
G0 = 452.0
ROCK = W.fibonacci(12) @ H.T                                     # three kinds of stone, in districts
LEVELS = (0, 52, 104, 158, 216, 280, 350)
N1, N2, N3 = land.noise(SEED, 2.15), land.noise(SEED + 1, 3.3), land.noise(SEED + 2, 8.5)


def height(d):
    """Nought down the middle of every fjord, then up the wall at once, and only after that slowly to the tops."""
    c = np.abs(N1(d)) - 0.17
    wall = 205 * np.clip(c / 0.16, -0.4, 1.0)
    top = 235 * np.clip((c - 0.16) / 0.62, 0, 1) * (0.72 + 0.34 * N2(d))
    return wall + top + 11 * N3(d) - 12


V = land.ball(6)[0]
F = height(V)


def slope(d, e=0.012):
    a, b = W.tangent_pair(d)
    g = a * (height(d + a * e) - height(d - a * e)) + b * (height(d + b * e) - height(d - b * e))
    return g / (2 * e)


def stone(w):
    """Every level line is a cliff as tall as the step to the next, with a ledge along the top of it."""
    for j, h in enumerate(LEVELS):
        up = (LEVELS[j + 1] if j + 1 < len(LEVELS) else h + 64) - h
        for run in land.lines(F, h + 1e-3):
            if land.span(run) < 0.16:
                continue
            P = W.resample(run * (G0 + h), 45 if j < 5 else 36)
            for i in range(len(P) - 1):
                m = (P[i] + P[i + 1]) / 2
                d = W.unit(m)
                g = W.unit(P[i + 1] - P[i])
                n = slope(d)
                n = -W.unit(n - g * (n @ g))                      # out of the rock
                side = W.TEAMS[int(np.argmax(ROCK @ d)) % 3]
                L = np.linalg.norm(P[i + 1] - P[i]) * 0.93
                snow = j >= 5
                w.part = "snow" if snow else "cliff"
                w.plate(d * (G0 + h + up * 0.47) - n * 6, W.unit(n + d * 0.22), g, (up * 0.90, 9, L), (W.BLUE if j % 2 else side) if not snow else side if i % 2 else W.BLUE)
                w.part = "ledge"
                back = 13 if j < 3 else 20
                w.plate(d * (G0 + h + up * 0.97) - n * (9 + back), d, g, (2 * back, 6, L * 0.92), side if j % 2 else W.BLUE)
                if i % 23 == 7:
                    w.sow(d * (G0 + h + up + 5) - n * (9 + back), d, (W.LEDGE, W.CLIMB, W.BED)[(i // 23 + j) % 3])


def tops(w):
    """The flat of every terrace, so that the mountains are solid from above."""
    for i, d in enumerate(W.fibonacci(3300) @ H.T):
        h = height(d)
        if h < 4:
            continue
        j = max(q for q, v in enumerate(LEVELS) if h >= v)
        up = (LEVELS[j + 1] if j + 1 < len(LEVELS) else LEVELS[j] + 64) - LEVELS[j]
        s = slope(d)
        steep = np.linalg.norm(s) / (G0 + LEVELS[j])
        if (h - LEVELS[j]) / max(steep, 1e-6) < (54 if j < 3 else 66):
            continue
        side = W.TEAMS[int(np.argmax(ROCK @ d)) % 3]
        w.part = "top"
        w.plate(d * (G0 + LEVELS[j] + up * 0.97), d, W.unit(np.cross(d, s)), (40, 6, 42), (side if i % 2 else W.BLUE) if j >= 5 else side if i % 5 == 0 else W.BLUE)


def falls(w):
    """Where a hanging valley ends: down in three threads, in a cloud of spray at the foot."""
    done = []
    for run in sorted(land.lines(F, LEVELS[3] + 1e-3), key=lambda r: -land.span(r)):
        for i in range(12, len(run) - 12, 31):
            d = run[i]
            if len(done) >= 16 or any(d @ q > 0.955 for q in done):
                continue
            done.append(d)
            n = slope(d)
            n = -W.unit(n - d * (n @ d))
            g = np.cross(d, n)
            hue = W.TEAMS[len(done) % 3]
            foot = d
            for q in range(60):                                  # out from the wall until it is over the water
                if height(W.unit(d + n * 0.004 * q)) < -14:
                    foot = W.unit(d + n * 0.004 * (q + 3))
                    break
            top = d * (G0 + LEVELS[3] + 10) + n * 16
            low = foot * (G0 + 2)
            w.part = "fall"
            for m in range(-1, 2):
                P = [top * (1 - t) + low * t + d * 34 * math.sin(math.pi * t) + g * m * (11 + 7 * t) for t in np.linspace(0, 1, 12)]
                w.rod(np.array(P), 9, 5, 21, hue if m == 0 else W.BLUE, normal=n, fill=0.84)
            w.part = "spray"
            for q in range(9):
                e = math.tau * q / 9
                o = n * math.cos(e) + g * math.sin(e)
                w.plate(low + o * 27 + d * (9 + 8 * (q % 3)), W.unit(o + 0.7 * d), d, (9, 4, 13), hue if q % 2 else W.BLUE)


def water(w):
    """The sea between, in long low swells down the middle of each arm."""
    for i, d in enumerate(W.fibonacci(2500) @ H.T):
        h = height(d)
        if h > -4:
            continue
        s = slope(d)
        s = W.unit(s - d * (s @ d) + 1e-6)
        q = math.sin(h * 0.16)
        w.part = "water"
        w.plate(d * (G0 - 13 + 3 * q), W.unit(d + 0.10 * s * math.cos(h * 0.16)), np.cross(d, s), (24, 5, 27), W.TEAMS[0] if q > 0.72 else W.BLUE)
        if i % 37 == 0:
            w.sow(d * (G0 - 8), d, W.WATER)


def fleet(w):
    """Seven boats, every one with its wake behind it and a sail up."""
    P = []
    for run in sorted(land.lines(N1(V), 0.0), key=lambda r: -land.span(r)):
        for i in range(8, len(run) - 8, 26):
            if len(P) < 9 and all(run[i] @ q[0] < 0.93 for q in P):
                g = run[i + 3] - run[i - 3]
                P.append((run[i], W.unit(g - run[i] * (g @ run[i])), run[max(0, i - 8):i]))
    for k, (d, g, back) in enumerate(P):
        s = np.cross(d, g)
        c = d * (G0 + 6)
        hue = W.TEAMS[k % 3]
        w.part = "boat"
        for z in (1, -1):
            for j in range(3):
                w.plate(c + g * (j - 1) * 21 + s * z * (11 - 4.5 * max(0, j - 1)) + d * (3 + 2 * max(0, j - 1)), W.unit(s * z - 0.4 * d + g * 0.35 * max(0, j - 1)), g, (15, 4, 20), hue)
        w.rod([c + d * 6, c + d * 78], 4, 4, 24, W.BLUE, normal=s, fill=0.95)
        for j in range(4):
            w.plate(c + d * (19 + 16 * j) - g * (17 - 3 * j), s, g, (14.5, 3, 30 - 7 * j), W.TEAMS[(k + 1) % 3] if j % 2 else hue)
            if j < 3:
                w.plate(c + d * (19 + 16 * j) + g * (11 - 2.5 * j), s, g, (14, 3, 16 - 5 * j), W.BLUE)
        w.part = "wake"
        for z in (1, -1):
            for j in range(6):
                w.plate(d * (G0 + 1) - g * (40 + 20 * j) + s * z * (10 + 7.5 * j), d, W.unit(-g + s * z * 0.36), (6, 4, 18), W.TEAMS[1])


def birds(w):
    """Gulls, going round and round over nothing."""
    for k, d in enumerate(W.fibonacci(16) @ H.T):
        a, b = W.tangent_pair(d)
        for j in range(5):
            e = 1.26 * j + k
            c = d * (900 + 34 * math.sin(2.2 * j + k)) + (a * math.cos(e) + b * math.sin(e)) * 88
            g = b * math.cos(e) - a * math.sin(e)
            s = np.cross(W.unit(c), g)
            lift = 0.35 * math.sin(j + k)
            w.part = "gull"
            w.plate(c, W.unit(c), g, (6, 5, 20), W.BLUE)
            for z in (1, -1):
                u = W.unit(s * z + W.unit(c) * (0.35 + lift))
                w.plate(c + u * 14, np.cross(g, u), u, (10, 3, 20), W.TEAMS[k % 3])
                v = W.unit(s * z - W.unit(c) * 0.25)
                w.plate(c + u * 24.5 + v * 11, np.cross(g, v), v, (7, 3, 19), W.TEAMS[k % 3] if j % 2 else W.BLUE)


def build(w):
    falls(w)
    fleet(w)
    birds(w)
    stone(w)
    tops(w)
    water(w)
    land.first(w, "boat", "fall", "spray", "gull", "wake", "snow", "cliff", "ledge", "top", "water")
    room.open_starts(w)


def road(k, up, back, look, fov=84):
    """Over the water, looking down the arm of the sea."""
    run = sorted(land.lines(N1(V), 0.0), key=lambda r: -land.span(r))[0]
    i = int(len(run) * k)
    a, b = run[i], run[min(len(run) - 1, i + back)]
    return {"pos": (a * (G0 + up)).tolist(), "target": (b * (G0 + look)).tolist(), "fov": fov, "up": a.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "road": road(0.15, 95, 16, 60),
    "high": road(0.40, 420, 22, 120),
    "wall": road(0.62, 150, 14, 150),
    "bend": road(0.80, 60, 16, 110, 90),
    "tops": road(0.30, 560, 30, 330),
}
PARTS = {"nucleus": "Twicealongthetop", "membrane": "Icefishing", "cytoplasm": ("Krill", "swell"), "sky": "Fjord"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.9},
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 5), ("Swallow", "Space", 6), ("Ray", "Charge", 4), ("Crane", "Time", 4))]
HIVES = []
