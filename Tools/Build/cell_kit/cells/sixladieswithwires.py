"""It has got four hundred lids in it, and you have to plug it in yourself.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sixladieswithwires"
SEED = 2923
NAME = "Nobody Asked Them to the Dinner"
DESCRIPTION = "There was a room, and the walls of it were a machine. It went all the way round, and it was as heavy as five elephants, and it had eighteen thousand little lamps in, and it was so hot that they had to have fans. And it could do a sum that took somebody all week, and it did it while you sneezed. But it did not know what sum you wanted. You had to tell it with wires. You had to take the wires out of there and put them in over here, and turn all the knobs, there were three thousand. And nobody knew how. So they fetched six ladies, who were good at sums, and they gave them the drawings, and they said, work it out. They were not even let in the room at first. So they worked it out from the drawings. They crawled about inside it. They could tell which lamp had gone by only thinking. And then it was the big day, and all the newspapers came, and the machine did a sum about a bullet, and it had finished before the bullet got there. And everybody clapped. And the men all shook hands, and they went to a dinner, with candles. And the ladies went home on the bus, and it was snowing. Somebody found the photograph, forty years after. And she said, who are those ladies. And they said, oh, those are only models, to stand in front of it."
SUBJECT = "ENIAC, first general purpose electronic computer, six women programmers, Betty Holberton, Jean Bartik, Kay McNulty, patch cables, vacuum tubes, Kathy Kleiman"
ORIGIN = {
    "maker": "six ladies who were given the drawings and not the key to the door",
    "today": "everybody is shaking hands",
    "needs": "somebody to ask who they are",
}
PANEL, LADY, LAMP = W.TEAMS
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

R = 940.0
SPAN = 2.05


def on(g, y, r=R):
    """A place on the machine. Nought is the middle of the back wall."""
    return np.array([math.sin(g) * r, y, math.cos(g) * r])


def build(w):
    cols = 20
    for c in range(cols):                                                    # it goes all the way round
        g0 = -SPAN + 2 * SPAN * (c + 0.5) / cols
        half = SPAN / cols
        o = on(g0, 0, 1.0)
        for m in range(11):
            y = -520 + 92.0 * m
            for e in (-1, 1):
                g = g0 + e * half * 0.47
                p = on(g, y)
                if not fits(p, 480, 1165):
                    continue
                w.part = "panel"
                w.plate(p, on(g, 0, 1.0), UP, (R * half * 0.86, 9 if m in (0, 10) else 16, 84), PANEL if m in (0, 10) or c % 5 == 0 and m % 4 == 1 else W.BLUE)
            for e in range(4):                                               # eighteen thousand little lamps
                g = g0 + half * (-0.7 + 0.46 * e)
                p = on(g, y + 14, R - 30)
                lit = (c * 7 + m * 5 + e * 3) % 5 < 2
                if 5 < m < 10 and fits(p, 460, 1165):
                    w.part = "lamp"
                    w.plate(p, on(g, 0, 1.0), UP, (17, 17, 17), LAMP if lit else W.BLUE)
            if m in (1, 2, 3, 4):                                            # and all the knobs. There were three thousand
                for e in (-1, 0, 1):
                    g = g0 + half * 0.62 * e
                    p = on(g, y, R - 26)
                    if fits(p, 460, 1165) and (c + m + e) % 3 == 0:
                        w.part = "knob"
                        w.plate(p, on(g, 0, 1.0), UP * math.cos(c + m) + np.cross(UP, on(g, 0, 1.0)) * math.sin(c + m), (13, 24, 44), LADY)
    for i in range(30):                                                      # you had to tell it with wires
        a = -SPAN * 0.95 + 1.9 * SPAN * ((i * 0.618) % 1)
        b = a + (0.32 + 0.5 * ((i * 0.7549) % 1)) * (1 if i % 2 else -1)
        if abs(b) > SPAN * 0.97:
            b = a - (b - a)
        ya, yb = -430 + 92.0 * (i % 4), -430 + 92.0 * ((i * 3) % 4)
        n = 13
        last = None
        for m in range(n + 1):
            t = m / n
            sag = math.sin(math.pi * t)
            p = on(a + (b - a) * t, ya + (yb - ya) * t - 130 * sag * abs(b - a), R - 40 - 120 * sag)
            if last is not None and fits((p + last) / 2, 460, 1165):
                w.part = "wire"
                w.plate((p + last) / 2, UP, p - last, (13, 13, np.linalg.norm(p - last) * 0.93), (LAMP, LADY, W.BLUE)[i % 3])
            last = p
        for g, y in ((a, ya), (b, yb)):
            w.part = "plug"
            w.plate(on(g, y, R - 34), UP, on(g, 0, 1.0), (26, 26, 26), LAMP)
    for i in range(-12, 13):                                                 # a floor, that has been polished for the newspapers
        for j in range(-12, 13):
            p = np.array([74.0 * i, -596.0, 74.0 * j])
            if math.hypot(p[0], p[2]) < 905 and fits(p, 480, 1160):
                w.part = "floor"
                w.plate(p, UP, X, (68, 9 if i % 3 == 0 and j % 3 == 0 else 13, 68), PANEL if i % 3 == 0 and j % 3 == 0 else W.BLUE)
    six = ((-1.55, 0.55, 0.9), (-0.95, 0.95, 0.4), (-0.35, 0.2, 0.3), (0.42, 1.05, 0.6), (1.02, 0.35, 0.9), (1.6, 0.8, 0.2))
    for i, (g, up, on_) in enumerate(six):                                   # so they fetched six ladies
        base = on(g, -580, 730)
        f = on(g, 0, 1.0)
        man(w, base, UP, f, LADY, 1.62, ((0.9, up), (0.8, on_)), stride=0.2, part="lady")
        for m in range(3):                                                   # a skirt
            r = 30 + 13 * m
            for k in range(10):
                q = math.tau * k / 10
                o = np.array([math.cos(q), 0, math.sin(q)])
                w.part = "skirt"
                w.plate(base + UP * (128 - 32 * m) + o * r, o + UP * 0.35, UP, (math.tau * r / 10 * 0.92, 9, 31), LADY if m == 2 else W.BLUE)
    for i in range(5):                                                       # and the men all shook hands
        x = -300 + 150.0 * i
        man(w, np.array([x, -580.0, -700 + 24 * abs(i - 2)]), UP, np.array([1.0 if i % 2 == 0 else -1.0, 0, -0.25]), PANEL, 1.25, ((0.75, -0.15), (0.2, -0.3)), hat=PANEL if i == 2 else None, part="gentleman")
    c = np.array([560.0, -580.0, -560.0])                                    # somebody has got a camera, on legs
    for i in range(3):
        g = math.tau * i / 3
        foot = c + np.array([math.cos(g), 0, math.sin(g)]) * 62
        head = c + UP * 190
        w.part = "camera"
        for m in range(4):
            q = foot + (head - foot) * (m + 0.5) / 4
            w.plate(q, np.cross(head - foot, Z), head - foot, (11, 11, 46), W.BLUE)
    for q in W.fibonacci(16):
        w.part = "camera"
        w.plate(c + UP * 222 + q * 38, q, W.tangent_pair(q)[0], (32, 11, 32), PANEL)
    for i in range(12):
        g = math.tau * i / 12
        o = np.array([math.cos(g), math.sin(g), 0])
        w.part = "flash"
        w.plate(c + np.array([-10.0, 330, 20]) + o * 56, Z, o, (11, 9, 58), LAMP)
    for i in range(3):                                                       # it was so hot that they had to have fans
        hub = on(-0.9 + 0.9 * i, 505, 800)
        o = on(-0.9 + 0.9 * i, 0, 1.0)
        a, b = np.cross(UP, o), UP
        for k in range(5):
            g = math.tau * k / 5 + i
            d = a * math.cos(g) + b * math.sin(g)
            for m in range(2):
                p = hub + d * (34 + 44 * m)
                if fits(p, 460, 1165):
                    w.part = "fan"
                    w.plate(p, o + np.cross(o, d) * 0.6, d, (38, 9, 41), W.BLUE if m else LAMP)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lady", "skirt", "gentleman", "camera", "flash", "fan", "plug", "wire", "lamp", "knob", "panel", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1172], [0, -60, 0], 122),
    "ladies": eye([-260, -200, -640], [-520, -380, 640], 100),
    "wires": eye([520, -60, -420], [420, -200, 800], 100),
    "above": eye([-200, 1050, -460], [0, -200, 100], 106),
}
PARTS = {"nucleus": "Shoptill", "membrane": "Circuit", "cytoplasm": ("Dart", "even"), "sky": "Hush"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
