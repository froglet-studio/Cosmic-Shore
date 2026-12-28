"""A hula hoop going round, with the core for the waist: one striped hoop drawn in the six places it has just been, each tilted its own way, a pleated skirt swung out below, a jumper above with its elbows held up out of the way, and one lolly in a hand.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "oncearoundthewaist"
SEED = 2539
NAME = "Do Not Think About It"
DESCRIPTION = "She can do two hundred. She can do two hundred and eat a lolly. The core is where the waist is, and the hoop goes round it, and the odd thing is that it only ever touches in one place. Everywhere else it is on its way down. What keeps it up is being caught, a bit late, every time, by a push that she could not tell you about. Fly along inside the hoop and you will feel the push go by. There is one hoop. You can see six because it is quick, and the palest is where it was longest ago. The skirt has given up being a skirt and gone out flat. The elbows are up out of the way. Somebody small is counting out loud and has just said a hundred and forty twice. It goes the moment you think about it."
ORIGIN = {
    "maker": "somebody on a flat bit of grass with nothing to do until tea",
    "today": "a hundred and forty, and a hundred and forty",
    "needs": "a push at the right moment, and no thinking",
}
HOOP, SKIRT, TOP = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])


def ring(k):
    """Where the hoop was k beats ago: its middle, and the two ways across it."""
    a = 0.7 - k * 0.98                                                       # the way it leans out
    out = np.array([math.cos(a), 0, math.sin(a)])
    n = W.unit(UP + out * 0.34)
    x = W.unit(out - n * (out @ n))
    y = np.cross(n, x)
    return out * 226 + UP * (66 - 27 * k), x, y, n


def hoops(w):
    R = 742
    for k in range(6):
        c, x, y, n = ring(k)
        thick = (40, 27, 22, 17, 13, 9)[k]
        m = (84, 72, 72, 60, 60, 60)[k]
        for j in range(m):
            f = math.tau * j / m
            d = x * math.cos(f) + y * math.sin(f)
            g = -x * math.sin(f) + y * math.cos(f)
            p = c + d * R
            if not 446 < np.linalg.norm(p) < 1140:
                continue
            col = W.BLUE if (j // 4) % 3 == 0 else HOOP
            w.part = "hoop" if k == 0 else "old hoop"
            if k == 0:
                for q in range(7):
                    b = math.tau * q / 7
                    e = d * math.cos(b) + n * math.sin(b)
                    if math.cos(b) < -0.8:
                        continue
                    w.plate(p + e * thick, e, g, (thick * 0.84, 11, math.tau * R / m * 0.94), col)
            elif k < 3 or j % 2:
                w.plate(p, d, g, (thick * 2, thick * 0.7, math.tau * R / m * (0.92 if k < 3 else 1.2)), HOOP if (j // 4) % 3 and k < 5 else W.BLUE)


def skirt(w):
    """Pleats, gone out flat and then turning up a little at the hem, behind where the hips are going."""
    m = 60
    for r in range(12):
        s = r / 11
        rad = 470 + 480 * s
        for j in range(m):
            f = math.tau * j / m + 0.42 * s
            wave = math.sin(3 * f - 2.0 * s)
            drop = -262 - 150 * s + 96 * s * wave + (42 if j % 2 else -10) * (0.4 + s * 0.6)
            p = np.array([math.cos(f) * rad, drop, math.sin(f) * rad])
            if not 480 < np.linalg.norm(p) < 1130:
                continue
            o = np.array([math.cos(f), 0, math.sin(f)])
            t = np.array([-math.sin(f), 0, math.cos(f)])
            tilt = 0.75 if j % 2 else -0.75
            w.part = "skirt"
            w.plate(p, UP + t * tilt + o * 0.2, o + UP * (-0.25 + 0.16 * wave), (math.tau * rad / m * 0.98, 8, 43), W.BLUE if r in (9, 11) else SKIRT)
    for j in range(36):                                                      # the waistband
        f = math.tau * j / 36
        o = np.array([math.cos(f), 0, math.sin(f)])
        w.part = "band"
        w.plate(o * 424 + UP * -214, o, UP, (68, 16, 54), W.BLUE if j % 6 == 0 else SKIRT)


def limb(w, pts, radii, name, colour, stripe=0):
    pts = [np.array(p, float) for p in pts]
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = int(L[-1] / 46)
    at = np.linspace(0, L[-1], m + 1)
    line = [np.array([np.interp(s, L, [p[k] for p in pts]) for k in range(3)]) for s in at]
    for _ in range(3):
        line = [line[0]] + [(line[i - 1] + 2 * line[i] + line[i + 1]) / 4 for i in range(1, m)] + [line[-1]]
    for i in range(m):
        p, g = (line[i] + line[i + 1]) / 2, W.unit(line[i + 1] - line[i])
        a, b = W.tangent_pair(g)
        r = np.interp(at[i], L, radii)
        k = max(6, int(math.tau * r / 40))
        if not 446 < np.linalg.norm(p) < 1120:
            continue
        for j in range(k):
            f = math.tau * (j + 0.5 * (i % 2)) / k
            d = a * math.cos(f) + b * math.sin(f)
            w.part = name
            w.plate(p + d * r, d, g, (math.tau * r / k * 0.92, 11, 43), W.BLUE if stripe and i % stripe == 0 else colour)
    return line


def top(w):
    """The jumper from the ribs up, and both arms bent up out of the way."""
    for r in range(15):
        y = 262 + 44 * r
        s = r / 14
        wide = 372 + 70 * math.sin(s * 2.6) - 210 * max(0, s - 0.70) / 0.30
        deep = wide * 0.72
        m = int(math.tau * (wide + deep) / 2 / 58)
        for j in range(m):
            f = math.tau * (j + 0.5 * (r % 2)) / m
            p = np.array([math.cos(f) * wide, y, math.sin(f) * deep])
            if not 440 < np.linalg.norm(p) < 1130 or (math.sin(f) > 0.55 and r < 11):
                continue                                                     # open behind, to fly in by
            d = W.unit([math.cos(f) * deep, 0, math.sin(f) * wide])
            w.part = "jumper"
            w.plate(p, d, UP, (math.tau * (wide + deep) / 2 / m * 0.93, 11, 41), W.BLUE if r in (0, 1, 7, 9) else TOP)
    a = limb(w, [(-390, 740, 0), (-600, 640, -30), (-800, 560, -90), (-850, 590, -200)], (92, 80, 72, 66), "sleeve", TOP, 7)
    b = limb(w, [(390, 740, 0), (600, 650, -40), (790, 590, -140), (770, 640, -280)], (92, 80, 72, 66), "sleeve", TOP, 7)
    fa = limb(w, [(-850, 590, -210), (-770, 660, -330), (-650, 710, -420)], (48, 44, 38), "arm", SKIRT)
    fb = limb(w, [(770, 640, -290), (670, 690, -370), (530, 690, -420)], (48, 44, 38), "arm", SKIRT)
    for end, s in ((fa[-1], 1), (fb[-1], -1)):
        for k in range(4):                                                   # fingers
            q = end + np.array([s * (18 + 6 * k), 28 - 22 * k, -10 - 6 * k])
            w.part = "finger"
            w.rod([q, q + np.array([s * 44, 14, -20]), q + np.array([s * 74, 34, -6])], 19, 19, 30, SKIRT)
    c = fb[-1] + np.array([-86, 30, -26])                                    # and the lolly
    w.part = "stick"
    w.rod([c + UP * t for t in (-84, -30, 40)], 13, 13, 44, W.BLUE)
    for i in range(7):
        for q in (-1, 0, 1):
            wide = 34 if i < 5 else 34 - 9 * (i - 4)
            w.part = "lolly"
            if not (i == 6 and q == 1):                                      # one bite
                w.plate(c + UP * (62 + 27 * i) + np.array([q * wide * 0.95, 0, 0]), [0, 0, -1], UP, (wide * 0.9, 42, 25), HOOP if i % 3 else W.BLUE)


def head(w):
    """A round head tipped back a bit, a face that is counting, and a plait that has not caught up."""
    c = np.array([14.0, 990.0, -20.0])
    f = W.unit([0.10, 0.10, -1])
    r = 116
    for d in W.fibonacci(96):
        x, y = d[0], d[1]
        hair = d @ f < 0.30 or y > 0.62
        p = c + d * r * (1.07 if hair else 1)
        w.part = "hair" if hair else "head"
        w.plate(p, d, W.tangent_pair(d)[0], (40, 11, 40), HOOP if hair else SKIRT)
    for k in (-1, 1):
        for q, z in ((0, (30, 14, 34)), (1, (13, 12, 15))):
            w.part = "eye"
            d = W.unit([k * 0.36 + 0.10, 0.12, -1])
            w.plate(c + d * (r + 14 + 14 * q), d, UP, z, W.BLUE if q == 0 else TOP)
    for t in (-1, 0, 1):
        d = W.unit([0.10 + t * 0.17, -0.42 - 0.07 * (1 - abs(t)), -1])
        w.part = "eye"
        w.plate(c + d * (r + 12), d, UP, (22, 12, 14), W.BLUE)
    for i in range(11):
        p = c + np.array([-96 - 34 * i, 34 - 3.2 * i * i + 22 * i, 60 + 12 * i])
        if np.linalg.norm(p) < 1120:
            for q in (-1, 1):
                w.part = "plait"
                w.plate(p + np.array([0, q * 15, 0]), [0.2, q * 0.5, -1], [1, q * 0.7, 0], (30, 34, 34), W.BLUE if i == 8 else HOOP)


def ground(w):
    """The grass, a long way down, with two feet on it and a daisy or two."""
    for i, d in enumerate(W.fibonacci(560)):
        if d[1] > -0.80:
            continue
        p = d * (1085 + 20 * math.sin(i * 1.9))
        a = W.unit(UP + np.array([math.sin(i * 2.3), 0, math.cos(i * 3.1)]) * 0.55)
        w.part = "grass"
        w.rod([p, p + a * 50 + UP * 4, p + a * 92 + np.array([math.sin(i), 0, math.cos(i)]) * 14], 13, 9, 36, TOP)
        if i % 9 == 4:
            w.part = "daisy"
            for q in range(6):
                f = math.tau * q / 6
                e = np.array([math.cos(f), 0.1, math.sin(f)])
                w.plate(p + UP * 112 + e * 21, UP, e, (15, 7, 24), W.BLUE)
            w.plate(p + UP * 116, UP, [1, 0, 0], (17, 15, 17), HOOP)
    for s in (-1, 1):
        limb(w, [(s * 175, -470, 0), (s * 160, -720, 40), (s * 170, -940, 0)], (92, 74, 52), "leg", SKIRT)
        for r in range(4):
            w.part = "shoe"
            w.plate([s * 172, -985, -20 - 40 * r], UP, [0, 0, -1], (92 - 10 * r, 56 - 9 * r, 38), W.BLUE if r == 1 else TOP)


def build(w):
    hoops(w)
    top(w)
    head(w)
    skirt(w)
    ground(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hoop", "eye", "head", "hair", "plait", "lolly", "stick", "old hoop", "jumper", "arm", "finger", "sleeve", "skirt", "band", "shoe", "leg", "daisy", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([190, 150, -1140], [0, 30, 0], 104),
    "lolly": eye([110, 660, -960], [330, 640, -200], 92),
    "hoops": eye([-1010, 330, -330], [0, -20, 60], 96),
    "below": eye([420, -640, -640], [0, -270, 0], 100),
}
PARTS = {"nucleus": "Castanets", "membrane": "Bicycles", "cytoplasm": ("Fairground", "arches"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Moth", "Charge", 4), ("Starling", "Space", 5), ("Hedgehog", "Mass", 2))]
HIVES = []
