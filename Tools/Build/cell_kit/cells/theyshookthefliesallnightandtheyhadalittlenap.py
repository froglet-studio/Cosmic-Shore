"""Shhh. He was up all night. Do not buzz.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyshookthefliesallnightandtheyhadalittlenap"
SEED = 4290
NAME = "He Had His Head Down and His Foot in His Breakfast"
DESCRIPTION = "Nobody knew if a fly has a sleep. Because who would you ask. And there was a lady, and she had got some flies in some glass tubes, and each one had got a tube, and it had got its breakfast at one end. And there was a red light beam, and it went across the middle, and if you walked through it then it went click. And they clicked all day. And then it was night, and they went down to the breakfast end, and they faced the wall. And they put their heads down. And it stopped clicking. And she tapped it with her finger, only a tiny tap. And he did not even look up. And so she said, well, that is asleep. And then she thought, but is he tired. And she made a machine, and it had a little arm, and it tipped them over every time that they nodded off. And it was all night. And in the morning she turned it off. And they had things to do. And they just lay down, all of them, in a row, and they slept right through till after lunch. And one of them had got his foot in his breakfast. And then she gave them some coffee. And they were up again. And one of the tubes went click, click, click, and it was two in the morning. And it was her, she was up as well."
SUBJECT = "Fruit flies sleep, discovered 2000, kept awake all night by a tilting machine and nap the next day, infrared beam tubes"
ORIGIN = {
    "maker": "a fly who had been up all night",
    "today": "zzz",
    "needs": "five more minutes",
}
GLASS, BEAM, FLY = W.TEAMS


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the fly and he is gone, and the core is what he is dreaming about
    FY = -800; PF = "that is the fly and he has got his head down"; b0 = P(120, -590, -330)
    ball(P(420, -520, -200), P(270, 150, 170), FLY, PF, 58, 16, lambda v: W.BLUE if int((v[0] + 1) * 5) % 2 and v[1] > -0.3 else FLY, lambda v: True); ball(P(90, -560, -330), P(150, 130, 140), FLY, PF, 48, 15, None, None); h = P(-130, -650, -420); ball(h, P(104, 100, 100), FLY, PF, 38, 14, None, None)
    for e in (-1, 1): c = h + P(-46, 24, e * 70 - 20); ball(c, P(74, 82, 60), BEAM, "and those are his eyes and they do not shut", 26, 14, lambda v: W.BLUE if v[1] > 0.7 else BEAM, None)
    for e in (-1, 1):
        d = W.unit(P(0.86, 0.32, e * 0.34)); s_ = W.unit(np.cross(d, UP)) ; r0 = P(120, -440, -330 + e * 60)
        for m in range(9): wd = 120 * math.sin(math.pi * (m + 0.8) / 10); [fill(w, r0 + d * (50 + 74 * m) + s_ * z * wd * 0.62, W.unit(np.cross(s_, d) * -1 if np.cross(s_, d)[1] < 0 else np.cross(s_, d)), d, (wd * 0.58, 11, 69), W.BLUE if (m + z) % 4 == 0 else GLASS, "and those are his wings and they are put away", 446, 1130) for z in (-1, 0, 1)]
    for e in (-1, 1): [tube(w, [P(x, -620, -330 + e * 90), P(x + dx * 0.6, -600, -330 + e * 190), P(x + dx, -770, -330 + e * 260)], [22, 18, 13], FLY, "and those are his feet and one is in his breakfast", 7, 44) for x, dx in ((-10, -110), (120, 10), (240, 130))]
    # those are the tubes and they have all got one in, and that is the red light and it goes click
    PG = "those are the tubes and they have each got a fly in"; PB = "that is the red light and it goes click"
    for g in range(15):
        a = math.radians(-20 + 15.8 * g); r = 760; c = P(math.cos(a) * r, 0, math.sin(a) * r)
        if math.sin(a) < -0.35: continue
        for m in range(11):
            y = -560 + 100 * m; q = c + UP * y
            if np.linalg.norm(q) > 1100: continue
            [fill(w, q + P(math.cos(b), 0, math.sin(b)) * 64, P(math.cos(b), 0, math.sin(b)), UP, (30, 12, 94), W.BLUE if m in (0, 10) or i == 2 else GLASS, PG, 446, 1130) for i in range(5) for b in [math.tau * i / 5 + a]]
        y = -500 + 60 * (g % 2); ball(c + UP * y, P(34, 50, 34), FLY, PG, 22, 12, None, None); ball(c + UP * (y - 62), P(24, 22, 24), BEAM, PG, 15, 11, None, None); ball(c - UP * 640, P(50, 40, 50), FLY, "and that is their breakfast", 28, 12, None, None)
    [fill(w, P(math.cos(a) * r, 40, math.sin(a) * r), UP, P(-math.sin(a), 0, math.cos(a)), (22, 22, r * 0.052 * 0.9), BEAM if i % 5 else W.BLUE, PB, 446, 1130) for r in (650, 880) for i in range(76) for a in [math.radians(-28 + 3.15 * i)]]
    # that is the arm that tips you over, that is her and she is up as well, and that is the coffee
    PA = "that is the arm and it tips them over"; tube(w, [P(-560, 640, 120), P(-330, 700, -60), P(0, 690, -200), P(300, 600, -260), P(420, 440, -270)], [40, 38, 34, 30, 24], BEAM, PA, 9, 56, bands=lambda t, i: W.BLUE if int(t * 14) % 4 == 0 else BEAM); [fill(w, P(420 + 40 * z, 370, -270), Z, W.unit(P(z, -1, 0)), (30, 22, 90), GLASS, PA, 446, 1130) for z in (-1, 1)]; ball(P(-560, 640, 120), P(80, 80, 80), GLASS, PA, 36, 14, None, None)
    PM = "that is her and she is up as well"; c = P(-420, FY + 14, -640); f = W.unit(P(0.7, 0, -0.7)); s_ = np.cross(UP, f); man(w, c, UP, f, GLASS, 1.9, ((0.9, 0.5), (0.3, 0.2)), 0.0, part=PM); hd(c + UP * 372, 54, W.unit(f - UP * 0.4), W.BLUE, FLY, PM, 0.9); q = c + f * 140 + UP * 236 - s_ * 50; spin(q, [(0, 30), (58, 36)], "and that is the coffee", lambda m, a, i: BEAM, 26, 11); [fill(w, q + UP * (84 + 32 * m) + s_ * 10 * math.sin(m * 2), f, UP, (13, 11, 29), W.BLUE, "and that is the coffee", 446, 1130) for m in range(3)]

    floors.lay(w, "lattice", FY - 6, "and that is the bench", BEAM, FLY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are his eyes and they do not shut", "and those are his wings and they are put away", "and those are his feet and one is in his breakfast", "that is her and she is up as well", "and that is the coffee")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tubes": eye([-60, 160, -1950], [0, 0, 0], 96),
    "fly": eye([-100, -230, -1850], [120, -560, -300], 56),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Candles", "membrane": "Buoys", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caligo", "Time", 4), ("Panda", "Mass", 2), ("BarnOwl", "Charge", 4), ("StarMole", "Space", 4), ("Myrmecobius", "Time", 4))]
HIVES = []
