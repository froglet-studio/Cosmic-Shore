"""Fifteen weights let go together, and every one keeps its own time.

The long ones are slow. Each is cut so that in one minute it swings exactly once more than its longer neighbour, and so they fall out of step in an orderly way:
first a wave, then a snake, then two lines passing through each other, then something you would swear was chaos. At the end of the minute, all together again.
"""
import math

import numpy as np

import land
import world as W

KEY = "pendulums"
SEED = 1399
NAME = "All Together in a Minute"
DESCRIPTION = "Seven long frames each hold fifteen weights on strings, from long to short, all let go at the same moment. Each frame shows a different second of the same minute. Fly down the row while it is a snake, between the two lines while it is a pair, and under the last one, where they have all come home together."
ORIGIN = {
    "maker": "a row of hanging pods that nothing drives, all let go by one gust",
    "today": "one great pendulum, or things that turn (Clockwork)",
    "needs": "a pattern made only of being slightly late",
}
H = W.frame([0.53, 0.60, 0.60], [0.8, -0.6, 0.0])
G0 = 456.0
N, SLOW, SWING = 15, 20, 0.62                                    # weights, swings of the longest in a minute, how far they were pulled
WHEN = (0.035, 1 / 4, 0.115, 1 / 2, 1 / 3, 0.43, 0.985)          # which part of the minute each frame shows
LONG = 455.0
TOP = 1088.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(7)]


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.3 + 1.9 * k
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def hung(k, i):
    """The place it hangs from, which way is down there, and which way it swings. The beam bends with the sky."""
    d, x, y = axes(k)
    e = (i - (N - 1) / 2) * 42.0 / TOP
    n = d * math.cos(e) + x * math.sin(e)
    return n * TOP, -n, y


def angle(i, t):
    return SWING * math.cos(math.tau * (SLOW + i) * t)


def length(i):
    return LONG * (SLOW / (SLOW + i)) ** 2


def bob(w, k, i, t, team):
    p, dn, y = hung(k, i)
    q = angle(i, t)
    u = dn * math.cos(q) + y * math.sin(q)
    s = np.cross(dn, y)
    c = p + u * length(i)
    v = np.cross(s, u)
    r = 20.0
    w.part = "bob"
    for j, (h, wide, tilt) in enumerate(((-0.72, 0.70, -0.75), (0.0, 1.0, 0.0), (0.72, 0.70, 0.75))):
        n = 6
        for z in range(n):
            e = math.tau * (z + 0.5 * (j % 2)) / n
            o = s * math.cos(e) + v * math.sin(e)
            m = W.unit(o * math.cos(tilt) + u * math.sin(tilt))
            w.plate(c + u * h * r + o * r * wide, m, np.cross(u, o), (15.5, 5, math.tau * r * wide / n * 0.80), W.BLUE if j == 1 and z % 3 == 0 else team)
    w.plate(c + u * r * 1.15, u, s, (12, 5, 12), team)
    w.part = "string"                                            # two strings each, so that it can only swing one way
    for z in (1, -1):
        a = p + y * z * 26
        b = c - u * (r * 1.1)
        L = np.linalg.norm(b - a)
        g = (b - a) / L
        m = max(1, round(L / 40))
        for h in range(m):
            w.plate(a + g * L * (h + 0.5) / m, s, g, (3.2, 3.2, L / m * 0.93), W.BLUE)
    return c


def frame(w, k):
    d, x, y = axes(k)
    t = WHEN[k]
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    C = [bob(w, k, i, t, team[0] if i % 2 else team[1]) for i in range(N)]
    # the shape they make at this moment, drawn through them for a little way, and where each has just been
    w.part = "trail"
    for i in range(N):
        p, dn, yy = hung(k, i)
        for z in range(1, 5):
            q = angle(i, t - z * 0.0021 * SLOW / (SLOW + i) * 2.1)
            q0 = angle(i, t)
            if abs(q - q0) * length(i) < 24:
                continue
            u = dn * math.cos(q) + yy * math.sin(q)
            w.plate(p + u * length(i), np.cross(np.cross(dn, yy), u), np.cross(dn, yy), (15 - 2.4 * z, 3, 18 - 3 * z), team[2])
    w.part = "beam"
    M = 21
    for z in (1, -1):
        for i in range(M):
            e = ((i + 0.5) / M - 0.5) * (N + 1.6) * 42.0 / TOP
            n = d * math.cos(e) + x * math.sin(e)
            g = x * math.cos(e) - d * math.sin(e)
            w.plate(n * (TOP + 5) + y * z * 28, n, g, (13, 12, (N + 1.6) * 42 / M * 0.94), team[2] if i % 5 == 0 else W.BLUE)
    for f in (-1, 1):                                            # at each end, two legs and a foot, all the way down to the ball
        e = f * (N + 2.6) * 21.0 / TOP
        n = d * math.cos(e) + x * math.sin(e)
        g = np.cross(n, y)
        w.plate(n * (TOP + 5), n, y, (22, 14, 92), team[2])
        for z in (1, -1):
            a, b = n * (TOP - 8) + y * z * 34, W.unit(n + y * z * 0.36) * (G0 + 2)
            L = np.linalg.norm(b - a)
            h = (b - a) / L
            m = round(L / 40)
            for i in range(m):
                w.plate(a + h * L * (i + 0.5) / m, g, h, (14, 12, L / m * 0.94), team[2] if i % 4 == 1 else W.BLUE)
            w.plate(b, W.unit(b), y, (38, 9, 46), team[2])
        for h in (0.30, 0.55, 0.78):
            a, b = n * (TOP - 8), n * (G0 + 2)
            r = TOP - 8 - h * (TOP - G0)
            wide = 34 + h * (0.36 * G0 - 34)
            m = max(1, round(2 * wide / 40))
            for i in range(m):
                w.plate(n * r + y * (2 * wide * ((i + 0.5) / m - 0.5)), n, y, (9, 9, max(6, (2 * wide - 18) / m * 0.92)), team[1])


def clocks(w):
    """The minute itself, laid out on the ground under each row: sixty marks, and the one it is now standing up."""
    for k in range(7):
        d, x, y = axes(k)
        R = 118.0
        w.part = "clock"
        for i in range(60):
            e = math.tau * i / 60
            n = W.unit(d * G0 + (x * math.sin(e) + y * math.cos(e)) * R)
            o = W.unit(x * math.sin(e) + y * math.cos(e))
            now = abs((i / 60 - WHEN[k] + 0.5) % 1 - 0.5) < 0.5 / 60
            big = i % 5 == 0
            w.plate(n * (G0 + (28 if now else 2)), n, o, (6 if big else 4, 58 if now else 7, 26 if big or now else 13), W.TEAMS[k % 3] if big or now else W.BLUE)


def ground(w):
    """Sand under the weights, with the lines a weight draws when it is left to itself: long loops that fill a leaf."""
    for i, d in enumerate(W.fibonacci(2300) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        c, x, y = axes(k)
        u, v = (d @ x) * G0, (d @ y) * G0
        q = math.hypot(u, v)
        w.part = "sand"
        if q < 92:
            w.plate(d * (G0 - 14), d, W.unit(x - d * (x @ d)), (25, 5, 28), W.BLUE)
            continue
        ring = math.sin((abs(u) ** 1.6 + (1.25 * abs(v)) ** 1.6) ** (1 / 1.6) / 17.0)
        t = W.unit(np.cross(c, d))
        w.plate(d * (G0 - 15 + 5 * (ring > 0.55)), d, t, (25, 6, 28), W.TEAMS[(k + 1) % 3] if ring > 0.62 else W.BLUE)
        if i % 41 == 0 and q > 160:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def build(w):
    for k in range(7):
        frame(w, k)
    clocks(w)
    ground(w)
    land.first(w, "bob", "string", "trail", "beam", "clock", "sand")


def by(k, u, v, h, look=760, lu=0, fov=82):
    d, x, y = axes(k)
    return {"pos": (d * h + x * u + y * v).tolist(), "target": (d * look + x * lu).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wave": by(0, -120, 430, 820),
    "pair": by(1, 420, 40, 800, 780, 0, 88),
    "snake": by(2, -430, 60, 830, 780, 0, 88),
    "three": by(4, 400, 60, 720, 800, 0, 88),
    "under": by(3, -60, 60, 560, 900, 60, 96),
    "home": by(6, -150, 420, 800),
}
PARTS = {"nucleus": "Clocks", "membrane": "Runningout", "cytoplasm": ("Horology", "streams"), "sky": "Stillgoing"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Firefly", "Charge", 5), ("Jerboa", "Mass", 4), ("Silkmoth", "Space", 4))]
HIVES = []
