"""Blub blub blub. Blub! He says that was a foul.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theyplayeditatthebottomandnobodycouldwatch"
SEED = 4210
NAME = "You Hold Your Breath and You Go Down and You Get a Goal"
DESCRIPTION = "It is a swimming pool, and it is hockey, and it is at the bottom. And they have got a snorkel and they have got flippers, and they have got a tiny little stick, it is as long as a banana, and there is a puck and it is made of lead. And there is a clock ticking for the winter, that is what it was for, because there was a diving club in Southsea and it was too cold to go in the sea, and everybody was going to stop coming. And a man said, let us do something in the pool. And there were eight in a team, and that is why it is octo, and a push. And you have to hold your breath. And you go down, and you push it, and you push it, and then you want to breathe very badly, and you have to give it to somebody, and he is just coming down and you are just going up. And so they go up and down like people in a lift. And nobody can shout. And the people who came to watch, they sat all along the side with their sandwiches, and all that they could see was some bottoms. And some bubbles. And then everybody comes up and half of them have got their arms in the air. And they say, who won? And there is a referee and he is down there too. And he has got a horn. And it goes, bloop."
SUBJECT = "Octopush, underwater hockey, British Sub-Aqua Club Southsea 1954, snorkel, lead puck squid"
ORIGIN = {
    "maker": "the puck, it is made of lead",
    "today": "blub, blub, bloop, blub, gasp",
    "needs": "somebody who can see",
}
WATER, PLAYERS, TILES = W.TEAMS


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the pool, it is the bottom of it, the core is the puck, that is the top of the water and that is everybody watching some bottoms
    FY = -800; PW = "that is the top of the water and it wobbles"
    for i in range(21):
        for j_ in range(21):
            x, z = (i - 10) * 94, (j_ - 10) * 94; y = 560 + 34 * math.sin(0.012 * x + 0.8) + 30 * math.cos(0.014 * z); q = P(x, y, z)
            if np.linalg.norm(q) < 1080 and (i + j_) % 2 == 0: fill(w, q, W.unit(P(-0.4 * math.cos(0.012 * x + 0.8), 1, 0.42 * math.sin(0.014 * z))), Z, (90, 13, 90), W.BLUE if (i * j_) % 5 == 0 else WATER, PW, 446, 1130)
    PB = "that is the side of the pool and that says how deep it is"
    for i in range(46):
        a = math.tau * i / 46
        if math.sin(a) < -0.35: continue
        for r in range(6): y = FY + 60 + 86 * r; R = min(900, math.sqrt(1060 ** 2 - y * y)); fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (R * math.tau / 46 * 0.92, 16, 81), W.BLUE if r == 5 or (i + r) % 9 == 0 else WATER if r == 3 else TILES, PB, 446, 1130)
    # those are the players, they are holding their breath, those are the flippers and that is the snorkel, some are going up and some are coming down
    def diver(c, d, u, C, k, part):
        s_ = W.unit(np.cross(d, u)); u = np.cross(s_, d); [fill(w, c + d * (34 - 48 * g) * k, u, d, ((54 - 8 * g) * k, (34 - 4 * g) * k, 44 * k), C, part, 446, 1130) for g in range(3)]; h = c + d * 84 * k; ball(h, P(27, 27, 27) * k, W.BLUE, part, 17 * k, 12, None, None); fill(w, h + d * 6 * k - u * 0 + u * 34 * k, u, s_, (24 * k, 12, 42 * k), TILES, part, 446, 1130); fill(w, h + s_ * 36 * k + u * 0 - d * 14 * k, s_, d, (12, 12, 74 * k), TILES if C is PLAYERS else PLAYERS, part, 446, 1130)
        for e in (-1, 1): [fill(w, c - d * (92 + 42 * g) * k + s_ * e * (17 + 5 * g) * k + u * 9 * e * g * k, u, d, ((20 if g < 2 else 40) * k, 18 if g < 2 else 11, (39 if g < 2 else 70) * k), W.BLUE if g == 1 else C if g == 0 else TILES, part, 446, 1130) for g in range(3)]
        fill(w, c + d * 74 * k + s_ * 46 * k + u * -26 * k, u, d, (15 * k, 15 * k, 70 * k), C, part, 446, 1130); fill(w, c + d * 126 * k + s_ * 50 * k + u * -34 * k, u, W.unit(d + s_ * 0.3), (22, 13, 36 * k), W.BLUE, part, 446, 1130)
    PP = "those are the players and they are holding their breath"
    for i in range(16):
        a = math.radians((210, 236, 262, 288, 314, 340, 8, 36, 64, 92, 120, 148, 176, 224, 300, 330)[i]); lv = i % 4; R = (620, 760, 700, 640)[lv]; y = (-640, -440, 30, 250)[lv]
        if lv > 1 and math.sin(a) < -0.5: y = -560; R = 740
        c = P(math.cos(a) * R, y, math.sin(a) * R); inn = -P(math.cos(a), 0, math.sin(a)); tt = P(-math.sin(a), 0, math.cos(a)); d = W.unit((inn + tt * 0.5 - UP * 0.2) if lv == 0 else (tt - UP * 0.8) if lv == 1 else (UP + tt * 0.5) if y > -500 else tt); diver(c, d, UP if abs(d[1]) < 0.9 else inn, PLAYERS if i % 2 else WATER, 1.75, PP)
    PR = "that is the referee and he has got a horn"; c = P(-60, FY + 40, -760); f = P(0, 0, -1); man(w, c, UP, f, TILES, 1.7, ((0.9, 2.0), (0.3, 2.6)), 0.0, part=PR); h = c + UP * 333; hd(h, 48, f, W.BLUE, PLAYERS, PR, False); [fill(w, c + f * (110 + 26 * g) + UP * (260 + 12 * g) - X * 40, f, UP, (30 + 17 * g, 24, 30 + 17 * g), PLAYERS if g < 2 else W.BLUE, PR, 446, 1130) for g in range(3)]
    PO = "those are the bubbles and that is all you can see from the top"
    for i in range(60):
        a = i * W.GOLDEN; R = 520 + 380 * ((i * 0.7549) % 1); y = -560 + 1060 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, y, math.sin(a) * R); 
        if (math.sin(a) < -0.5 and abs(y) < 360) or not 520 < np.linalg.norm(q) < 1060: continue
        ball(q, P(25, 25, 25) * (1 + 0.5 * (i % 3) / 2), WATER if i % 3 else W.BLUE, PO, 21, 11, None, None)
    PQ = "that is everybody watching and they have got sandwiches"
    for i in range(13): a = math.radians(8 + 164 * i / 12); b0 = P(math.cos(a), 0, math.sin(a)); c = b0 * 700 + UP * 640; f = -b0; C = PLAYERS if i % 2 else TILES; [fill(w, c + UP * (30 + 48 * g), f, UP, (64 - 8 * g, 40, 45), C, PQ, 446, 1130) for g in range(2)]; ball(c + UP * 136, P(30, 32, 30), W.BLUE, PQ, 18, 12, None, None)

    floors.lay(w, "lattice", FY - 6, "that is the bottom and those are the little tiles", PLAYERS, TILES)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "those are the players and they are holding their breath", "that is the referee and he has got a horn")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pool": eye([-60, 160, -1950], [0, -20, 0], 92),
    "referee": eye([20, -330, -1980], [0, -580, -700], 52),
    "over": eye([1250, 300, -1400], [0, -60, 0], 80),
}
PARTS = {"nucleus": "Lightship", "membrane": "Buoys", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.43},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("SeaDragon", "Charge", 4), ("Cyanea", "Time", 4), ("Hapalochlaena", "Space", 4), ("HorseshoeCrab", "Time", 4))]
HIVES = []
