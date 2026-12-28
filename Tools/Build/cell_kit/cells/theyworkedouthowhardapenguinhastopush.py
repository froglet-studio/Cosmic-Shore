"""Do not stand there. No, not there either. Get behind me.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyworkedouthowhardapenguinhastopush"
SEED = 4330
NAME = "He Got Up and He Turned Round and He Bent Over"
DESCRIPTION = "And she has got eggs, and if she gets off them they get cold. And so when she has to go, she has to go from there. And she gets up and she turns her back, and she puts her head down, and she lifts up her tail. And it goes! And it goes right over the edge of the nest and it goes on for as long as a bed. And there are lines all round every nest like a sun, and they are white, and they are pink if it was shrimps. And two men saw a photograph. And they said, how hard would you have to push. And they did it properly. And they got out a ruler, and they looked up how thick it is, and it is a bit like paint. And they did a drawing of her with arrows on. And it is a lot! It is four times as hard as you. It is like the tyre on a bus. And they sent it in and it was printed. And they got a prize, and they were not allowed in to America to fetch it. And next door is always just coming home when she does it. And she says sorry, and it is his own fault for having it there."
SUBJECT = "Pressures produced when penguins pooh, chinstrap and Adelie nests with streaks like rays, Ig Nobel fluid dynamics 2005"
ORIGIN = {
    "maker": "two eggs who must not get cold",
    "today": "a ruler and a photograph",
    "needs": "somebody who said sorry to next door",
}
BIRD, SHRIMP, STONE = W.TEAMS


def build(w):
    ball, rows, hd = on(w, "ball", "rows", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    def mask(fn, z, part, s=74):
        for i in range(-14, 15):
            for j_ in range(-14, 15):
                x, y = i * s + s / 2 * (j_ % 2), j_ * s * 0.97 + 10; C = fn(x, y)
                if C is not None and 468 < math.hypot(x, y) < 1062 and y > -700: fill(w, P(x, y, z), P(0, 0, -1), UP, (s - 5, 18, s - 7), C, part, 446, 1130)
    # that is her and she has got a strap on her chin, and the core is her front, and those are the lines and they go all round like a sun
    FY = -800; PF = "that is her and she cannot leave the eggs"; PL = "and those are the lines and they go all round like a sun"
    def coat(x, y):
        a = abs(x); body = (x / 610) ** 2 + ((y + 40) / 700) ** 2 < 1; head = (x / 270) ** 2 + ((y - 720) / 250) ** 2 < 1
        if head: return BIRD if y > 760 or a > 190 else SHRIMP if abs(y - 620) < 30 else W.BLUE
        return BIRD if body else None
    mask(coat, 30, PF)
    for e in (-1, 1): [fill(w, P(e * (640 + 52 * m), 150 - 92 * m, 20), P(0, 0, -1), W.unit(P(e * 0.5, -0.9, 0)), (104 - 12 * m, 20, 98), BIRD if m % 3 else W.BLUE, "and those are her flippers", 446, 1130) for m in range(5)]; fill(w, P(e * 92, 800, 4), P(0, 0, -1), UP, (40, 16, 40), W.BLUE, "and that is her eye and she is thinking about it", 446, 1130)
    [fill(w, P(0, 712 - 26 * m, -20 - 36 * m), W.unit(P(0, 0.8, -0.6)), W.unit(P(0, -0.5, -0.9)), (62 - 18 * m, 22, 42), SHRIMP, "and that is her beak", 446, 1130) for m in range(3)]
    for k in range(22):
        a = math.tau * (k + 0.5) / 22; d = P(math.cos(a), math.sin(a), 0); s_ = P(-d[1], d[0], 0); n = 3 + (k * 5) % 4
        for m in range(n):
            q = d * (800 + 70 * m) + P(0, 0, 150)
            if q[1] > -700 and np.linalg.norm(q) < 1110: fill(w, q, P(0, 0, -1), d, (38 + 5 * m, 16, 66), (W.BLUE, SHRIMP, STONE)[k % 3], PL, 446, 1130)
    # that is the nest and those are the eggs, and that is her bending over and there it goes
    PN = "that is the nest and it is all stones"; PE = "and those are the eggs"; c = P(-40, FY + 14, -700); [ball(c + P(math.cos(b) * 150, 26, math.sin(b) * 110), P(34, 28, 34), STONE if m % 3 else W.BLUE, PN, 20, 12, None, None) for m in range(14) for b in [math.tau * m / 14]]; [ball(c + P(e * 48, 40, 0), P(38, 48, 38), W.BLUE, PE, 22, 12, None, None) for e in (-1, 1)]
    def peng(c, f, k, bend, Q, C):
        s_ = np.cross(UP, f); ax = W.unit(UP * (0.35 if bend else 1) + f * (0.94 if bend else 0)); m_ = c + UP * (150 if bend else 160) * k; rows(m_, P(78, 140, 78) * k, 34, 13, Q, lambda q, r, i: W.BLUE if q[2] > 0.45 else C, lambda q: True, ax, s_); h = m_ + ax * 176 * k; ball(h, P(50, 50, 50) * k, C, Q, 26, 12, None, None); fill(w, h + (f if not bend else W.unit(f - UP * 0.4)) * 66 * k, UP, f, (24, 18, 44), SHRIMP, Q, 446, 1130); [fill(w, m_ + s_ * e * 98 * k + ax * 10, W.unit(s_ * e), W.unit(-ax + s_ * e * 0.3), (40 * k, 12, 110 * k), C, Q, 446, 1130) for e in (-1, 1)]; [fill(w, c + s_ * e * 34 * k + f * 14 + UP * 8, UP, f, (40, 14, 62), SHRIMP, Q, 446, 1130) for e in (-1, 1)]
    peng(P(210, FY + 14, -720), W.unit(P(-0.95, 0, -0.2)), 1.25, True, "that is her when she bends over", BIRD); PJ = "and there it goes and it is as long as a bed"; a0 = P(330, FY + 260, -700); [fill(w, a0 + P(56 * m, 24 * m - 9 * m * m, 14 * m), W.unit(P(0.2, 0, -1)), W.unit(P(1, 0.4 - 0.32 * m, 0.2)), (24 + 4 * m, 22, 54), W.BLUE if m % 2 else SHRIMP, PJ, 446, 1130) for m in range(6)]
    PM = "that is the man with the ruler and he is doing it properly"; c = P(-430, FY + 14, -660); f = W.unit(P(0.8, 0.0, -0.5)); man(w, c, UP, f, STONE, 1.8, ((0.8, 1.2), (0.4, 0.4)), 0.0, part=PM); hd(c + UP * 352, 52, f, W.BLUE, BIRD, PM); [fill(w, c + P(40, 250, -120) + X * 40 * m, P(0, 0, -1), X, (40, 14, 36), SHRIMP if m % 2 else W.BLUE, "and that is the ruler", 446, 1130) for m in range(6)]
    PO = "that is next door and he is just coming home"
    for g in range(7): a = math.radians(0 + 30 * g); o = P(math.cos(a), 0, math.sin(a)); peng(o * 800 + UP * (FY + 14), -o, 1.1, False, PO, (BIRD, STONE)[g % 2])

    floors.lay(w, "floes", FY - 6, "and that is the ice and it was white", SHRIMP, STONE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is her eye and she is thinking about it", "and that is her beak", "and there it goes and it is as long as a bed", "that is her when she bends over", "and those are the eggs", "and that is the ruler", "that is the man with the ruler and he is doing it properly")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "penguin": eye([-60, 160, -1950], [0, 80, 0], 98),
    "nest": eye([0, -330, -1850], [0, -620, -700], 58),
    "side": eye([1300, 650, -1450], [0, 40, 0], 86),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Icicles", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gazelle", "Time", 4), ("Owl", "Space", 2), ("Solifuge", "Charge", 4), ("Goose", "Mass", 3), ("Elasmotherium", "Mass", 2))]
HIVES = []
