"""He is thinking. Leave him. He is THINKING.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heputaboxonaboxandhegotthebanana"
SEED = 4270
NAME = "He Sat Down for a Bit and Then He Got Up Very Quickly"
DESCRIPTION = "There was an island, and there was a man there and he could not go home because of the war. And there were some chimps. And one of them was called Sultan and he was the cleverest. And there was a banana, and it was hanging on a string. And he jumped. And he jumped again. And he got a stick and he threw it at the banana, and he shouted at it. And then he went and he sat in the corner with his back to everybody. And there was a box. And it had been there all day, and it was just a box. And he looked at it. And you could see it happen. And he got up, and he got the box, and he pushed it right across the yard, and he got on it, and he got it. And the next day the banana was higher. And so there were two boxes. And he put one on the other one, and he put it on the corner, and it was all wobbly, and there was another chimp holding on to it and he was not helping. And he was up there on one foot. And there were three boxes, and there were four. And they were all in a crowd at the bottom and they were looking up. And nobody told him. And the man had a note book, and he wrote, he had an idea. And that was all that he wrote on that day. And on the next day there were no boxes. And Sultan had a look round. And he took the man by the hand. And he walked him over, very nicely. And he climbed up him."
SUBJECT = "Wolfgang Kohler, Sultan the chimpanzee, Tenerife 1914, stacked crates to reach a banana, insight learning"
ORIGIN = {
    "maker": "a chimp called Sultan, sitting in the corner",
    "today": "he had an idea",
    "needs": "another box",
}
BOX, CHIMP, YARD = W.TEAMS


def build(w):
    ball, disc, hd = on(w, "ball", "disc", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the box, the core is in it, it is what he was thinking about
    FY = -800; PB = "that is the box and it had been there all day"
    def crate(c, h, tw, part, C, st=66, open_=False):
        ux = P(math.cos(tw), 0, math.sin(tw)); uz = P(-math.sin(tw), 0, math.cos(tw)); k = max(2, round(2 * h[0] / st)); r = max(1, round(2 * h[1] / 78))
        for (o, s_, a_, b_) in ((ux, uz, h[0], h[2]), (-ux, uz, h[0], h[2]), (uz, ux, h[2], h[0]), (-uz, ux, h[2], h[0])):
            for i in range(k):
                for j_ in range(r):
                    if open_ and j_ not in (0, r - 1) and i not in (0, k - 1): continue
                    fill(w, c + o * a_ + s_ * ((i + 0.5) / k * 2 - 1) * (b_ - 14) + UP * ((j_ + 0.5) / r * 2 - 1) * h[1], o, s_, (2 * h[1] / r * 0.88, 20, 2 * b_ / k * 0.92), W.BLUE if (i * 3 + j_ * 5) % 11 == 0 else C, part, 446, 1130)
        if not open_: [fill(w, c + UP * h[1] + ux * ((i + 0.5) / k * 2 - 1) * h[0] * 0.92 + uz * ((j_ + 0.5) / 3 * 2 - 1) * h[2] * 0.92, UP, uz, (2 * h[0] / k * 0.85, 18, 2 * h[2] / 3 * 0.85), C, part, 446, 1130) for i in range(k) for j_ in range(3)]
    crate(P(0, 0, 0), (560, 440, 560), 0.35, PB, BOX, 100, True)
    crate(P(60, -630, -120), (300, 140, 250), -0.2, "and that is the first one", CHIMP); crate(P(-90, 610, -40), (210, 130, 190), 0.55, "and that is the third one and it is wobbling", BOX); crate(P(330, -715, 420), (120, 70, 110), -0.3, "and that is the fourth one and it is coming", YARD)
    # that is him and he is on one foot, and that is the banana
    def chimp(c, u, f, k, part, arms, C=CHIMP, face=W.BLUE):
        s_ = np.cross(u, f); ball(c + u * 78 * k, P(50, 62, 46) * k, C, part, max(20, 26 * k), 12, lambda v: face if v @ f > 0.75 else C, None); h = c + u * 170 * k + f * 14 * k; ball(h, P(44, 44, 42) * k, C, part, max(18, 23 * k), 12, lambda v: face if v @ f > 0.55 else C, None); fill(w, h + f * 50 * k - u * 12 * k, f, s_, (24 * k, 22 * k, 34 * k), face, part, 446, 1130)
        for e in (-1, 1):
            disc(h + s_ * e * 54 * k, W.unit(f + s_ * e * 0.5), 19 * k, face, part, 18, 11); fill(w, h + f * 48 * k + s_ * e * 16 * k + u * 12 * k, f, u, (13, 13, 15), YARD, part, 446, 1130); d = arms[(e + 1) // 2]; tube(w, [c + s_ * e * 48 * k + u * 118 * k, c + (s_ * e * 48 + s_ * e * 30) * k + u * 118 * k + d * 60 * k, c + s_ * e * 60 * k + u * 118 * k + d * 150 * k], [19 * k, 17 * k, 14 * k], C, part, 6, 30); tube(w, [c + s_ * e * 24 * k + u * 40 * k, c + s_ * e * 50 * k + u * 22 * k + f * 24 * k, c + s_ * e * 34 * k], [20 * k, 17 * k, 14 * k], C, part, 6, 26)
    chimp(P(-60, 772, -60), W.unit(P(0.3, 1, -0.1)), P(0, 0.1, -1), 1.25, "that is Sultan and he is on one foot", (W.unit(P(-1, 0.3, 0)), W.unit(P(0.9, 0.45, -0.1))))
    PN = "that is the banana"; [fill(w, P(410 + 34 * math.sin(b) * 5.2, 880 + 170 * (1 - math.cos(b)), -60), W.unit(P(math.sin(b) * 0, 0, -1)), W.unit(P(math.cos(b), math.sin(b), 0)), (74 - 20 * abs(b), 44, 46), YARD if abs(b) < 1.0 else CHIMP, PN, 446, 1130) for m in range(7) for b in [-1.2 + 0.4 * m]]
    # that is him thinking, it is the same one, and those are the ones who are not helping
    PT_ = "that is him thinking and leave him alone"; chimp(P(-240, FY + 16, -740), UP, W.unit(P(-0.3, 0, -1)), 1.45, PT_, (W.unit(P(0.4, 0.4, -0.6)), W.unit(P(0, -0.6, -0.7)))); [ball(P(-240 + 30 * m - 14 * m, FY + 380 + 62 * m, -740 + 30 * m), P(1, 0.85, 1) * (18 + 9 * m), W.BLUE, "and that is the thought", 20, 11, None, None) for m in range(3)]
    PC = "those are the ones who are holding it and they are not helping"
    for g in range(8): a = math.radians((-20, 8, 36, 64, 100, 140, 176, 200)[g]); c = P(math.cos(a) * 780, FY + 16, math.sin(a) * 760); f = W.unit(P(-math.cos(a), 0.0, -math.sin(a))); chimp(c, W.unit(UP + f * 0.1), f, 1.25, PC, (W.unit(UP + f * 0.8), W.unit(UP * (0.2 if g % 2 else 1) + f)), (CHIMP, BOX)[g % 3 == 2])
    PM = "that is the man and he wrote he had an idea"; c = P(230, FY + 10, -790); f = W.unit(P(-0.6, 0, -0.9)); s_ = np.cross(UP, f); man(w, c, UP, f, YARD, 1.75, ((0.9, 0.3), (0.9, 0.3)), 0.0, part=PM); hd(c + UP * 343, 50, W.unit(f - UP * 0.3), W.BLUE, BOX, PM); [fill(w, c + f * 124 + UP * 216 + s_ * (z * 31) + UP * 0, W.unit(UP - f * 0.4 + s_ * z * -0.2), W.unit(f + UP * 0.4), (56, 12, 84), W.BLUE, "and that is his note book", 446, 1130) for z in (-1, 1)]

    floors.lay(w, "planks", FY - 6, "and that is the yard and there is a stick he threw", YARD, CHIMP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is Sultan and he is on one foot", "that is the banana", "that is him thinking and leave him alone", "and that is the thought", "that is the man and he wrote he had an idea", "and that is his note book")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tower": eye([-60, 160, -1950], [0, 60, 0], 96),
    "thinking": eye([-60, -330, -1850], [-20, -540, -760], 52),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Climbers", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Time", 2), ("Haliclystus", "Charge", 4), ("BlanketOctopus", "Space", 4), ("Amblyrhynchus", "Mass", 4), ("Heterocentrotus", "Space", 4))]
HIVES = []
