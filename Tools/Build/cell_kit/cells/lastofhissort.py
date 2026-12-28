"""He was the last one, and he took his time.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "lastofhissort"
SEED = 2930
NAME = "He Was Not in Any Hurry About It"
DESCRIPTION = "There was an island, and there used to be a great many of them on it, as big as a bath. But the sailors came and put them in the boat, upside down, because they will keep for a year like that. And then somebody left some goats. And the goats ate everything that there was. So everybody said, well, that is the end of them. And then a man went there to count snails. And there was a tortoise. He was only standing there, by a bush. And that was him. So they fetched him home to live with some people, and they gave him a pond, and they looked everywhere for a lady. They looked in all the zoos. They said that they would give ten thousand dollars to anybody who had got one. There was not one. They put two others in with him, who were nearly the right sort, and he did not take any notice of them for fifteen years. And then he did, and there were some eggs, and everybody was so happy, and they were only eggs. He used to come and see the man who looked after him. He would come right across the grass in the morning, and put his neck up as high as it goes. It took him ages. And then one Sunday the man came, and he was on his way to the pond, and he had stopped. The goats have all gone now. It has all grown back. It is just how he liked it."
SUBJECT = "Lonesome George, last Pinta Island giant tortoise Chelonoidis abingdonii, Galapagos, Fausto Llerena, endling, extinction 2012"
ORIGIN = {
    "maker": "an island, and a bush, and a hundred years or so",
    "today": "he is on his way to the pond, and you may walk with him if you like",
    "needs": "nobody to hurry him",
}
GRASS, SHELL, HIM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

C = np.array([60.0, 585.0, 60.0])                                            # the middle of the underneath of him
R = np.array([500.0, 370.0, 400.0])


def build(w):
    seeds = [q for q in W.fibonacci(46) if q[1] > -0.12]
    for q in W.fibonacci(1500):                                              # every one of the plates has got rings in it, one for each year
        if q[1] < -0.06:
            continue
        d = sorted((np.linalg.norm(q - s) for s in seeds))
        near = seeds[int(np.argmin([np.linalg.norm(q - s) for s in seeds]))]
        gap = d[1] - d[0]
        saddle = 70 * max(0.0, -q[0]) ** 2 * max(0.0, q[1])                  # his sort had it turned up at the front, for reaching
        lift = 26 * min(1.0, gap / 0.16)
        p = C + q * R + q * lift + UP * saddle
        if not fits(p, 455, 1168):
            continue
        n = q / R
        n = W.unit(n) + (q - near) * 0.9
        w.part = "seam" if gap < 0.045 else "shell"
        w.plate(p, n, W.tangent_pair(q)[0], (36, 15, 36), W.BLUE if gap < 0.045 else HIM if d[0] < 0.075 else SHELL)
    for i in range(54):                                                      # the edge of it
        g = math.tau * i / 54
        o = np.array([math.cos(g), 0, math.sin(g)])
        p = C + o * R * 1.05 + UP * (-26 + 60 * max(0, -math.cos(g)) ** 3)
        if fits(p, 455, 1168):
            w.part = "rim"
            w.plate(p, o + UP * 0.6, np.cross(o, UP), (62, 18, 47), HIM)
    k = lambda x, y, z=0.0: np.array([x, y, z])
    w.part = "neck"
    T.limb(w, [k(-380, 600, 0), k(-530, 580, -60), k(-625, 660, -130), k(-640, 775, -170)], 54, HIM, 30, lambda t: 1 - 0.25 * t)
    head = k(-690, 800, -215)
    f = W.unit(k(-0.72, 0.05, -0.55))
    s = np.cross(UP, f)
    w.part = "head"
    T.limb(w, [head - f * 96, head + UP * 8, head + f * 62, head + f * 120 - UP * 16], 74, HIM, 27, lambda t: 1 - 0.42 * max(0.0, t - 0.45) / 0.55)
    for i in range(7):                                                       # he has got quite a serious mouth
        g = -1.35 + 0.45 * i
        w.part = "mouth"
        w.plate(head + f * (122 - 34 * abs(g) ** 1.5 * 0.7) + s * 60 * math.sin(g) - UP * 26, f * math.cos(g) + s * math.sin(g), UP, (26, 16, 11), W.BLUE)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(head + f * 52 + UP * 26 + s * 73 * e, s * e, UP, (30, 26, 30), SHELL)
    for x, z, on in ((-300, -300, -70), (-300, 330, 40), (380, -300, 50), (380, 330, -40)):        # one foot at a time
        a = k(x, 575, z)
        out = np.array([x, 0, z]) / np.linalg.norm([x, z])
        b = k(x + on, 300, z) + out * 60
        w.part = "leg"
        T.limb(w, [a, (a + b) / 2 + out * 40, b], 66, HIM, 32)
        for i in range(-2, 3):
            w.part = "toe"
            w.plate(b - UP * 24 + np.array([-62.0, 0, 27 * i]), UP - X * 0.4, X, (22, 22, 40), W.BLUE)
    for q in W.fibonacci(1100):                                              # the island, and it has all grown back
        if q[1] > 0.62 or q[1] < -0.35:
            continue
        hill = 470 + 80 * math.sin(3 * q[0] + 2 * q[2]) * (1 - abs(q[1]))
        p = q * max(462, hill) + UP * -10
        if fits(p, 455, 1150):
            w.part = "grass"
            tall = 36 + 30 * abs(math.sin(23 * q[0] + 31 * q[2]))
            w.plate(p + q * tall * 0.4, np.cross(q, W.unit(np.array([math.sin(17 * q[1]), 0.2, math.cos(29 * q[0])]))), q, (24, 10, tall), GRASS)
    for r in range(7):                                                       # and the sea goes in and out
        for i in range(64):
            g = math.tau * i / 64
            q = 600 + 82.0 * r
            p = np.array([q * math.cos(g), -470 - 26 * r + 20 * math.sin(5 * g + r), q * math.sin(g)])
            if fits(p, 480, 1160) and (i * 3 + r * 7) % 11 < 7:
                w.part = "sea"
                w.plate(p, UP + 0.25 * np.array([math.cos(g), 0, math.sin(g)]), np.array([-math.sin(g), 0, math.cos(g)]), (44, 12, math.tau * q / 64 * 0.86), SHELL if r % 2 else W.BLUE)
    for i in range(9):                                                       # prickly pears, which is what he is after
        g = 0.55 + 0.7 * i
        d = W.unit(np.array([math.cos(g), -0.12 - 0.05 * (i % 3), math.sin(g)]))
        for m, (up, side) in enumerate(((60, 0), (150, 0), (232, 40), (232, -44))):
            t = np.cross(d, UP)
            p = d * 505 + UP * up + t * side
            for x in (-1, 0, 1):
                for y in (-1, 0, 1):
                    if abs(x) + abs(y) < 2 and fits(p, 470, 1150):
                        w.part = "pear"
                        w.plate(p + t * 27 * x + UP * 27 * y, d, UP, (25, 17, 25), GRASS)
            if m > 1:
                w.plate(p + UP * 58, UP, d, (22, 22, 22), HIM)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "mouth", "head", "neck", "rim", "seam", "shell", "leg", "toe", "pear", "grass", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 420, -1080], [-90, 400, 0], 104),
    "face": eye([-1080, 840, -390], [-600, 850, 0], 78),
    "under": eye([-620, 380, -830], [150, 560, 60], 96),
    "back": eye([780, 800, 760], [-60, 560, 0], 100),
}
PARTS = {"nucleus": "Mummycase", "membrane": "Compasses", "cytoplasm": ("Scallop", "even"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Cholla", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Time", 3), ("Crab", "Mass", 3), ("Butterfly", "Space", 3), ("Hummingbird", "Charge", 2))]
HIVES = []
