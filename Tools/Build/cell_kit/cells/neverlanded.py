"""It is flying lower than anything has ever flown, and it has not landed in six years.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "neverlanded"
SEED = 2687
NAME = "It Has Been Flying for Six Years, Lower Than a Hair"
DESCRIPTION = "Three mirrors are stacked on one post and turning a hundred and twenty times a second, and between them on long thin arms are the heads that read what is written there. They do not touch. They ride on the wind the mirrors make, lower than the thickness of a hair and lower than a fingerprint. Everything somebody has ever saved is down there in rings, holidays and wages and one unfinished novel. There is a speck of dust on the top one, and it is as big as a house, and the arm is on its way round."
SUBJECT = "The read and write head of a hard disk flying over spinning platters on a cushion of air."
ORIGIN = {
    "maker": "somebody who did not want to lose anything",
    "today": "a hundred and twenty times round, every second, for six years",
    "needs": "to be shut in a box, and for nobody to cough",
}
MIRROR, ARM, MARK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
FLOORS = (-330.0, 0.0, 330.0)
POST = np.array([790.0, 0.0, 500.0])                                        # what the arms turn on
TIP = np.array([-120.0, 0.0, 760.0])                                        # and where they have got to


def mirrors(w):
    """Three mirrors on one post, with what is written on them in rings. The upper two are cut open, to see in."""
    for k, y in enumerate(FLOORS):
        for a in range(12):
            r = 482.0 + 51 * a
            if math.hypot(r, y) > 1105:
                break
            n = int(math.tau * r / 62)
            for i in range(n):
                f = math.tau * i / n
                off = (f + 2.2 + math.pi) % math.tau - math.pi
                if abs(off) < (0, 0.55, 0.95)[k]:
                    continue
                o = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "mirror"
                w.plate(o * r + UP * y, UP, np.cross(UP, o), (43, 8, 53), W.BLUE if a in (0, 11) else MIRROR)
                bit = (i * 5 + a * a * 3 + i * i // 7 + k) % 7               # the writing
                if bit < 3 and 0 < a < 11:
                    w.part = "writing"
                    w.plate(o * r + UP * (y + 23), UP, np.cross(UP, o), (20, 19, 38 if bit else 24), MARK)


def arms(w):
    """One arm over every mirror and one under it, all on the one post, all moving together."""
    for y in np.arange(-430, 431, 62):                                       # the post
        for i in range(8):
            f = math.tau * i / 8
            o = np.array([math.cos(f), 0, math.sin(f)])
            c = POST + UP * y + o * 58
            if fits(c):
                w.part = "post"
                w.plate(c, o, UP, (40, 40, 52), ARM if i % 4 else W.BLUE)
    d = W.unit(TIP - POST)
    side = np.cross(UP, d)
    far = np.linalg.norm(TIP - POST)
    for y in FLOORS:
        for e in (-1, 1):
            def rise(t):
                return UP * (y + e * (92 - 34 * t / far))
            for s in (-1, 1):
                pts = [POST + d * t + side * s * 74 * (1 - t / far) + rise(t) for t in np.linspace(84, far - 40, 60)]
                w.part = "arm"
                w.rod([q for q in pts if fits(q)], 32, 30, 52, ARM, normal=UP)
            for t in (190, 330, 470, 610):
                if fits(POST + d * t + rise(t)):
                    w.part = "arm struts"
                    w.plate(POST + d * t + rise(t), UP, side, (18, 14, max(24, 148 * (1 - t / far) - 30)), ARM)
            w.part = "head"                                                  # the head, riding on the wind
            w.plate(TIP + rise(far), UP, d, (54, 22, 62), W.BLUE)
            w.plate(TIP + d * 52 + UP * (y + e * 52), UP, d, (32, 18, 32), MARK)
    for y in (-150, -75, 75, 150):                                           # the magnet at the back that swings them
        for i in range(9):
            f = 0.55 + 0.17 * (i - 4)
            o = np.array([math.cos(f), 0, math.sin(f)])
            if fits(POST + o * 160 + UP * y):
                w.part = "magnet"
                w.plate(POST + o * 160 + UP * y, UP, o, (27, 50, 80), ARM)


def speck(w):
    """A speck of dust. It is as big as a house, from here."""
    c = np.array([-400.0, 330 + 142, 540.0])
    rng = np.random.default_rng(3)
    for q in W.fibonacci(46):
        w.part = "speck"
        w.plate(c + q * (106 + 26 * rng.random()), W.unit(q + rng.normal(0, 0.3, 3)), W.tangent_pair(q)[0], (52, 30, 46), MARK)
    for i in range(9):                                                       # and it needs a shave
        q = W.fibonacci(18)[i * 2]
        if q[1] > -0.3:
            pts = [c + q * t + np.array([22 * math.sin(t / 34 + i), 0, 22 * math.cos(t / 34 + i)]) for t in np.linspace(140, 250, 20)]
            w.part = "speck hairs"
            w.rod([x for x in pts if fits(x)], 12, 12, 34, MARK)


def wind(w):
    """The wind the mirrors make, which is what everybody is riding on."""
    for k, y in enumerate((-165.0, 165.0, 430.0, -500.0)):
        for m in range(12):
            r = 520 + 48 * m
            if math.hypot(r, y) > 1105:
                continue
            for i in range(7):
                f = 2.4 * m + k + 0.085 * i
                o = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "wind"
                w.plate(o * r + UP * (y + 14 * math.sin(i)), UP, np.cross(UP, o), (17, 14, r * 0.085 * 0.7), ARM)


def build(w):
    arms(w)
    speck(w)
    mirrors(w)
    wind(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "arm", "post", "speck", "magnet", "arm struts", "writing", "speck hairs", "mirror", "wind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-560, 620, -900], [0, -40, 60], 112),
    "arm": eye([-140, 620, 980], [180, 180, 420], 98),
    "between": eye([-1080, 165, -160], [0, 120, 200], 106),
    "speck": eye([-900, 640, 260], [-300, 380, 480], 100),
}
PARTS = {"nucleus": "Biplanes", "membrane": "Circuit", "cytoplasm": ("Gull", "rings"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "Asterionella", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("GiraffeWeevil", "Mass", 3), ("Hobby", "Time", 3), ("Skua", "Space", 3), ("Firefly", "Charge", 4))]
HIVES = []
