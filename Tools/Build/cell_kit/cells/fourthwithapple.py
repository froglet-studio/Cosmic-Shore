"""He has had a sleep, and he still came fourth.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fourthwithapple"
SEED = 2947
NAME = "He Had Stopped for an Apple"
DESCRIPTION = "It was twenty five miles, and it was very hot, and there was only one place to get a drink. And thirty two people started. The first one who got back had gone in a car. It broke down, so he ran the last bit, and they nearly gave him the cup. And another one got chased by some dogs, a mile the wrong way, through a field of corn. And there was a postman. He had come all the way from Cuba and he had lost all his money, so he ran it in his ordinary clothes, with the trousers cut off. And he was hungry, and there was an orchard. And they were bad ones. So he had a lie down. And then he got up, and he came fourth."
SUBJECT = "The 1904 Olympic marathon in St Louis: a runner who rode in a car, one chased by dogs through a cornfield, dust, and the Cuban postman Felix Carvajal who ate rotten apples and napped"
ORIGIN = {
    "maker": "a postman, who had walked most of the way there as well",
    "today": "everybody has gone past, and he has got his hat over his eyes",
    "needs": "nobody to wake him up until he is ready",
}
LEAVES, HIM, DUST = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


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


def road(g):
    """The road goes right round, and up and down. There were seven hills. Gives a place, which way it goes, and which way is up."""
    def at(g):
        r = 880 + 60 * math.sin(3 * g + 0.6)
        return np.array([r * math.sin(g), -330 + 120 * math.sin(2 * g + 0.5) + 45 * math.sin(5 * g), -r * math.cos(g)])
    a, b = at(g), at(g + 0.01)
    d = W.unit(b - a)
    out = W.unit(np.array([a[0], 0, a[2]]))
    return a, d, W.unit(np.cross(d, out) if np.cross(d, out)[1] > 0 else np.cross(out, d))


def build(w):
    n = 104
    for i in range(n):                                                       # it was all dust, and there were motor cars going up and down in it
        g = math.tau * i / n
        if abs(math.remainder(g, math.tau)) < 0.98:                          # it does not go past him. He has got off it
            continue
        c, d, u = road(g)
        s = np.cross(u, d)
        for j in range(-2, 3):
            fill(w, c + s * 56 * j, u, d, (51, 17, 50), DUST if abs(j) < 2 else W.BLUE if i % 4 == 0 else DUST, "road")
        for e in (-1, 1):
            if i % 3 == 0:
                fill(w, c + s * 172 * e - u * 70, s * e, u, (60, 15, 150), LEAVES, "bank")
    # him. He is lying down along the bottom, with his head on the left
    tube(w, [(-420, -640, -300), (-180, -650, -330), (60, -660, -330), (250, -650, -310)], (106, 122, 116, 104), HIM, "body", 14, bands=lambda u, g: W.BLUE if 2.0 < u < 2.2 else HIM)
    for e in (-1, 1):
        z = 72.0 * e
        knee = -350.0 if e > 0 else -560.0
        tube(w, [(270, -650, -310 + z), (480, knee, -330 + z * 1.2), (600, -690 if e > 0 else -640, -330 + z * 1.4)] if e > 0 else [(270, -650, -310 + z), (480, -590, -350 + z * 1.6), (690, -600, -330 + z * 1.8)], (74, 56, 40), HIM, "leg", 10, bands=lambda u, g: HIM if u < 1.05 else DUST)
        f = np.array([632.0, -730, -330 + z * 1.4]) if e > 0 else np.array([735.0, -585, -330 + z * 1.8])
        for m in range(3):                                                   # and his walking shoes on
            fill(w, f + (X * 28 * m if e > 0 else UP * 28 * m), UP if e > 0 else X, X if e > 0 else UP, (54 - 6 * m, 40, 26), LEAVES, "shoe")
    h = np.array([-600.0, -590, -300])
    for q in W.fibonacci(120):
        fill(w, h + q * np.array([98, 92, 84.0]), q, W.tangent_pair(q)[0], (30, 15, 30), HIM if q[0] < 0.1 else DUST, "head")
    c, u = h + np.array([-10.0, 92, -34]), W.unit(np.array([-0.22, 0.86, -0.42]))    # the hat. It is a sort of a beret
    for m, (r, y) in enumerate(((60, 6), (112, 0), (120, 26), (84, 50), (40, 62))):
        ring(w, c + u * y, u, float(r), max(6, round(math.tau * r / 44)), (15, 42), LEAVES if m != 1 else W.BLUE, "hat", tilt=(4.0, 4.0, 0.7, 2.0, 5.0)[m])
    tube(w, [(-400, -560, -380), (-330, -470, -500), (-200, -500, -560), (-90, -560, -500)], (46, 40, 34, 28), HIM, "arm", 8, bands=lambda u, g: HIM if u < 1.6 else DUST)
    tube(w, [(-440, -560, -210), (-560, -480, -110), (-690, -560, -150), (-660, -620, -240)], (46, 40, 34, 28), HIM, "arm", 8, bands=lambda u, g: HIM if u < 1.6 else DUST)
    for q in W.fibonacci(90):                                                # the apple he did not finish, in his hand
        p = np.array([-70.0, -480, -560])
        bite = np.linalg.norm(q - np.array([0.55, 0.35, -0.72])) < 0.62
        if not bite:
            fill(w, p + q * 92 * (1 - 0.16 * abs(q[1]) ** 6), q, W.tangent_pair(q)[0], (30, 14, 30), HIM if q[1] < 0.45 else LEAVES, "apple")
        elif q[2] < 0:
            fill(w, p + q * 60, q, W.tangent_pair(q)[0], (26, 12, 26), W.BLUE, "apple")
    for i in range(-15, 16):                                                 # it is nice grass, that is why he picked it
        for j in range(-17, 4):
            x, z = 58.0 * i, 58.0 * j
            p = np.array([x, -800 + 26 * math.sin(i * 0.7) * math.cos(j * 0.6), z])
            if fits(p, 500, 1130) and x * x + z * z < 830 ** 2:
                fill(w, p, UP + 0.2 * X * math.sin(i), Z, (53, 14, 53), LEAVES if (i * 3 + j) % 11 else W.BLUE, "grass")
    foot, top = np.array([60.0, -560, 620]), np.array([0.0, 330, 560])           # the tree, and it goes over the top of everything
    T.limb(w, [foot, foot * 0.5 + top * 0.5 + X * 60, top], 84, DUST, 56, lambda t: 1.3 - 0.45 * t)
    tips = []
    for k in range(11):
        g = math.tau * k / 11 + 0.2
        o = np.array([math.cos(g), 0, math.sin(g)])
        end = np.array([720 * math.cos(g), 640 - 130 * (k % 2), -60 + 660 * math.sin(g)])
        mid = (top + end) / 2 + UP * 190
        if np.linalg.norm(end) > 1030:
            end = end * 1030 / np.linalg.norm(end)
        T.limb(w, [top, mid, end], 30, DUST, 54, lambda t: 1.3 - 0.8 * t)
        for t in (0.5, 0.72, 0.95):
            tips.append(top * (1 - t) ** 2 + 2 * mid * t * (1 - t) + end * t * t)
    for k, p in enumerate(tips):
        for i in range(26):
            a = i * W.GOLDEN
            y = 1 - 2 * (i + 0.5) / 26
            o = np.array([math.sqrt(1 - y * y) * math.cos(a + k), y, math.sqrt(1 - y * y) * math.sin(a + k)])
            fill(w, p + o * np.array([150, 82, 150.0]), o + 0.4 * W.unit(np.array([math.sin(i), 0.3, math.cos(2 * i)])), np.cross(o, UP + 0.1 * X), (46, 12, 66), LEAVES if i % 9 else W.BLUE, "leaf", 470, 1130)
        if k % 2 == 0:                                                       # they do not look very well, those apples
            c = p - UP * 150
            T.limb(w, [p - UP * 84, c + UP * 46], 5, DUST, 24)
            for q in W.fibonacci(22):
                fill(w, c + q * 44, q, W.tangent_pair(q)[0], (28, 12, 28), HIM if q[1] < 0.6 else LEAVES, "hanging apple", 470, 1130)
    for k in range(13):                                                      # everybody else, going by
        g = 1.05 + 0.345 * k + 0.06 * math.sin(3 * k)
        c, d, u = road(g)
        s = np.cross(u, d)
        man(w, c + u * 12 + s * 50 * math.sin(2.3 * k), u, d, HIM if k % 3 else LEAVES, 0.86, ((0.6, 0.7), (0.5, 0.6)), stride=0.8, part="runner")
        if k == 9:                                                           # he took a wrong turn, and there were dogs
            for i in range(3):
                q = road(g - 0.13 - 0.1 * i)
                beast(w, q[0] + q[2] * 10 + np.cross(q[2], q[1]) * (60 * (i - 1)), q[2], q[1], LEAVES, 0.5, legs=70, part="dog")
    c, d, u = road(2.45)                                                      # and that one is in a car
    s = np.cross(u, d)
    for i in range(-3, 4):
        for e in (-1, 1):
            fill(w, c + d * 40 * i + s * 58 * e + u * 62, s * e, d, (44, 13, 36), LEAVES, "car")
            if i in (-3, -2, 0):
                fill(w, c + d * 40 * i + s * 58 * e + u * 106, s * e, d, (38, 13, 36), LEAVES, "car")
        for j in (-1, 0, 1):
            fill(w, c + d * 40 * i + s * 38 * j + u * (88 if i > 0 else 42), u, d, (34, 13, 36), LEAVES, "car")
    for i in (-2, 2):
        for e in (-1, 1):
            ring(w, c + d * 42 * i + s * 82 * e + u * 44, s, 36, 9, (12, 16), W.BLUE, "wheel")
    for i in range(70):                                                      # corn, both sides
        g = i * W.GOLDEN * 1.7
        c, d, u = road(g)
        s = np.cross(u, d)
        e = 1 if i % 2 else -1
        a = c + s * e * (205 + 60 * ((i * 0.7549) % 1)) - UP * 60
        if np.linalg.norm(a) > 1090 or a[2] < -560 and abs(a[0]) < 760:
            continue
        for m in range(4):
            fill(w, a + UP * 44 * m, X, UP, (13, 13, 40), LEAVES, "corn", 480, 1140)
            fill(w, a + UP * (44 * m + 16) + d * 26 * (-1) ** m, s, d * (-1) ** m + UP * 0.8, (13, 8, 50), LEAVES, "corn", 480, 1140)
        fill(w, a + UP * 184, X, UP, (24, 24, 46), DUST, "corn", 480, 1140)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "apple", "head", "hat", "arm", "shoe", "leg", "body", "runner", "dog", "wheel", "car", "hanging apple", "limb", "road", "grass", "leaf", "corn", "bank")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -60, -1172], [0, -60, 0], 116),
    "him": eye([-380, -280, -1080], [-300, -580, -320], 88),
    "tree": eye([560, -120, 1000], [-40, 380, 300], 104),
    "road": eye([1010, 80, -480], [500, -300, 500], 96),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Bakehouse", "cytoplasm": ("Sheepcount", "even"), "sky": "Sunburst"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swallow", "Time", 3), ("Beetle", "Mass", 3), ("Butterfly", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
