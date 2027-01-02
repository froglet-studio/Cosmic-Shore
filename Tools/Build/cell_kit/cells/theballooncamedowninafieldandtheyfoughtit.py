"""It is breathing! Get the forks! It is trying to get up!
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "theballooncamedowninafieldandtheyfoughtit"
SEED = 4295
NAME = "The Priest Was at the Back and He Said It Was the Moon"
DESCRIPTION = "They made a balloon in Paris, and it was silk and it had rubber on, and it was as big as a cottage, and there was nobody in it. And they let go. And it went up in the clouds, and all the ladies got wet and they did not mind. And it went fifteen miles. And there was a village, and nobody had told them. And they were getting the hay in. And a thing came down out of the sky. And it was round, and it was striped, and it bounced! And it came down again, and it lay there, and it was breathing. And it smelled horrible. And somebody screamed. And they all went home and they came back with forks. And they went round it in a ring, and nobody wanted to be the first. And a man threw a stone. And it went puff at him. And an old man had a gun, and he shot it, and it hissed like a hundred geese and it got smaller. And they all ran in, and they stuck their forks in it, and they jumped on it! And then it did not move. And so they tied it to a horse's tail and the horse ran all over the fields with it, and there was nothing left but strips. And the king had to put a notice up. And it said that it is only a bag, and it will not do you any harm. And there was a lady and she had made a very good apron."
SUBJECT = "Jacques Charles hydrogen balloon 1783 attacked by villagers of Gonesse with pitchforks and tied to a horse"
ORIGIN = {
    "maker": "somebody who was getting the hay in",
    "today": "puff",
    "needs": "strips",
}
BAG, FORK, HAY = W.TEAMS


def build(w):
    rod, hd, horse, spin = on(w, "rod", "hd", "horse", "spin")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is the balloon and it has come down in the field, and the core is what is in it and it smells
    FY = -800; PB = "that is the thing and it came out of the sky"
    for vi in range(15):
        v = math.radians(-76 + 11.4 * vi); R0 = 640
        for ui in range(max(6, round(math.tau * 640 * math.cos(v) / 104))):
            k = max(6, round(math.tau * 640 * math.cos(v) / 104)); a = math.tau * ui / k; wob = 1 + 0.03 * math.sin(4 * a + 2 * v) + 0.03 * math.sin(5 * v + 3 * a); r = R0 * wob * (1 + 0.16 * max(0, -math.sin(v)))
            d = P(math.cos(v) * math.cos(a), math.sin(v), math.cos(v) * math.sin(a)); q = P(d[0] * r * 1.18 + 60 * math.sin(v) ** 2 * (1 if v > 0 else 0), d[1] * r * 0.98 + 20, d[2] * r)
            if d[2] < -0.42 and abs(d[0]) < 0.72 - 0.4 * abs(d[1]) and -0.62 < d[1] < 0.8: continue
            st = int((a / math.tau) * 10 + 0.5) % 2; fill(w, q, W.unit(d + 0.1 * P(math.sin(9 * a), 0.2, math.cos(9 * a))), W.unit(P(-math.sin(a), 0, math.cos(a))), (108 if abs(v) < 1.2 else 80, 13, math.tau * 640 * math.cos(v) / k * 1.12 * 0.9), W.BLUE if vi == 7 else BAG if st else HAY, PB, 446, 1130)
    PG = "and that is the hole and it went puff"
    for g in range(13): a = math.radians(-70 + 24 * g) ; e = P(math.cos(a) * 470, 60 + math.sin(a) * 480, -560 + 90 * abs(math.cos(a))); [fill(w, e + P(math.cos(a) * 30 * m, math.sin(a) * 30 * m - 12 * m * m, -52 * m), W.unit(P(math.cos(a), math.sin(a), -0.6)), W.unit(P(math.cos(a) * 30, math.sin(a) * 30 - 20 * m, -52)), (50 - 9 * m, 12, 54), (BAG, HAY)[g % 2], PG, 446, 1130) for m in range(3)]
    # those are the men with forks and nobody wants to be the first
    PM = "those are the men and they have got forks"
    for g in range(10):
        a = math.radians((-42, -18, 6, 30, 56, 124, 150, 174, 198, 222)[g]); o = P(math.cos(a), 0, math.sin(a)); c = o * 800 + UP * (FY + 14); f = -o; s_ = np.cross(UP, f); C = (FORK, HAY)[g % 2]
        man(w, c, W.unit(UP - f * 0.18), f, C, 1.7, ((1.1, 0.5), (0.9, 0.6)), 0.5, part=PM); hd(c + W.unit(UP - f * 0.18) * 333, 48, f, W.BLUE, (HAY, FORK, BAG)[g % 3], PM)
        p0 = c + s_ * 80 + UP * 150 - f * 40; d = W.unit(f * 0.7 + UP * 0.8); rod(p0, p0 + d * 240, 16, W.BLUE, "and those are the forks", 60); [fill(w, p0 + d * 300 + s_ * e * 30, f, d, (15, 15, 84), FORK, "and those are the forks", 446, 1130) for e in (-1, 0, 1)]; fill(w, p0 + d * 250, f, s_, (15, 15, 76), FORK, "and those are the forks", 446, 1130)
    # that is the horse and it has got strips on, and that is the priest and that is the apron
    PH = "that is the horse and it had to run all over the fields"; c = P(330, FY + 14, -730); f = W.unit(P(0.95, 0, -0.3)); horse(c, f, FORK, 1.4, HAY, PH, 1.1, 0.8); [tube(w, [c - f * 236 + UP * (220 - 34 * e), c - f * 330 + UP * (250 - 70 * e) + Z * 20 * e, c - f * 430 + UP * (190 - 70 * e) - Z * 16 * e, c - f * 520 + UP * (210 - 60 * e)], [17, 17, 17, 14], BAG, "and those are the strips", 6, 44) for e in (0, 1, 2)]
    PP = "that is the priest and he said that it is the moon"; c = P(-330, FY + 14, -770); f = W.unit(P(0.4, 0, -1)); s_ = np.cross(UP, f); spin(c, [(0, 100), (180, 70), (280, 60), (330, 34)], PP, lambda m, a, i: W.BLUE if i % 7 == 0 else BAG, 42, 13); hd(c + UP * 390, 54, W.unit(f + UP * 0.4), W.BLUE, BAG, PP); tube(w, [c + UP * 260 - s_ * 60, c + UP * 330 - s_ * 140, c + UP * 460 - s_ * 190], [20, 18, 15], W.BLUE, PP, 6, 44)
    for g, a in enumerate((78, 98, -58 + 0, 238)):
        a = math.radians(a); r = 860 if g < 2 else 800; c = P(math.cos(a) * r, FY + 10, math.sin(a) * r)
        if g < 2: spin(c, [(0, 128), (90, 134), (170, 100), (240, 30)], "and that is the hay", lambda m, a_, i: W.BLUE if i % 5 == 0 else HAY, 48, 14)

    floors.lay(w, "rays", FY - 6, "and that is the field and it is all stubble", BAG, FORK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the forks", "that is the horse and it had to run all over the fields", "and those are the strips", "that is the priest and he said that it is the moon")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "thing": eye([-60, 160, -1950], [0, 0, 0], 98),
    "priest": eye([0, -330, -1850], [0, -560, -760], 56),
    "side": eye([1300, 650, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Molecule", "membrane": "Kites", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colugo", "Mass", 4), ("Hornet", "Charge", 4), ("Nyctosaurus", "Space", 4), ("Rhamphorhynchus", "Time", 4), ("Tipula", "Mass", 4))]
HIVES = []
