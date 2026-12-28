"""It is a big glass ball, and they have put two people in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisallwindow"
SEED = 3024
NAME = "You Can See Everything and It Can All See You"
DESCRIPTION = "It is a boat, only it is a ball, and it is all window. There is no inside to it. You sit in a chair, in a bubble, and then somebody unhooks you and you go down. And first it is blue. And then it is a blue that you have not got a name for. And then he turns the lights off, and it is not dark! It is all going off out there, like fireworks with no bang, and all of it is somebody. Green ones, and one like a train with all of its windows lit. And every single one of them is saying either come here or go away. And it is hard to tell which. And there was a big squid, and they had waited forty years to see it, and they had tried big lights, and engines, and it did not come. And then a lady made a little ring of blue lights that go round and round, like a jellyfish who is being eaten. And it came straight away. It was not hungry for the jellyfish. It wanted who was eating it. And it looked in at them, with an eye as big as a plate, all silver. And nobody said anything at all. They just forgot to."
SUBJECT = "a bubble submersible in the deep sea at night among bioluminescent animals, the electronic jellyfish lure, giant squid, Edith Widder"
ORIGIN = {
    "maker": "a lady with a ring of little blue lights",
    "today": "it has come, and it is looking in",
    "needs": "nobody to say anything at all",
}
BOAT, SQUID, LIGHTS = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    for m in range(3):                                                       # it is a ball, and it is all window
        for i in range(60):
            g = math.tau * i / 60
            o = (P(math.cos(g), math.sin(g), 0), P(0, math.sin(g), math.cos(g)), P(math.cos(g), 0, math.sin(g)))[m]
            ax = (Z, X, UP)[m]
            if m == 1 and o[2] < -0.3 or m == 2 and o[2] < 0.2:
                continue
            fill(w, o * 446, o, np.cross(ax, o), (44, 24, 44), W.BLUE if i % 5 else BOAT, "hoops", 420, 1172)
    for e in (-1, 1):
        for i in range(25):                                                  # it has got two fat feet
            x = i
            z = -560 + 46 * i
            t = i / 24
            r = 104 * math.sin(math.pi * min(1, max(0.06, 0.06 + 0.94 * t))) ** 0.35
            for k in range(12):
                g = math.tau * k / 12
                fill(w, P(400 * e + r * math.cos(g), -470 + r * math.sin(g) * 0.9, z), P(math.cos(g), math.sin(g), 0), Z, (math.tau * r / 12 * 0.9, 8, 43), W.BLUE if i in (3, 21) else BOAT, "feet", 424, 1172)
        for z in (-160, 240):
            for i in range(5):
                fill(w, P(e * (440 + 13 * i), -330 + 60 * i, z), X, UP, (52, 34, 54), BOAT, "struts", 424, 1172)
        for m in range(3):                                                   # and a fan on each side
            ring(w, P(610 * e, 60, 330 + 38 * m), Z, 124, 19, (15, 35), BOAT if m != 1 else W.BLUE, "fans")
        for k in range(5):
            g = math.tau * k / 5
            for m in range(2):
                fill(w, P(610 * e, 60, 368) + P(math.cos(g), math.sin(g), 0) * (34 + 40 * m), P(math.sin(g) * 0.6, -math.cos(g) * 0.6, 1), P(math.cos(g), math.sin(g), 0), (38, 10, 37), W.BLUE, "fans", 424, 1172)
    for i in range(-6, 7):                                                   # a roof, with the lights turned off
        for j in range(-5, 8):
            if abs(i) > 4 and abs(j - 1) > 4:
                continue
            fill(w, P(54 * i, 520 - 2.2 * i * i, 56 * j), P(0.09 * i, 1, 0), X, (52, 17, 50), W.BLUE if abs(i) == 6 or j in (-5, 7) else BOAT, "roof", 424, 1172)
    for i in range(-2, 3):
        ring(w, P(100 * i, 500, -330), Z, 37, 9, (13, 40), W.BLUE, "lamps")
    # a lady made a little ring of blue lights, like a jellyfish who is being eaten
    hub = P(330, -330, -760)
    for i in range(13):
        a, b = P(330, -400, -570), hub
        q = a + (b - a) * (i + 0.5) / 13
        fill(w, q, X, b - a, (22, 22, 17), W.BLUE, "arm", 424, 1172)
    for i in range(16):
        g = math.tau * i / 16
        o = P(math.cos(g), math.sin(g), 0)
        lit = i % 16 in (3, 4, 5, 6)
        for q in W.fibonacci(8):
            fill(w, hub + P(0, 0, -20) + o * 104 + q * (17 if lit else 11), q, W.tangent_pair(q)[0], (14 if lit else 9, 9, 14 if lit else 9), LIGHTS, "ring of lights", 424, 1172)
        fill(w, hub + o * 62, Z, o, (12, 12, 58), W.BLUE, "arm", 424, 1172)
    body = [P(-560, 930, 160), P(-640, 760, 60), P(-700, 520, -60), P(-690, 270, -200), P(-640, 90, -330)]   # and it came straight away
    tube(w, body, [34, 104, 150, 156, 128], SQUID, "squid", 18, 46, lambda u, g: W.BLUE if int(g * 3 + u * 5) % 9 == 0 else SQUID)
    for e in (-1, 1):
        for i in range(7):
            for j in range(4):
                t = i / 6
                if j / 4 > math.sin(math.pi * (0.12 + 0.8 * t)):
                    continue
                q = P(-575 - 20 * i, 930 - 46 * i, 150 - 14 * i) + W.unit(P(0.8, 0.25, 0.5)) * e * (70 + 12 * i + 44 * j)
                fill(w, q, W.unit(P(-0.4, 0.1, 0.9)), P(-0.4, -1, -0.3), (42, 14, 46), SQUID, "squid", 424, 1172)
    hd = P(-610, -10, -400)
    for q in W.fibonacci(90):
        fill(w, hd + q * P(124, 122, 118), q, W.tangent_pair(q)[0], (44, 16, 44), SQUID, "its head", 424, 1172)
    F = W.unit(P(0.45, 0.02, -0.90))                                         # with an eye as big as a plate, all silver
    s1 = np.cross(UP, F)
    ec = hd + F * 128
    for m in range(5):
        r = 5 + 22 * m
        c = max(1, round(math.tau * r / 21))
        for i in range(c):
            g = math.tau * i / c
            o = s1 * math.cos(g) + np.cross(F, s1) * math.sin(g)
            fill(w, ec + F * (26 - 4 * m) + o * r, F, o, (19, 14, 21), LIGHTS if m < 2 else W.BLUE, "eye", 424, 1172)
    ends = [P(-700, -960, -200), P(-560, -930, -420), P(-250, -880, -560), P(-60, -760, -760), P(-820, -760, -300), P(-420, -1000, -240), P(60, -900, -480), P(-900, -500, -120)]
    for k, end in enumerate(ends):                                           # it wanted who was eating it
        a = hd + P(20 * math.cos(k), -96, 20 * math.sin(k)) + P(26 * (k - 4), 0, -10 * (k % 3))
        side = W.unit(np.cross(end - a, Z)) * (110 if k % 2 else -110)
        mid1, mid2 = a + (end - a) * 0.36 + side, a + (end - a) * 0.72 - side * 0.8
        tube(w, [a, mid1, mid2, end], [39, 33, 24, 10], SQUID, "arms", 8, 40, lambda u, g: W.BLUE if math.cos(g) > 0.7 else SQUID)
    for k, end in enumerate((P(180, -330, -850), P(250, -470, -820))):       # and two very long ones
        a = hd + P(70, -80 - 40 * k, -80)
        tube(w, [a, P(-330, -270 - 150 * k, -640), P(-60, -200 - 210 * k, -790), end + P(-90, 0, 10)], [21, 17, 15, 17], SQUID, "arms", 6, 38)
        for i in range(4):
            for e in (-1, 1):
                fill(w, end + P(-70 + 34 * i, 15 * e, 0), Z, X, (27 - 5 * abs(i - 1), 26, 31), SQUID if i % 2 else W.BLUE, "arms", 424, 1172)
    for i in range(56):                                                      # and one like a train with all of its windows lit
        t = i / 55
        q = P(300 + 560 * t, 760 - 900 * t + 150 * math.sin(7 * t), 640 * math.sin(2.0 * t + 0.5) - 620 * t)
        q = q / np.linalg.norm(q) * max(820, min(1120, np.linalg.norm(q)))
        a = P(0.5, -0.8, 0.1)
        for e in (-1, 1):
            fill(w, q + P(0, 0, 26 * e), Z * e, a, (33, 14, 21), LIGHTS if i % 3 else W.BLUE, "the train", 424, 1172)
        if i % 4 == 0:
            for m in range(4):
                fill(w, q + P(30 + 5 * m, -34 - 30 * m, 14 * math.sin(m + i)), Z, P(0.2, -1, 0), (8, 8, 27), LIGHTS, "the train", 424, 1172)
    for k in range(150):                                                     # all of it is somebody
        q = W.fibonacci(150)[k]
        r = 760 + 380 * ((k * 0.7549) % 1)
        c = q * r
        if q[0] < -0.35 and q[2] < 0.2 or q[2] < -0.86:
            continue
        kind = k % 3
        for i in range(4 if kind == 0 else 7):
            g = math.tau * i / 7
            if kind == 0:
                fill(w, c + W.tangent_pair(q)[0] * 26 * i, q, W.tangent_pair(q)[0], (26 - 5 * i, 22, 24), LIGHTS, "somebody", 424, 1172)
            else:
                t1, t2 = W.tangent_pair(q)
                o = t1 * math.cos(g) + t2 * math.sin(g)
                fill(w, c + o * 30, o, q, (17, 10, 26), LIGHTS if kind == 1 else W.BLUE, "somebody", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "ring of lights", "arm", "its head", "squid", "arms", "hoops", "roof", "lamps", "feet", "struts", "fans", "the train", "somebody")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 40, -1165], [0, 0, 0], 116),
    "eye": eye([-160, 60, -1000], [-560, -20, -400], 88),
    "above": eye([460, 860, -640], [0, 0, 0], 108),
    "back": eye([720, 60, 860], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Heathasgonein", "membrane": "Youmissedthecorner", "cytoplasm": ("Jelly", "even"), "sky": "Tenpaces"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 6), ("Crab", "Mass", 3), ("Moth", "Space", 3))]
HIVES = []
