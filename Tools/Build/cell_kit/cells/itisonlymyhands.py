"""It is a rabbit, and it is somebody's hands.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisonlymyhands"
SEED = 2981
NAME = "It Is Only My Hands"
DESCRIPTION = "The light has gone off, so somebody has got a torch. And you put your two hands together, like that, and you stick that finger up, and on the wall there is a dog. It is a big one. It is as big as the wardrobe. And if you move your little finger then it talks. You can do a rabbit, and you can do a bird, that is the easy one, you hook your thumbs and flap. My uncle can do a man who has lost his hat. And if you go nearer to the light then he gets bigger, and he goes all fuzzy, and he is on the ceiling. And you look down at your hands, and there is no dog. It is only fingers. And you look back at the wall, and he is still there. When the lights came back on we said oh. Nobody wanted them to."
SUBJECT = "Hand shadow puppets: hands in torchlight casting a dog, a rabbit and a bird on a bedroom wall during a power cut, shadowgraphy"
ORIGIN = {
    "maker": "somebody's uncle, on the night that all the lights went off",
    "today": "there is a dog on the wall, and it is as big as the wardrobe",
    "needs": "a torch, and nobody looking at his hands",
}
LIGHT, SHADOW, HANDS = W.TEAMS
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

DOG = [
    "....##..##........",
    "...###.####.......",
    "...############...",
    "..######.#######..",
    "..################",
    ".#################",
    ".################.",
    ".##########.......",
    ".#############....",
    "..############....",
    "..##########......",
    "..########........",
    "..########........",
    ".##########.......",
    "############......",
]
RABBIT = [
    "....##....##....",
    "...###...###....",
    "...###..###.....",
    "...###..###.....",
    "....###.###.....",
    "....#######.....",
    "...##########...",
    "..############..",
    "..######.######.",
    "..#############.",
    "..############..",
    "...#########....",
    "...##########...",
    "..#############.",
    ".###############",
]
BIRD = [
    "##..................##",
    "####..............####",
    ".#####....##....#####.",
    ".#######.####.#######.",
    "..##################..",
    "...################...",
    ".....############.....",
    ".......########.......",
    ".........####.........",
    "..........##..........",
]
CELL = 41.0


def dark(shape, u, v, flip):
    """Is there something in the way of the light, just there?"""
    i = math.floor(u / CELL * flip + len(shape[0]) / 2)
    j = math.floor(-v / CELL + len(shape) / 2)
    return 0 <= j < len(shape) and 0 <= i < len(shape[0]) and shape[j][i] == "#"


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    A = {-1: P(-490, 0, 560), 1: P(490, 0, 560)}                             # the walls. He goes round the corner of the room
    for e, shape in ((-1, DOG), (1, RABBIT)):
        along = W.unit(P(580 * e, 0, -740))
        n = W.unit(np.cross(UP, along))
        n = n if n @ A[e] < 0 else -n
        for i in range(24):
            for j in range(-10, 10):
                u, v = CELL * (i + 0.5), CELL * (j + 0.5)
                if ((u - 490) / 520) ** 2 + (v / 415) ** 2 > 1:
                    continue
                d = dark(shape, (u - 470) * e, v, 1 if e < 0 else -1)
                far = ((u - 490) / 520) ** 2 + (v / 415) ** 2 > 0.84
                fill(w, A[e] + along * u + UP * (v + 40) + n * (24 if d else 0), n, along, (38, 24 if d else 12, 38), SHADOW if d else W.BLUE if far else LIGHT, "shadows" if d else "wall", 440, 1172)
    for i in range(-14, 14):                                                 # and there is a bird on the ceiling
        for j in range(-8, 8):
            u, v = CELL * (i + 0.5), CELL * (j + 0.5)
            if (u / 570) ** 2 + (v / 320) ** 2 > 1:
                continue
            d = dark(BIRD, u, v, 1)
            n = W.unit(P(0, -0.80, -0.60))
            fill(w, P(0, 790, 330) + X * u + np.cross(X, n) * -v * -1 + n * (24 if d else 0), n, X, (38, 24 if d else 12, 38), SHADOW if d else LIGHT, "shadows" if d else "wall", 440, 1172)
    for s in (-1, 1):                                                        # and that is all it is. It is only two hands
        o = P(120 * s, -560, -560)
        tube(w, [P(560 * s, -800, -420), P(400 * s, -700, -490), P(250 * s, -600, -540)], (92, 78, 66), HANDS, "arms", 13, 40.0, lambda u, g, s=s: SHADOW if u < 0.9 and int(u * 8) % 2 else W.BLUE if u < 0.9 else HANDS)
        tube(w, [P(250 * s, -600, -540), P(160 * s, -540, -560), P(70 * s, -500, -570)], (66, 88, 74), HANDS, "hands", 13, 34.0)
        for k in range(4):
            a = 1.05 - 0.42 * k
            d = P(-0.35 * s - 0.25 * k * s, math.sin(a) + 0.35, -0.25 + 0.1 * k)
            b = P(80 * s, -470 + 6 * k, -560 - 24 * k)
            long = (190, 215, 200, 160)[k]
            tube(w, [b, b + d * long * 0.5 + P(16 * s, 0, 0), b + d * long], (30, 28, 20), HANDS, "fingers", 7, 27.0, lambda u, g: W.BLUE if u > 1.72 else HANDS)
        tube(w, [P(150 * s, -500, -600), P(130 * s, -400, -650), P(90 * s, -330, -670)], (32, 30, 22), HANDS, "fingers", 7, 27.0, lambda u, g: W.BLUE if u > 1.75 else HANDS)
    c, d = P(0, -760, -760), W.unit(P(0, 0.42, 1.0))                          # the torch
    for m in range(7):
        r = 62 if m < 4 else 62 + 22 * (m - 3)
        ring(w, c + d * (-130 + 42.0 * m), d, r, round(math.tau * r / 34), (17, 38), SHADOW if m not in (3, 6) else W.BLUE, "torch")
    for k in range(9):                                                       # and what comes out of it
        for i in range(10):
            g = math.tau * i / 10 + 0.12 * k
            x, y = W.tangent_pair(d)
            p = c + d * (200 + 62.0 * k) + (x * math.cos(g) + y * math.sin(g)) * (132 + 34 * k)
            fill(w, p, x * math.cos(g) + y * math.sin(g), d, (9, 9, 44), LIGHT, "beam", 440, 1172)
    for k, (x, z, dom) in enumerate(((-620, -380, LIGHT), (-440, -560, SHADOW), (520, -470, LIGHT), (690, -300, SHADOW))):   # everybody is sitting on the bed
        a = P(x, -690, z)
        man(w, a - UP * 60, UP, P(-0.2 * np.sign(x), 0, 1), dom, 1.15, ((0.3, 0.1), (0.5, 0.9 if k == 1 else 0.1)), part="everybody")
    for i in range(-15, 16):                                                 # the bed
        for j in range(-15, 5):
            x, z = 62.0 * i, 62.0 * j
            y = -790 + 16 * math.sin(x / 120) * math.cos(z / 100)
            fill(w, P(x, y, z), UP + X * 0.12 * math.cos(x / 120), Z, (57, 15, 57), HANDS if (i // 2 + j // 2) % 2 else SHADOW if (i + j) % 3 == 0 else HANDS, "bed", 455, 1165)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fingers", "hands", "arms", "torch", "everybody", "limb", "shadows", "wall", "beam", "bed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1168], [0, 0, 0], 114),
    "hands": eye([330, -260, -1080], [0, -480, -540], 88),
    "dog": eye([-60, 100, -900], [-800, 40, 160], 92),
    "over": eye([-60, -330, -1000], [120, 640, 260], 100),
}
PARTS = {"nucleus": "Andtheotherseven", "membrane": "Thisisyourcard", "cytoplasm": ("Warren", "even"), "sky": "Longears"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 5), ("Beetle", "Time", 3), ("Ant", "Mass", 3))]
HIVES = []
