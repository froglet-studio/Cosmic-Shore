"""It is empty. But it is heavy. It is empty! But it is HEAVY.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thebottlewasemptyanditweighedjustthesame"
SEED = 4248
NAME = "They Sawed It in Half and It Was Like Snow and It Ran Away"
DESCRIPTION = "There was a bottle of gas, and he opened the tap, and nothing came out. And so he said, it is empty. And there was another man and he picked it up, and he said, it is not. And they put it on the scales. And it weighed the same as it did when it was full. And they poked a wire up it. And they shook it. And they looked at each other. And you must not saw a bottle of gas in half. And they got a saw. And they stood behind a door. And inside there was no gas, there was some white stuff, all round the walls, and it was like snow, and it was like wax. And they put it on a finger and it went off again. And they tried to stick it to something and it did not want to. And they tried to burn it, and they tried to melt it, and they poured the worst thing they had got on it, and it just sat there. And nothing would hold hands with it. And there was a lizard who can walk on a ceiling, and he can walk on anything in the world. And they put him on it. And he went, wheeeee. And there was a man in France and he put it on his fishing line. And his wife looked at the fishing line. And she looked at the pan. And then there was an egg, and it went round and round and round all by itself. And it slid onto the plate, and it slid off the plate. And the dog was ready."
SUBJECT = "Teflon, Roy Plunkett 1938, frozen cylinder of tetrafluoroethylene sawn open, gecko slips, non-stick pan"
ORIGIN = {
    "maker": "some gas that got bored and held its own hands",
    "today": "it is empty but it is heavy",
    "needs": "an egg",
}
PAN, IRON, SNOW = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def build(w):
    ball, rod, disc, hd, dog, spin = on(w, "ball", "rod", "disc", "hd", "dog", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the bottle, they sawed it in half, and the core is the white stuff that would not come out
    FY = -800; PB = "that is the bottle of gas and they sawed it in half"
    def half(e):
        c = P(e * 215, 0, 40); prof = [(-690, 60), (-690, 420), (-650, 470), (420, 470), (560, 380), (660, 200), (700, 130), (800, 130)]
        def col(m, a, i):
            x = math.cos(a) * e
            if x < 0.02: return None
            return W.BLUE if m == 3 and i % 9 == 0 else SNOW if m in (2, 3, 4) and i % 6 == 3 else IRON
        spin(c, prof, PB, col, 62, 15)
        for m in range(19):
            y = -650 + 60 * m; r = 440 if y < 420 else 440 - (y - 420) * 1.0
            if r < 130: continue
            for z in (-1, 1): fill(w, c + P(0, y, z * r), X, UP, (36, 26, 56), SNOW, "and that is where the saw went", 446, 1130)
    half(-1); half(1)
    PS = "and that is the white stuff and it is like snow"
    for g in range(120):
        a = g * W.GOLDEN; y = -600 + 1100 * ((g * 0.7549) % 1); e = 1 if g % 2 else -1; b = math.radians(-80 + 160 * ((g * 0.5698) % 1)); o = P(e * math.cos(b), 0, math.sin(b)); r = 440 if y < 420 else 380
        fill(w, P(e * 215, y, 40) + o * (r - 12), o, UP, (50, 24, 50), SNOW if g % 4 else W.BLUE, PS, 446, 1130)
    # that is the saw
    PW = "that is the saw and you must not"; q = P(0, 930, -260); [fill(w, q + X * (i - 6) * 58, Z, X, (74, 12, 55), W.BLUE if i % 4 == 0 else IRON, PW, 446, 1130) for i in range(13) if abs(i - 6) < 9]; [fill(w, q + X * (i - 12) * 30 - UP * 48, Z, W.unit(UP + X * 0.5), (18, 12, 26), IRON, PW, 446, 1130) for i in range(25)]; tube(w, [q + P(390, 20, 0), q + P(480, 70, 0), q + P(500, -40, 0), q + P(400, -50, 0)], [24, 24, 24, 24], PAN, PW, 7, 40)
    # that is the pan, that is the egg and it goes round and round
    PP = "that is the pan"; c = P(-190, FY + 60, -760); disc(c, UP, 220, PAN, PP, 50, 16); spin(c, [(0, 222), (54, 262)], PP, lambda m, a, i: W.BLUE if i % 7 == 0 else PAN, 48, 15); d = W.unit(P(-0.85, 0.12, -0.3)); rod(c + d * 262 + UP * 40, c + d * 520 + UP * 70, 38, IRON, PP, 46)
    PE = "and that is the egg and it is going round by itself"; q = c + P(50, 30, -20)
    for g in range(16): a = math.tau * g / 16; r = 104 + 20 * math.sin(3 * a); fill(w, q + P(math.cos(a), 0, math.sin(a)) * r, UP, P(-math.sin(a), 0, math.cos(a)), (74, 16, 44), W.BLUE, PE, 446, 1130)
    disc(q + UP * 4, UP, 60, W.BLUE, PE, 40, 14); ball(q + UP * 28, P(52, 34, 52), SNOW, PE, 26, 12, None, lambda v: v[1] > -0.2)
    # that is the lizard and he has never fallen off anything, wheeeee
    PZ = "that is the lizard and he went wheeeee"; d = W.unit(P(0.55, -0.82, -0.12)); c = P(505, -250, -520); s_ = W.unit(np.cross(Z, d)); tube(w, [c - d * 250 + s_ * 60, c - d * 150 - s_ * 20, c - d * 60, c + d * 40, c + d * 110], [10, 26, 48, 54, 34], SNOW, PZ, 10, 38, lambda t, k: W.BLUE if round(t * 12) % 3 == 2 else SNOW); h = c + d * 168; ball(h, P(56, 56, 44), SNOW, PZ, 26, 13, None, None); [ball(h + s_ * e * 44 - Z * 28 + d * 6, P(24, 24, 24), W.BLUE, PZ, 16, 11, None, None) for e in (-1, 1)]
    for (t, e) in ((-50, -1), (-50, 1), (70, -1), (70, 1)): a0 = c + d * t + s_ * e * 48; a1 = a0 + s_ * e * 84 - d * 40; tube(w, [a0, (a0 + a1) / 2 - Z * 20, a1], [16, 15, 13], SNOW, PZ, 6, 34); [fill(w, a1 + W.unit(s_ * e + d * (k - 1) * 0.8) * 26, Z, W.unit(s_ * e + d * (k - 1) * 0.8), (14, 12, 34), PAN, PZ, 446, 1130) for k in range(3)]
    # that is the man and that is the wife and she is looking at the pan, that is the dog
    PM = "that is the man and he has got the scales"; c = P(150, FY + 10, -800); f = W.unit(P(0.1, 0, -1)); s_ = np.cross(UP, f); man(w, c, UP, f, PAN, 1.7, ((0.6, 0.6), (0.6, 0.6)), 0.0, part=PM); hd(c + UP * 333, 48, f, W.BLUE, IRON, PM); rod(c + f * 118 - s_ * 110 + UP * 292, c + f * 118 + s_ * 110 + UP * 276, 15, W.BLUE, PM, 38); [spin(c + f * 118 + s_ * e * 108 + UP * (196 - 8 * e), [(0, 12), (24, 48)], PM, lambda m, a, i: IRON, 24, 11) for e in (-1, 1)]
    PL = "that is his wife and she looked at the pan"; c = P(-560, FY + 10, -560); f = W.unit(P(0.9, 0, -0.6)); s_ = np.cross(UP, f); spin(c, [(0, 140), (180, 78), (300, 62), (335, 34)], PL, lambda m, a, i: W.BLUE if i % 5 == 0 else SNOW, 38, 12); hd(c + UP * 395, 54, W.unit(f - UP * 0.5), W.BLUE, PAN, PL, 1.0)
    dog(P(390, FY + 6, -780), W.unit(P(-0.8, 0, -0.6)), IRON, 1.15, PAN, "and that is the dog and he is ready")
    PO = "those are the ones behind the door"
    for g in range(8): a = math.radians(12 + 22 * g); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 830); f = P(-math.cos(a), 0, -math.sin(a)); man(w, c, UP, f, (PAN, SNOW)[g % 2], 1.45, ((0.7, 0.8), (0.7, 0.8)), 0.0, part=PO); hd(c + UP * 284, 41, f, W.BLUE, (IRON, PAN)[g % 2], PO); [fill(w, c + f * 100 + np.cross(UP, f) * (i - 1) * 56 + UP * (30 + 54 * j_), f, UP, (53, 16, 51), W.BLUE if i == 1 and j_ == 2 else (IRON, PAN)[g % 2], PO, 446, 1130) for i in range(3) for j_ in range(4)]

    floors.lay(w, "herringbone", FY - 6, "and that is the floor of the laboratory", PAN, SNOW)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the egg and it is going round by itself", "that is the pan", "that is the lizard and he went wheeeee", "that is his wife and she looked at the pan", "that is the man and he has got the scales", "and that is the dog and he is ready")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bottle": eye([-60, 160, -1950], [0, 40, 0], 92),
    "egg": eye([-100, -330, -1850], [-60, -620, -760], 50),
    "side": eye([1300, 550, -1450], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Buoys", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("Remora", "Space", 4), ("Flounder", "Time", 4), ("Mola", "Charge", 2), ("AngelShark", "Space", 4))]
HIVES = []
