"""Put your ear on it. Sssh. She is telling him to hurry up.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theeggstalktoeachotherandtheyallcomeoutatonce"
SEED = 4341
NAME = "They Have Agreed On It Before They Are Even Born"
DESCRIPTION = "And she lays one every day and it takes her two weeks, and so there is one who is two weeks old and there is one who is only just there. And they should come out two weeks apart. And then she would have to sit on the last one with all the rest of them running about, and there is a fox. But they do not! They all come out on the same day. And a lady put her ear on them, and then she put a microphone on. And they were clicking! And it is the old ones, and they click slowly, and it means wait for me. And there are the ones who are behind, and they hear it through the wall, and they hurry. And she took one away and she put it in a box by itself, with nobody to talk to. And it came out late. And then she played it a click on a machine, and it thought that it was somebody, and it got a move on. And they have not got any faces yet. And they know each other. And on the day there is a tap, and there is another tap, and then it is all of them. And their mother says, there you are. And nobody is left behind."
SUBJECT = "Quail eggs click to one another and hatch together, Margaret Vince, Cambridge 1960s, hatching synchronised"
ORIGIN = {
    "maker": "twelve sisters who had not met",
    "today": "a microphone and a warm box",
    "needs": "somebody who did not want to leave anybody behind",
}
SHELL, SPECK, QUAIL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, rod, rows, hd, spin = on(w, "ball", "rod", "rows", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is one of them and she is nearly out, and the core is her and she is clicking
    FY = -800; PE = "that is an egg and she is nearly out"; PK = "and that is the crack and it was her that did it"
    for i in range(-13, 14):
        for j_ in range(-10, 15):
            x, y = i * 71 + 35.5 * (j_ % 2), j_ * 69 + 10; yy = (y - 90) / (900 if y > 90 else 740); R = 700 * (1 - 0.13 * yy)
            d = (x / R) ** 2 + yy ** 2; crack = abs(y - 330 - 74 * (abs(((x + 2000) / 190) % 2 - 1) * 2 - 1)) < 44
            if d > 1 or math.hypot(x, y) < 468 or math.hypot(x, y) > 1065 or y < -690: continue
            sp = math.sin(x * 0.0113 + 1.3 * math.sin(y * 0.009)) + math.sin(y * 0.0137 + 1.7 * math.sin(x * 0.007)) > 0.75
            fill(w, P(x + (26 if y > 330 else 0), y + (40 if y > 330 else 0), 90 * d - 20), W.unit(P(0.4 * x / R, 0.4 * yy, -1)), UP, (67, 18, 65), QUAIL if crack else SPECK if sp else W.BLUE if d > 0.86 else SHELL, PK if crack else PE, 446, 1130) if np.linalg.norm(P(x + 26, y + 40, 0)) < 1090 else None
    # and those are the clicks and they go through the wall
    PC = "and those are the clicks and they go through the wall"
    for e in (-1, 1): [fill(w, P(e * math.cos(b) * R, math.sin(b) * R - 20, -10), P(0, 0, -1), P(-e * math.sin(b), math.cos(b), 0), (24, 20, 74), W.BLUE if k == 1 else QUAIL, PC, 446, 1130) for k in range(4) for R in [800 + 74 * k] for m in range(-2 - k // 2, 3 + k // 2) for b in [math.radians(5.6 * m)]]
    # that is the nest and those are her sisters, and two of them are out
    PN = "that is the nest and those are her sisters"; PH = "and those two are out and they are waiting"; c = P(-60, FY + 14, -700)
    [fill(w, c + P(math.cos(b) * (200 + 26 * k), 16 + 34 * k, math.sin(b) * (130 + 20 * k)), W.unit(P(math.cos(b), 0.6, math.sin(b))), P(-math.sin(b), 0.2 * (-1) ** m, math.cos(b)), (30, 13, 72), W.BLUE if (m + k) % 5 == 0 else SPECK, PN, 446, 1130) for k in range(3) for m in range(18) for b in [math.tau * (m + 0.5 * k) / 18]]
    for g, (x, z) in enumerate(((-110, -10), (-30, 50), (50, -20), (120, 40), (10, -80))): spin(c + P(x, 30, z), [(0, 22), (30, 42), (74, 36), (104, 12)], PN, lambda m, a, i, g=g: SPECK if (i + m + g) % 3 == 0 else SHELL, 26, 12)
    def chick(c, f, k, C, Q): rows(c + UP * 62 * k, P(62, 56, 60) * k, 30, 12, Q, lambda q, r, i: W.BLUE if (r + i) % 4 == 0 else C); h = c + UP * 128 * k + f * 24 * k; ball(h, P(40, 38, 40) * k, C, Q, 24, 12, None, None); fill(w, h + f * 58 * k, UP, f, (20, 15, 30), SPECK, Q, 446, 1130); [fill(w, c + UP * 4 + np.cross(UP, f) * e * 26 * k + f * 10, UP, f, (24, 12, 40), SPECK, Q, 446, 1130) for e in (-1, 1)]
    chick(P(210, FY + 14, -790), W.unit(P(-0.7, 0, -0.7)), 1.2, QUAIL, PH); chick(P(-290, FY + 14, -790), W.unit(P(0.7, 0, -0.7)), 1.2, QUAIL, PH)
    # that is the lady and that is her microphone, and that is the mother
    PL = "that is the lady and she is listening"; c = P(420, FY + 14, -600); f = W.unit(P(-0.8, -0.3, -0.5)); spin(c, [(0, 126), (150, 84), (260, 60), (290, 30)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else SPECK, 40, 12); hd(c + UP * 346, 53, f, W.BLUE, QUAIL, PL, 1.4); PMc = "and that is her microphone"; q = c + P(-190, 170, -100); rod(c + P(-60, 210, -60), q, 14, SPECK, PMc, 40); ball(q - X * 20 - UP * 20, P(34, 34, 34), SHELL, PMc, 21, 12, None, None)
    PQ = "that is their mother and she has got a hat"; c = P(-520, FY + 14, -470); f = W.unit(P(0.8, 0, -0.6)); rows(c + UP * 130, P(112, 116, 130), 40, 13, PQ, lambda q, r, i: W.BLUE if (r + 2 * i) % 7 == 0 else QUAIL if r % 2 else SHELL, lambda q: True, UP, np.cross(UP, f)); h = c + UP * 280 + f * 70; ball(h, P(56, 56, 56), QUAIL, PQ, 27, 12, None, None); fill(w, h + f * 74, UP, f, (26, 18, 36), SPECK, PQ, 446, 1130); tube(w, [h + UP * 56, h + UP * 130 + f * 20, h + UP * 150 + f * 90], [12, 17, 26], SPECK, PQ, 6, 32)
    PO = "those are the other nests and they have not agreed yet"
    for g in range(8): a = math.radians(6 + 24 * g); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); [fill(w, c + P(math.cos(b) * 112, 24, math.sin(b) * 112), W.unit(P(math.cos(b), 0.6, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (44, 13, 66), SPECK if g % 2 else QUAIL, PO, 446, 1130) for m in range(10) for b in [math.tau * m / 10]]; [spin(c + P(math.cos(b) * 48, 20, math.sin(b) * 48), [(0, 22), (34, 44), (84, 38), (118, 12)], PO, lambda m, a, i, k=k: QUAIL if (i + m + k) % 3 == 0 else SHELL, 27, 12) for k in range(3) for b in [math.tau * k / 3 + g]]

    floors.lay(w, "sunflower", FY - 6, "and that is the grass and there is a fox in it somewhere", QUAIL, SPECK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those two are out and they are waiting", "and those are the clicks and they go through the wall", "and that is her microphone", "that is their mother and she has got a hat", "that is the lady and she is listening")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "egg": eye([-60, 160, -1950], [0, 100, 0], 98),
    "nest": eye([0, -330, -1850], [0, -620, -700], 58),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Neurons", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lepas", "Charge", 4), ("Centrocercus", "Time", 4), ("Chlamydoselachus", "Space", 4), ("Lyrebird", "Mass", 4), ("Uroplatus", "Time", 4))]
HIVES = []
