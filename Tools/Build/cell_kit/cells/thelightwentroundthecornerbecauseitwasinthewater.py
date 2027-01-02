"""Blow the candle out. Now look at the water. LOOK at it.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thelightwentroundthecornerbecauseitwasinthewater"
SEED = 4280
NAME = "He Put His Hand in the Stream and His Hand Lit Up"
DESCRIPTION = "Light goes straight. You know it does, it can not go round the corner, or you would see the kitchen from in bed. And there was a man and he had a lecture to do, and it was a Friday night, and everybody had got their good clothes on. And he had a big tank of water, and he had a lamp behind it. And he pulled out the cork. And the water came out at the side, and it went over in a curve and it went down into a bucket. And he said, put out the lights. And they put out the lights. And the light went into the water, and it could not get out. And it hit the side and it bounced, and it hit the other side and it bounced. And it went over the top of the curve and all the way down, and it was in the bucket. The bucket was full of light! And everybody said oh. And a lady put her fan down. And he put his finger in the stream, and there was a spot of light on it, and it had come round the corner. And that is how you do the telephone now. It is a bit of glass as thin as a hair, and it goes under the sea, and it is somebody saying hello, bouncing. And he had wet cuffs all the way home."
SUBJECT = "John Tyndall 1854 light pipe, a lamp shining along a curved jet of water into a bucket, total internal reflection at the Royal Institution"
ORIGIN = {
    "maker": "a man at the Royal Institution with a cork",
    "today": "oh",
    "needs": "somebody to put the lights out",
}
WATER, LIGHT, TANK = W.TEAMS


def build(w):
    ball, rod, disc, hd, spin = on(w, "ball", "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the water, it goes over in a curve, and the light is in it and it can not get out, and the core is the lamp
    FY = -800; PW = "that is the water and it goes over in a curve"; PL = "and that is the light and it bounces"
    ctrl = [P(-800, 300, 120), P(-640, 520, 60), P(-330, 690, -20), P(20, 730, -80), P(360, 640, -150), P(600, 400, -240), P(700, 80, -330), P(700, -240, -400), P(640, -520, -460)]
    def cr(t):
        t = min(max(t, 0), 0.9999) * (len(ctrl) - 1); i = int(t); u = t - i; a, b, c, d = ctrl[max(0, i - 1)], ctrl[i], ctrl[min(len(ctrl) - 1, i + 1)], ctrl[min(len(ctrl) - 1, i + 2)]; return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    N = 44; pt = [cr(i / N) for i in range(N + 1)]
    for i in range(N):
        q = (pt[i] + pt[i + 1]) / 2; d = pt[i + 1] - pt[i]; L = np.linalg.norm(d); d = d / L; s_ = W.unit(np.cross(d, P(0, 0, 1))); b_ = np.cross(d, s_); R = 118 - 0.8 * i
        for k in range(12):
            b = math.tau * (k + 0.5) / 12; o = s_ * math.cos(b) + b_ * math.sin(b)
            if o[2] < -0.5 and i % 9 not in (0,): continue
            fill(w, q + o * R, o, d, (math.tau * R / 12 * 0.78, 14, L * 0.9), W.BLUE if (i + k * 3) % 11 == 0 else WATER, PW, 446, 1130)
    for i in range(9):
        t0, t1 = i / 9, (i + 1) / 9; d0 = W.unit(cr(t0 + 0.01) - cr(t0)); s0 = W.unit(np.cross(d0, Z)); d1 = W.unit(cr(min(t1, 0.98) + 0.01) - cr(min(t1, 0.98))); s1 = W.unit(np.cross(d1, Z)); e = 1 if i % 2 else -1; rod(cr(t0) - s0 * 66 * e, cr(t1) + s1 * 66 * e, 40, LIGHT, PL, 52)
    # that is the tank and that is where the cork was, and that is the bucket and it is full of light
    PT_ = "that is the tank and he has pulled out the cork"; c = P(-800, 60, 170)
    for i in range(16):
        b = math.tau * (i + 0.5) / 16; o = P(math.cos(b), 0, math.sin(b)); [fill(w, c + o * 168 + UP * (j_ * 74 - 340), o, UP, (62, 20, 69), W.BLUE if j_ in (0, 6) else WATER if j_ < 5 and i % 3 == 0 else TANK, PT_, 446, 1130) for j_ in range(7)]
    disc(c + UP * 110, UP, 140, WATER, PT_, 46, 13); ball(P(-560, 250, -170), P(42, 52, 42), LIGHT, "and that is the cork", 24, 13, None, None)
    PB = "that is the bucket and it is full of light"; c = P(610, FY + 10, -480); spin(c, [(0, 116), (180, 158)], PB, lambda m, a, i: W.BLUE if m % 2 else TANK, 50, 15); disc(c + UP * 150, UP, 136, LIGHT, PB, 42, 15); [fill(w, c + UP * 160 + P(math.cos(b), 0, math.sin(b)) * 190 + UP * 40, UP, W.unit(P(math.cos(b), 0.8, math.sin(b))), (16, 14, 70), LIGHT, PB, 446, 1130) for m in range(9) for b in [math.tau * m / 9]]
    # that is him and his finger is lit up, and those are the people and they have all said oh
    PM = "that is him and he has put his finger in it"; c = P(330, FY + 10, -720); f = W.unit(P(0.7, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, UP, f, TANK, 1.8, ((1.1, 0.9), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 353, 51, W.unit(f + UP * 0.3), W.BLUE, LIGHT, PM); [fill(w, c + f * 60 + UP * 236 + s_ * e * 22, f, W.unit(s_ * e + UP * 0.3), (26, 12, 36), W.BLUE, PM, 446, 1130) for e in (-1, 1)]
    PO = "those are the people and they have all said oh"
    for t in range(3):
        n = 9 + 2 * t; r = 560 + 125 * t; y = FY + 20 + 74 * t
        for g in range(n):
            a = math.radians(8 + 164 * g / (n - 1)); c = P(math.cos(a) * r, y, math.sin(a) * r); f = P(-math.cos(a), 0, -math.sin(a)); C = (TANK, LIGHT, WATER)[(g + t) % 3]; spin(c, [(0, 58), (90, 46), (110, 20)], PO, lambda m, a_, i, C=C: C, 34, 12); hd(c + UP * 150, 36, W.unit(f + UP * 0.6), W.BLUE, (LIGHT, WATER, TANK)[(g + t) % 3], PO, 0.5 if g % 2 else 0.0)
        if t: [fill(w, P(math.cos(a) * r, y - 26, math.sin(a) * r), UP, P(-math.sin(a), 0, math.cos(a)), (112, 18, math.radians(172) * r / 26 * 0.92), TANK if i % 4 else W.BLUE, "and those are the benches", 446, 1130) for i in range(26) for a in [math.radians(4 + 172 * (i + 0.5) / 26)]]
    PF = "that is the lady and she has put down her fan"; c = P(-200, FY + 10, -780); f = W.unit(P(0.5, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 170), (120, 120), (210, 58), (300, 62), (332, 30)], PF, lambda m, a, i: W.BLUE if i % 4 == 0 and m < 2 else LIGHT, 40, 12); hd(c + UP * 390, 52, W.unit(f + UP * 0.6), W.BLUE, TANK, PF, 0.4); [fill(w, c - s_ * 110 + f * 60 + UP * 200 + (s_ * math.sin(b) + UP * math.cos(b)) * 70, f, s_ * math.sin(b) + UP * math.cos(b), (20, 11, 80), WATER if m % 2 else W.BLUE, "and that is her fan", 446, 1130) for m in range(-3, 4) for b in [m * 0.33]]

    floors.lay(w, "steps", FY - 6, "and that is the floor and his cuffs are wet", LIGHT, TANK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the light and it bounces", "that is him and he has put his finger in it", "that is the bucket and it is full of light", "that is the lady and she has put down her fan", "and that is her fan", "and that is the cork")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "curve": eye([-60, 160, -1950], [0, 60, 0], 96),
    "bucket": eye([100, -330, -1850], [120, -540, -760], 54),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Lightship", "membrane": "Gaslights", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Time", 4), ("Poodle", "Charge", 4), ("Musca", "Mass", 4), ("Zeus", "Space", 4), ("Bathypterois", "Space", 4))]
HIVES = []
