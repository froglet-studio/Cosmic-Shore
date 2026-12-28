"""It comes back because it never stopped turning.

Thrown down, it falls and spins up, and at the bottom of the string it has all its fall stored in going round. If the string is tied, it climbs. If the string
is only looped, it stays there, asleep, and while it is asleep you can do anything you like with the string.
"""
import math

import numpy as np

import land
import world as W

KEY = "yoyos"
SEED = 1367
NAME = "Asleep on Its String"
DESCRIPTION = "Nine giant yo-yos hang from ten giant hands, every one caught halfway through a trick. One rocks in its cradle, one walks along the ground, one goes round the world. Follow a string down from the finger, through the gap between the two halves, and out the other side."
ORIGIN = {
    "maker": "a climber that lets itself down on a thread, and spins so as to have something to come back up with",
    "today": "strings here are plucked or walked on (Cat's Cradle, Spans)",
    "needs": "a wheel with a gap down the middle wide enough to fly",
}
H = W.frame([0.55, 0.58, 0.60], [0.9, -0.2, -0.4])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(8)]
RY = 94.0                                                        # radius of a yo-yo
GAP = 23.0                                                       # half the slot


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.5 + 2.1 * k
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)                                  # up, across (the plane the string lies in), and the axle


def yoyo(w, c, ax, up, k, r=RY):
    """Two halves, each a rim, a dished face with a painted star, and a cap, on one short axle."""
    a = W.unit(up - ax * (up @ ax))
    b = np.cross(ax, a)
    hue, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    for s in (1, -1):
        for rad, off, wide, thick, team, tilt in ((r, GAP + 16, 30, 11, hue, 0.0), (r * 0.80, GAP + 32, 25, 8, W.BLUE, 1.0), (r * 0.50, GAP + 38, 24, 8, other, 1.25), (r * 0.22, GAP + 41, 17, 10, third, 1.45)):
            n = max(6, int(math.tau * rad / 27))
            w.part = "yoyo"
            for i in range(n):
                e = math.tau * i / n
                o = a * math.cos(e) + b * math.sin(e)
                t = np.cross(ax, o)
                norm = W.unit(o * math.cos(tilt) + ax * s * math.sin(tilt))
                star = team is W.BLUE and int(5 * e / math.tau * 2) % 2 == 0
                w.plate(c + ax * s * off + o * rad, norm, t, (wide, thick, (math.tau * rad / n - (0 if tilt == 0 else wide * 0.45 * math.tau / n)) * 0.94), third if star else team)
        n = int(math.tau * r * 0.72 / 27)
        for i in range(n):                                       # the inside wall of the slot
            e = math.tau * i / n
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + ax * s * (GAP + 5) + o * r * 0.74, ax * s, np.cross(ax, o), (27, 6, math.tau * r * 0.72 / n * 0.86), W.BLUE if i % 2 else hue)
    w.part = "axle"
    for i in range(6):
        e = math.tau * i / 6
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * 11, o, ax, (11, 4, 2 * GAP + 4), third)


def string(w, P, k, closed=False):
    w.part = "string"
    P = np.array(P)
    m = P.mean(0)
    w.rod(W.resample(P, 23), 7, 7, 23, W.TEAMS[(k + 2) % 3], normal=W.unit(np.cross(P[len(P) // 2] - P[0], P[-1] - m) + 1e-6 * SPOTS[k % 8]), fill=0.95)


def hand(w, c, d, x, y, k, spread=0.35, point=None):
    """A hand held out flat with the palm down: four fingers, a thumb, a cuff, and a loop on the middle finger."""
    team, cuff = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "hand"
    for i in range(3):
        for j in (-1, 0, 1):
            w.plate(c - x * (16 + 25 * i) + y * j * 22, d, x, (20, 22, 24), team)
    for i, l in enumerate((3, 4, 4, 3)):
        v = (i - 1.5) * 17
        g = W.unit(x + y * (i - 1.5) * spread * 0.55)
        p = c + y * v
        for j in range(l):
            t = 0.30 * j
            u = W.unit(g * math.cos(t) - d * math.sin(t))
            q = p + u * 12
            w.plate(q, np.cross(y, u), u, (13.5, 13, 21), team)
            p = p + u * 23
    g = W.unit(x * 0.6 + y * 1.0)
    for j in range(2):
        w.plate(c - x * 34 + y * 38 + g * (6 + 23 * j), d, g, (14, 14, 21), team)
    w.part = "cuff"
    for i in range(12):
        e = math.tau * i / 12
        o = d * math.cos(e) * 0.72 + y * math.sin(e)
        w.plate(c - x * 90 + o * 42, W.unit(d * math.cos(e) + y * math.sin(e)), x, (19, 7, 27), cuff)
        w.plate(c - x * 119 + o * 45, W.unit(d * math.cos(e) + y * math.sin(e)), x, (21, 7, 26), W.BLUE if i % 2 else cuff)


def arc(c, a, b, r, t0, t1, n=40):
    return [c + (a * math.cos(t) + b * math.sin(t)) * r for t in np.linspace(t0, t1, n)]


def tip(c, d, x):
    return c + x * 52 - d * 20


def trick(w, k):
    d, x, y = axes(k)
    if k == 0:                                                   # the sleeper: down, and staying there
        c = d * 1065 - x * 40
        t = tip(c, d, x)
        q = d * 700 + x * 12
        hand(w, c, d, x, y, k)
        string(w, [t, q + d * 12], k)
        yoyo(w, q, y, d, k, RY * 1.12)
        for r in (128, 156):                                     # still turning: marks of it in the air
            for s in range(3):
                e = math.tau * s / 3 + r
                w.part = "turn"
                w.rod(arc(q, d, x, r, e, e + 1.0), 5, 8, 22, W.TEAMS[(s + k) % 3], normal=y, fill=0.7)
    elif k == 1:                                                 # rock the baby: a triangle of string, and the yo-yo swinging in it
        c = d * 1070
        q = d * 800 + x * 34
        hand(w, c - x * 40, d, x, y, k)
        l, r, low = d * 960 - x * 135, d * 960 + x * 135, d * 670
        t = tip(c - x * 40, d, x)
        string(w, [t, d * 985 + x * 8], k)
        string(w, [d * 975, l], k)
        string(w, [d * 975, r], k)
        string(w, [l, low - x * 16], k)
        string(w, [r, low + x * 16], k)
        string(w, [d * 975, q + d * 16], k + 1)
        yoyo(w, q, y, d, k, RY * 0.95)
        for s in (1, -1):                                        # where it has just been
            w.part = "turn"
            w.rod(arc(d * 975, -d, x * s, 262, 0.10, 0.42), 5, 9, 22, W.TEAMS[(k + 1) % 3], normal=y, fill=0.6)
    elif k == 2:                                                 # walk the dog: along the ground, leaving a track
        g = W.unit(d * math.cos(0.12) + x * math.sin(0.12))
        q = g * (G0 + RY + 6)
        hand(w, d * 860 - x * 170, d, x, y, k)
        string(w, [tip(d * 860 - x * 170, d, x), q + W.unit(d - x * 0.5) * 13], k)
        yoyo(w, q, y, d, k)
        w.part = "track"
        for i in range(1, 12):
            e = 0.12 - 0.075 * i
            u = d * math.cos(e) + x * math.sin(e)
            for s in (1, -1):
                w.plate(u * (G0 + 2) + y * s * (GAP + 16), u, np.cross(y, u), (15, 6, 24), W.TEAMS[(k + (i % 2)) % 3])
    elif k == 3:                                                 # round the world: one whole turn, and the path of it
        c = d * 800
        hand(w, c, d, x, y, k)
        t = tip(c, d, x)
        R = 235
        e = 0.7
        q = t + (d * math.sin(e) + x * math.cos(e)) * R
        string(w, [t, q], k)
        yoyo(w, q, y, W.unit(t - q), k, RY * 0.92)
        w.part = "turn"
        for v in (GAP + 16, -GAP - 16):
            w.rod([p + y * v for p in arc(t, x, d, R + 6, e + 0.42, math.tau + e - 0.42, 110)], 9, 7, 24, W.TEAMS[(k + (v > 0)) % 3], normal=y, fill=0.72)
    elif k == 4:                                                 # the brain twister, or anyway a star of string
        c = d * 1075
        hand(w, c, d, x, y, k)
        m = d * 820
        P = [m + (d * math.cos(math.tau * i / 5) + x * math.sin(math.tau * i / 5)) * 150 for i in range(5)]
        for i in range(5):
            f = y * (9 if i % 2 else -9)
            string(w, [P[i] + f, P[(i + 2) % 5] + f], k + (i % 2))
        string(w, [tip(c, d, x), P[0]], k)
        q = d * 610
        string(w, [(P[2] + P[3]) / 2, q + d * 14], k)
        yoyo(w, q, y, d, k, RY * 0.90)
    elif k == 5:                                                 # loop the loop: two hands, two of them, out and back
        for s in (1, -1):
            c = d * 880 + y * s * 105 - x * 110
            hand(w, c, d, x, y * s, k + (s > 0))
            t = tip(c, d, x)
            e = 0.65 if s > 0 else -0.75
            q = t + (x * math.cos(e) + d * math.sin(e)) * 205
            string(w, [t, q - W.unit(q - t) * 13], k)
            yoyo(w, q, y, W.unit(t - q), k + (s > 0), RY * 0.80)
            w.part = "turn"
            w.rod(arc(t + x * 120 + d * 10, x, d, 150, e + 0.6 * s, e + 3.9 * s, 60), 6, 8, 23, W.TEAMS[(k + (s > 0)) % 3], normal=y, fill=0.6)
    elif k == 6:                                                 # the climb: wound up most of the way, string in a spiral about the axle
        c = d * 1080
        hand(w, c, d, x, y, k)
        q = d * 850 + x * 20
        P = [q + (d * math.cos(t) + x * math.sin(t)) * (14 + 5.6 * t) for t in np.linspace(0, 9.6, 90)]
        string(w, P, k)
        string(w, [tip(c, d, x), q + x * 62 + d * 40], k)
        yoyo(w, q, y, d, k, RY * 1.18)
        for i in range(4):                                       # and all the places it was on the way up
            u = d * (760 - 62 * i) + x * 20
            w.part = "turn"
            for s in (1, -1):
                w.rod(arc(u + y * s * (GAP + 14), d, x, 78, 1.9, 4.4, 24), 6, 6, 22, W.TEAMS[(k + i) % 3], normal=y, fill=0.6)
    else:                                                        # the tower: string held up in both hands, and it stands at the foot
        l, r = d * 1010 - x * 150, d * 1010 + x * 150
        hand(w, l, d, x, y, k)
        hand(w, r + x * 40, d, -x, y, k + 1)
        q = d * 640
        a1, a2 = tip(l, d, x), tip(r + x * 40, d, -x)
        for s in (1, -1):
            string(w, [a1 + y * s * 8, d * 830 + x * s * 26 + y * s * 8, q + x * s * 12 + d * 10], k)
            string(w, [a2 + y * s * 8, d * 830 - x * s * 40 + y * s * 24, q - x * s * 30 + y * s * 9 + d * 60], k + 1)
        yoyo(w, q, y, d, k, RY * 1.05)


def ground(w):
    """The floor of the hall, in rings of light, one round each player."""
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        ring = int(q / 28)
        w.part = "light" if ring in (3, 4, 7) else "floor"
        w.plate(d * (G0 - 14 - (4 if ring in (5, 6) else 0)), d, t, (25, 6, 28), W.TEAMS[(k + (ring == 7)) % 3] if w.part == "light" else W.BLUE)
        if i % 43 == 0:
            w.sow(d * (G0 - 7), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 43) % 3])


def build(w):
    for k in range(8):
        trick(w, k)
    ground(w)
    land.first(w, "axle", "string", "yoyo", "hand", "cuff", "turn", "track", "light", "floor")


def by(k, u, v, h, look=800, lx=0, fov=80):
    d, x, y = axes(k)
    return {"pos": (d * h + x * u + y * v).tolist(), "target": (d * look + x * lx).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "sleeper": by(0, -120, 340, 760, 800),
    "baby": by(1, 40, 420, 850, 850),
    "dog": by(2, 330, 300, 640, 600, -40),
    "world": by(3, 60, 480, 860, 830, 40),
    "star": by(4, 90, 400, 800, 800),
}
PARTS = {"nucleus": "Orrery", "membrane": "Hehasgotthebottom", "cytoplasm": ("Pirouette", "streams"), "sky": "Neitherletgo"}
FLORA = [
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 4), ("Firefly", "Charge", 6), ("Swallow", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
