"""She has found the one note that it can't help, and it is a very good glass.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thatwasawedding"
SEED = 2765
NAME = "That Was One of a Set"
DESCRIPTION = "Everything has a note. If you flick a glass it will tell you what it is, and it is always the same. So somebody with a big chest sings it that note back. The glass shakes a little. She sings it again before it has stopped, and it shakes a little more, and every time she is just in time to give it another small push, like a child on a swing. The rim goes long this way, and then it goes long that way. You could not see it. Nothing else on the table minds at all. A glass can bend only so far, and she has plenty of breath. It was one of a set."
SUBJECT = "Resonance, an opera singer breaking a wine glass by singing its own note, the rim bending in standing waves."
ORIGIN = {
    "maker": "a lady from Milan, who was only showing somebody",
    "today": "there are five left",
    "needs": "a dustpan",
}
VOICE, LADY, WINE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
HER = np.array([-640.0, -640.0, -420.0])
BREAK = W.unit([0.50, 0.12, -0.86])


def bowl(f, t):
    """A place on the glass: f round it, t up it, 0 at the stem and 1 at the rim. It is long one way at the top, then it will be long the other."""
    r = 640 * math.sin(math.pi * (0.03 + 0.60 * t)) ** 0.72
    r *= 1 + 0.17 * t ** 2 * math.cos(2 * (f + 0.5))
    return np.array([math.cos(f) * r + 60, -640 + 1060 * t, math.sin(f) * r + 60])


def glass(w):
    rng = np.random.default_rng(4)
    rows = 27
    for m in range(rows):
        t = (m + 0.5) / rows
        n = max(8, int(math.tau * np.linalg.norm(bowl(0, t)[[0, 2]]) / 44))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            p = bowl(f, t)
            u = bowl(f, t + 0.01) - bowl(f, t - 0.01)
            s = bowl(f + 0.01, t) - bowl(f - 0.01, t)
            q = W.unit(np.cross(u, s))
            q = q if q @ p > 0 or t < 0.1 else -q
            a = math.acos(max(-1, min(1, float(W.unit(p) @ BREAK))))
            jag = 0.52 + 0.16 * abs(((math.atan2(p[1], p[0] - 300) * 2.2) % 1) - 0.5) * 2
            out = 0.0
            if a < jag:
                out = rng.uniform(60, 420) * (1.1 - a / jag) + 30              # this bit has gone
                p = p + W.unit(p + BREAK * 300) * out - UP * 0.10 * out
                q = W.unit(q + 0.9 * rng.normal(size=3))
                u = W.tangent_pair(q)[0] + 0.0 * u
                if rng.random() < 0.15:
                    continue
            if fits(p, 445, 1150):
                w.part = "splinter" if out else "glass"
                wine = t < 0.42 and not out
                w.plate(p, q, u, (40, 11 if not out else 15, 40), WINE if wine else W.BLUE if not out else VOICE if (i + m) % 3 == 0 else W.BLUE)
    for i in range(96):                                                      # the rim
        f = math.tau * i / 96
        p = bowl(f, 1.0)
        if math.acos(max(-1, min(1, float(W.unit(p) @ BREAK)))) > 0.60 and fits(p, 445, 1150):
            w.part = "rim"
            w.plate(p, UP, bowl(f + 0.01, 1) - bowl(f - 0.01, 1), (24, 17, 38), VOICE)
    for k in range(5):
        for i in range(8):
            g = math.tau * i / 8
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "stem"
            w.plate(o * (30 + 5 * (k - 2) ** 2) + UP * (-735 - 58 * k), o, UP, (29 + 4 * (k - 2) ** 2, 11, 54), W.BLUE)
    for m in range(6):
        r = 40 + 60 * m
        for i in range(max(6, int(math.tau * r / 58))):
            n = max(6, int(math.tau * r / 58))
            o = np.array([math.cos(math.tau * i / n), 0, math.sin(math.tau * i / n)])
            if fits(o * r - UP * 1040, 450, 1165):
                w.part = "stem"
                w.plate(o * r + UP * (-1000 - 9 * m), W.unit(UP + 0.15 * o), o, (math.tau * r / n - 4, 12, 56), W.BLUE if m < 5 else WINE)


def lady(w):
    """Her: a hat with horns, two plaits, and a very big breath."""
    f = W.unit(np.array([0.55, 0.12, 0.10]) + 0.0 * HER)
    f = W.unit(np.array([0.78, 0.0, -0.62]))
    s = np.cross(UP, f)
    c = HER
    for m in range(9):                                                       # the frock
        t = m / 8
        r = 215 - 110 * t + 40 * math.sin(math.pi * t)
        n = int(math.tau * r / 46)
        for i in range(n):
            g = math.tau * i / n
            o = s * math.cos(g) + f * math.sin(g)
            p = c + UP * (-150 + 44 * m) + o * r
            if fits(p, 450, 1165):
                w.part = "frock"
                w.plate(p, W.unit(o + 0.3 * UP), UP, (math.tau * r / n - 4, 12, 41), W.BLUE if m in (0, 5) else LADY)
    h = c + UP * 345 + f * 16
    look = W.unit(f + 0.30 * UP)
    w.part = "head"
    T.ball(w, h, 92, look, lambda o: W.BLUE if o @ look > 0.05 else LADY, 27, 12)
    up = W.unit(UP - look * (UP @ look))
    for i in range(12):                                                      # the note, coming out
        g = math.tau * i / 12
        o = s * math.cos(g) + up * math.sin(g)
        w.part = "mouth"
        w.plate(h + look * 97 - up * 20 + o * 33, look, o, (16, 20, 18), WINE)
    for e in (-1, 1):
        w.part = "mouth"
        w.plate(h + look * 97 + up * 34 + s * 36 * e, look, s, (11, 16, 30), LADY)
        for k in range(5):                                                   # a horn
            g = 0.32 * k
            w.part = "horn"
            w.plate(h + up * (74 + 56 * math.sin(g) * 2) + s * e * (84 + 74 * math.sin(1.2 * g) - 10 * k * (k > 2)), look, W.unit(up * math.sin(0.4 + g) + s * e * math.cos(0.4 + g)), (46 - 8 * k, 32 - 4 * k, 48), WINE)
        last = h + s * 72 * e - up * 10
        for k in range(9):                                                   # and a plait
            p = h + s * e * (100 + 9 * k) - UP * (38 + 34 * k) + f * (20 + 5 * k)
            if fits(p, 450, 1165):
                w.part = "plait"
                w.plate(p, W.unit(f + 0.6 * s * e * (-1) ** k), UP, (46, 32, 31), WINE if k < 8 else LADY)
        T.limb(w, [c + UP * 200 + s * 88 * e, c + UP * 160 + s * 150 * e + f * 60, c + UP * 170 + s * 96 * e + f * 142], 26, LADY, 25)
    for i in range(14):
        g = math.tau * i / 14
        o = s * math.cos(g) + look * math.sin(g)
        w.part = "hat"
        w.plate(h + up * 58 + o * 92, W.unit(o + 0.5 * up), up, (40, 15, 52), VOICE)
        w.plate(h + up * 104 + o * 54, W.unit(0.5 * o + up), o, (24, 15, 56), VOICE)
    return h + look * 80, W.unit(np.array([0.35, 420, 0]) - 0 * h + np.array([0, 0, -180.0]) - (h + look * 80))


def note(w, c, d):
    """The note, going out from her in rings, right round both sides of the glass."""
    a, b = W.tangent_pair(d)
    for m in range(8):
        r = 215 + 165 * m
        for ring_, g0 in enumerate((0.12, 0.30, 0.48, 0.66)):
            k = max(8, int(math.tau * r * math.sin(g0) / 60))
            for i in range(k):
                g = math.tau * (i + 0.5 * (ring_ % 2)) / k
                o = a * math.cos(g) + b * math.sin(g)
                q = W.unit(d * math.cos(g0) + o * math.sin(g0))
                p = c + q * r
                if not fits(p, 600, 1130) or (p[2] < -120 and p[0] > -430) or (math.hypot(p[0], p[2]) < 800 and -760 < p[1] < 500) or np.linalg.norm(p - HER) < 270:
                    continue
                w.part = "note"
                w.plate(p, q, np.cross(q, o), (16, 13, 46), VOICE if m % 3 else W.BLUE)


def build(w):
    c, d = lady(w)
    note(w, c, d)
    glass(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "mouth", "horn", "plait", "hat", "head", "frock", "arm", "rim", "splinter", "stem", "glass", "note")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([140, 220, -1150], [-40, -60, 0], 114),
    "lady": eye([-240, -200, -1120], [-640, -420, -340], 86),
    "break": eye([860, 300, -760], [0, -60, 0], 104),
    "above": eye([-260, 1060, -300], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Splash", "membrane": "Symphony", "cytoplasm": ("Valentine", "layers"), "sky": "Afterglow"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
