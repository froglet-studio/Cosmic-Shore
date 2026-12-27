"""There are twenty-three of them at the party, and two of them have gone quiet.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "mineaswell"
SEED = 2805
NAME = "That Is My Birthday as Well"
DESCRIPTION = "There are only twenty-three people here. There are three hundred and sixty-five days, so there is plenty of room, and nobody would need to share. So go round and ask. It is as likely as not that two of them have got the same one. It does not seem right. It is because you were thinking about yours. Everybody does. But she has got to be asked about him, and he has got to be asked about the one by the window, and when you have tied a string from everybody to everybody else, there are two hundred and fifty-three strings, and you only need one of them to be tight. There it is. They have both stopped talking, and they are looking at each other. It is the fourth of March. One of them has always had to have it with the sheep, because it was in the lambing."
SUBJECT = "The birthday problem, birthday paradox, twenty-three people, 253 pairs, shared birthday, probability, coincidence, complete graph of strings between party guests, birthday cakes with candles"
ORIGIN = {
    "maker": "twenty-three people, and a string from everybody to everybody else",
    "today": "the fourth of March, twice",
    "needs": "only one of the two hundred and fifty-three to be tight",
}
SOME, OTHERS, TIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)
PEOPLE = 23
PAIR = (8, 11)                                  # these two


def seats():
    """Room for everybody, and the same amount each."""
    p = W.fibonacci(PEOPLE).astype(float)
    for _ in range(300):
        d = p[:, None] - p[None]
        far = np.linalg.norm(d, axis=2) + np.eye(PEOPLE)
        p = p + 0.012 * (d / far[..., None] ** 3).sum(1)
        p /= np.linalg.norm(p, axis=1)[:, None]
    turn = np.array([[1, 0, 0], [0, math.cos(0.4), -math.sin(0.4)], [0, math.sin(0.4), math.cos(0.4)]])
    return p @ turn


def string(a, b, near):
    """From one to another. It goes straight if it can, and round the middle if it can't."""
    out = []
    n = max(4, int(np.linalg.norm(a - b) / 24))
    for i in range(n + 1):
        t = i / n
        p = a * (1 - t) + b * t
        r = np.linalg.norm(p)
        if r < near:
            q = W.unit(p + 0.5 * W.unit(np.cross(a, b) + 1e-3) * (near - r)) if r < 200 else p / r
            p = q * (near + (r - near) * 0.12 + 0)
        out.append(p)
    return out


def build(w):
    at = seats()
    front = sorted(range(PEOPLE), key=lambda i: np.linalg.norm(at[i] - W.unit(np.array([0, 0.1, -1.0]))))
    best = min(((i, j) for i in range(PEOPLE) for j in range(i)), key=lambda ij: abs(math.acos(np.clip(at[ij[0]] @ at[ij[1]], -1, 1)) - 1.35) + 0.9 * abs(at[ij[0]][1] - at[ij[1]][1]) + 1.2 * max(0, at[ij[0]][2] + 0.45) + 1.2 * max(0, at[ij[1]][2] + 0.45))
    for i, d in enumerate(at):
        c = d * 960
        u = UP - d * (UP @ d)
        u = W.unit(u) if np.linalg.norm(u) > 0.35 else W.unit(np.array([0.0, 0.0, 1.0]) - d * d[2])
        f = -d
        mine = i in best
        dom = TIGHT if mine else (SOME, OTHERS)[i % 2]
        if mine:
            j = best[0] if i == best[1] else best[1]
            f = W.unit(at[j] - d)
        man(w, c - u * 150, u, f, dom, 1.42 if mine else 1.12, ((0.9, 0.35), (0.3, -0.7)) if i % 3 else ((0.2, 1.1), (0.8, 0.1)), hat=(OTHERS if dom != OTHERS else SOME), part="guest")
        s = np.cross(u, W.unit(f - u * (f @ u)))
        for k in range(10):                                                  # something to stand on
            g = math.tau * k / 10
            q = np.cross(u, s) * math.cos(g) + s * math.sin(g)
            w.part = "stool"
            w.plate(c - u * 164 + q * 44, u, q, (30, 14, 34), W.BLUE if k % 2 else dom)
    tied = 0
    for i in range(PEOPLE):
        for j in range(i):
            a, b = at[i] * 905, at[j] * 905
            tight = {i, j} == set(best)
            tied += 1
            pts = string(a, b, 505 + 9 * ((i * 7 + j * 3) % 9))
            for k, (p, q) in enumerate(zip(pts, pts[1:])):
                if tight:
                    w.part = "tight"
                    w.plate((p + q) / 2, (p + q) / 2, q - p, (34, 26, np.linalg.norm(q - p) - 2), TIGHT)
                elif k % 3 == 1:
                    w.part = "string"
                    m = (p + q) / 2
                    if np.linalg.norm(m) < 860:
                        w.plate(m, m, q - p, (8, 7, 56), W.BLUE)
    assert tied == 253
    for i in best:                                                           # what they both said
        c = at[i] * 960
        for k in range(6):
            q = W.fibonacci(6)[k]
            w.part = "tight"
            w.plate(at[i] * 850 + q * 40, q, W.tangent_pair(q)[0], (42, 12, 42), TIGHT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tight", "guest", "stool", "string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "pair": eye([-300, 420, -1080], [100, 0, -500], 100),
    "side": eye([1140, 160, 120], [0, 0, 0], 112),
    "strings": eye([-560, -160, -420], [300, 100, 300], 104),
}
PARTS = {"nucleus": "Parasols", "membrane": "Paperdolls", "cytoplasm": ("Confetti", "layers"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
