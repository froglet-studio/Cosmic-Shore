"""Put your hand out flat. Now. Is it a dog?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theychosethefoxeswhowaggedandtheirearsfelldown"
SEED = 4320
NAME = "And Then One of Them Wanted to Come In"
DESCRIPTION = "And there was a farm and it was all foxes and it was so cold that your eyes stuck. And they bit. And a man said, I want to know how you get a dog. And so he went along with a big glove, and he put it in. And if a fox bit the glove he said no thank you. And if a fox only looked at it he put a tick. And he let the ones with a tick have the babies. And then he did it again with the babies. And he did it again. And it was four goes and one of them wagged! And nobody had told him about wagging. And he did it again. And then there was one that licked. And then it all went funny. Their ears flopped down. And their tails went curly like a pig's. And they came out in patches, like a cow. And he had not asked for any of that. He only asked for nice. And they barked when a car came. And one of them went home with a lady and slept on the bed, and she sat on the step with her at night. And it had been fifty years and it was still cold. And they all come to the front now when they hear the boots."
SUBJECT = "Dmitry Belyaev and Lyudmila Trut from 1959, tame silver foxes in Siberia get floppy ears, curly tails and spots"
ORIGIN = {
    "maker": "a man with a big glove",
    "today": "dinner at five",
    "needs": "a fox who only looked at it",
}
FOX, SNOW, GLOVE = W.TEAMS


def build(w):
    ball, disc, rows, hd = on(w, "ball", "disc", "rows", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her and she has come to the front, and the core is her nose and it is wet
    FY = -800; PF = "that is her and she has heard the boots"
    for i in range(-9, 10):
        for j_ in range(-9, 9):
            x, y = i * 78 + 39 * (j_ % 2), j_ * 78 + 60; wd = 700 - 0.62 * (y - 330) if y > 330 else 760 - 0.2 * (330 - y) if y > -60 else 680 - 0.95 * (-60 - y)
            if abs(x) > wd or math.hypot(x, y) < 452 or y < -590: continue
            z = 30 + 0.00034 * (x * x) + (0.0002 * y * y); eye_ = math.hypot(abs(x) - 390, y - 350) < 84
            if eye_: continue
            fill(w, P(x, y, z), W.unit(P(x * 0.0007, y * 0.0004, -1)), UP, (73, 20, 73), W.BLUE if y < 0.55 * abs(x) - 330 else W.BLUE if abs(x) < 40 and y > 520 else FOX, PF, 446, 1130)
    for e in (-1, 1): ball(P(e * 400, 350, 60), P(66, 66, 44), GLOVE, "those are her eyes and she is looking at you", 26, 14, None, None); fill(w, P(e * 388, 364, 6), P(0, 0, -1), UP, (30, 12, 34), W.BLUE, "those are her eyes and she is looking at you", 446, 1130)
    # that ear is up, and that ear has fallen down and nobody asked it to
    PU = "that ear is up"; PD = "and that ear has fallen down and nobody asked it to"
    for m in range(5):
        n = 5 - m; [fill(w, P(-500 + (i - (n - 1) / 2) * 68 - 14 * m, 650 + 74 * m, 60), W.unit(P(-0.1, 0.1, -1)), UP, (63, 20, 69), GLOVE if 0 < i < n - 1 else FOX, PU, 446, 1130) for i in range(n) if math.hypot(500 + 14 * m, 650 + 74 * m) < 1090]
    for m in range(6):
        n = 5 - (m > 1) - (m > 3) - (m > 4); y = 700 - 72 * m if m > 1 else 640 + 70 * m; [fill(w, P(560 + 26 * m + (i - (n - 1) / 2) * 68, 740 - 70 * m, -40 - 10 * m), W.unit(P(0.25, 0.1, -1)), W.unit(P(0.2, -1, 0)), (63, 20, 65), W.BLUE if m == 5 else FOX if i % 3 else GLOVE, PD, 446, 1130) for i in range(n)]
    # that is her tail and it has gone curly like a pig, and it is wagging
    PT_ = "that is her tail and it is wagging"; tube(w, [P(560, -560, 420), P(800, -380, 480), P(960, -60, 460), P(900, 260, 420), P(740, 200, 470)], [60, 84, 96, 76, 40], FOX, PT_, 9, 60, lambda t, i: W.BLUE if t > 0.8 else FOX)
    # that is him with the glove, and that is the one that licked, and that is the one who still bites
    PM = "that is the man and that is the glove"; c = P(-270, FY + 14, -750); f = W.unit(P(0.85, 0, -0.45)); man(w, c, UP, f, SNOW, 1.95, ((1.1, 0.5), (0.2, 0.2)), 0.0, part=PM); hd(c + UP * 382, 55, f, W.BLUE, GLOVE, PM); disc(c + UP * 430, UP, 74, FOX, "and that is his hat and it is not off anybody", 38, 14); q = c + f * 186 + UP * 190; [fill(w, q + f * 40 * m, UP, f, (72 - 8 * m, 60, 38), GLOVE, "that is the glove and there are teeth marks", 446, 1130) for m in range(3)]
    def fx(c, f, C, k, Q):
        rows(c + UP * 74 * k, P(56, 74, 56) * k, 32, 12, Q, lambda q, r, i: W.BLUE if q[1] < -0.3 and (i % 3 == 0) else C); h = c + UP * 172 * k + f * 24 * k; ball(h, P(48, 44, 46) * k, C, Q, 25, 12, None, None); s_ = np.cross(UP, f); fill(w, h + f * 70 * k - UP * 8, UP, f, (30, 26, 52), W.BLUE, Q, 446, 1130); [fill(w, h + UP * 66 * k + s_ * e * 34 * k, f, W.unit(UP + s_ * e * 0.3), (34, 13, 48), C, Q, 446, 1130) for e in (-1, 1)]; tube(w, [c + UP * 40 - f * 60 * k, c + UP * 100 - f * 120 * k, c + UP * 170 - f * 100 * k], [24, 30, 20], C, Q, 6, 36)
    fx(P(60, FY + 14, -770), W.unit(P(-0.9, 0, -0.4)), FOX, 1.35, "that is the one that licked"); fx(P(400, FY + 14, -680), W.unit(P(0.6, 0, -0.7)), SNOW, 1.25, "and that is the one who still bites, and no thank you")
    PO = "those are all the others and they have come to the front as well"
    for g in range(9): a = math.radians(-20 + 27.5 * g); o = P(math.cos(a), 0, math.sin(a)); fx(o * 800 + UP * (FY + 14), -o, (FOX, SNOW, GLOVE)[g % 3], 1.15, PO)

    floors.lay(w, "furrows", FY - 6, "and that is the snow and it squeaks", SNOW, GLOVE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the glove and there are teeth marks", "and that is his hat and it is not off anybody", "that is the one that licked", "and that is the one who still bites, and no thank you", "those are her eyes and she is looking at you", "and that ear has fallen down and nobody asked it to", "that is the man and that is the glove")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fox": eye([-60, 160, -1950], [0, 60, 0], 98),
    "glove": eye([0, -330, -1850], [20, -560, -760], 56),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("YetiCrab", "Charge", 4), ("Megaloceros", "Mass", 2), ("Wolf", "Space", 2), ("StarMole", "Time", 4), ("Owl", "Space", 2))]
HIVES = []
