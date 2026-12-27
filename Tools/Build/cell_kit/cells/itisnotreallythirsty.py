"""It has a drink, and it thinks about it, and it has a drink.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisnotreallythirsty"
SEED = 2966
NAME = "It Can Do That All Day"
DESCRIPTION = "It is made of glass, and it has got a hat on, and it is standing next to a cup of water. It puts its beak in. And it stands up again, and it wobbles, and it thinks. And then it goes down very slowly and it has another one. There is no battery. You can look. What it is, its head is wet, and when a wet thing dries it gets cold, and when its head is cold then the red stuff climbs up its neck, out of its bottom. So then it is top heavy, and over it goes. And that lets it all run down again. It is the drying that does it, it is not the drink. My dad had one on his desk and he put it by the window, and it was going when he went on his holidays, and it was going when he came back. The cup was empty."
SUBJECT = "The drinking bird toy: a glass heat engine, evaporation cools the wet felt head, dichloromethane rises up the neck, it tips over and dips its beak in a glass"
ORIGIN = {
    "maker": "somebody with some glass, some red stuff and a very small hat",
    "today": "it is just getting to the drink, and it was the drink before that as well",
    "needs": "a wet head, and a window that is not too hot",
}
BIRD, RED, HAT = W.TEAMS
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

TILT = W.unit(np.array([-0.70, 0.71, 0.0]))                                   # which way its neck goes, now that it is nearly over
PIVOT = TILT * 560
HEAD = TILT * 905


def ball(w, c, r, dom, part, keep=None, size=30.0):
    for q in W.fibonacci(round(4 * math.pi * r * r / (size * size * 1.22))):
        d = dom(q) if callable(dom) else dom
        if d is not None and (keep is None or keep(q)):
            fill(w, c + q * r, q, W.tangent_pair(q)[0], (size, 14, size), d, part, 440, 1172)


def build(w):
    level = lambda q: q[1] * 470 < -40                                       # the red stuff has nearly all gone up, there is only a bit in the bottom
    ball(w, np.zeros(3), 470.0, lambda q: RED if level(q) else None, "bottom", lambda q: q @ TILT < 0.95, 44.0)
    for i in range(66):                                                      # the top of it stays level, whichever way the bird goes
        g = math.tau * i / 66
        fill(w, np.array([478 * math.cos(g), -22, 478 * math.sin(g)]), UP, np.array([-math.sin(g), 0, math.cos(g)]), (26, 24, 41), W.BLUE, "bottom", 440, 1172)
    for k in range(3):                                                       # the glass, only the edges of it
        ax = (Z, W.unit(np.cross(TILT, Z)), TILT)[k]
        x, y = W.tangent_pair(ax)
        for i in range(70):
            g = math.tau * i / 70
            o = x * math.cos(g) + y * math.sin(g)
            if o[1] * 470 > 10:
                fill(w, o * 476, o, np.cross(ax, o), (17, 14, 38), BIRD, "glass", 440, 1172)
    tube(w, [TILT * 470, PIVOT, TILT * 720, TILT * 800], (62, 54, 54, 62), RED, "neck", 11, 36.0, lambda u, g: RED if int(g / math.tau * 11) % 4 else BIRD)
    ball(w, HEAD, 148.0, lambda q: W.BLUE if q @ TILT > 0.90 else BIRD, "head", None, 30.0)
    across = W.unit(np.cross(Z, TILT))
    across = across if across[0] < 0 else -across
    for m in range(8):                                                       # the beak. It is in the water
        r = 60 * (1 - m / 9.0)
        ring(w, HEAD + across * (152 + 25.0 * m) - UP * (4 + 3.2 * m * m * 0.4), across, r, max(5, round(math.tau * r / 27)), (14, 23), HAT if m < 7 else W.BLUE, "beak")
    for e in (-1, 1):                                                        # it has only got a felt eye, one each side
        c = HEAD + across * 62 + TILT * 44 + Z * e * 128
        ball(w, c, 24.0, W.BLUE, "eye", None, 15.0)
    for m in range(6):                                                       # the hat
        r = 178 if m == 0 else 98 - 2 * m
        c = HEAD + TILT * (112 + 21.0 * m)
        ring(w, c, TILT, r, round(math.tau * r / 34), (16, 23) if m else (16, 62), HAT if m != 2 else W.BLUE, "hat", tilt=0.0 if m else 6.0)
    for q in range(7):
        g = math.tau * q / 6
        o = across * math.cos(g) + Z * math.sin(g)
        fill(w, HEAD + TILT * 236 + (o * 52 if q < 6 else 0), TILT, o, (50, 15, 50), HAT, "hat", 440, 1172)
    down = -TILT                                                             # its tail. It is a real feather
    for k in range(-3, 4):
        d = W.unit(down * 0.5 + X * 0.95 + UP * (0.10 + 0.16 * k))
        for m in range(8):
            p = np.array([395.0, -120, 0]) + d * (110 + 56.0 * m)
            fill(w, p + Z * 7 * (k % 2), Z, d, (58 - 3 * abs(m - 4), 18, 51), (BIRD, HAT, RED)[k % 3] if m != 6 else W.BLUE, "tail", 455, 1165)
    for e in (-1, 1):                                                        # the legs. It hangs on a bar, and that is all that is holding it
        z = 505.0 * e
        for m in range(23):
            y = PIVOT[1] - 45.0 * m
            fill(w, np.array([PIVOT[0] + 14 * math.sin(m / 3), y, z]), Z, UP, (92 + 5 * abs(m - 9), 24, 41), HAT if m % 6 else W.BLUE, "leg", 440, 1172)
        for m in range(-4, 6):
            fill(w, np.array([PIVOT[0] + 50.0 * m, -622.0, z]), UP, X, (96 - 6 * abs(m), 24, 46), HAT, "foot", 440, 1172)
        for m in range(10):
            fill(w, PIVOT + Z * e * (74 + 45.0 * m), UP, Z, (30, 30, 41), W.BLUE, "bar", 440, 1172)
    c = np.array([-905.0, 0, 0])                                             # the drink
    for m in range(15):
        r = 128 + 3.0 * m
        y = -470 + 48.0 * m
        n = round(math.tau * r / 50)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            if m < 11 or i % 3 == 0:
                fill(w, c + o * r + UP * y, o, UP, (math.tau * r / n * 0.86, 15, 41), BIRD if m < 11 else W.BLUE, "cup", 440, 1172)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i, j) < 3.2:
                fill(w, c + X * 38 * i + Z * 38 * j + UP * (52 + 5 * math.sin(2.0 * math.hypot(i, j))), UP, X, (34, 13, 34), W.BLUE if (i + j) % 2 else BIRD, "drink", 440, 1172)
    for i in range(-16, 17):                                                 # Dad's desk
        for j in range(-16, 17):
            p = np.array([61.0 * i, -664.0, 61.0 * j + (30 if i % 2 else 0)])
            fill(w, p, UP, Z, (56, 17, 57), HAT if (i * 5 + j // 3) % 9 else RED, "desk", 455, 1130)
    for i in range(-7, 8):                                                   # the window. It is a nice day out there
        for e in (-1, 0, 1):
            fill(w, np.array([54.0 * i + 160, 210 + 330.0 * e, 860.0]), Z, X, (38, 34, 49), RED, "window", 455, 1165)
    for i in range(-7, 7):
        for e in (-1, 0, 1):
            fill(w, np.array([160 + 390.0 * e, 210 + 47.0 * i + 23, 860.0]), Z, UP, (38, 34, 42), RED, "window", 455, 1165)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "beak", "hat", "head", "neck", "bar", "bottom", "glass", "tail", "leg", "foot", "drink", "cup", "window", "desk")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 60, -1165], [-90, 40, 0], 114),
    "head": eye([-420, 330, -1040], [-720, 480, 0], 88),
    "tail": eye([900, 240, -700], [40, -80, 0], 100),
    "cup": eye([-1000, 380, -560], [-560, -260, 60], 100),
}
PARTS = {"nucleus": "Bronchi", "membrane": "Brollies", "cytoplasm": ("Thaw", "even"), "sky": "Window"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Butterfly", "Time", 3), ("Ant", "Mass", 3))]
HIVES = []
