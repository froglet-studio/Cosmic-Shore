"""It has gone to Shinjuku. It has not even got a brain!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "ithadnobrainanditdidthetrainmapwithoats"
SEED = 4272
NAME = "It Is Only a Yellow Blob and It Did It in a Day"
DESCRIPTION = "There is a thing and it lives under a log. And it is not a plant, and it is not an animal, and it is yellow, and it is just one great big drip. And it has not got any eyes and it has not got any brain at all. And it likes oats. And there were some men in Japan and they got a dish, and they put a big oat in the middle and it was Tokyo. And they put all the other oats round it, and one was Yokohama, and one was Chiba, and one was up in the hills. And they put a bright light where the sea is, because it does not like a light. And they put the blob on Tokyo. And they went home, on the train. And it was full, and they had to stand up, and it stopped three times. And in the night it went out in all directions, like when you spill a yolk. And it found an oat, and it found another oat. And then it thought about it, and it had not got anything to think with. And it pulled in all the bits that it did not need. And in the morning there were lines. And they were thin ones and there were fat ones. And they got the map off the wall. And it was the railway. And it was every line. And it had taken a hundred clever people a hundred years, and they had had lunches. And one man looked at it for a long time. And there was one bit that was different. And he put it to the boss. And he said, it thinks we should have gone round by the river."
SUBJECT = "Slime mould Physarum designs the Tokyo rail network, 2010, oat flakes as cities, light for the sea"
ORIGIN = {
    "maker": "a big yellow drip, in the dark, with no clothes on",
    "today": "have you got any more oats",
    "needs": "one more oat",
}
BLOB, OAT, TOKYO = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, disc, hd = on(w, "ball", "disc", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is it and it has no brain at all, it is going to every station, and the core is Tokyo
    FY = -800; PV = "that is the blob and it has done the railway"; PO = "those are the oats and that one is Yokohama"
    pts = [P(math.cos(a) * r, math.sin(a) * r, 0) for g in range(40) for a, r in [(g * W.GOLDEN + 0.4, 540 + 440 * ((g * 0.7549) % 1))] if not (math.sin(a) < -0.45)]
    root = P(0, 0, 0); done = [(root, 0)]; todo = sorted(pts, key=lambda p: np.linalg.norm(p)); par = {}; nodes = [root] + todo
    for i, p in enumerate(todo):
        c_ = [root] + todo[:i]; j_ = min(range(len(c_)), key=lambda k: np.linalg.norm(c_[k] - p) + 0.3 * np.linalg.norm(c_[k]) - (90 if k == 0 else 0)); par[i + 1] = j_
    load = [1] * len(nodes)
    for i in range(len(nodes) - 1, 0, -1): load[par[i]] += load[i]
    zz = lambda p: -150 - 0.00012 * (p[0] ** 2 + p[1] ** 2) * 0.6
    def vein(a, b, r, C, sd):
        d = b - a; L = np.linalg.norm(d); d = d / L; s_ = P(-d[1], d[0], 0); k = max(2, round(L / 60)); ps = [a + d * L * t / k + s_ * 26 * math.sin(math.pi * t / k) * math.sin(sd * 2.4) for t in range(k + 1)]; ps = [P(q[0], q[1], zz(q)) for q in ps if np.linalg.norm(q) > 445]
        if len(ps) > 1: tube(w, ps, [r] * len(ps), C, PV, max(6, round(r / 5)), 46, bands=lambda t, i: W.BLUE if (int(t * 9) + i * 3) % 13 == 0 else C, th=14)
    for i in range(1, len(nodes)): vein(nodes[par[i]], nodes[i], 26 + 9 * math.sqrt(load[i]), BLOB, i)
    for i in range(1, len(nodes) - 1):
        b = min(range(i + 1, len(nodes)), key=lambda k: np.linalg.norm(nodes[k] - nodes[i]) + (900 if par.get(k) == i or par.get(i) == k else 0)); L = np.linalg.norm(nodes[b] - nodes[i])
        if 100 < L < 420: vein(nodes[i], nodes[b], 17, BLOB, i + 3)
    for i, p in enumerate(todo): ball(P(p[0], p[1], zz(p) - 62), P(50, 40, 34), OAT, PO, 22, 13, lambda v: W.BLUE if abs(v[0]) < 0.14 else OAT, None)
    # that is the dish and it is round and that is the sea and it does not like the light
    PD = "that is the dish"; [fill(w, P(math.cos(a) * 1050, math.sin(a) * 1050, -40), P(0, 0, -1), P(-math.sin(a), math.cos(a), 0), (60, 60, 76), TOKYO if i % 6 else W.BLUE, PD, 446, 1130) for i in range(84) for a in [math.tau * i / 84] if math.sin(a) > -0.62]
    PL = "and that is the light and that is where the sea is"; [fill(w, P(330 + 62 * i, -330 - 62 * j_, -60), P(0, 0, -1), UP, (52, 14, 52), W.BLUE if (i + j_) % 3 else TOKYO, PL, 446, 1130) for i in range(6) for j_ in range(5) if 560 < math.hypot(330 + 62 * i, 330 + 62 * j_) < 900 and i + j_ < 9]
    # that is the train, and they are all standing up and it has stopped again
    PT_ = "that is the train and it has stopped again"; c = P(110, FY + 20, -750); d = W.unit(P(1, 0, 0.16)); n_ = np.cross(d, UP); n_ = n_ if n_[2] < 0 else -n_
    for i in range(-4, 5):
        for j_ in range(5):
            win = j_ in (2, 3) and i % 3 != 1; q = c + d * i * 62 + UP * (52 + 54 * j_)
            if not win: fill(w, q, n_, UP, (57, 20, 49), W.BLUE if j_ == 1 else TOKYO, PT_, 446, 1130)
            fill(w, q - n_ * 170, -n_, UP, (57, 20, 49), TOKYO, PT_, 446, 1130)
        [fill(w, c + d * i * 62 + UP * 320 - n_ * (22 + 62 * z), UP, d, (56, 18, 57), OAT if i % 4 == 0 else TOKYO, PT_, 446, 1130) for z in range(3)]
    [disc(c + d * z * 190 + UP * 14 + n_ * 6, n_, 36, OAT, PT_, 24, 12) for z in (-1, 1)]; [hd(c + d * x * 62 + UP * 176 - n_ * 60, 34, W.unit(n_ + d * 0.3 * (x % 2)), W.BLUE, (OAT, BLOB)[x % 2], "and those are the men and they are squashed") for x in (-4, -3, -1, 0, 2, 3)]
    PM = "that is the one who put it on Tokyo"; m_ = P(-330, FY + 10, -720); f = W.unit(P(0.3, 0, -1)); s_ = np.cross(UP, f); man(w, m_, UP, f, W.BLUE, 1.8, ((0.9, 0.4), (0.9, 0.4)), 0.0, part=PM); hd(m_ + UP * 353, 51, W.unit(f - UP * 0.2), W.BLUE, TOKYO, PM); q = m_ + f * 130 + UP * 236; [fill(w, q + s_ * (i - 1) * 56 + UP * (j_ - 1) * 52, W.unit(f + UP * 0.2), s_, (48, 12, 52), BLOB if (i + j_) % 2 else OAT, "and that is the map off the wall", 446, 1130) for i in range(3) for j_ in range(3)]

    floors.lay(w, "lattice", FY - 6, "and that is the log it lives under", OAT, BLOB)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the men and they are squashed", "that is the train and it has stopped again", "that is the one who put it on Tokyo", "and that is the map off the wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "map": eye([-60, 160, -1950], [0, 60, 0], 94),
    "train": eye([0, -330, -1850], [0, -560, -760], 52),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Signals", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lybia", "Time", 4), ("Badger", "Space", 4), ("Goose", "Mass", 3), ("Firefish", "Charge", 4), ("Hapalochlaena", "Space", 4))]
HIVES = []
