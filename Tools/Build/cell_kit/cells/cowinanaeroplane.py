"""She had been up in an aeroplane, and she had been milked.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "cowinanaeroplane"
SEED = 2941
NAME = "She Gave Three Gallons, and They Dropped It"
DESCRIPTION = "Nobody knew what a cow would do in an aeroplane. So they got one. She was a good one, she had to be done three times a day, and they put her in, and it was only a small aeroplane, and she had her own bit of straw. And they went up. And a man milked her. He was the first man that ever did. And they put it in paper cartons, and they let it out, on little parachutes, over the town, and everybody ran about underneath with their arms up. There is a song about her now, and they do it every year, in February. She was called something else, but after that she was called Sky Queen."
SUBJECT = "Elm Farm Ollie, 1930: the first cow to fly in an aeroplane and to be milked in flight, cartons of milk dropped by parachute over St Louis"
ORIGIN = {
    "maker": "somebody who wanted to know, and then a dairy",
    "today": "they are over the town, and she has done a gallon already",
    "needs": "you to stand underneath with your arms up",
}
PLANE, PATCHES, STRAW = W.TEAMS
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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def build(w):
    for q in W.fibonacci(300):                                               # she is the middle one. These are her brown bits
        n = math.sin(3.1 * q[0] + 1) + math.sin(3.7 * q[1] + 2.2 * q[2]) + math.sin(4.3 * q[2] - 1.3 * q[0])
        if n > 0.35:
            fill(w, q * 444, q, W.tangent_pair(q)[0], (72, 15, 72), PATCHES, "patch", 430)
    head = np.array([-640.0, 60, -170])
    ax = W.unit(np.array([-0.82, -0.25, -0.5]))                              # her head, and it is looking at you
    s = W.unit(np.cross(UP, ax))
    u = np.cross(ax, s)
    for i in range(3):
        ring(w, np.array([-470.0 - 34 * i, 30, -60 - 34 * i]), W.unit(np.array([-0.85, 0.12, -0.5])), 150 - 14 * i, 13, (14, 32), PATCHES, "neck")
    for i in range(6):
        r = (112, 118, 108, 90, 82, 84)[i]
        for e in range(12):
            g = math.tau * (e + 0.5) / 12
            q = s * math.cos(g) * 0.9 + u * math.sin(g)
            fill(w, head + ax * (46.0 * i - 60) + q * r, q, ax, (r * 0.47, 15, 42), W.BLUE if abs(math.cos(g)) < 0.45 and math.sin(g) > 0 or i > 3 else PATCHES, "head")
    for i in range(-1, 2):
        for j in range(-1, 2):
            fill(w, head + ax * 182 + s * 45 * i + u * 45 * j, ax, u, (41, 14, 41), STRAW if (i and j == 0) else W.BLUE, "nose")
    for e in (-1, 1):
        for i in range(4):
            fill(w, head - ax * 40 + s * e * (128 + 34 * i) + u * (66 - 12 * i), u - ax * 0.4, s, (62 - 11 * i, 13, 32), PATCHES, "ear")
        T.limb(w, [head - ax * 50 + s * e * 50 + u * 118, head - ax * 50 + s * e * 104 + u * 160, head - ax * 40 + s * e * 112 + u * 214], 13, STRAW, 30)
        for i in range(4):
            g = math.tau * i / 4 + 0.78
            fill(w, head + ax * 62 + s * e * 104 + u * 44 + (s * math.cos(g) * 0.3 + ax * math.cos(g) + u * math.sin(g)) * 14, s * e, u, (22, 12, 22), STRAW, "eye")
    for x, z in ((-255, -260), (250, -270), (-270, 240), (255, 250)):         # legs
        T.limb(w, [np.array([x, -340.0, z]), np.array([x * 1.04, -480, z * 1.03]), np.array([x * 1.04, -612, z * 1.03])], 44, PATCHES, 46, lambda t: 1.15 - 0.35 * t)
        ring(w, np.array([x * 1.04, -640.0, z * 1.03]), UP, 44, 9, (15, 38), STRAW, "hoof")
    T.limb(w, [np.array([452.0, 130, 40]), np.array([560.0, 40, 30]), np.array([590.0, -180, -20]), np.array([570.0, -300, -40])], 12, PATCHES, 40)
    for i in range(7):
        g = math.tau * i / 7
        fill(w, np.array([568.0, -345, -44]) + np.array([math.cos(g), 0, math.sin(g)]) * 20, np.array([math.cos(g), 0.2, math.sin(g)]), UP, (17, 12, 62), STRAW, "tassel")
    for i in range(-16, 17):                                                 # the aeroplane, with this side taken off so that you can see
        x = 58.0 * i
        if abs(x) > 880:
            continue
        r = 800 * (1 - 0.18 * max(0.0, (abs(x) - 500) / 400) ** 2)
        r = min(r, math.sqrt(1125.0 ** 2 - x * x))
        n = 30
        for e in range(n):
            g = -0.98 + 3.62 * e / (n - 1)                                   # from the floor at the front, round the back, and over
            o = np.array([0, -math.cos(g), math.sin(g)])
            window = e in (13, 14, 15) and i % 4 in (1, 2)
            if window:
                continue
            fill(w, o * r + X * x, o, X, (3.62 * r / n * 0.86, 7, 53), W.BLUE if i % 8 == 0 else PLANE, "aeroplane")
    for s in (-1, 1):                                                        # the wing goes out at each side, and there is a propeller on it
        for i in range(7):
            for j in range(-3, 4):
                p = np.array([s * (590.0 + 58 * i), 690.0 - 12 * i, 58.0 * j - 260])
                fill(w, p, UP, X, (53, 10, 53), PLANE, "wing", 455, 1150)
    c = np.array([905.0, 330, -480])
    for e in range(3):
        g = 0.5 + math.tau * e / 3
        d = np.array([0.0, math.cos(g), math.sin(g)]) * 0.0 + X * math.cos(g) + UP * math.sin(g)
        for i in range(5):
            fill(w, c - X * 90 + d * (34 + 40.0 * i), -Z + np.cross(Z, d) * 0.5, d, (40 - 3 * i, 12, 37), STRAW, "propeller")
    for i in range(-12, 13):                                                 # her own bit of straw
        for j in range(-9, 10):
            k = i * 7 + j * 3
            p = np.array([60.0 * i, -684 + 8 * math.sin(k), 58.0 * j - 20])
            if (k % 5) and p[2] ** 2 + p[1] ** 2 < 780 ** 2:
                fill(w, p, UP + 0.2 * X * math.sin(k * 1.7), np.array([math.sin(k * 2.3), 0, math.cos(k * 2.3)]), (24, 13, 66), STRAW, "straw")
    man(w, np.array([90.0, -668, -470]), UP, np.array([0.3, 0, 0.9]), PLANE, 1.15, ((0.7, 0.2), (0.7, 0.2)), part="milkman")
    for m in range(3):
        ring(w, np.array([120.0, -650.0 + 30 * m, -372]), UP, 40 + 5 * m, 9, (11, 27), PLANE, "bucket")
    for k, (x, y, z) in enumerate(((-420, -760, -640), (-160, -900, -560), (190, -830, -700), (480, -780, -560), (20, -960, 120), (-420, -900, 220), (430, -900, 280))):
        a = np.array([float(x), float(y), float(z)])                           # and down it goes
        for i in range(3):
            for e in range(8):
                g = math.tau * e / 8
                o = np.array([math.cos(g), 0, math.sin(g)])
                t = 0.35 + 0.42 * i
                fill(w, a + UP * 62 * math.cos(t) + o * 78 * math.sin(t), o * math.sin(t) + UP * math.cos(t), o * math.cos(t) - UP * math.sin(t), (78 * math.sin(t) * 0.7, 9, 29), PATCHES if e % 2 else STRAW, "little parachute")
        for i in range(2):
            fill(w, a - UP * (60 + 29 * i), Z, UP, (33, 33, 26), W.BLUE, "carton")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "nose", "head", "ear", "neck", "milkman", "bucket", "patch", "hoof", "limb", "tassel", "propeller", "carton", "little parachute", "straw", "wing", "aeroplane")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, -60, -1172], [-20, -40, 0], 116),
    "face": eye([-700, 40, -920], [-690, 30, -300], 86),
    "milking": eye([420, -480, -960], [60, -520, -380], 88),
    "under": eye([240, -1130, -200], [-60, -300, -200], 104),
}
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Kingofthecity", "cytoplasm": ("Teacup", "even"), "sky": "Sheissittingstill"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swallow", "Time", 4), ("Beetle", "Mass", 3), ("Butterfly", "Time", 3), ("Swift", "Space", 3))]
HIVES = []
