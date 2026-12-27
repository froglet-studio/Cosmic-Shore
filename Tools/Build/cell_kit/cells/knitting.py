"""One thread, and it is only loops.

There are no knots in it anywhere. Each loop is held up by the one above and holds down the one below, and the only thing in the whole garment that stops it all
from coming undone is the last row, and the only thing holding the last row is a stick.
"""
import math

import numpy as np

import land
import world as W

KEY = "knitting"
SEED = 1447
NAME = "Drop One, Start Again"
DESCRIPTION = "Something is being knitted round the world, and every stitch is a loop big enough to fly through. Weave in and out along a row, or find where a stitch has been dropped and go straight up the ladder it left. The needles are still in, and the wool runs off to a ball the size of a hill."
ORIGIN = {
    "maker": "a spinner that never cuts its thread",
    "today": "cloth here is woven, over and under (The Loom)",
    "needs": "a cloth that is one long line and can be undone by pulling it",
}
H = W.frame([0.44, 0.76, 0.48], [0.9, -0.3, -0.35])
G0 = 456.0
R = 830.0
COLS, ROWS = 36, 10                                              # stitches in a round, and rounds
PITCH = 104.0
DROP = (9, 4)                                                    # which column has been dropped, and how many rows it ran down
STRIPES = (0, 0, 1, 1, 0, 2, 2, 0, 1, 1)
UP = H[:, 1]


def at(col, lat, out):
    """A place on the garment: which stitch round, how far up, how far off the cloth."""
    e = math.tau * col / COLS
    q = lat / R
    return (UP * math.sin(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q)) * (R + out)


def stitch(col, row, t):
    """One loop: up, over and down, wider at the head than at the neck. The head and the feet are at the front and the legs behind."""
    lat = (row - (ROWS - 1) / 2) * PITCH
    return at(col + t / math.tau + 0.170 * math.sin(2 * t), lat - math.cos(t) * PITCH * 0.80, 17.0 * math.cos(2 * t))


def strand(w, P, team, r=7.5, size=26.0, part="wool"):
    """One thick thread."""
    P = W.resample(np.array(P), size)
    w.part = part
    for i in range(len(P) - 1):
        g = W.unit(P[i + 1] - P[i])
        m = (P[i] + P[i + 1]) / 2
        n = W.unit(m - g * (m @ g))
        L = np.linalg.norm(P[i + 1] - P[i])
        w.plate(m, n, g, (2 * r, 1.5 * r, L * 0.93), team(i) if callable(team) else team)


def cloth(w):
    for row in range(ROWS):
        run = []

        def flush():
            if len(run) > 3:
                hue = STRIPES[row]
                strand(w, run, lambda i: W.BLUE if i % 9 == 4 else W.TEAMS[hue], part="wool")
            run.clear()
        for col in range(COLS):
            if row >= ROWS - DROP[1] and col == DROP[0]:         # where the loop ran down, only a straight rung is left
                lat = (row - (ROWS - 1) / 2) * PITCH
                for t in np.linspace(0, 1, 10):
                    run.append(at(col + t, lat - PITCH * 0.80 * (1 - 0.12 * math.sin(math.pi * t)), 17.0))
                continue
            for t in np.linspace(0, math.tau, 48, endpoint=False):
                run.append(stitch(col, row, t))
        flush()


def stick(w, a, b, r, hue, tip):
    """A needle: six long flats, a point, and a knob at the other end so that nothing falls off."""
    g = W.unit(b - a)
    L = np.linalg.norm(b - a)
    x, y = W.tangent_pair(g)
    n = max(1, round(L / 40))
    w.part = "needle"
    for i in range(n):
        for z in range(6):
            e = math.tau * z / 6
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(a + g * L * (i + 0.5) / n + o * r, o, g, (r * 0.98, 4, L / n * 0.95), hue if i % 4 else W.BLUE)
    for j in range(3):
        w.plate(b + g * (11 + 19 * j), x, g, ((r * 1.5) * (1 - 0.3 * j), (r * 1.5) * (1 - 0.3 * j), 17), tip)
    for z in range(9):
        e = math.tau * z / 9
        o = x * math.cos(e) + y * math.sin(e)
        w.plate(a - g * 12 + o * 25, o, g, (16, 6, 25), tip)
        w.plate(a - g * 27 + o * 13, g, o, (8, 5, 15), tip)


def needles(w):
    """Four of them, in a square, as for a sock, each laid through a quarter of the last row."""
    lat = (ROWS - 0.5 - (ROWS - 1) / 2) * PITCH + PITCH * 0.10
    for k in range(4):
        c0, c1 = COLS * k / 4 + 0.6, COLS * (k + 1) / 4 - 0.6
        a, b = at(c0 - 0.5, lat, 0), at(c1 + 0.4, lat, 0)
        m = at((c0 + c1) / 2, lat, 0)
        g = W.unit(b - a)
        lift = UP * (30 if k % 2 else 0)
        c = (a + b) / 2 * 1.0 + W.unit(m - UP * (m @ UP)) * 84 + lift + UP * 14
        half = np.linalg.norm(b - a) / 2
        stick(w, c - g * (half + 20), c + g * (half + 10), 12.0, W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3])


BALL = W.unit(-UP + 0.5 * H[:, 0]) * 880


def ball(w):
    """The rest of it, wound in great circles, every layer across the last, and the thread that goes up to the work."""
    rng = np.random.default_rng(SEED)
    for i in range(15):
        z = W.unit(rng.normal(size=3))
        a, b = W.tangent_pair(z)
        r = 128 + 3.4 * i
        off = rng.uniform(-0.75, 0.75)
        rr = r * math.cos(off)
        n = max(8, int(math.tau * rr / 28))
        w.part = "ball"
        for j in range(n):
            e = math.tau * j / n
            o = (a * math.cos(e) + b * math.sin(e)) * math.cos(off) + z * math.sin(off)
            p = BALL + o * r
            if 474 < np.linalg.norm(p) < 1160:
                w.plate(p, o, a * -math.sin(e) + b * math.cos(e), (15, 6, math.tau * rr / n * 0.92), W.TEAMS[i % 3] if i % 4 else W.BLUE)
    a = BALL + W.unit(H[:, 0] - 0.2 * UP) * 178
    end = at(0.2, -(ROWS - 1) / 2 * PITCH - PITCH * 0.80, 17)
    P = []
    for f in np.linspace(0, 1, 90):
        p = a * (1 - f) + end * f
        P.append(W.unit(p) * (np.linalg.norm(a) * (1 - f) + R * f + 110 * math.sin(math.pi * f)) + H[:, 2] * 85 * math.sin(math.tau * 1.5 * f) * math.sin(math.pi * f))
    strand(w, P, lambda i: W.BLUE if i % 9 == 4 else W.TEAMS[0], part="thread")


def scissors(w):
    """On the other side, lying open: two loops for a hand, and two blades. Nobody has used them yet."""
    c = W.unit(-UP - 0.75 * H[:, 0] + 0.15 * H[:, 2])
    x, y = W.tangent_pair(c)
    p0 = c * 830
    for z in (1, -1):
        g = W.unit(x * math.cos(0.36) + y * z * math.sin(0.36))
        s = np.cross(c, g)
        w.part = "scissors"
        lift = c * z * 7
        for i in range(8):
            w.plate(p0 + lift + g * (16 + 27 * i) + s * z * 5, c, g, (30 - 3.1 * i, 6, 25.5), W.BLUE if i % 4 else W.TEAMS[1])
        w.plate(p0 + lift - g * 34, c, g, (17, 9, 64), W.TEAMS[2])
        m = p0 + lift - g * 118 - s * z * 6
        for i in range(14):
            e = math.tau * i / 14
            o = g * math.cos(e) * 1.25 + s * math.sin(e)
            t = W.unit(-g * math.sin(e) * 1.25 + s * math.cos(e))
            w.plate(m + o * 42, W.unit(np.cross(t, c)), t, (13, 13, 20), W.TEAMS[2])
    for i in range(8):
        e = math.tau * i / 8
        o = x * math.cos(e) + y * math.sin(e)
        w.plate(p0 + o * 9, o, c, (7, 4, 32), W.TEAMS[0])


def ground(w):
    """The pattern to follow, squared paper with one stitch to a square: a zigzag, a row of hearts, a zigzag."""
    for i, d in enumerate(W.fibonacci(2300) @ H.T):
        lat = math.asin(max(-1, min(1, d @ UP)))
        e = math.atan2(d @ H[:, 2], d @ H[:, 0]) / math.tau + 0.5
        t = np.cross(UP, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        u, v = (e * 10) % 1 * 11 - 5.5, lat * G0 / 27            # ten repeats, eleven squares wide
        on = False
        a = abs(u)
        if abs(v) < 5:                                           # a heart
            on = a < 4.6 and v > -4.2 + a * 0.95 and v < (3.6 if 0.9 < a < 3.7 else 2.3)
        elif 6.5 < abs(v) < 12.5:
            on = abs((abs(v) - 9.5) - (a - 2.75) * 0.9) < 1.05
        w.part = "chart"
        w.plate(d * (G0 - 14 + (5 if on else 0)), d, t, (25, 6, 28), W.TEAMS[0 if abs(v) < 5 else 1 if v > 0 else 2] if on else W.BLUE)
        if i % 43 == 0:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 43) % 3])


def build(w):
    cloth(w)
    needles(w)
    ball(w)
    scissors(w)
    ground(w)
    land.first(w, "scissors", "wool", "thread", "needle", "ball", "chart")


def look(p, t, fov=82):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": UP.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "cloth": look(at(4, 60, 290), at(5.5, 0, 0)),
    "inside": look(at(20, -40, -230), at(23, 60, 0), 92),
    "ladder": look(at(DROP[0] + 0.5, 60, 250), at(DROP[0] + 0.5, 330, 0), 84),
    "needles": look(at(1, 760, 160), at(5, 470, 0), 86),
    "ball": look(BALL + H[:, 0] * 400 + H[:, 2] * 130 + UP * 120, BALL, 78),
}
PARTS = {"nucleus": "Reels", "membrane": "Workbasket", "cytoplasm": ("Haberdashery", "streams"), "sky": "Patchwork"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 4), ("Silkmoth", "Space", 6), ("Firefly", "Charge", 5), ("Swallow", "Time", 4))]
HIVES = []
