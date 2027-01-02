"""I have changed my mind. Can I have it runny?
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyunboiledtheeggandnowitcouldstartalloveragain"
SEED = 4237
NAME = "It Was Hard and They Said Sorry to It and It Went Runny"
DESCRIPTION = "An egg is all string. And it is all wound up in little balls, very tidy, and it is runny because the balls roll. And when you boil it they all come undone. And they get hold of each other, and they get in such a tangle that nobody can move, and that is a hard one. And everybody knows that you cannot go back. And you can say it to people, you can say, well, you cannot unboil an egg. And some people did. And they did it for twenty minutes first, so it was really hard, it would have bounced. And they put some stuff on it, and it is the stuff that is in wee, and it goes round and it says to every one, let go, let go. And then it is all soup and they are all loose. And then they put it in a machine and it spins, ever so fast, and it pulls them all straight, and it lets go, and they go, ping, and they wind themselves back up. And it took five minutes. And there it was in the glass, and it was clear. And everybody looked at it. And the hen came to have a look. And she did not say anything for a while. And then she said, what else can you do. And there is a man and he burned the toast. And he is outside with it, and he is knocking on the door."
SUBJECT = "Unboiled egg white 2015, urea and vortex fluid device, lysozyme protein refolding"
ORIGIN = {
    "maker": "twenty minutes in the pan, and a sorry",
    "today": "I have changed my mind",
    "needs": "the toast is at the door as well",
}
HEN, STRING, PEOPLE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the hen, she has come to look, and the core is the egg and it is all string
    FY = -800; PH = "that is the hen and she has come to have a look"
    tube(w, [P(640, 430, 330), P(420, 500, 360), P(120, 560, 300), P(-190, 610, 170), P(-370, 690, 40), P(-440, 820, -60)], [90, 250, 310, 260, 150, 92], HEN, PH, 20, 60, lambda t, k: W.BLUE if (k * 7 + round(t * 40) * 3) % 13 == 0 else HEN, th=13)
    h = P(-470, 890, -110); ball(h, P(98, 94, 98), HEN, PH, 40, 13, None, None); f = W.unit(P(-0.2, -0.45, -1)); s_ = W.unit(np.cross(UP, f)); [fill(w, h + f * (104 + 26 * m) - UP * 6 * m, W.unit(UP + f * 0.3), f, (54 - 16 * m, 32 - 8 * m, 27), STRING, PH, 446, 1130) for m in range(3)]
    for e in (-1, 1): fill(w, h + f * 76 + s_ * e * 62 + UP * 26, W.unit(f + s_ * e), UP, (32, 14, 32), PEOPLE, PH, 446, 1130); fill(w, h + f * 84 + s_ * e * 72 + UP * 26, W.unit(f + s_ * e), UP, (14, 14, 14), W.BLUE, PH, 446, 1130); ball(h + f * 92 + s_ * e * 18 - UP * 74, P(20, 38, 20), PEOPLE, PH, 17, 10, None, None)
    [fill(w, h + UP * (112 + 10 * (2 - abs(m - 1))) + f * (40 - 42 * m), s_, UP, (40, 20, 62), PEOPLE, "and that is the red bit on her head", 446, 1130) for m in range(4)]
    for g in range(5): d = W.unit(P(0.75, 1.0 - 0.32 * g, 0.12)); [fill(w, P(700, 470, 330) + d * (40 + 58 * m) + Z * 14 * (g - 2), Z, d, (50, 13, 54), (STRING, W.BLUE, HEN)[(g + m) % 3], "and that is her tail", 446, 1130) for m in range(4)]
    for e in (-1, 1): tube(w, [P(150 + 90 * e, 280, 520), P(170 + 130 * e, -100, 640), P(150 + 130 * e, -500, 640), P(150 + 130 * e, -770, 620)], [44, 26, 22, 24], STRING, "and those are her legs", 7, 46, lambda t, k: W.BLUE if k % 4 == 0 else STRING); [rod(P(150 + 130 * e, -780, 620), P(150 + 130 * e + 110 * x, -785, 470), 28, STRING, "and those are her legs", 40) for x in (-1, 0, 1)]
    # that is the string, it was all in a tangle and now it is letting go
    PS = "that is the string and it is letting go"
    for g in range(9):
        a0 = g * 0.7; tl = W.unit(P(0.28 * math.cos(g * 2.4), 1, 0.28 * math.sin(g * 2.4))); x_ = W.unit(np.cross(tl, Z)); y_ = np.cross(tl, x_); R = 545 + 26 * (g % 4); y0 = -330 - 26 * (g % 5); loop = [UP * y0 + (x_ * math.cos(t) + y_ * math.sin(t)) * (R + 24 * math.sin(4 * t + g)) for t in np.linspace(a0, a0 + math.tau * 0.93, 26)]; tube(w, loop, [25] * 26, STRING, PS, 7, 50, lambda t, k, g=g: W.BLUE if k % 7 == g % 7 else PEOPLE if g % 4 == 3 else STRING, th=11)
    for g in range(7):                                                                                      # those are the ones who have wound themselves back up
        a = math.radians(-205 + 36 * g + (40 if g > 2 else 0)); c = P(math.cos(a) * 760, FY + 100, math.sin(a) * 740)
        for l in range(3): n_ = W.unit(P(math.cos(l * 2.1 + g), 0.7, math.sin(l * 2.1 + g))); A, B = W.tangent_pair(n_); [fill(w, c + (A * math.cos(b) + B * math.sin(b)) * (84 - 9 * l), A * math.cos(b) + B * math.sin(b), -A * math.sin(b) + B * math.cos(b), (24, 14, 34), W.BLUE if m % 5 == 0 else (HEN, STRING, PEOPLE)[(g + l) % 3], "and those ones have wound themselves back up", 446, 1130) for m in range(14) for b in [math.tau * m / 14]]
    # that is the machine and it spins, and those are the people who said sorry to it
    PP = "those are the people and they said sorry to it"
    for (x, z, C, hr, dx) in ((-250, -760, PEOPLE, HEN, 0.4), (60, -800, HEN, STRING, -0.2)): c = P(x, FY + 10, z); f = W.unit(P(dx, 0, -1)); spin(c, [(0, 112), (170, 74), (270, 60)], PP, lambda m, a, i: W.BLUE if i % 3 == 0 else C, 34, 12); hd(c + UP * 318, 47, f, W.BLUE, hr, PP); [fill(w, c + UP * 318 + f * 48 + X * 19 * e + UP * 8, f, X, (34, 10, 34), PEOPLE, PP, 446, 1130) for e in (-1, 1)]; q = c + f * 90 + UP * 210; spin(q, [(0, 20), (60, 26)], PP, lambda m, a, i: W.BLUE, 18, 9); fill(w, q + UP * 24, UP, X, (34, 28, 34), STRING, PP, 446, 1130)
    # that is the man with the toast and he is knocking on the door
    PD = "that is the man with the toast and he is knocking"; c = P(500, FY + 10, -600); n_ = W.unit(P(-0.3, 0, -1)); s_ = np.cross(UP, n_); d0 = c + s_ * 150 
    for i in range(4):
        for j_ in range(8): fill(w, d0 + s_ * (i - 1.5) * 50 + UP * (26 + 50 * j_), n_, UP, (47, 18, 47), W.BLUE if (i in (1, 2) and j_ in (2, 5)) else PEOPLE, "and that is the door", 446, 1130)
    man(w, c - s_ * 70 + n_ * 40, UP, W.unit(s_ - n_ * 0.2), HEN, 1.7, ((0.9, 1.3), (0.5, 0.3)), 0.1, part=PD); hd(c - s_ * 70 + n_ * 40 + UP * 333, 47, W.unit(s_ * 0.6 + n_), W.BLUE, STRING, PD); q = c - s_ * 150 + n_ * 90 + UP * 170; [fill(w, q + X * (i - 0.5) * 48 + UP * (j_ - 0.5) * 48, n_, UP, (46, 24, 46), W.BLUE if (i, j_) == (0, 1) else STRING, "and that is the toast and it is burnt", 446, 1130) for i in range(2) for j_ in range(2)]

    floors.lay(w, "harlequin", FY - 6, "and that is the kitchen", STRING, PEOPLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the people and they said sorry to it", "that is the man with the toast and he is knocking", "and that is the toast and it is burnt", "and that is the red bit on her head")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hen": eye([-60, 160, -1950], [0, 60, 0], 92),
    "people": eye([60, -400, -1850], [60, -580, -760], 52),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Druse", "membrane": "Festmasks", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Koala", "Space", 2), ("Babirusa", "Charge", 4), ("Myrmecobius", "Time", 4), ("Salamander", "Mass", 4), ("Goose", "Time", 5))]
HIVES = []
