"""It went through THAT gap and it came back through the NEXT one.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heshonealamponahillandcaughtitwithacog"
SEED = 4292
NAME = "It Went Five Miles and Back and He Had Moved On One Tooth"
DESCRIPTION = "Light is so quick that you can not catch it. You turn it on and it is there already. And there was a man in Paris and he thought, well, I shall need something with teeth. And he had a cog and it had seven hundred and twenty teeth, and it went round if you wound it up. And he put a lamp behind it. And the light went through a gap, and it went out of his dad's window and it went over all the roofs and it went to a hill, and it was five miles away. And there was a mirror on the hill, and it came all the way back. And if the cog was slow then it came in at the same gap, and he saw a little star. And so he wound it up faster. And it went round and round and it hummed. And he had his eye on it. And the star went out! And that was because there was a tooth there now. The light had gone all the way to the hill and all the way back, and in that time the cog had moved on by one half of one tooth. And he had got it. He had got light with a tooth. And he did his sums and it was nearly right. And his dad came in and he said, what is that noise, and can I have my window back."
SUBJECT = "Hippolyte Fizeau 1849, speed of light measured with a spinning toothed wheel and a mirror five miles away, Suresnes to Montmartre"
ORIGIN = {
    "maker": "a man whose dad wanted his window back",
    "today": "faster",
    "needs": "it stopped, wait, it has gone out",
}
COG, LIGHT, ROOF = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    rod, hd, spin = on(w, "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the cog, and the core is the lamp behind it, and it has got ever so many teeth
    FY = -800; PC = "that is the cog and it is going round"; ax = W.unit(P(0.32, 0.08, -1)); sx, sz = W.tangent_pair(ax); at = lambda a, r, o=0.0: sx * math.cos(a) * r + sz * math.sin(a) * r + ax * o
    for ri, r in enumerate((500, 572, 644, 716)):
        k = round(math.tau * r / 84); [fill(w, at(a, r), ax, W.unit(-sx * math.sin(a) + sz * math.cos(a)), (66, 24, math.tau * r / k * 0.93), W.BLUE if ri == 0 or (ri == 2 and i % 3 == 0) else COG, PC, 446, 1130) for i in range(k) for a in [math.tau * i / k]]
    for i in range(30): a = math.tau * (i + 0.5) / 30; [fill(w, at(a, 784 + 62 * m), ax, sx * math.cos(a) + sz * math.sin(a), (92 - 26 * m, 26, 58), W.BLUE if m else COG, "and those are the teeth", 446, 1130) for m in range(2)]
    # that is the light, it goes through a gap and it goes to the hill and it comes back in the next one
    PL = "that is the light and it goes to the hill"; PK = "and that is the light and it is coming back"
    for i in range(20):
        t = (i + 0.5) / 20; q = P(-1010 + 2020 * t, 420 + 330 * math.sin(math.pi * t) + 60 * t, -330 + 300 * t); d = W.unit(P(2020, 330 * math.pi * math.cos(math.pi * t) + 60, 300)); s_ = W.unit(np.cross(d, UP)); u_ = np.cross(s_, d)
        [fill(w, q + (s_ * math.cos(b) + u_ * math.sin(b)) * 40, s_ * math.cos(b) + u_ * math.sin(b), d, (46, 14, 92), W.BLUE if (i + n) % 4 == 0 else LIGHT, PL, 446, 1130) for n in range(5) for b in [math.tau * n / 5]]
    for i in range(16):
        t = (i + 0.5) / 16; q = P(960 - 1700 * t, 270 + 180 * math.sin(math.pi * t), -470 - 120 * math.sin(math.pi * t)); d = W.unit(P(-1700, 180 * math.pi * math.cos(math.pi * t), -120 * math.pi * math.cos(math.pi * t)))
        [fill(w, q + UP * e * 22, -Z, d, (34, 14, 58), LIGHT, PK, 446, 1130) for e in (-1, 1) if np.linalg.norm(q) > 500]
    PM = "that is the mirror and it is on a hill five miles away"; c = P(900, 330, -120); spin(c, [(0, 40), (2, 92), (4, 148)], PM, lambda m, a, i: W.BLUE if m == 1 else COG, 46, 14, ax=W.unit(P(-1, 0, -0.5)), sx=UP)
    for j_ in range(6): k = 6 + 2 * j_; [fill(w, P(880 - 0.5 * j_ * 10 + math.cos(b) * (70 + 32 * j_), 140 - 120 * j_, -60 + math.sin(b) * (70 + 32 * j_)), W.unit(P(math.cos(b), 0.35, math.sin(b))), UP, ((70 + 32 * j_) * math.tau / k * 0.9, 16, 108), W.BLUE if (i + j_) % 6 == 0 else LIGHT, "and that is the hill", 446, 1130) for i in range(k) for b in [math.tau * i / k]]
    # those are all the roofs, and that is the window and it has not got a window in it
    PR = "those are the roofs and it goes over all of them"
    for g in range(11):
        a = math.radians(20 + 14.5 * g + (0 if g < 6 else 12)); r = 800; h = 150 + 90 * (g * 0.7549 % 1); o = P(math.cos(a), 0, math.sin(a)); s_ = P(-o[2], 0, o[0]); c = o * r + UP * (FY + 10); C = (ROOF, COG)[g % 2]
        for j_ in range(int(h // 64) + 1): [fill(w, c - o * 66 + s_ * i * 58 + UP * (34 + 64 * j_), -o, UP, (54, 15, 60), W.BLUE if i == 0 and j_ else C, PR, 446, 1130) for i in (-1, 0, 1)]
        top = 64 * (int(h // 64) + 1) + 40; [fill(w, c + UP * (top + 34) + o * e * 36 + s_ * i * 58, W.unit(UP + o * e), s_, (94, 15, 55), ROOF, PR, 446, 1130) for e in (-1, 1) for i in (-1, 0, 1)]; [fill(w, c + s_ * 40 + UP * (top + 104 + 30 * m), -o, UP, (34, 30, 28), COG, PR, 446, 1130) for m in range(2)]
    # that is him, and he is winding it, and that is his dad
    PH = "that is him and he has got his eye on it"; c = P(-300, FY + 14, -760); f = W.unit(P(0.5, 0, 0.8)); f = W.unit(P(0.9, 0, -0.35)); s_ = np.cross(UP, f); man(w, c, UP, f, LIGHT, 1.95, ((1.1, 1.0), (0.8, 0.6)), 0.1, part=PH); hd(c + UP * 382, 56, f, W.BLUE, ROOF, PH); tube(w, [c + UP * 392 + f * 66, c + UP * 400 + f * 150, c + UP * 410 + f * 230], [18, 24, 32], COG, "and that is the thing that you look in", 8, 40)
    PW = "and that is the handle and he is winding it"; q = c + f * 210 + UP * 190; spin(q, [(0, 88), (34, 88)], PW, lambda m, a, i: W.BLUE if i % 4 == 0 else COG, 32, 15, ax=-s_, sx=UP); rod(q - UP * 170, q - UP * 90, 22, ROOF, PW, 80); tube(w, [q - s_ * 40, q - s_ * 60 + UP * 60, q - s_ * 120 + UP * 64], [15, 15, 15], LIGHT, PW, 6, 40)
    PD = "that is his dad and he would like his window back"; c = P(270, FY + 14, -770); f = W.unit(P(-0.8, 0, -0.6)); s_ = np.cross(UP, f); man(w, c, UP, f, ROOF, 1.85, ((0.5, 1.9), (0.5, 1.9)), 0.0, part=PD); hd(c + UP * 363, 55, f, W.BLUE, COG, PD); [fill(w, c + UP * 340 + f * 62 + s_ * e * 26, f, W.unit(s_ * e - UP * 0.5), (18, 14, 42), COG, PD, 446, 1130) for e in (-1, 1)]
    q = P(470, FY + 20, -640); [fill(w, q + X * (i * 176) + UP * (30 + 58 * m), P(0, 0, -1), UP, (26, 24, 55), LIGHT, "and that is the window and it is on the floor", 446, 1130) for i in (-0.5, 0, 0.5) for m in range(4)]; [fill(w, q + X * e * 44 + UP * (6 + 116 * m), P(0, 0, -1), X, (24, 24, 54), W.BLUE, "and that is the window and it is on the floor", 446, 1130) for e in (-1, 1) for m in range(3)]

    floors.lay(w, "plait", FY - 6, "and that is the floor and it is up at the top", ROOF, LIGHT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the light and it goes to the hill", "that is the mirror and it is on a hill five miles away", "that is him and he has got his eye on it", "and that is the thing that you look in", "and that is the handle and he is winding it", "that is his dad and he would like his window back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cog": eye([-60, 160, -1950], [0, 0, 0], 98),
    "dad": eye([0, -330, -1850], [0, -560, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Clocks", "membrane": "Gaslights", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Acherontia", "Mass", 4), ("Llama", "Space", 2), ("Stegosaur", "Charge", 2), ("VampireSquid", "Time", 4))]
HIVES = []
