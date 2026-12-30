"""It has not moved for four hundred years, and it is still falling, and it is glass.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "neverquitesolid"
SEED = 2763
NAME = "It Was in a Hurry and It Never Sat Down"
DESCRIPTION = "When things go hard they get into rows. But this was in a hurry. It was so thick by the time that it got cold that nobody could get past anybody, and they all stopped where they were, as if the music had gone off. So it is a crowd and not a drill. That is why you can see through it, there are no walls in there to stop you. People say that it runs, and that old windows are thick at the bottom. It does not. The man put the thick end at the bottom. You would have to wait longer than there have been stars."
SUBJECT = "Glass, an amorphous solid, atoms stuck in a crowd with no rows, a leaded window pane."
ORIGIN = {
    "maker": "a man with a long pipe and strong lungs",
    "today": "it has been a window since sixteen hundred and twelve",
    "needs": "more time than there is",
}
LEAD, GLASS, SUN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X = np.array([1.0, 0, 0])
Z = np.array([0.0, 0, 1.0])
WZ = 500.0


def inside(x, y):
    """Inside the shape of the window: straight sides, and a point at the top."""
    if y < 120:
        return abs(x) < 640 and y > -860
    return (abs(x) + 640) ** 2 + (y - 120) ** 2 < 1280 ** 2 * 0.72 + 0 * x if False else math.hypot(abs(x) + 330, y - 120) < 970


def window(w):
    """The window at the back, in diamonds, thick at the bottom because the man put it in that way up."""
    a, b = 92.0, 128.0
    for i in range(-16, 17):
        for j in range(-16, 17):
            if (i + j) % 2:
                continue
            x, y = a * i * 0.5 * 2 / 1.0 * 0.5 * 2, b * j * 0.5 * 2
            x, y = a * i, b * j * 0.62
            if not inside(x, y) or not fits([x, y, WZ], 505, 1120):
                continue
            col = SUN if (i // 2 + j // 2) % 5 == 0 else GLASS if (i + 2 * j) % 7 < 2 else W.BLUE
            for sx, sy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                w.part = "pane"
                p = np.array([x + sx * 34, y + sy * 34, WZ])
                w.plate(p, W.unit([0.05 * math.sin(i * 3 + j), 0.05 * math.cos(j * 2 + i), -1]), W.unit([0.7, 0.55, 0]), (43, 9 + (13 if y < -500 else 0), 43), col)
            for sx, sy in ((1, 1), (1, -1)):
                q = np.array([x + sx * a * 0.5, y + sy * b * 0.31, WZ])
                if inside(q[0], q[1]):
                    w.part = "lead"
                    d = W.unit([a * sx, -b * 0.62 * sy, 0])
                    w.plate(q, -Z, d, (15, 26, 108), LEAD)
    for i in range(120):                                                     # the stone round it
        t = i / 119
        if t < 0.33:
            p = np.array([-690.0, -860 + 980 * t / 0.33, WZ])
        elif t > 0.67:
            p = np.array([690.0, 120 - 980 * (t - 0.67) / 0.33, WZ])
        else:
            s = (t - 0.33) / 0.34 * 2 - 1
            g = math.acos(330 / 1020) * (1 - abs(s))
            p = np.array([np.sign(s if s else 1) * (1020 * math.cos(g) - 330), 120 + 1020 * math.sin(g), WZ])
        if fits(p, 480, 1130):
            w.part = "stone"
            o = W.unit([p[0], max(0, p[1] - 100), 0]) if p[1] > 100 else X * np.sign(p[0])
            w.plate(p, o, W.unit(np.cross(Z, o)), (120, 22, 27), W.BLUE)


def lens(w, c, n, r, h):
    """A magnifying glass: the hoop of it, and the handle."""
    a = W.unit(np.cross(UP, n))
    b = np.cross(n, a)
    k = int(math.tau * r / 42)
    for i in range(k):
        g = math.tau * i / k
        o = a * math.cos(g) + b * math.sin(g)
        for z in (-1, 1):
            w.part = "hoop"
            w.plate(c + o * (r + 26) + n * 16 * z, n * z, np.cross(n, o), (46, 12.5, math.tau * (r + 26) / k - 4), W.BLUE if i % 8 == 0 else LEAD)
    d = a * h[0] + b * h[1]
    for i in range(8):
        for m in range(6):
            g = math.tau * m / 6
            o = np.cross(d, n) * math.cos(g) + n * math.sin(g)
            p = c + d * (r + 80 + 40 * i) + o * 27
            if fits(p, 470, 1150):
                w.part = "hoop"
                w.plate(p, o, d, (24, 12, 37), W.BLUE if i % 3 == 0 else LEAD)
    return a, b


def ball_(w, p, r, dom, part, n=16):
    for q in W.fibonacci(n):
        w.part = part
        w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), 12, r * 3.0 / math.sqrt(n)), dom)


def hold(w, p, q, part, trim):
    u = q - p
    long = np.linalg.norm(u) - 2 * trim
    if long > 6:
        x, y = W.tangent_pair(u)
        for o in (x, y):
            w.part = part
            w.plate((p + q) / 2 + o * 6, o, u, (17, 11, long), W.BLUE)


def crowd(w):
    """This is what it is like in there, through a glass. Nobody is in a row. They all stopped where they were."""
    c, n = np.array([-555.0, 40.0, -450.0]), W.unit([-0.50, 0.05, -0.86])
    a, b = lens(w, c, n, 392, (0.62, -0.78))
    rng = np.random.default_rng(1612)
    put = []
    for _ in range(9000):
        x, y = rng.uniform(-385, 385, 2)
        if math.hypot(x, y) < 352 and all(math.hypot(x - u, y - v) > 78 for u, v in put):
            put.append((x, y))
    at = [c + a * x + b * y + n * rng.uniform(-26, 26) for x, y in put]
    held = [0] * len(put)
    pairs = sorted((math.hypot(put[i][0] - put[j][0], put[i][1] - put[j][1]), i, j) for i in range(len(put)) for j in range(i))
    for d, i, j in pairs:
        if d < 142 and held[i] < 3 and held[j] < 3:
            held[i] += 1
            held[j] += 1
            hold(w, at[i], at[j], "hold", 27)
    for k, p in enumerate(at):
        ball_(w, p, 23, SUN if k % 9 == 4 else GLASS, "one")
    c, n = np.array([610.0, -420.0, -470.0]), W.unit([0.50, -0.20, -0.86])   # and a bit of rock, where they had plenty of time
    a, b = lens(w, c, n, 262, (-0.55, -0.83))
    e = 62.0
    for i in range(-6, 7):
        for j in range(-5, 6):
            for s in (0, 1):
                x, y = e * math.sqrt(3) * (i + 0.5 * (j % 2)), e * 1.5 * j + s * e
                if math.hypot(x, y) > 226:
                    continue
                p = c + a * x + b * y
                ball_(w, p, 17, LEAD, "neat", 12)
                if s == 0:
                    for g in (math.pi / 2, math.pi / 2 + math.tau / 3, math.pi / 2 - math.tau / 3):
                        z = (x + math.cos(g) * e, y + math.sin(g) * e)
                        if math.hypot(*z) < 226:
                            hold(w, p, c + a * z[0] + b * z[1], "neat hold", 20)


def beams(w):
    """The sun, coming straight in, because there is nobody in there to stop it."""
    d = W.unit([0.42, -0.62, -1.0])
    a, b = W.tangent_pair(d)
    for i in range(9):
        s = np.array([-420.0 + 105 * i, 330 - 90 * (i % 3), WZ - 40])
        for k in range(13):
            p = s + d * (30 + 64 * k)
            if not fits(p, 480, 1130):
                if k > 2 and np.linalg.norm(p) < 480:
                    break
                continue
            w.part = "beam"
            w.plate(p, a, d, (24, 9, 57), SUN)


def build(w):
    crowd(w)
    beams(w)
    window(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one", "hold", "neat", "neat hold", "hoop", "beam", "lead", "pane", "stone")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-300, 160, -1130], [0, -10, 0], 112),
    "crowd": eye([-900, 60, -760], [-430, 40, -300], 96),
    "window": eye([260, 60, -520], [0, 0, 560], 112),
    "side": eye([1080, 180, 140], [0, 0, 60], 108),
}
PARTS = {"nucleus": "Hourglass", "membrane": "Runningout", "cytoplasm": ("Snowflake", "layers"), "sky": "Icecave"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
