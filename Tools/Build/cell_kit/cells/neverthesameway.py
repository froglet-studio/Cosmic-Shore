"""A double pendulum: one arm hung from the end of another arm, let go twice from almost the same place, and the two lines that they drew, which agree for a moment and then never again.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "neverthesameway"
SEED = 2676
NAME = "It Has Two Arms and It Will Not Do the Same Thing Twice"
DESCRIPTION = "It is an arm, and on the end of it is another arm. That is all there is. There is no trick in it. You pull it up and let it go, and it swings, and it goes right over the top, and it stops dead, and thinks, and goes the other way. So you do it again. You pull it up to the very same place, or the same as near as you can see, and for three swings it is the same, you could lay one over the other. Then it is not. It is never the same again, not if you did it until the sun went out. You did not do anything wrong. It was a hair to the left."
ORIGIN = {
    "maker": "two sticks and a pin",
    "today": "the fourth swing, which is the one where it stops being the same",
    "needs": "a hair to the left",
}
FIRST_GO, SECOND_GO, ARMS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
NEAR = np.array([0.0, 0.0, -1.0])


def swing(a, b, steps, dt=0.004, L=1.0, g=9.8):
    """The real sum of it: two equal arms and two equal weights, and where the end of the second goes."""
    s = np.array([a, b, 0.0, 0.0])

    def f(s):
        t1, t2, p, q = s
        d = t1 - t2
        k = 3 - math.cos(2 * d)
        return np.array([p, q,
                         (-3 * g * math.sin(t1) - g * math.sin(t1 - 2 * t2) - 2 * math.sin(d) * (q * q + p * p * math.cos(d))) / k,
                         (2 * math.sin(d) * (2 * p * p + 2 * g * math.cos(t1) + q * q * math.cos(d))) / k])
    out = []
    for _ in range(steps):
        k1 = f(s); k2 = f(s + dt / 2 * k1); k3 = f(s + dt / 2 * k2); k4 = f(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        out.append((s[0], s[1]))
    return out


def place(t1, t2, k, n):
    """Where that is in here: drawn on a big bent sheet, so that it goes round the core, and coming toward you as time goes on."""
    x = math.sin(t1) + math.sin(t2)
    y = -math.cos(t1) - math.cos(t2)
    f = x / 2 * 1.75
    r = 640 + 400 * k / n
    return np.array([r * math.sin(f), 430 * y + 60, r * math.cos(f) * 0.92])


def lines(w):
    """The two lines it drew. For three swings you could lay one over the other."""
    n = 1500
    for m, (off, dom) in enumerate(((0.0, FIRST_GO), (0.004, SECOND_GO))):
        run = swing(2.25 + off, 2.60, n)
        pts = [place(a, b, k, n) + UP * (15 if m else -15) for k, (a, b) in enumerate(run)]
        last = pts[0]
        count = 0
        for p in pts[1:]:
            d = p - last
            long = np.linalg.norm(d)
            if long < 52:
                continue
            c = (p + last) / 2
            if 455 < np.linalg.norm(c) < 1120:
                w.part = "first go" if m == 0 else "second go"
                o = W.unit([c[0], 0, c[2]])
                w.plate(c, o, d, (19, 15, long * 0.90), W.BLUE if count % 9 == 0 else dom)
            count += 1
            last = p


def sticks(w):
    """The thing itself, which is an arm on the end of an arm, in the six places where it last was."""
    top = np.array([0.0, 560, -330])
    for m, (t1, t2) in enumerate(((1.95, 0.9), (1.55, 1.7), (1.10, 2.5), (0.62, 3.2), (0.18, 3.9), (-0.30, 4.6))):
        z = -330 - 30 * m
        a = np.array([0.0, 560, z])
        b = a + np.array([math.sin(t1), -math.cos(t1), 0]) * 400
        c = b + np.array([math.sin(t2), -math.cos(t2), 0]) * 330
        now = m == 5
        for p, q in ((a, b), (b, c)):
            d = q - p
            for k in range(7):
                e = p + d * (k + 0.5) / 7
                if 460 < np.linalg.norm(e) < 1120:
                    w.part = "arm" if now else "where it was"
                    w.plate(e, NEAR, d, (58 if now else 24, 24 if now else 12, np.linalg.norm(d) / 7 * 0.9), ARMS if now or k % 3 else W.BLUE)
        for p in (b, c):
            if now:
                for i in range(18):
                    f = i * W.GOLDEN
                    r = 66 * math.sqrt((i + 0.5) / 18)
                    e = p + np.array([r * math.cos(f), r * math.sin(f), -30])
                    if 455 < np.linalg.norm(e) < 1130:
                        w.part = "weights"
                        w.plate(e, NEAR, UP, (30, 40, 30), ARMS)
    for y in range(9):                                                       # what it hangs from
        for s in (-1, 1):
            p = np.array([s * (60 + 62 * y), 700 - 172 * y + 60, 330 - 40 * y])
    for x in range(-5, 6):
        w.part = "beam"
        p = np.array([92.0 * x, 690 - 0.00028 * (92 * x) ** 2, -330])
        w.plate(p, UP, [1, 0, 0], (92, 46, 84), W.BLUE if x % 2 else ARMS)
    for k in range(3):
        w.plate([0, 640 - 40 * k, -330], NEAR, UP, (40, 40, 34), W.BLUE)


def build(w):
    sticks(w)
    lines(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "weights", "arm", "beam", "where it was", "first go", "second go")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-420, 360, 1000], [0, 20, 0], 112),
    "lines": eye([760, 330, -760], [100, 0, 300], 108),
    "arms": eye([-170, 200, -1130], [0, 30, 0], 116),
    "under": eye([-120, -960, -560], [0, 0, 60], 106),
}
PARTS = {"nucleus": "Higherplease", "membrane": "Twisters", "cytoplasm": ("Filament", "layers"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 5), ("Hare", "Time", 4), ("Raccoon", "Mass", 3), ("Firefly", "Charge", 3))]
HIVES = []
