"""Sing to it. Go on, sing. Higher. It ANSWERED you!
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hesangtotheflameandtheflamesangback"
SEED = 4294
NAME = "If You Get the Note Wrong It Does Not Say Anything"
DESCRIPTION = "There was a man and he had a little gas flame, and it was only as big as your finger nail. And he had a long glass tube. And he put the tube down over the flame. And it started to hum. It was all by itself. And you could see it shaking, it went up and down so fast that it was a blur. And he put a bigger tube on another one, and it was lower, and he had eight. And they were all singing at once and it was like a church. And there was a professor and he was going to give a talk. And he put his hand on the glass and it stopped. And it was quiet, and it was just a flame, and it was minding its own business. And then he went right to the other end of the room, he was behind all the people. And he sang one note. And it was the wrong one. And the flame did not do anything. And he went up a little bit. And he went up a little bit more. And it was the right note. And the flame jumped! And it began to sing it back to him! And all the people turned round. And there was a lady with a high voice and she did it as well. And there was a boy and he had a cough. And the flame did the cough. No it did not, but it did wobble."
SUBJECT = "John Tyndall singing flames, gas flame in a glass tube that answers a sung note, resonance lecture 1867"
ORIGIN = {
    "maker": "a professor at the wrong end of the room",
    "today": "aaah",
    "needs": "no, higher",
}
FLAME, GLASS, ROOM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, hd, spin = on(w, "ball", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the big tube and it is the low one, and the core is the flame, and it hums
    FY = -800; PG = "that is the glass tube and it has got a flame in it"
    def pipe(c, R, y0, y1, n, C, part, st=92, wd=0.5):
        m_ = round((y1 - y0) / st)
        for i in range(n):
            a = math.tau * (i + 0.5) / n; o = P(math.cos(a), 0, math.sin(a))
            for m in range(m_):
                q = c + o * R + UP * (y0 + (y1 - y0) * (m + 0.5) / m_); ring = m in (0, m_ - 1)
                fill(w, q, o, UP, (math.tau * R / n * (0.9 if ring else wd), 13, (y1 - y0) / m_ * 0.93), W.BLUE if ring or (m * 3 + i) % 11 == 0 else C, part, 446, 1130)
    pipe(P(0, 0, 0), 520, -600, 930, 22, GLASS, PG, 90, 0.34)
    for g in range(9):
        a = math.tau * g / 9; o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0])
        for m in range(7): t = m / 6; q = o * (455 - 60 * t * t + 20 * math.sin(m * 1.7)) + UP * (-500 + 116 * m - 30) ; fill(w, q * (max(1.0, 452 / np.linalg.norm(q))), o, W.unit(UP + s_ * 0.35 * math.sin(m * 1.3 + g)), (92 * (1 - 0.8 * t) + 14, 13, 104), W.BLUE if m == 0 else FLAME, "that is the flame and it is going up and down", 446, 1130)
    # those are the other ones and they are all singing, it is like a church
    PO = "those are the other ones and it is like a church"
    for g in range(9):
        a = math.radians(-22 + 28 * g); r = 830; h = 380 + 700 * abs(math.sin(g * 0.62 + 0.5)); h = min(h, 1180); R = 74 - 3 * (g % 3); c = P(math.cos(a) * r, 0, math.sin(a) * r)
        pipe(c, R, -700, -700 + h, 7, GLASS if g % 2 else ROOM, PO, 94, 0.6); [ball(c + UP * (-690 + 62 * m), P(36 - 9 * m, 44, 36 - 9 * m), FLAME, "and each one has got its own flame", 24, 11, None, None) for m in range(3)]
        [fill(w, c + UP * (-700 + h + 60 + 58 * k_) + P(math.cos(b), 0, math.sin(b)) * (74 + 34 * k_), W.unit(UP + P(math.cos(b), 0, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (24, 14, (74 + 34 * k_) * math.tau / 8 * 0.7), ROOM, "and that is what it is singing", 446, 1130) for k_ in range(2) for n in range(8) for b in [math.tau * n / 8]]
    # that is the professor and he is at the back, and that is what he sang
    PM = "that is the professor and he sang one note"; c = P(-270, FY + 14, -780); f = W.unit(P(0.55, 0, 0.7)); f = W.unit(P(0.95, 0, -0.35)); s_ = np.cross(UP, f); man(w, c, UP, f, ROOM, 1.95, ((1.4, 0.5), (0.4, 0.2)), 0.1, part=PM); hd(c + UP * 382, 58, W.unit(f + UP * 0.35), W.BLUE, FLAME, PM); [fill(w, c + UP * (396 + 30 * k_) + f * (112 + 74 * k_) + (s_ * math.cos(b) + UP * math.sin(b)) * (24 + 26 * k_), f, -s_ * math.sin(b) + UP * math.cos(b), (18, 14, (24 + 26 * k_) * math.tau / 8 * 0.85), FLAME, "and that is the note", 446, 1130) for k_ in range(3) for n in range(8) for b in [math.tau * n / 8]]
    PL = "that is the lady and she can do it as well"; c = P(300, FY + 14, -760); f = W.unit(P(-0.8, 0, -0.6)); s_ = np.cross(UP, f); spin(c, [(0, 142), (120, 96), (220, 58), (280, 70), (330, 36)], PL, lambda m, a, i: W.BLUE if i % 6 == 0 else FLAME, 42, 13); hd(c + UP * 390, 54, W.unit(f + UP * 0.4), W.BLUE, GLASS, PL, 0.9); [ball(c + UP * 462 + s_ * e * 24, P(30, 34, 30), GLASS, PL, 20, 11, None, None) for e in (-1, 1)]
    PB = "that is the boy and he has got a cough"; c = P(30, FY + 14, -810); f = W.unit(P(0.2, 0, -1)); s_ = np.cross(UP, f); man(w, c, W.unit(UP + f * 0.15), f, GLASS, 1.35, ((1.6, 1.9), (0.2, 0.3)), 0.0, part=PB); hd(c + W.unit(UP + f * 0.15) * 265, 42, W.unit(f - UP * 0.3), W.BLUE, ROOM, PB); [ball(c + UP * (246 - 12 * g) + f * (80 + 34 * g) + s_ * (g - 1) * 26, P(15, 15, 15), ROOM, "and that is the cough", 13, 11, None, None) for g in range(3)]

    floors.lay(w, "sunflower", FY - 6, "and that is the floor of the room", FLAME, ROOM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the flame and it is going up and down", "and each one has got its own flame", "that is the professor and he sang one note", "and that is the note", "that is the lady and she can do it as well", "that is the boy and he has got a cough")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tubes": eye([-60, 160, -1950], [0, 40, 0], 98),
    "boy": eye([0, -330, -1850], [0, -570, -780], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Candles", "membrane": "Fiddles", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Theraphosa", "Space", 4), ("Corythosaurus", "Mass", 2), ("Carnotaurus", "Time", 2), ("FlyingFrog", "Space", 3), ("Carassius", "Charge", 4))]
HIVES = []
