"""The floor is up there. Mind your head on the carpet.
"""
import math

import numpy as np

from figures import fill, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heworeglassesthatputhisfeetontheceiling"
SEED = 4283
NAME = "On the Fifth Day the Fire Was Going the Right Way Up"
DESCRIPTION = "What you see is upside down. It is, it is upside down in your eye, and you turn it over in your head and you never notice. And there was a man and he wanted to know what would happen if you turned it over first. And so he made a tube with glass in it, and he tied it on his face. And everything was the wrong way up. And the lamp was growing out of the floor. And his feet were up there, and they were walking about. And he put out his hand to get the milk and it went the other way. And he was sick. And his wife had to cut up his dinner. And at night she put a scarf on his eyes, so that he could not peep. And that was one day. And on the third day he could go in the garden. And he heard the fire, and it was crackling, and it was over there where his hand was. And on the fifth day he was just sitting. And it all went round, very quietly, like a cat does. And it was the right way up! And he had it on for eight days. And he had a biscuit. And then he took it off. And the whole room went over. And his wife said, are you coming to bed. And he was holding on to the table."
SUBJECT = "George Stratton 1896 inverting glasses, eight days wearing a lens that turned the world upside down"
ORIGIN = {
    "maker": "a man with a tube tied on his face",
    "today": "mind your head on the carpet",
    "needs": "the fifth day",
}
MAN, ROOM, CARPET = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, spin = on(w, "ball", "rod", "disc", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the room and it is up there, that is the right way up for them, and the core is the lamp
    FY = 812; dn = -UP; PT_ = "that is the table and it is laid for dinner"
    for x, z in ((-300, -520),):
        c = P(x, 790, z); [fill(w, c + dn * 150 + X * i * 58 + Z * j_ * 58, dn, X, (54, 18, 54), W.BLUE if (i + j_) % 2 else ROOM, PT_, 446, 1130) for i in (-2, -1, 0, 1, 2) for j_ in (-1, 0, 1)]; [rod(c + X * e * 120 + Z * k * 56 + dn * 10, c + X * e * 120 + Z * k * 56 + dn * 136, 18, ROOM, PT_, 42) for e in (-1, 1) for k in (-1, 1)]; [disc(c + dn * 168 + X * e * 78, dn, 34, MAN, "and that is his dinner and she has cut it up", 20, 11) for e in (-1, 1)]; spin(c + dn * 164, [(0, 26), (60, 30), (62, 6)], "and that is the milk", lambda m, a, i: W.BLUE, 22, 11, ax=dn)
    def chair(c, f, C): s_ = np.cross(dn, f); [fill(w, c + dn * 80 + s_ * i * 44 + f * j_ * 44, dn, s_, (41, 16, 41), C, "those are the chairs", 446, 1130) for i in (-0.5, 0.5) for j_ in (-0.5, 0.5)]; [fill(w, c + dn * (106 + 44 * j_) + s_ * i * 44 - f * 52, f, dn, (40, 14, 41), C, "those are the chairs", 446, 1130) for i in (-0.5, 0.5) for j_ in range(3)]; [rod(c + dn * 6 + s_ * e * 38 + f * k * 38, c + dn * 68 + s_ * e * 38 + f * k * 38, 14, C, "those are the chairs", 32) for e in (-1, 1) for k in (-1, 1)]
    chair(P(-540, 792, -480), W.unit(P(1, 0, 0)), CARPET); chair(P(-40, 792, -560), W.unit(P(-1, 0, 0.1)), CARPET)
    PF = "that is the fire and he can hear it"; c = P(420, 790, -420); f = W.unit(P(-0.5, 0, -0.85)); s_ = np.cross(dn, f)
    for i in range(-3, 4):
        for j_ in range(5):
            if abs(i) < 2 and j_ < 3: continue
            fill(w, c + s_ * i * 56 + dn * (30 + 54 * j_), f, dn, (52, 44, 50), W.BLUE if j_ == 4 else MAN if (i + j_) % 2 else ROOM, PF, 446, 1130)
    [fill(w, c + s_ * (-54 + 36 * m) + dn * (34 + 30 * (m % 2) + 14), f, W.unit(dn + s_ * 0.2 * math.sin(m * 2)), (26, 18, 74 + 26 * (m % 2)), CARPET, PF, 446, 1130) for m in range(4)]
    PL = "that is his wife and she says are you coming to bed"; c = P(160, 792, -640); f = W.unit(P(-0.4, 0.0, -0.9)); s_ = np.cross(dn, f); spin(c, [(0, 112), (120, 78), (200, 50), (222, 26)], PL, lambda m, a, i: W.BLUE if m == 1 and i % 2 else MAN, 36, 12, ax=dn)
    h = c + dn * 262; ball(h, P(44, 46, 44), W.BLUE, PL, 24, 12, None, None); ball(h + dn * 34 - f * 14, P(46, 30, 46), CARPET, PL, 22, 12, None, None); [ball(h + f * 42 + s_ * e * 16 + dn * 6, P(12, 12, 12), ROOM, PL, 11, 11, None, None) for e in (-1, 1)]
    PC = "that is the cat and it does not mind"; c = P(-120, 790, -780); ball(c + dn * 40, P(42, 40, 60), CARPET, PC, 24, 12, None, None); ball(c + dn * 78 - Z * 48, P(32, 30, 30), CARPET, PC, 18, 12, None, None); [fill(w, c + dn * 112 - Z * 48 + X * e * 18, Z, dn, (18, 12, 24), CARPET, PC, 446, 1130) for e in (-1, 1)]; tube(w, [c + dn * 40 + Z * 56, c + dn * 80 + Z * 90, c + dn * 120 + Z * 84], [14, 12, 10], CARPET, PC, 6, 28)
    PS = "that is the lamp and it is growing out of the floor, and that is the picture of his auntie"; [rod(P(x, 790, z), P(x, 520, z), 18, ROOM, PS, 48) for x, z in ((-640, 80), (640, 60))]; [spin(P(x, 420, z), [(0, 44), (110, 104)], PS, lambda m, a, i: W.BLUE if i % 3 == 0 else ROOM, 38, 12) for x, z in ((-640, 80), (640, 60))]
    for g in range(9): a = math.radians(10 + 20 * g); q = P(math.cos(a) * 860, 560, math.sin(a) * 800); n_ = W.unit(P(-math.cos(a), 0, -math.sin(a))); t_ = P(-math.sin(a), 0, math.cos(a)); [fill(w, q + t_ * i * 84 + UP * j_ * 90, n_, UP, (80, 14, 84), W.BLUE if (i + j_ + g) % 3 == 0 else ROOM, "and that is the wall paper", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1) if np.linalg.norm(q + t_ * i * 84 + UP * j_ * 90) < 1090]
    # that is him, he is down here, that is the tube and it is tied on, and he is reaching for the milk
    PM = "that is him and he is holding on"; h = P(0, -630, -230); f = W.unit(P(0.05, 0.42, -1)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_); ball(h, P(140, 160, 140), W.BLUE, PM, 46, 15, lambda v: CARPET if v[1] > 0.35 or v[2] > 0.3 else W.BLUE, None); spin(P(0, -1010, -190), [(0, 330), (100, 300), (190, 190), (230, 100)], PM, lambda m, a, i: MAN if i % 4 else CARPET, 58, 16)
    [fill(w, h + s_ * e * 146 + u_ * 6, s_ * e, u_, (44, 20, 66), W.BLUE, PM, 446, 1130) for e in (-1, 1)]; [fill(w, h + f * 146 + s_ * (z * 34) - u_ * 92, f, W.unit(s_ - u_ * z * 0.4), (16, 14, 36), CARPET, PM, 446, 1130) for z in (-1, 0, 1)]
    PG = "and that is the tube and there is glass in it"
    for e in (-1, 1): q = h + f * 130 + s_ * e * 66 + u_ * 34; spin(q, [(0, 58), (90, 58), (180, 58), (196, 72)], PG, lambda m, a, i: ROOM if m % 2 else CARPET, 34, 14, ax=f, sx=s_); disc(q + f * 176, f, 44, W.BLUE, PG, 26, 12)
    [fill(w, h + (s_ * math.cos(b) + f * math.sin(b)) * 156 + u_ * 34, s_ * math.cos(b) + f * math.sin(b), u_, (34, 14, 50), MAN, "and that is the string", 446, 1130) for m in range(14) for b in [math.tau * m / 14] if math.sin(b) < 0.55]
    for e, tip in ((-1, P(-560, -330, -560)), (1, P(610, -520, -420))): tube(w, [P(e * 270, -830, -230), P(e * 480, -760, -360), tip], [66, 54, 40], MAN, PM, 10, 48); [fill(w, tip + W.unit(P(e * 0.3 + 0.25 * m, 1, -0.4)) * (56 + 0 * m), Z, W.unit(P(e * 0.3 + 0.25 * m, 1, -0.4)), (18, 18, 62), W.BLUE, PM, 446, 1130) for m in (-1, 0, 1, 2)]; ball(tip, P(44, 40, 36), W.BLUE, PM, 24, 12, None, None)

    floors.lay(w, "rug", FY - 6, "that is the carpet and it is on the ceiling", ROOM, CARPET)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the tube and there is glass in it", "and that is the string", "and that is the milk", "and that is his dinner and she has cut it up", "that is his wife and she says are you coming to bed", "that is the cat and it does not mind")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "over": eye([-60, 60, -1950], [0, 0, 0], 96),
    "carpet": eye([0, 330, -1850], [0, 560, -760], 54),
    "side": eye([1300, -350, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Space", 2), ("Tarsier", "Time", 4), ("Micromys", "Mass", 4), ("Helix", "Charge", 4), ("Myrmecobius", "Mass", 4))]
HIVES = []
