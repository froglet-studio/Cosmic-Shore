"""Are you watching? You were not watching. You were talking. Watch this time.

That was not the one. This is the one.
"""
import math

import numpy as np

import land
import world as W

KEY = "trampolines"
SEED = 1619
NAME = "Mum, Watch This"
DESCRIPTION = "Fourteen giant trampolines are all in use. Over each one a jumper is drawn at six moments of the same jump, up, right over in a somersault and down again, like the pages of a flick book spread out along an arc. Fly up the arc beside them, dive through where they turn over, and pull out just above the bed. The shoes are lined up where they were left."
ORIGIN = {
    "maker": "a bed that somebody was told not to jump on",
    "today": "leaps here belong to animals and to horses on glass (The Old Quarrel, Clean Over)",
    "needs": "one body in the air many times over",
}
H = W.frame([0.52, 0.64, 0.57], [0.84, -0.12, -0.53])
G0 = 456.0
N = 14
SPOTS = W.fibonacci(N) @ H.T
R = 116.0


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 2.05 * k
    f = a * math.cos(t) + b * math.sin(t)
    return d, f, np.cross(d, f)


def bed(w, k):
    d, f, s = axes(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    h = 74.0
    dip = (6, 44, 18)[k % 3]                                     # somebody has just landed on some of them
    w.part = "mat"
    for j, r in enumerate((15, 40, 65, 90)):
        n = max(5, round(math.tau * r / 29))
        z = -dip * (1 - r / 100) ** 1.5
        slope = 1.5 * dip / 100 * (1 - r / 100) ** 0.5
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(d * (G0 + h + z) + o * r, W.unit(d - o * slope), W.unit(np.cross(d, o)), (23.5, 5, math.tau * r / n * 0.95), trim if j == 0 else W.BLUE)
    w.part = "spring"
    for i in range(28):
        e = math.tau * i / 28
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(d * (G0 + h + 1) + o * (R - 5), d, o, (5, 5, 17), trim)
    w.part = "pad"
    for i in range(24):
        e = math.tau * i / 24
        o = f * math.cos(e) + s * math.sin(e)
        w.plate(d * (G0 + h + 3) + o * (R + 19), W.unit(d + o * 0.12), np.cross(d, o), (28, 10, math.tau * (R + 19) / 24 * 0.95), hue if i % 4 else trim)
    w.part = "leg"
    for i in range(6):
        e = math.tau * (i + 0.5) / 6
        o = f * math.cos(e) + s * math.sin(e)
        for j in range(2):
            w.plate(d * (G0 + 10 + 32 * j) + o * (R + 16), o, d, (13, 11, 31), W.BLUE if j else hue)


def jumper(w, c, up, g, k, m, size, tuck):
    """Head, body, and arms and legs that are out or in depending on how brave it is being. up is where the head points."""
    s = np.cross(up, g)
    skin, shirt = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]      # sleeves and trousers go with the shirt
    z = size
    w.part = "jumper"
    w.plate(c, g, up, (30 * z, 17 * z, 40 * z), shirt)
    w.plate(c + up * 36 * z, g, up, (22 * z, 20 * z, 24 * z), skin)
    out = 1 - tuck
    for q in (1, -1):
        v = W.unit(s * q * (0.35 + 0.65 * out) + up * (0.95 * out) + g * 0.9 * tuck - up * 0.5 * tuck)
        w.plate(c + up * 15 * z + s * q * 18 * z + v * 21 * z, W.unit(np.cross(v, np.cross(g, v)) + 1e-6 * g), v, (9 * z, 9 * z, 36 * z), shirt)
        t = W.unit(-up * (0.9 - 0.55 * tuck) + s * q * (0.45 * out + 0.12) + g * 1.1 * tuck)
        p = c - up * 22 * z + s * q * 9 * z
        w.plate(p + t * 19 * z, W.unit(np.cross(t, s)), t, (12 * z, 11 * z, 34 * z), shirt)
        t2 = W.unit(t * (1 - tuck) - up * tuck * 0.9 - g * tuck * 0.55 + t * 0.15)
        w.plate(p + t * 38 * z + t2 * 18 * z, W.unit(np.cross(t2, s)), t2, (11 * z, 10 * z, 32 * z), skin)


def jump(w, k):
    """The same person six times. The gaps are even in time, so they crowd together at the top."""
    d, f, s = axes(k)
    high = 345.0 + 40 * ((k * 5) % 4)
    span = 84.0
    turns = (1, 2, 1, 0)[k % 4]
    n = 6
    z = 1.55
    foot = 74 + 100
    for i in range(n):
        t = i / (n - 1)
        x = 2 * t - 1
        h = foot + high * (1 - x * x)
        tip = math.tau * turns * (t - math.sin(math.tau * t) / math.tau * 0.9)
        wide = span * (1.0 + 2.1 * (1 - x * x))                 # leaning out, so that the way up is not the way down
        c = d * (G0 + h) + f * x * wide
        up = d * math.cos(tip) + f * math.sin(tip)
        g = np.cross(s, up)
        tuck = (1 - x * x) ** 2 if turns else 0.0
        jumper(w, c, up, g, k, i, z, 0.85 * tuck)


def shoes(w):
    """In pairs, except one."""
    for k in range(N):
        d0, f, s = axes(k)
        for i in range(5):
            for q in (1, -1):
                if k == 6 and i == 3 and q == 1:
                    continue
                e = 0.19 * (i - 2)
                o = f * math.cos(e) + s * math.sin(e)
                d = W.unit(d0 * G0 + o * 186 + np.cross(d0, o) * 8.5 * q)
                g = W.unit(o - d * (o @ d))
                x = np.cross(d, g)
                c = d * (G0 - 6)
                hue = W.TEAMS[(k + i) % 3]
                w.part = "shoe"
                w.plate(c + d * 3, d, g, (14, 5, 36), W.BLUE)
                w.plate(c + d * 10 + g * 7, W.unit(d + g * 0.35), g, (13, 7, 20), hue)
                w.plate(c + d * 15 - g * 10, x, d, (15, 12, 18), hue)


def watchers(w):
    """Somebody on a bench who says that yes, she saw."""
    n = 0
    for d in W.fibonacci(90) @ H.T:
        c = np.sort(np.arccos(np.clip(SPOTS @ d, -1, 1)))
        if c[0] * G0 < 245 or n >= 9:
            continue
        k = int(np.argmax(SPOTS @ d))
        f = W.unit(SPOTS[k] - d * (SPOTS[k] @ d))
        s = np.cross(d, f)
        m = d * (G0 - 8)
        w.part = "bench"
        for q in (-1, 0, 1):
            w.plate(m + d * 28 + s * 38 * q, d, s, (30, 6, 36), W.TEAMS[(n + 1) % 3])
            w.plate(m + d * 52 - f * 17 + s * 38 * q, W.unit(f + d * 0.2), s, (26, 6, 36), W.TEAMS[(n + 1) % 3])
        for q in (1, -1):
            w.plate(m + d * 12 + s * 40 * q, s, d, (26, 8, 25), W.BLUE)
        w.part = "mum"
        c = m + d * 65 + f * 4 + s * (20 if n % 2 else -20)
        w.plate(c, f, d, (32, 20, 44), W.TEAMS[n % 3])
        w.plate(c + d * 37, f, d, (21, 20, 23), W.TEAMS[(n + 2) % 3])
        for q in (1, -1):
            w.plate(c - d * 23 + f * 18 + s * 9 * q, d, f, (13, 12, 32), W.BLUE)
            w.plate(c - d * 42 + f * 36 + s * 9 * q, f, d, (11, 11, 30), W.TEAMS[(n + 2) % 3])
        w.plate(c + d * 24 + s * 26 + f * 5, f, W.unit(d + s * 0.45), (9, 9, 40), W.TEAMS[(n + 2) % 3])
        n += 1


def ground(w):
    """Grass, worn bare in rings."""
    for i, d in enumerate(W.fibonacci(2000) @ H.T):
        c = np.arccos(np.clip(SPOTS @ d, -1, 1)) * G0
        k = int(np.argmin(c))
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        worn = 150 < c[k] < 208
        w.part = "grass"
        w.plate(d * (G0 - (16 if worn else 20)), d, t, (26, 6, 30), W.TEAMS[k % 3] if worn else W.BLUE)
        if c[k] > 220 and i % 7 == 0:
            w.sow(d * (G0 - 10), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 7) % 3])


def build(w):
    for k in range(N):
        jump(w, k)
        bed(w, k)
    shoes(w)
    watchers(w)
    ground(w)
    land.first(w, "jumper", "mum", "shoe", "mat", "pad", "spring", "bench", "leg", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def side(k, far, h, th, on=0.0, fov=84):
    d, f, s = axes(k)
    return look(d * (G0 + h) + s * far + f * on, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "jump": side(4, 470, 330, 300),
    "twice": side(1, 480, 360, 310, 60),
    "top": side(6, 230, 620, 330, 60, 90),
    "low": side(9, 300, 70, 250, 190, 96),
    "shoes": look(SPOTS[6] * (G0 + 110) + axes(6)[1] * 360, SPOTS[6] * (G0 + 40) + axes(6)[1] * 120, 82, SPOTS[6]),
}
PARTS = {"nucleus": "Parasols", "membrane": "Watchers", "cytoplasm": ("Playroom", "clumps"), "sky": "Moonrise"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Blowball", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 6), ("Jerboa", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4))]
HIVES = []
