"""I will just do this one and then I will go to bed.
"""
import math

import numpy as np

from figures import fill, on, sit, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "hecouldnotsleepandsohesewedonabuttonandthenanother"
SEED = 4200
NAME = "He Did His Suit and Then the Car and Then He Did the Loo"
DESCRIPTION = "There is a man and he cannot go to sleep. And he has tried it on his side and he has tried it on his back. And so he got up and there was a button in the tin, and he sewed it on his jacket. And then he did another one. And in the morning there were a lot. And he did the whole suit, and it was sixteen thousand, and it was so heavy it stood up. And he still was not asleep. So he did his guitar. And his shoes. And then he looked out of the window and there was the car. And he used glue for the car. And it went down the road and it went click click click. And then he did the toilet, and you would not want to sit on it for a long time. And people sent him buttons in the post from all over the world. And he was on the television. And they said, why do you do it. And he said, I am tired. And then he did a big long box and it had got a lid, and he said, that one is for later. And there is a museum, and it is all buttons, and he is in the middle of it, and he has got a needle. And it is two o'clock in the morning."
SUBJECT = "The Button King of South Carolina, suit of buttons, button car, insomnia"
ORIGIN = {
    "maker": "the button that he is doing now",
    "today": "tick, tock, in, out, click click click",
    "needs": "the one that came off your coat",
}
CAR, SUIT, BUTTONS = W.TEAMS


def build(w):
    hd = on(w, "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the biggest button, the core is in the middle, those are the four holes and that is the thread and it goes all the way down to him
    FY = -800; PB = "that is the biggest button and it goes on the moon"; ax = W.unit(P(0.12, 0.3, -1)); e1 = W.unit(np.cross(UP, ax)); e2 = np.cross(ax, e1); holes = [math.tau * (n + 0.5) / 4 for n in range(4)]
    for r in range(6):
        R = 478 + 84 * r; n = int(math.tau * R / 82)
        for i in range(n):
            a = math.tau * i / n; o = e1 * math.cos(a) + e2 * math.sin(a); t = e2 * math.cos(a) - e1 * math.sin(a); q = o * R + ax * (46 if r >= 4 else -8)
            if min(np.linalg.norm(o * R - (e1 * math.cos(h) + e2 * math.sin(h)) * 640) for h in holes) < 98 or q[1] < -700 or np.linalg.norm(q) > 1085: continue
            fill(w, q, ax, t, (78, 22 + 24 * (r >= 4), math.tau * R / n * 0.93), W.BLUE if (r == 4 and i % 2) or i % 13 == 0 else CAR if r in (1, 2) and (i // 3) % 2 else BUTTONS, PB, 446, 1130)
    for (n_, h) in enumerate(holes):
        c = (e1 * math.cos(h) + e2 * math.sin(h)) * 640; [fill(w, c + (e1 * math.cos(b) + e2 * math.sin(b)) * 92 + ax * 26, e1 * math.cos(b) + e2 * math.sin(b), ax, (50, 13, 52), W.BLUE if g % 2 else SUIT, "those are the holes", 446, 1130) for g in range(11) for b in [math.tau * g / 11]]
    for (h0, h1) in ((0, 1), (2, 3)):
        A = (e1 * math.cos(holes[h0]) + e2 * math.sin(holes[h0])) * 640; B = (e1 * math.cos(holes[h1]) + e2 * math.sin(holes[h1])) * 640
        for k_ in (-1, 0, 1): [fill(w, A + (B - A) * (g + 0.5) / 11 + ax * (118 + 30 * math.sin(math.pi * (g + 0.5) / 11)) + UP * 27 * k_, ax, W.unit(B - A), (22, 22, 78), SUIT if k_ else W.BLUE, "and that is the thread and it goes all the way to him", 446, 1130) for g in range(11) if np.linalg.norm(A + (B - A) * (g + 0.5) / 11 + ax * 130) > 470]
    TH = [P(560, -300, -430), P(620, -440, -560), P(520, -560, -680), P(300, -600, -760), P(80, -560, -800), P(-60, -580, -800)]; tube(w, TH, [14] * 6, SUIT, "and that is the thread and it goes all the way to him", 4, 44, lambda t, k: W.BLUE if k % 4 == 0 else SUIT, th=11)
    # that is him, he is not asleep, that is the needle, that is the car and it goes click click click, and that is the loo
    PH = "that is him and he is not asleep"; c = P(-120, FY + 10, -760); f = W.unit(P(0.5, 0, -0.85)); fill(w, c + UP * 45, UP, f, (120, 80, 100), CAR, PH, 446, 1130); sit(w, c + UP * 100, f, SUIT, 1.9, ((0.9, 0.9), (0.9, 1.3)), PH); hd(c + UP * 335, 52, f, W.BLUE, CAR, PH, False); [fill(w, c + UP * (150 + 34 * g) + f * 78 + np.cross(UP, f) * e * 26, f, UP, (25, 12, 25), BUTTONS, PH, 446, 1130) for g in range(4) for e in (-1, 1)]; fill(w, c + P(120, 190, -110), f, W.unit(P(1, 0.6, 0)), (12, 12, 116), W.BLUE, PH, 446, 1130)
    PC = "that is the car and it goes click click click"; c = P(500, FY + 10, -470); f = W.unit(P(0.75, 0, -0.66)); s_ = np.cross(UP, f)
    for (y, L, Wd, a0) in ((76, 2.0, 1.0, 0), (134, 2.0, 1.0, 0), (196, 1.0, 0.86, -20)):
        for u in range(-3, 4):
            if abs(u) > 3.2 * L / 2: continue
            for e in (-1, 1): fill(w, c + f * (u * 62 + a0) + s_ * e * 92 * Wd + UP * y, s_, f, (52, 18, 57), W.BLUE if (u + y) % 5 == 0 else BUTTONS if (u + y // 58) % 2 else CAR, PC, 446, 1130)
        for v in (-1, 0, 1):
            for e in (-1, 1): fill(w, c + f * (e * 218 * L / 2 + a0) + s_ * v * 58 * Wd + UP * y, f, s_, (52, 16, 53), W.BLUE if v == 0 else CAR, PC, 446, 1130)
    [fill(w, c + f * (u * 62 - 20 * (abs(u) < 2)) + s_ * v * 60 + UP * (228 if abs(u) < 2 else 168), UP, f, (56, 14, 57), BUTTONS if (u + v) % 2 else CAR, PC, 446, 1130) for u in range(-3, 4) for v in (-1, 0, 1)]; [fill(w, c + f * u * 128 + s_ * e * 112 + UP * 42 + (f * math.cos(b) + UP * math.sin(b)) * 32, f * math.cos(b) + UP * math.sin(b), f * -math.sin(b) + UP * math.cos(b), (30, 13, 25), W.BLUE if g % 4 == 0 else SUIT, PC, 446, 1130) for u in (-1, 1) for e in (-1, 1) for g in range(8) for b in [math.tau * g / 8]]
    for i in range(44):
        a = math.radians(-20 + 236 * ((i * 0.7549) % 1)); R = 560 + 270 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, FY + 24, math.sin(a) * R); C = (BUTTONS, CAR, SUIT)[i % 3]; r_ = 44 + 14 * (i % 3); nn = W.unit(P(0.4 * math.sin(3 * i), 1, 0.4 * math.cos(5 * i))); u1 = W.tangent_pair(nn)[0]; u2 = np.cross(nn, u1); [fill(w, q + (u1 * math.cos(b) + u2 * math.sin(b)) * r_ + UP * 8, nn, u2 * math.cos(b) - u1 * math.sin(b), (30, 16, math.tau * r_ / 9 * 0.9), W.BLUE if g % 3 == 0 else C, "and those are the ones people sent", 446, 1130) for g in range(9) for b in [math.tau * g / 9]]

    floors.lay(w, "rug", FY - 6, "that is the bedroom floor and it is two o'clock", CAR, SUIT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is him and he is not asleep", "those are the holes", "that is the car and it goes click click click")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "button": eye([-60, 160, -1950], [0, 20, 0], 92),
    "him": eye([60, -360, -1980], [40, -620, -700], 46),
    "car": eye([1450, 60, -1250], [240, -480, -250], 62),
}
PARTS = {"nucleus": "Clocks", "membrane": "Gaslights", "cytoplasm": ("Button", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Skunk", "Mass", 2), ("Casuarius", "Space", 2), ("Cassida", "Mass", 3), ("Tapirus", "Charge", 2))]
HIVES = []
