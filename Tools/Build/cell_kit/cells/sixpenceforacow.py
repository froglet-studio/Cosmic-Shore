"""They have put a door in the road, and you have to pay to get out.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sixpenceforacow"
SEED = 3008
NAME = "He Will Not Take a Button"
DESCRIPTION = "It is a gate, and it is right across the road, and there is a little house with a window that looks both ways. And nobody can go past until they have paid the man. There is a board, and it says how much you are. A horse is a penny. A cow is less than a horse. Twenty sheep is five pence, and he comes out in his nightshirt and he counts them, and they will not stand still. And if you are the king then you are nothing. You just go through. And if you are going to church then you are nothing, only you have to really be going. So everybody was always going to church. And it was for mending the road, because all of the wheels made holes in it. And one night a lot of men came dressed up as ladies, with their faces black with coal, and they chopped it all up. They never found out who it was. They were all so polite in the morning. There is still the house. It has got eight sides and there is a lady in it who does the lottery."
SUBJECT = "a turnpike toll gate and toll house, a board of charges for horses, cows and sheep, the Rebecca riots"
ORIGIN = {
    "maker": "a lot of wheels that made a lot of holes",
    "today": "he is counting twenty sheep in his nightshirt",
    "needs": "some men dressed up as ladies",
}
HOUSE, GATE, WAITING = W.TEAMS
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

FONT = {"C": ("###", "#..", "#..", "#..", "###"), "O": ("###", "#.#", "#.#", "#.#", "###"), "W": ("#.#", "#.#", "###", "###", "#.#"), "1": (".#.", "##.", ".#.", ".#.", "###"), "D": ("##.", "#.#", "#.#", "#.#", "##."),
        "K": ("#.#", "#.#", "##.", "#.#", "#.#"), "I": ("###", ".#.", ".#.", ".#.", "###"), "N": ("#.#", "###", "###", "###", "#.#"), "G": ("###", "#..", "#.#", "#.#", "###"), "0": ("###", "#.#", "#.#", "#.#", "###")}

def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    R0 = 540.0
    for k in range(8):                                                       # it has got eight sides, and it looks both ways
        g = math.tau * (k + 0.5) / 8 + math.pi / 8 * 0
        o = P(math.cos(g), 0, math.sin(g))
        s = P(-math.sin(g), 0, math.cos(g))
        half = R0 * math.tan(math.pi / 8)
        for i in range(9):
            x = (i - 4) / 4.5 * half
            for j in range(17):
                y = -440 + 49 * j
                window = abs(i - 4) <= 2 and 4 <= j <= 12
                bar = window and (i == 4 or j == 8)
                if window and not bar:                                       # you can see right in
                    continue
                edge = abs(i - 4) == 3 and 3 <= j <= 13 or j in (3, 13) and abs(i - 4) <= 3
                fill(w, o * (R0 + (8 if edge else 0)) + s * x + UP * y, o, UP, (half / 4.5 * 0.92, 24 if bar else 5.5, 46), W.BLUE if bar or edge else HOUSE, "house", 424, 1172)
        for m in range(9):                                                   # and a pointy roof
            t = m / 9
            r = (R0 + 74) * (1 - t)
            y = 400 + 470 * t
            c = max(1, round(9 * (1 - t)))
            hh = r * math.tan(math.pi / 8)
            for i in range(c):
                fill(w, o * r + s * (2 * (i + 0.5) / c - 1) * hh + UP * y, o * 0.62 + UP * 0.78, UP * 0.62 - o * 0.78, (2 * hh / c * 0.93, 14, 66), GATE if m % 3 else W.BLUE, "roof", 424, 1172)
    for m in range(5):
        ring(w, UP * (900 + 44 * m), UP, 46, 8, (17, 41), HOUSE if m < 4 else W.BLUE, "chimney")
    G = -500.0
    for i in range(-19, 20):                                                 # the road, and it has got holes in it
        for j in range(4):
            x, z = 57.0 * i, -640.0 - 57 * j
            if math.sin(i * 2.1 + j * 4.4) > 0.86:
                continue
            fill(w, P(x, G - 6 * math.sin(i * 1.3), z), UP, X, (52, 14, 53), W.BLUE if j in (0, 3) else GATE, "road", 424, 1172)
    gx = -170.0                                                              # it is right across, and nobody can go past
    for z in (-600, -880):
        for m in range(8):
            for q in range(4):
                h = math.pi / 2 * q
                fill(w, P(gx + 27 * math.cos(h), G + 30 + 44 * m, z + 27 * math.sin(h)), P(math.cos(h), 0, math.sin(h)), UP, (48, 14, 41), W.BLUE if m == 7 else GATE, "gate", 424, 1172)
    for m in range(5):
        for i in range(5):
            fill(w, P(gx, G + 62 + 58 * m, -650 - 45 * i), X, Z, (26, 26, 42), W.BLUE if m == 2 else GATE, "gate", 424, 1172)
    bx, by, bz = 470.0, 150.0, -720.0                                        # there is a board, and it says how much you are
    rows = ("COW 1D", "KING 0")
    for a in range(2):
        word = rows[a]
        for n, ch in enumerate(word):
            if ch == " ":
                continue
            for r, row in enumerate(FONT[ch]):
                for q, dot in enumerate(row):
                    if dot == "#":
                        fill(w, P(bx - 260 + (4 * n + q) * 23, by + 150 - 150 * a - 23 * r, bz - 26), Z, UP, (21, 12, 21), WAITING, "how much you are", 424, 1172)
    for i in range(13):
        for j in range(8):
            fill(w, P(bx - 270 + 45 * i, by + 172 - 45 * j, bz), Z, UP, (42, 13, 42), GATE, "board", 424, 1172)
    for e in (-1, 1):
        for m in range(9):
            fill(w, P(bx + 200 * e, by - 210 - 46 * m, bz), Z, UP, (30, 30, 43), GATE, "board", 424, 1172)
    man(w, P(gx - 110, G + 8, -745), UP, P(1, 0, -0.3), HOUSE, 1.35, ((0.3, 0.9), (0.8, 0.2)), hat=W.BLUE, part="nightshirt")
    for k in range(9):                                                       # they will not stand still
        x = 20 + 118 * (k % 6) + 16 * math.sin(3 * k)
        z = -690 - 128 * (k // 6) - 30 * math.sin(2.2 * k)
        c = P(x, G + 74 + (26 if k == 3 else 0), z)
        f = W.unit(P(-1, 0, 0.6 * math.sin(k * 1.9)))
        if np.linalg.norm(c) > 1090:
            continue
        for q in W.fibonacci(26):
            fill(w, c + q * P(52, 38, 38), q, W.tangent_pair(q)[0], (29, 13, 29), WAITING, "sheep", 424, 1172)
        for q in W.fibonacci(9):
            fill(w, c + f * 66 + UP * 26 + q * 17, q, W.tangent_pair(q)[0], (16, 9, 16), W.BLUE, "sheep faces", 424, 1172)
        for a in (-1, 1):
            for b in (-1, 1):
                fill(w, c + f * 26 * a + np.cross(UP, f) * 18 * b - UP * 52, f, UP, (12, 12, 34), W.BLUE, "sheep legs", 424, 1172)
    beast(w, P(-560, G + 8, -720), UP, P(-1, 0, 0.1), WAITING, 1.5, 70, (52, 74), 40, 44, ((-24, 24), (-20, -4)), trim=GATE, part="cow")   # that one has paid
    for k in range(6):                                                       # and these ones are all dressed up as ladies
        g = 0.30 + 0.42 * k
        q = P(860 * math.cos(g), G, 860 * math.sin(g))
        man(w, q, UP, -q, (GATE, WAITING, HOUSE)[k % 3], 1.15, ((0.7, 1.0), (0.7, 0.7)), 0.7, part="ladies")
        for m in range(4):
            ring(w, q + UP * (14 + 22 * m), UP, 62 - 9 * m, 9, (12, 20), (GATE, WAITING, HOUSE)[k % 3], "skirts")
        h = q - W.unit(q * P(1, 0, 1)) * 90 + UP * 270
        for m in range(4):
            fill(w, h + UP * 26 * m, X, UP, (13, 13, 24), W.BLUE, "axes", 424, 1172)
    for r in range(15):
        rr = 570 + 44 * r
        c = round(math.tau * rr / 62)
        for i in range(c):
            g = math.tau * i / c
            x, z = rr * math.cos(g), rr * math.sin(g)
            if z > -560:
                fill(w, P(x, G - 14 + 20 * math.sin(x / 190) * math.cos(z / 210), z), UP, P(math.cos(g), 0, math.sin(g)), (58, 5, 41), HOUSE if (i + r) % 9 else W.BLUE, "grass", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "how much you are", "sheep faces", "sheep legs", "sheep", "nightshirt", "cow", "gate", "axes", "skirts", "ladies", "house", "roof", "chimney", "board", "limb", "road", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, 180, -1140], [0, -40, 0], 116),
    "gate": eye([-620, -160, -960], [40, -330, -640], 96),
    "board": eye([520, 40, -1050], [260, -80, -400], 98),
    "ladies": eye([760, 330, 820], [0, -60, 0], 108),
}
PARTS = {"nucleus": "Lamp", "membrane": "Cartwheels", "cytoplasm": ("Roadworks", "even"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Charge", 4), ("Hedgehog", "Mass", 2), ("Mantid", "Space", 4), ("WeaverBird", "Time", 4), ("Silverfish", "Time", 4))]
HIVES = []
