"""He tied a bit of beef on a string, and he let it down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onabitofstring"
SEED = 2931
NAME = "He Would Like It Back When You Have Finished"
DESCRIPTION = "There was a man who had an accident, with a gun, in a shop. And nobody thought that he would get better, and he did get better, he was very strong, he could carry a canoe. But there was a hole. It never did grow over. It was in his side, and it went right in, and it was his tummy, and if you lifted up the flap you could look. And the doctor thought, well, nobody has ever had one of those. Everybody used to say it was like a mill in there, or a stew, but no one had ever been to see. So he got some beef, and he tied it on a bit of string, and he let it down. And he had a cup of tea and he pulled it up again and looked. He did a bit of cabbage. He did an oyster. He did a raw one and a cooked one. He wrote down how long it was before each of them went. And he found out that it is a juice, and it comes in down the sides like sweating, but only when there is somebody at home. And when the man was cross, it all stopped. He was often cross. He had got a wife, and he had got to stand there with a bit of beef in him. He used to run away, right back to Canada, and the doctor would write to him. They did it two hundred times. And he lived a lot longer than the doctor did."
SUBJECT = "Alexis St Martin and William Beaumont, gastric fistula 1822, observations on digestion, gastric juice, stomach experiments, Fort Mackinac"
ORIGIN = {
    "maker": "a shop, a gun going off, and a doctor who wondered",
    "today": "there is some beef in, and a bit of cabbage, and he is having his tea",
    "needs": "you to pull it up again and see",
}
GREEN, MEAT, LINING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

HOLE = W.unit(np.array([0.34, 0.60, -0.62]))                                 # where the doctor looks in


def build(w):
    for i in range(64):                                                      # the folds go up and down it, and they are never straight
        for j in range(44):
            lat = -1.42 + 2.84 * (j + 0.5) / 44
            thin = 1 if abs(lat) < 0.85 else 2 if abs(lat) < 1.18 else 4
            if i % thin:
                continue
            g = math.tau * i / 64 + 0.10 * math.sin(4.2 * lat + 0.7) + 0.05 * math.sin(9 * lat + i)
            q = np.array([math.cos(lat) * math.sin(g), math.sin(lat), math.cos(lat) * math.cos(g)])
            if q @ HOLE > 0.905 or q @ np.array([0, 0, -1.0]) > 0.90 or abs(q @ np.array([-0.77, 0.64, 0])) > 0.965:
                continue
            fold = (i // thin) % 2
            deep = 1105 - (92 if fold else 0) * (0.6 + 0.4 * math.sin(3 * lat + i))
            a = W.unit(np.cross(UP, q))
            w.part = "fold"
            w.plate(q * deep, q + a * 0.5 * (1 if fold else -1), np.cross(q, a), (math.tau * 1080 * math.cos(lat) * thin / 64 * 0.86, 4.4, 66), LINING if fold or j % 3 else W.BLUE)
    a, b = W.tangent_pair(HOLE)
    for r in range(3):                                                       # the flap, and the edge of it
        for i in range(30):
            g = math.tau * i / 30
            o = a * math.cos(g) + b * math.sin(g)
            p = HOLE * (1085 - 20 * r) + o * (400 + 42 * r)
            if fits(p, 460, 1172):
                w.part = "edge"
                w.plate(p, HOLE + o * 0.5, np.cross(HOLE, o), (40, 20, math.tau * 420 / 30 * 0.8), MEAT if r % 2 == 0 else LINING)
    top = HOLE * 1120
    def hang(way, long, tie):                                                # a bit of string, and what he has tied on it
        n = int(long / 40)
        for i in range(n):
            t = (i + 0.5) / n
            p = top + (tie - top) * t + way * 46 * math.sin(math.pi * t)
            if fits(p, 455, 1165):
                w.part = "string"
                w.plate(p, way, tie - top, (11, 11, 33), W.BLUE)
    beef, leaf, shell = np.array([-430.0, -60, -610]), np.array([470.0, -230, -560]), np.array([30.0, -560, -430])
    hang(X, 1300, beef + UP * 150)
    hang(Z, 1150, leaf + UP * 170)
    hang(-X, 1500, shell + UP * 90)
    for q in W.fibonacci(150):                                               # beef, a good big bit
        s = np.array([190.0, 150, 105]) * (1 + 0.13 * math.sin(5 * q[0] + 3 * q[1]))
        w.part = "beef"
        w.plate(beef + q * s, q / s, W.tangent_pair(q)[0], (41, 15, 41), W.BLUE if abs(math.sin(6 * q[1] + 3 * q[0])) > 0.93 else MEAT)
    for ring, (r, m) in enumerate(((60, 7), (112, 10), (164, 13), (205, 15))):        # a cabbage, coming undone
        for i in range(m):
            g = math.tau * (i + 0.5 * (ring % 2)) / m
            for y in range(-3, 4 - ring):
                la = y * 0.36
                o = np.array([math.cos(g) * math.cos(la), math.sin(la), math.sin(g) * math.cos(la)])
                w.part = "cabbage"
                w.plate(leaf + o * r * (1 + 0.16 * ring * max(0, y + 2) / 3) + UP * 16 * math.sin(2.4 * i + y) * (y > -1), o + 0.2 * UP - 0.3 * ring * UP * (y > -1), np.cross(o, np.cross(UP, o)), (math.tau * r / m * 0.9 * math.cos(la), 11, max(20, r * 0.33)), GREEN)
    for e in (-1, 1):                                                        # and an oyster, open
        for i in range(-4, 5):
            for j in range(1, 6):
                g = i * 0.19
                o = np.array([math.sin(g), 0.30 * e * (j / 5), -math.cos(g)])
                p = shell + o * 47.0 * j + UP * e * 10
                if fits(p, 450, 1150):
                    w.part = "oyster"
                    w.plate(p, UP * e + 0.3 * o + 0.2 * X * (i % 2), o, (47.0 * j * 0.17, 13, 42), GREEN if i % 2 else MEAT)
    for k in range(60):                                                      # it comes in down the sides, like sweating
        g = (k * 0.7549) % 1 * math.tau
        y = 1 - 2 * ((k * 0.5698) % 1)
        q = np.array([math.sqrt(1 - y * y * 0.8) * math.sin(g), y * 0.8, math.sqrt(1 - y * y * 0.8) * math.cos(g)])
        q = W.unit(q)
        if q[2] < -0.75 or q @ HOLE > 0.8:
            continue
        for i in range(5):
            r = 17 - 3.0 * i
            p = q * 930 - UP * (0 - 30 * i)
            w.part = "juice"
            w.plate(p, q, UP, (2 * r, 2 * r, 27), GREEN)
    for i in range(48):                                                      # where it has got to
        for r in range(5, 17):
            g = math.tau * (i + 0.5 * (r % 2)) / 48
            p = np.array([52.0 * r * math.sin(g), -690 + 13 * math.sin(3 * g + r), 52.0 * r * math.cos(g)])
            if fits(p, 480, 985) and i % (2 if r < 9 else 1) == 0:
                w.part = "pool"
                w.plate(p, UP, np.array([math.cos(g), 0, -math.sin(g)]), (44, 12, 52.0 * r * math.tau / 48 * 0.84 * (2 if r < 9 else 1)), GREEN if r % 4 else MEAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "string", "beef", "cabbage", "oyster", "juice", "edge", "fold", "pool")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1000], [0, -60, 0], 124),
    "window": eye([-460, -420, 520], [330, 580, -600], 100),
    "beef": eye([-700, 260, -760], [-380, -80, -540], 88),
    "pool": eye([760, -120, -420], [-120, -620, 80], 104),
}
PARTS = {"nucleus": "Notthatone", "membrane": "Fourstrings", "cytoplasm": ("Cherries", "even"), "sky": "Recitals"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Salp", "Time", 3), ("Copepod", "Space", 3), ("Spore", "Charge", 3), ("Nettle", "Mass", 2))]
HIVES = []
