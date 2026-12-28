"""Left is right. No. RIGHT is left. Mind the hedge!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyturneditlefttogorightandhefelloff"
SEED = 4288
NAME = "It Took Him Eight Months and His Little Boy Two Weeks"
DESCRIPTION = "You never forget how to ride a bike. Everybody says it. And there was a man and his friends worked with metal, and they made him one for a joke. And they had put a little cog in it, so that when you turned it left then it went right. And that was the only thing. And he laughed, and he got on, and he fell off. And he got on again. And he fell off on the other side. And he knew how it went, he could say it out loud, he said, left is right. And his hands did not listen to him. And he went out every day, and it was five minutes, and the people next door brought their chairs. And it was a week and it was a month. And it was eight months! And then one day there was a sort of a click in his head and he was doing it. And he went right down the road. And he had a little boy, and he gave him one as well, and it was two weeks. And then he went to another country, and there was an ordinary one, and he thought, ah. And he got on it in front of everybody. And he fell off. And they said, can he not ride a bike. And it was twenty minutes. And then there was another click."
SUBJECT = "Backwards steering bicycle, reversed handlebars geared the wrong way, unlearning to ride, eight months"
ORIGIN = {
    "maker": "some men who worked with metal, for a joke",
    "today": "left is right",
    "needs": "a plaster",
}
BIKE, HEDGE, MAN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, hd, spin = on(w, "ball", "rod", "hd", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bike and it is the wrong way round, and the core is the cog
    FY = -800; PB = "that is the bike and it goes right when you go left"
    def wheel(c, R, ax, part, sp=10):
        a_, b_ = W.tangent_pair(ax); n = round(math.tau * R / 62)
        for i in range(n): g = math.tau * i / n; o = a_ * math.cos(g) + b_ * math.sin(g); [fill(w, c + o * R + ax * z * 20, W.unit(o + ax * z * 0.6), np.cross(ax, o), (36, 26, math.tau * R / n * 0.93), W.BLUE if i % 6 == 0 else BIKE, part, 446, 1130) for z in (-1, 1)]
        for i in range(sp): g = math.tau * i / sp; o = a_ * math.cos(g) + b_ * math.sin(g); rod(c + o * 60, c + o * (R - 26), 11, W.BLUE, part, 56)
        spin(c - ax * 34, [(0, 44), (68, 44)], part, lambda m, a, i: MAN, 26, 13, ax=ax, sx=a_)
    wheel(P(-660, -440, -120), 280, W.unit(P(0.12, 0, 1)), PB); wheel(P(670, -400, -200), 280, W.unit(P(0.75, 0.0, 1)), "and that is the front one and it has gone the other way")
    J = lambda pts, r, C, part=PB: tube(w, pts, [r] * len(pts), C, part, 8, 52)
    seat = P(-420, 430, -40); head = P(500, 420, -140); bb = P(-60, -480, -120); J([P(-660, -440, -60), P(-180, -490, -90), bb], 26, BIKE); J([bb, P(-300, -330, -80), P(-440, 0, -60), seat], 28, BIKE); J([P(-660, -430, -190), P(-560, 0, -120), seat - UP * 60], 22, BIKE); J([seat - UP * 30, P(-160, 520, -60), P(180, 540, -100), head], 28, BIKE); J([head + P(-40, 170, 0), head, P(600, 0, -170), P(670, -380, -270)], 30, BIKE)
    F_ = "and that is the cog that does it"; q = head + P(-46, 200, -10); spin(q - Z * 60, [(0, 74), (52, 74)], F_, lambda m, a, i: MAN if i % 2 else W.BLUE, 30, 18, ax=Z, sx=X); spin(q + P(104, 60, -60), [(0, 52), (52, 52)], F_, lambda m, a, i: BIKE if i % 2 else W.BLUE, 28, 18, ax=Z, sx=X)
    J([q + P(-210, 130, -150), q + P(-130, 150, -40), q + P(0, 110, 0), q + P(90, 160, 60), q + P(120, 130, 190)], 24, MAN, "those are the handle bars"); [fill(w, seat + P(-60 + 52 * m, 50, z * (62 - 16 * m)), UP, X, (50, 28, 48), MAN, PB, 446, 1130) for m in range(4) for z in ((-1, 0, 1) if m < 2 else (0,))]
    J([bb + P(0, 0, -50), bb + P(70, -100, -60)], 17, W.BLUE); [fill(w, bb + P(70, -110, -100), UP, X, (56, 18, 84), MAN, PB, 446, 1130)]
    # that is him and he is going over the top, and that is the hedge, and that is his little boy
    PM = "that is him and he said left is right and he still fell off"; c = P(180, 760, -330); u_ = W.unit(P(0.86, -0.28, -0.3)); f = W.unit(P(0.1, -1, -0.3)); man(w, c, u_, f, MAN, 1.75, ((1.3, 0.8), (0.9, 1.5)), 0.9, part=PM) if False else man(w, P(-330, 700, -330), W.unit(P(0.9, 0.28, -0.1)), W.unit(P(0.2, -1, -0.4)), MAN, 1.9, ((1.3, 0.8), (0.9, 1.5)), 0.9, part=PM); hd(P(-330, 700, -330) + W.unit(P(0.9, 0.28, -0.1)) * 374, 56, W.unit(P(0.5, -0.5, -1)), W.BLUE, HEDGE, PM)
    PH = "that is the hedge, and there is a hole in it and it is him"
    for g in range(30):
        a = math.radians(-34 + 248 * g / 29)
        for j_ in range(3):
            q = P(math.cos(a) * 830, FY + 70 + 96 * j_, math.sin(a) * 810)
            if g in (3, 4) and j_ < 3 or g in (24, 25) and j_: continue
            ball(q, P(66, 58, 62), HEDGE, PH, 34, 13, lambda v, g=g, j_=j_: W.BLUE if (g + j_) % 5 == 0 and v[1] > 0.5 else HEDGE, None)
    PL = "that is his little boy and it took him two weeks"; c = P(-240, FY + 14, -760); wheel(c + P(-110, 74, 0), 66, W.unit(P(0.2, 0, 1)), PL, 0); wheel(c + P(120, 74, -10), 66, W.unit(P(0.2, 0, 1)), PL, 0); J([c + P(-110, 80, 0), c + P(-30, 170, 0), c + P(80, 180, 0), c + P(120, 90, -10)], 14, MAN, PL); man(w, c + P(-20, 120, 0), W.unit(UP + X * 0.1), W.unit(P(1, 0, -0.3)), HEDGE, 1.1, ((1.0, 0.4), (1.0, 0.4)), 0.5, part=PL); hd(c + P(0, 344, -6), 42, W.unit(P(0.6, 0, -1)), W.BLUE, MAN, PL)
    PN = "those are the people next door and they have brought their chairs"
    for x, C in ((130, MAN), (270, BIKE), (400, HEDGE)): c = P(x, FY + 14, -790 + 0.45 * (x - 130)); f = W.unit(P(-0.5, 0, -1)); spin(c, [(0, 60), (70, 64), (84, 40)], PN, lambda m, a, i, C=C: W.BLUE if i % 3 == 0 else C, 34, 12); ball(c + UP * 140, P(52, 66, 46), C, PN, 28, 12, None, None); hd(c + UP * 246, 42, W.unit(f + UP * 0.4), W.BLUE, (HEDGE, MAN, BIKE)[(x > 130) + (x > 270)], PN)

    floors.lay(w, "scales", FY - 6, "and that is the road and there is a bit of his trousers", BIKE, MAN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the cog that does it", "those are the handle bars", "that is him and he said left is right and he still fell off", "that is his little boy and it took him two weeks", "those are the people next door and they have brought their chairs")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bike": eye([-60, 160, -1950], [0, 40, 0], 98),
    "boy": eye([0, -330, -1850], [0, -580, -760], 54),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Gears", "membrane": "Cartwheels", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mudskipper", "Space", 4), ("LeafInsect", "Charge", 4), ("Catfish", "Mass", 4), ("Agapornis", "Time", 4), ("Spirobranchus", "Charge", 4))]
HIVES = []
