"""Has anybody seen my nose? It is the Sunday one.
"""
import math

import numpy as np

from figures import fill, man, on, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "helosthisnoseinafightaboutasumandhehadametalone"
SEED = 4202
NAME = "He Had Glue in His Pocket and a Moose on the Stairs"
DESCRIPTION = "It was dark, and there were two men, and they were having a fight with swords, and it was about who was the best at sums. And one of them went swish. And that was the nose. And so he had one made, and it was metal, and it was shiny, and he stuck it on with glue, and he had a little pot of it in his pocket for when it went wonky. And then the king gave him an island, and he built a castle on it, and it was all for looking at the stars, and there were no telescopes yet, he did it with his eyes and a big brass ring as high as a house. And he had a very small man called Jepp who sat under the table and told the future. And he had a moose. And it was a tame moose and it went for walks next to the coach. And it went to a party at another castle, and it went up the stairs, and somebody had given it beer, and it had a lot of beer. And it came down the stairs. And that was the moose. And he wrote down where all the stars were, every night, for twenty years. And he got it right. And in the morning they had to look for his nose in the bed."
SUBJECT = "Tycho Brahe, metal nose, Uraniborg on the island of Hven, great mural quadrant, the elk who drank beer"
ORIGIN = {
    "maker": "the star that was not there yesterday",
    "today": "swish, ow, sniff, clop, glug, bump bump bump",
    "needs": "a spare one, for Sundays",
}
BRASS, NIGHT, CASTLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    hd, horse = on(w, "hd", "horse")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the big brass thing, it is as high as a house, it is for looking at the stars, and the core is the star that he found
    FY = -800; PQ = "that is the big brass thing and he did it with his eyes"; ax = W.unit(P(-0.18, 0.12, -1)); e1 = W.unit(np.cross(UP, ax)); e2 = np.cross(ax, e1)
    for r in range(3):
        R = 760 + 86 * r; n = int(math.tau * R * 0.36 / 74)
        for i in range(n):
            a = math.radians(-28 - 124 * 1.05 * i / (n - 1) + 0); a = math.radians(152 - 130 * i / (n - 1)); o = e1 * math.cos(a) + e2 * math.sin(a); t = e2 * math.cos(a) - e1 * math.sin(a); fill(w, o * R, ax, t, (80, 40 if r == 1 else 60, 70), W.BLUE if (r == 1 and i % 2) else NIGHT if r == 1 else BRASS, PQ, 446, 1130)
    for i in range(27): a = math.radians(152 - 130 * i / 26); o = e1 * math.cos(a) + e2 * math.sin(a); fill(w, o * (1016 + 0 * i) + ax * 6, ax, o, (18, 26, 60 if i % 5 == 0 else 36), W.BLUE if i % 5 == 0 else BRASS, PQ, 446, 1130)
    for d_ in (152, 22, 74): a = math.radians(d_); o = e1 * math.cos(a) + e2 * math.sin(a); t = e2 * math.cos(a) - e1 * math.sin(a); [fill(w, o * (462 + 74 * g) - ax * 20 * (d_ == 74) * -3, ax, o, (62 if d_ != 74 else 38, 44, 70), W.BLUE if g == 2 else CASTLE if d_ == 74 else BRASS, "and that is the pointer" if d_ == 74 else PQ, 446, 1130) for g in range(4 if d_ != 74 else 7)]
    # that is the castle and it is only for the stars, those are the roofs like an onion
    PC = "that is the castle and it is only for the stars"
    for (i, (d_, H, R0)) in enumerate(((20, 8, 105), (52, 6, 90), (90, 11, 150), (128, 6, 90), (160, 8, 105), (-14, 5, 85), (194, 5, 85))):
        a = math.radians(d_); c = P(math.cos(a) * 730, FY, math.sin(a) * 730)
        for r in range(H): n = max(7, int(math.tau * R0 / 74)); [fill(w, c + P(math.cos(b), 0, math.sin(b)) * R0 + UP * (44 + 82 * r), P(math.cos(b), 0, math.sin(b)), UP, (math.tau * R0 / n * 0.9, 15, 77), W.BLUE if (g + r) % 6 == 0 else NIGHT if r % 3 == 1 and g % 2 else CASTLE, PC, 446, 1130) for g in range(n) for b in [math.tau * (g + 0.5 * (r % 2)) / n]]
        for (g2, (rr, dy)) in enumerate(((1.15, 20), (1.25, 78), (0.95, 134), (0.5, 184), (0.2, 236))): n = max(5, int(math.tau * R0 * rr / 64)); [fill(w, c + P(math.cos(b), 0, math.sin(b)) * R0 * rr + UP * (82 * H + dy), W.unit(P(math.cos(b), 0.1 + 0.4 * g2, math.sin(b))), UP, (math.tau * R0 * rr / n * 0.9, 13, 56), W.BLUE if g2 == 4 else BRASS if g % 3 == 0 else NIGHT, "those are the roofs and they are like an onion", 446, 1130) for g in range(n) for b in [math.tau * g / n]]
    # that is him, that is his nose, that is the moose and he has had a lot of beer, and those are the stairs
    PH = "that is him and that is his nose"; c = P(-330, FY + 10, -690); f = W.unit(P(0.5, 0, -0.85)); s_ = np.cross(UP, f); man(w, c, UP, f, NIGHT, 1.95, ((0.9, 2.4), (0.3, 0.5)), 0.0, part=PH); h = c + UP * 382; hd(h, 56, f, W.BLUE, CASTLE, PH, False); [fill(w, h + f * (74 + 16 * g) - UP * (2 + 9 * g), f, UP, (30 + 8 * g, 24, 40 - 8 * g), BRASS, PH, 446, 1130) for g in range(2)]; n = 11; [fill(w, c + UP * 322 + (s_ * math.cos(math.tau * g / n) + f * math.sin(math.tau * g / n)) * 72, UP, s_ * math.cos(math.tau * g / n) + f * math.sin(math.tau * g / n), (36, 20, 52), W.BLUE, PH, 446, 1130) for g in range(n)]
    PM = "that is the moose and he has had a lot of beer"; c = P(330, FY + 190, -650); f = W.unit(P(-0.85, -0.42, -0.3)); horse(c, f, BRASS, 1.8, CASTLE, PM, 2.2, 0.55); hh = c + UP * 1.8 * 150 + f * 1.8 * 92 + W.unit(f + UP * 0.55) * 104 * 1.8; s_ = W.unit(np.cross(UP, f))
    for e in (-1, 1): [fill(w, hh + UP * (52 + 16 * g) + s_ * e * (48 + 46 * g), W.unit(f + UP * 0.3), W.unit(s_ * e + UP * 0.35), (58 + 16 * g, 15, 44), W.BLUE if g == 2 else CASTLE, PM, 446, 1130) for g in range(3)]; [fill(w, hh + UP * (112 + 16 * g) + s_ * e * (64 + 40 * g), f, W.unit(UP + s_ * e * 0.3), (15, 14, 44), W.BLUE, PM, 446, 1130) for g in range(4)]
    for g in range(8): [fill(w, P(230 + 62 * g, FY + 20 + 40 * g * 0.9, -640 + 8 * g + u * 86), UP, Z, (59, 30 + 0 * g, 82), W.BLUE if (g + u) % 4 == 0 else CASTLE if g % 2 else NIGHT, "and those are the stairs, bump bump bump", 446, 1130) for u in (-1, 0, 1) if np.linalg.norm(P(230 + 62 * g, FY + 20 + 36 * g, -640 + 8 * g + u * 86)) < 1085]

    floors.lay(w, "whirl", FY - 6, "that is the island and a king gave it to him", NIGHT, BRASS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and that is his nose", "that is the moose and he has had a lot of beer", "and that is the pointer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "brass": eye([-60, 160, -1950], [0, 20, 0], 92),
    "nose": eye([-60, -330, -1980], [-20, -560, -680], 48),
    "over": eye([-1250, 850, -1350], [0, 0, 0], 78),
}
PARTS = {"nucleus": "Druse", "membrane": "Compasses", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MorningGlory", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StarMole", "Time", 4), ("Chauliodus", "Mass", 4), ("Opabinia", "Charge", 4), ("Orthocone", "Space", 4), ("Zeus", "Mass", 4))]
HIVES = []
