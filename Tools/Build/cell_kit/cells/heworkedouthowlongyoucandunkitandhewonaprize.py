"""One. Two. Three. Now! Oh. Too late.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "heworkedouthowlongyoucandunkitandhewonaprize"
SEED = 4234
NAME = "It Was Three and a Half Seconds and Then You Need a Spoon"
DESCRIPTION = "It is a cup of tea and it is hot. And there is a biscuit and it is going in. And there was a man, and he was a doctor of how things soak, and he said, there must be a sum. And there is. And a biscuit is not one thing. It is a lot of bits of flour, and they are holding hands, and what they are holding hands with is sugar. And there are lots of little tunnels. And the tea comes up the tunnels, and it is going as fast as it can, and it gets to where they are holding hands. And the sugar lets go. And they all let go. And it goes, plop. And there is a hush. And it is not anybody's fault. And he did it with a hundred of them, and a stop watch, and he had to have a lot of tea. And a ginger one is three seconds and a digestive is eight. And he said, do it sideways. And if you do it sideways then the top stays dry and it holds the rest of it up, like a stretcher. And there was a prize for it, and it was for things that make you laugh first and then think. And at the bottom of the cup it is all brown, and it is very quiet, and there is half of a biscuit from Wednesday. And it is still waiting for somebody with a spoon."
SUBJECT = "Physics of biscuit dunking, Washburn equation, Ig Nobel 1999, horizontal dunk, digestive and ginger nut"
ORIGIN = {
    "maker": "a doctor of how things soak",
    "today": "one, two, three, now, oh",
    "needs": "a spoon, there is somebody down there",
}
CUP, BISCUIT, TEA = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def build(w):
    rod, disc, hd, spin = on(w, "rod", "disc", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the cup, it is hot, and the core is what has gone in
    FY = -800; PC = "that is the cup and it is hot"
    spin(P(0, 0, 0), [(-745, 300), (-690, 330), (-560, 540), (-360, 680), (-130, 740), (-110, 775)], PC, lambda m, a, i: BISCUIT if (m == 3 and i % 6 < 2) else W.BLUE if m == 4 or (m == 2 and i % 7 == 0) else CUP, 60, 13)
    tube(w, [P(735, -230, 80), P(900, -180, 100), P(960, -330, 100), P(860, -480, 90), P(650, -470, 70)], [40, 38, 38, 36, 40], CUP, PC, 9, 46, lambda t, k: W.BLUE if k % 6 == 0 else CUP)
    PT_ = "and that is the tea"
    for h_ in range(5):
        r = 460 + 58 * h_; k = round(math.tau * r / 60)
        for i in range(k): a = math.tau * (i + 0.5 * (h_ % 2)) / k; fill(w, P(math.cos(a) * r, -196 + 10 * math.sin(h_ * 1.4 + a * 2), math.sin(a) * r), W.unit(P(0.1 * math.cos(a) * math.cos(h_), 1, 0)), P(-math.sin(a), 0, math.cos(a)), (54, 12, math.tau * r / k * 0.93), W.BLUE if h_ == 4 and i % 3 == 0 else TEA, PT_, 446, 1130)
    # that is the biscuit, that is the bit that let go, and those are the holes
    PB = "that is the biscuit and it was only three and a half seconds"; n_ = W.unit(P(0.28, 0.10, -1)); c = P(-380, 420, 210); s_ = W.unit(np.cross(UP, n_)); u_ = np.cross(n_, s_)
    for i in range(-7, 8):
        for j_ in range(-7, 8):
            x, y = i * 58, j_ * 58; r = math.hypot(x, y)
            if r > 412 or y < -190 + 40 * math.sin(x * 0.02) + 22 * math.sin(x * 0.055): continue
            hole = (i % 3 == 0 and j_ % 3 == 0) and r < 330; q = c + s_ * x + u_ * y
            for e in (0, 1): fill(w, q + n_ * 40 * e, n_, u_, (54, 34, 54), W.BLUE if hole and e else TEA if y < -110 else CUP if (r > 368 and e) else BISCUIT, PB, 446, 1130)
    PL = "that is the bit that let go"; c = P(330, 560, -160); n2 = W.unit(P(-0.4, 0.5, -1)); a2, b2 = W.tangent_pair(n2)
    for i in range(-3, 4):
        for j_ in range(-2, 3): fill(w, c + a2 * i * 56 + b2 * j_ * 56, n2, a2, (52, 40, 52), W.BLUE if (i + j_) % 4 == 0 else BISCUIT, PL, 446, 1130) if abs(i) + abs(j_) * 1.3 < 4.2 + (i % 2) else None
    for g in range(26): a = g * W.GOLDEN; r = 505 + 210 * ((g * 0.7549) % 1); y = -90 + 420 * ((g * 0.5698) % 1); q = P(math.cos(a) * r, y, math.sin(a) * r); fill(w, q, W.unit(P(math.cos(g), 1, math.sin(g))), W.tangent_pair(W.unit(P(math.cos(g), 1, math.sin(g))))[0], (38, 24, 38), BISCUIT if g % 3 else TEA, "and those are the crumbs and they were holding hands", 446, 1130) if not (math.sin(a) < -0.45 and y < 330) else None
    PS = "and that is the steam"
    for e in range(3): tube(w, [P(-60 + 210 * e, 560, 330), P(20 + 210 * e, 680, 330), P(-70 + 210 * e, 800, 320), P(0 + 200 * e, 930, 280)], [24, 32, 30, 12], W.BLUE, PS, 7, 44, lambda t, k: W.BLUE)
    # that is the man who did the sum, that is the one with the watch, that is the prize, and that is a spoon
    PM = "that is the doctor and he has had ever such a lot of tea"; c = P(-300, FY + 10, -770); f = W.unit(P(0.4, 0, -1)); spin(c, [(0, 118), (170, 76), (280, 62)], PM, lambda m, a, i: W.BLUE if i % 3 == 0 else CUP, 34, 12); hd(c + UP * 328, 48, f, W.BLUE, BISCUIT, PM); s_ = np.cross(UP, f); rod(c + s_ * 62 + UP * 240, c + s_ * 110 + f * 60 + UP * 310, 25, W.BLUE, PM, 34); disc(c + s_ * 116 + f * 66 + UP * 356, f, 46, BISCUIT, PM, 24, 15, lambda t: W.BLUE if 0.4 < t < 0.8 else BISCUIT)
    PW = "that is the one with the watch"; c = P(180, FY + 10, -800); f = W.unit(P(-0.35, 0, -1)); man(w, c, UP, f, TEA, 1.6, ((0.8, 0.8), (0.1, 0.3)), 0.0, part=PW); hd(c + UP * 314, 45, f, W.BLUE, CUP, PW); q = c + UP * 296 + f * 104 - np.cross(UP, f) * 66; disc(q, f, 40, W.BLUE, PW, 22, 12); [fill(w, q + (X * math.cos(b) + UP * math.sin(b)) * 55, f, -X * math.sin(b) + UP * math.cos(b), (18, 18, 28), CUP, PW, 446, 1130) for g in range(11) for b in [math.tau * g / 11]]
    PZ = "and that is the spoon"; tube(w, [P(-60, FY + 14, -840), P(130, FY + 18, -850), P(330, FY + 30, -760)], [13, 13, 13], TEA, PZ, 6, 40, lambda t, k: TEA); disc(P(-120, FY + 20, -820), W.unit(P(0, 1, -0.3)), 68, TEA, PZ, 32, 13, lambda t: W.BLUE if t > 0.8 else TEA)
    for g in range(7): a = math.radians(-20 + 36 * g); c = P(math.cos(a) * 890, FY + 14, math.sin(a) * 850); [disc(c + UP * (18 + 34 * m) + X * 6 * math.sin(m * 2 + g), UP, 74, BISCUIT, "and those are the other ones and they have seen it", 36, 26, lambda t, m=m: (TEA if m % 2 else BISCUIT) if t < 0.8 else W.BLUE) for m in range(2 + g % 3)]

    floors.lay(w, "rug", FY - 6, "and that is the cloth and there is a ring on it", BISCUIT, TEA)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the doctor and he has had ever such a lot of tea", "that is the one with the watch", "and that is the spoon")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cup": eye([-60, 260, -1950], [0, 20, 0], 92),
    "doctor": eye([-60, -400, -1850], [-60, -600, -760], 46),
    "side": eye([1300, 650, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Planets", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panda", "Time", 2), ("Koala", "Space", 2), ("Mouse", "Mass", 3), ("Raphus", "Charge", 4), ("Myrmecobius", "Mass", 4))]
HIVES = []
