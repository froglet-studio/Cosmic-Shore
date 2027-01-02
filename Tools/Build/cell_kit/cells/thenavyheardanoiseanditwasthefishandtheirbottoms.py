"""Captain! It is a submarine! No, wait. It is, um. Oh.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thenavyheardanoiseanditwasthefishandtheirbottoms"
SEED = 4310
NAME = "They Had Sent Two Ships and a Helicopter"
DESCRIPTION = "It was the middle of the night. And there was a man with ear phones on, and he was listening to the sea, because there might be a submarine. And there was. It went tick tick tick prrrrp. And he put his hand up. And the captain came and he had a listen, and he had gone white. And they sent two ships, and they sent a helicopter. And they went round and round. And there were not any bubbles and there was not any oil. And the prime minister wrote a very cross letter to another country. And it did it again. And it did it for ten years! And they asked two men who knew about noises. And they had to sign a bit of paper, and they went down a corridor and into a room, and there was a man with medals and he played it to them. And they looked at each other. And one of them went to the shop. And he bought a herring, and he gave it a squeeze. And it went prrrrp. And it was that! They do it with their bottoms. And there were ten thousand million of them, and they only do it in the dark, and it is how they say, I am here, where are you, stay close. And nobody wanted to be the one who told the prime minister. And down at the bottom there is a herring, and he has done ever such a big one, and they have sent a helicopter."
SUBJECT = "Swedish navy hears submarines that were herring, fast repetitive tick, Ig Nobel prize 2004"
ORIGIN = {
    "maker": "a herring who was only saying hello",
    "today": "prrrrp",
    "needs": "pardon",
}
SEA, FISH, SHIP = W.TEAMS


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are the fish, there are ever so many, and they are all going round, and the core is the middle of it
    FY = -800; PH = "those are the herring and it is how they say hello"
    def her(c, f, k, C, part, rear=None):
        f = W.unit(f); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_); [fill(w, c + f * (52 - 40 * m) * k + s_ * e * (15, 24, 21, 11)[m] * k, W.unit(s_ * e + f * (0.4 - 0.27 * m)), f, ((46, 66, 56, 30)[m] * k, 12, 37 * k), W.BLUE if m == 1 and k < 2 else C, part, 446, 1130) for m in range(4) for e in (-1, 1)]; [fill(w, c - f * (104 + 10 * k) + u_ * e * 22 * k, s_, W.unit(-f + u_ * e * 0.9), (22 * k, 12, 42 * k), C, part, 446, 1130) for e in (-1, 1)]
    for ring, (R, y0, n, tilt) in enumerate(((560, 0, 15, 0.45), (690, 120, 18, 0.30), (800, 320, 19, 0.12), (780, -330, 18, -0.15))):
        for i in range(n):
            a = math.tau * (i + 0.37 * ring) / n; q = P(math.cos(a) * R, y0 + tilt * R * math.sin(a + ring), math.sin(a) * R); T = P(-math.sin(a), tilt * math.cos(a + ring), math.cos(a)) * (1 if ring % 2 else -1)
            if 480 < np.linalg.norm(q) < 1040: her(q, T, 1.15, (FISH, SEA, FISH, SEA)[ring], PH)
            if i % 3 == 0: [ball(q - W.unit(T) * (175 + 34 * m) + UP * 14 * m, P(13, 13, 13) * (1 + 0.2 * m), SHIP, "and those are the bubbles and it is their bottoms", 14, 11, None, None) for m in range(2) if np.linalg.norm(q - W.unit(T) * (175 + 34 * m)) > 460]
    # that is the big ship, and that is the helicopter
    PS = "that is the ship and it is looking for a submarine"; Y = 800
    for i in range(13):
        t = (i - 6) / 6; x = 620 * t; wd = 120 * (1 - max(0, t) ** 2.4) ** 0.5 if t < 0.98 else 26
        [fill(w, P(x, Y - 20 + 40 * max(0, t) ** 2, -230 + e * wd), W.unit(P(0.2 * max(0, t), -0.35, e)), X, (120, 15, 92), W.BLUE if i % 4 == 0 else SHIP, PS, 446, 1130) for e in (-1, 1)]; fill(w, P(x, Y - 86, -230), -UP, X, (max(30, wd * 1.5), 15, 92), SHIP, PS, 446, 1130)
    [fill(w, P(-60 + 74 * i, Y + 80 + 62 * j_, -230), P(0, 0, -1), UP, (69, 130 - 30 * j_, 57), W.BLUE if j_ == 1 else SHIP, PS, 446, 1130) for i in range(3) for j_ in range(3) if j_ < 2 or i == 1]; [fill(w, P(-330, Y + 60, -230) + P(-30 * m, 14 * m, 0), UP, X, (24, 24, 28), SEA, PS, 446, 1130) for m in range(4)]
    PL = "that is the helicopter and it cost a lot of money"; c = P(560, 640, -560); ball(c, P(96, 68, 64), SEA, PL, 36, 14, lambda v: W.BLUE if v[0] < -0.45 and v[1] > -0.2 else SEA, None); [fill(w, c + X * (116 + 50 * m) + UP * 14, Z, X, (30 - 4 * m, 24, 47), SEA, PL, 446, 1130) for m in range(4)]; [fill(w, c + X * 312 + UP * (14 + 44 * e), Z, UP, (22, 12, 40), SHIP, PL, 446, 1130) for e in (-1, 1)]; fill(w, c + UP * 92, Z, UP, (24, 24, 44), SHIP, PL, 446, 1130); [fill(w, c + UP * 122 + (X * math.cos(b) + Z * math.sin(b)) * (60 + 74 * m), UP, X * math.cos(b) + Z * math.sin(b), (30, 12, 70), W.BLUE if m == 2 else SHIP, PL, 446, 1130) for n in range(4) for b in [math.tau * n / 4 + 0.4] for m in range(3)]
    PW = "that is the string and it has got an ear on the end"; tube(w, [P(-420, 700, -260), P(-560, 420, -480), P(-600, 60, -560), P(-560, -260, -600)], [13, 13, 13, 13], SHIP, PW, 5, 56); spin(P(-560, -260, -600), [(0, 20), (70, 60), (110, 110)], PW, lambda m, a, i: W.BLUE if i % 3 == 0 else SHIP, 34, 13, ax=W.unit(P(0.6, -0.8, 0)), sx=Z)
    # that is the one that did it, and there is the prime minister and he is cross
    PO = "that is the one that did it and he is ever so proud"; c = P(60, -590, -700); her(c, P(-0.95, 0.12, -0.25), 3.0, FISH, PO); fill(w, c + P(-150, 24, -74), W.unit(P(-0.3, 0, -1)), UP, (26, 14, 26), SHIP, PO, 446, 1130); [ball(c + P(420 + 52 * m, -10 + 40 * (m % 2) + 18 * m, 70 + 30 * m), P(1, 1, 1) * (26 + 9 * m), W.BLUE if m % 2 else SHIP, "and that is how big it was", 22, 12, None, None) for m in range(4)]
    PP = "that is the prime minister and nobody wants to tell him"; c = P(-420, FY + 14, -640); f = W.unit(P(0.5, 0, -0.85)); s_ = np.cross(UP, f); man(w, c, UP, f, SHIP, 1.8, ((0.6, 1.9), (0.6, 1.9)), 0.0, part=PP); hd(c + UP * 353, 53, f, W.BLUE, SEA, PP); [fill(w, c + UP * 356 + f * 60 + s_ * e * 22 + UP * 16, f, W.unit(s_ * e + UP * 0.6), (12, 13, 36), SEA, PP, 446, 1130) for e in (-1, 1)]
    PA = "those are the two men and they went to the shop"
    for g, (x, z) in enumerate(((470, -600), (610, -480))): c = P(x, FY + 14, z); f = W.unit(P(-0.7, 0, -0.7)); man(w, c, UP, f, (SEA, FISH)[g], 1.65, ((1.4, 0.6), (0.3, 0.3)), 0.0, part=PA); hd(c + UP * 323, 47, f, W.BLUE, (FISH, SHIP)[g], PA); (her(c + f * 170 + UP * 250, UP, 0.95, FISH, "and that is the one that they squeezed") if g == 0 else None)

    floors.lay(w, "floes", FY - 6, "and that is the bottom of the sea", SHIP, SEA)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the one that did it and he is ever so proud", "and that is how big it was", "that is the helicopter and it cost a lot of money", "that is the string and it has got an ear on the end", "that is the prime minister and nobody wants to tell him", "those are the two men and they went to the shop", "and that is the one that they squeezed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shoal": eye([-60, 160, -1950], [0, 40, 0], 98),
    "bottom": eye([0, -330, -1850], [40, -560, -700], 58),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Fishbones", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("EagleRay", "Mass", 2), ("Lybia", "Space", 4), ("Eunice", "Charge", 4), ("Megaptera", "Time", 2), ("Zanclus", "Mass", 4))]
HIVES = []
