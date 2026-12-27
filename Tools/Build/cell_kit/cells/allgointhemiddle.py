"""You would think that they would go to the outside.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allgointhemiddle"
SEED = 2932
NAME = "I Did Stir It the Same as Always"
DESCRIPTION = "When you go round and round on the roundabout, you get pushed out. Everybody does. If you let go you go in the hedge. So I had a cup of tea, and there were leaves in it, right at the bottom, and I stirred it, round and round, as fast as I could without any going in the saucer. And I took the spoon out. And they should all have gone to the outside. And they did not. They went in the middle, and they sat there in a heap. I did it again, and they did it again. I asked my dad. He said, that is because of the sugar. It is not the sugar. There was a very clever man, with hair, and somebody's wife asked him at dinner, and he had to go home and think about it. And he wrote it down, with a picture of a cup. It is because the bottom of the cup is holding on to the tea. So the tea at the bottom can not go round as fast as the tea at the top. So it all goes down the outside, and in along the bottom, and up in the middle. And the tea can go up but the leaves are too fat to go with it, so that is where they stop. And he said, it is the same with rivers. It is why they have got bends in. So it is not only my cup."
SUBJECT = "Tea leaf paradox, Albert Einstein 1926, secondary flow, Ekman boundary layer friction, swirling cup, Baer's law, river meanders"
ORIGIN = {
    "maker": "a spoon, going round as fast as it can without any in the saucer",
    "today": "the spoon has come out, and they have all begun to go in the middle",
    "needs": "you to go round with them and see",
}
CUP, LEAF, TEA = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def build(w):
    arms = 7
    for k in range(arms):                                                    # the tea, going round: it is one long curl, seven times
        for i in range(92):
            t = i / 91
            r = 1010 * (1 - t) ** 0.8 + 440 * (1 - (1 - t) ** 0.8)
            g = math.tau * k / arms + 5.4 * t ** 1.15
            y = 330 - 560 * t ** 1.4
            for m in range(-2, 3):
                q = r + 25.0 * m * (1.25 - 0.6 * t)
                p = np.array([q * math.cos(g), y + 26 * math.cos(m * 0.8) - 20, q * math.sin(g)])
                if fits(p, 450, 1150):
                    o = np.array([math.cos(g), 0, math.sin(g)])
                    way = np.array([-math.sin(g), -0.12, math.cos(g)]) - o * 0.35
                    w.part = "tea"
                    w.plate(p, UP + o * 0.24 * m, way, (23, 12, min(56, 52 * r / 700)), TEA if m else W.BLUE if k % 3 == 0 else TEA)
    for i in range(420):                                                     # the leaves: a lot of them have got there already
        t = ((i * 0.618) % 1) ** 0.62
        g = i * 0.7549 % 1 * math.tau
        r = 1000 - 540 * t
        y = -330 - 300 * t + 40 * math.sin(i * 1.3)
        p = np.array([r * math.cos(g), y, r * math.sin(g)])
        if not fits(p, 465, 1120):
            continue
        o = np.array([math.cos(g), 0, math.sin(g)])
        way = W.unit(np.array([-math.sin(g), 0, math.cos(g)]) - o * 0.6)
        side = np.cross(way, UP)
        big = 0.8 + 0.7 * ((i * 0.5698) % 1)
        for m, wide in ((-1, 16), (0, 30), (1, 15)):
            w.part = "leaf"
            w.plate(p + way * 31 * big * m, UP + side * 0.5 * math.sin(i) + way * 0.22 * m, way, (wide * big, 10, 29 * big), LEAF)
    for i in range(130):                                                     # and there they are, in a heap
        q = W.fibonacci(130)[i]
        if q[1] > -0.25:
            continue
        a, b = W.tangent_pair(q)
        g = i * W.GOLDEN
        for d in range(2):
            w.part = "heap"
            w.plate(q * (452 + 42 * d), q + a * 0.35 * math.sin(i), a * math.cos(g + d) + b * math.sin(g + d), (30, 12, 66), LEAF)
    for j in range(17):                                                      # the cup, and it has got stripes on, and a gold line
        lat = 0.28 - 1.62 * j / 16
        r = 1128 * math.cos(lat)
        n = max(8, int(math.tau * r / 76))
        for i in range(n):
            g = math.tau * i / n
            q = np.array([math.cos(lat) * math.cos(g), math.sin(lat), math.cos(lat) * math.sin(g)])
            w.part = "cup"
            w.plate(q * 1138, q, np.cross(q, np.cross(UP, q)) if abs(q[1]) < 0.99 else X, (math.tau * r / n * 0.9, 8.5, 105), TEA if j == 1 else CUP if j % 4 != 2 else W.BLUE)
    for i in range(26):                                                      # the spoon is coming out
        t = i / 25
        p = np.array([-300 - 380 * t, 460 + 420 * t, -430 - 180 * t])
        if fits(p, 460, 1165):
            w.part = "spoon"
            w.plate(p, UP + Z * -0.4, np.array([-380.0, 420, -180]), (30 + 14 * t, 14, 22), CUP)
    bowl = np.array([-300.0, 420, -400]); d = W.unit(np.array([-380.0, 420, -180])); u = np.cross(d, Z); u = W.unit(u); s = np.cross(d, u)
    for i in range(-3, 4):
        for j in range(-4, 5):
            if (i / 3.4) ** 2 + (j / 4.4) ** 2 > 1:
                continue
            p = bowl - d * (110 - 28.0 * j) + s * 28.0 * i + u * (5.0 * (i * i + 0.6 * j * j) - 40)
            if fits(p, 450, 1165):
                w.part = "spoon"
                w.plate(p, u - s * 0.3 * i - d * 0.18 * j, d, (26, 12, 26), CUP)
    for i in range(9):                                                       # three bubbles, which means a letter
        q = i % 3
        g = 2.1 + 0.42 * q
        c = np.array([850 * math.cos(g), 385, 850 * math.sin(g)])
        for v in W.fibonacci(20) if i < 3 else ():
            if v[1] > -0.2 and fits(c + v * 60, 450, 1150):
                w.part = "bubble"
                w.plate(c + v * (44 + 12 * q), v, W.tangent_pair(v)[0], (27, 9, 27), CUP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "spoon", "bubble", "heap", "leaf", "tea", "cup")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 1080, -470], [0, -60, 0], 116),
    "round": eye([860, 470, -500], [-160, -60, 200], 100),
    "leaves": eye([-760, -420, -640], [220, -430, 200], 96),
    "heap": eye([640, -720, 420], [-60, -330, 0], 92),
}
PARTS = {"nucleus": "Stegosaurus", "membrane": "Mobiles", "cytoplasm": ("Teacup", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
    {"species": "Lotus", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Polliwog", "Space", 3), ("Daphne", "Time", 3), ("Crayfish", "Charge", 2), ("Axolotl", "Mass", 2))]
HIVES = []
