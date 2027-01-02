"""Not that hand. The OTHER hand. Click.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hecrackedonehandforsixtyyearsandnottheother"
SEED = 4274
NAME = "His Mum Said It Would Give Him Bad Fingers So He Waited"
DESCRIPTION = "There was a boy and he cracked his fingers. And his mum said, stop it, you will get bad hands. And his auntie said it as well. And his other auntie. And so he thought, right. And he cracked the left ones. And he did not crack the right ones, not ever, not even when he really wanted to. And he did it in the morning and he did it at night. And he grew up, and he got to be a doctor. And he did it at his wedding, but only the left. And people looked round on the bus. And it was sixty years. And that is thirty six thousand times, and he had worked it out. And then he got both his hands and he put them on the table, next to each other, under the lamp. And he looked at the left one. And he looked at the right one. And they were just the same. They were just two hands and they were old. And he looked up at the sky and he said, mother, you were wrong. And then he said, and what about the spinach."
SUBJECT = "Doctor who cracked the knuckles of his left hand only for sixty years, arthritis self experiment, Ig Nobel medicine 2009"
ORIGIN = {
    "maker": "a boy who was told not to",
    "today": "click",
    "needs": "another sixty years",
}
SLEEVE, BAD, GOOD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # those are his hands, that is the one he did and that is the one he did not, and they are the same
    FY = -800
    for e, C, D, PH, PK in ((-1, BAD, SLEEVE, "that is the hand he cracked and it is all right", "and those are the ones that go click"), (1, GOOD, SLEEVE, "that is the hand he did not crack and it is just the same", "and those are the ones he never did, not once")):
        c = P(e * 640, -120, -60)
        for i in range(6):
            for j_ in range(7):
                x, y = (i - 2.5) * 56, (j_ - 3) * 56; k_ = abs(x) / 190
                if j_ == 0 and i in (0, 5): continue
                [fill(w, c + P(x, y, z * 52 * math.sqrt(max(0.1, 1 - k_ * k_ * 0.7))), W.unit(P(x * 0.003, 0, z)), UP, (52, 18, 52), W.BLUE if z < 0 and j_ in (2, 4) and (i + j_) % 3 == 0 else C, PH, 446, 1130) for z in (-1, 1)]
        for n, (x, L, sp) in enumerate(((-126, 400, -0.16), (-44, 490, -0.05), (40, 470, 0.05), (122, 350, 0.17))):
            x *= -e; sp *= -e; b = c + P(x, 222, 0); u = W.unit(P(sp, 1, 0)); bend = 0.5 if e < 0 and n in (1, 2) else 0.0; pts = [b, b + u * L * 0.45, b + W.unit(u - Z * bend) * L * 0.75 - Z * 0, b + W.unit(u - Z * bend * 1.4) * L]; tube(w, pts, [40, 38, 34, 28], C, PH, 9, 46, bands=lambda t, i: W.BLUE if t > 0.86 and i in (6, 7) else C); [ball(b + u * L * q, P(48, 34, 48), D, PK, 24, 13, None, None) for q in (0.02, 0.44)]
        tube(w, [c + P(-e * 150, -70, 0), c + P(-e * 238, 60, -30), c + P(-e * 262, 170, -50)], [48, 42, 34], C, PH, 9, 46)
        spin(c + P(0, -620, 0), [(-20, 170), (380, 150), (410, 176)], "and those are his sleeves and he is a doctor", lambda m, a, i: W.BLUE if m == 1 else SLEEVE, 60, 14)
        if e < 0: [[fill(w, c + P(math.cos(a) * r, 330 + math.sin(a) * r * 0.9, -150), P(0, 0, -1), P(math.cos(a), math.sin(a), 0), (15 + 9 * (m % 2), 14, 52), W.BLUE if m % 2 else SLEEVE, "and that is the click", 446, 1130) for r in (270, 330)] for m in range(13) for a in [math.radians(20 + 26 * m)] if np.linalg.norm(c + P(math.cos(a) * 330, 330 + math.sin(a) * 300, -150)) < 1100]
    # that is his mum up there, and his aunties, and she has got her finger out
    PC = "that is his mum and those are his aunties and they are up there"; [ball(P(x, 700 + 26 * math.cos(x / 90), 60 + 40 * math.sin(x)), P(94, 58, 88), W.BLUE, "and that is the cloud", 38, 12, None, None) for x in range(-330, 331, 132)]
    for g, x in enumerate((-210, 0, 210)): c = P(x, 764, -20); spin(c, [(0, 84), (80, 52), (150, 42), (168, 18)], PC, lambda m, a, i, g=g: (SLEEVE, GOOD, BAD)[g], 32, 11); hd(c + UP * 208, 40, W.unit(P(-0.15 * (g - 1), -0.35, -1)), W.BLUE, (GOOD, BAD, SLEEVE)[g], PC, 0.6); tube(w, [c + UP * 134 - X * 40, c + UP * 150 - X * 80 - Z * 50, c + UP * 130 - X * 70 - Z * 120], [16, 14, 11], W.BLUE, PC, 6, 28)
    # that is him, he is very old, and that is the table and the lamp
    PM = "that is him and he is looking up"; c = P(-60, FY + 10, -780); f = P(0, 0, -1); man(w, c, UP, f, SLEEVE, 1.8, ((0.9, 0.2), (0.9, 0.2)), 0.0, part=PM); hd(c + UP * 353, 51, W.unit(f + UP * 0.9), W.BLUE, GOOD, PM); [fill(w, P(-60 + (i - 2) * 62, FY + 150, -880 - 0 * j_), UP, X, (110, 18, 57), GOOD, "and that is the table", 446, 1130) for i in range(5) for j_ in range(1)]; [rod(P(-60 + z * 120, FY + 140, -880), P(-60 + z * 120, FY + 20, -880), 20, GOOD, "and that is the table", 40) for z in (-1, 1)]
    PS = "and that is the spinach"; c = P(260, FY + 14, -760); spin(c, [(0, 50), (60, 112), (72, 120)], PS, lambda m, a, i: W.BLUE if i % 3 == 0 else SLEEVE, 34, 12); [fill(w, c + P(70 * math.cos(m * 2.4) * (m / 14) ** 0.5, 96 + 5 * (m % 5), 70 * math.sin(m * 2.4) * (m / 14) ** 0.5), W.unit(P(math.cos(m * 2.4) * 0.5, 1, math.sin(m * 2.4) * 0.5)), W.unit(P(math.cos(m * 2.4), 0.3, math.sin(m * 2.4))), (34, 11, 54), BAD, PS, 446, 1130) for m in range(14)]

    floors.lay(w, "rays", FY - 6, "and that is thirty six thousand times", GOOD, BAD)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the ones that go click", "and those are the ones he never did, not once", "that is him and he is looking up", "and that is the table", "and that is the spinach")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hands": eye([-60, 160, -1950], [0, 40, 0], 92),
    "table": eye([0, -330, -1850], [0, -560, -780], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Clocks", "membrane": "Knotwork", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Lemur", "Mass", 3), ("Macroglossum", "Charge", 4), ("Axolotl", "Time", 3), ("Microraptor", "Time", 4))]
HIVES = []
