"""She has been reading that same page since Tuesday.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shenevereverwavesback"
SEED = 3203
NAME = "She Has Been on the Same Page All Week"
DESCRIPTION = "There is a girl who sits up on the balcony and she reads a book, and she is very pretty and she never looks at you. And he blew a kiss at her. And he had already got a girlfriend. So the girlfriend was cross, and she got the key and she went in to have a look. And it was dark and it was full of people, and they were all just stood there. And one had a drum. And she poked one and it went. They were all clockwork. And the girl with the book was clockwork as well, she was behind a curtain. So she took off all her clothes and she put them on, and she sat in the chair, and when the old man came in she started to move. And he thought that he had made her come alive. And he was so happy. And she danced and she kicked over all his things, and then she said, it is me. And he went and looked behind the curtain and there she was with no dress on. And everybody laughed. And he sat down on the floor. I do not think it was that funny."
SUBJECT = "Coppelia, the clockwork doll on the toymaker's balcony, Swanilda takes her place, Dr Coppelius's workshop of automata"
ORIGIN = {
    "maker": "an old man with nobody to talk to",
    "today": "she has been on the same page all week",
    "needs": "somebody to wind her up",
}
DOLL, HOUSE, WIND = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    hc = P(90, 610, -200)                                                    # and she is very pretty
    ball(hc, (150, 168, 146), W.BLUE, "she is very pretty and she never looks at you", 62, 15, lambda q: DOLL if q[1] > 0.42 or q[2] > 0.25 else W.BLUE)
    for e in (-1, 1):
        ball(hc + P(e * 172, 60, 40), 74, DOLL, "she is very pretty and she never looks at you", 28, 14, lambda q: W.BLUE if abs(q[1]) < 0.2 else DOLL)
        fill(w, hc + P(e * 54, -10, -146), -Z, X, (24, 26, 58), HOUSE, "she never looked up", 446, 1130)
        for i in range(3): fill(w, hc + P(e * 54 + 22 * (i - 1), -36, -146), -Z, UP - X * 0.4 * (i - 1), (13, 22, 28), HOUSE, "she never looked up", 446, 1130)
        ball(hc + P(e * 88, -62, -112), 26, WIND, "she is very pretty and she never looks at you", 12, 13)
    fill(w, hc + P(0, -96, -132), -Z, X, (22, 26, 48), WIND, "she never looked up", 446, 1130)
    for m in range(4): fill(w, hc + P(0, -178 - 34 * m, 10), -Z, UP, (74, 74, 30), W.BLUE if m % 2 else WIND, "you could see her neck was a screw", 446, 1130)
    for i in range(20):                                                      # she had got a lace collar
        a = math.tau * i / 20
        fill(w, P(60 + math.cos(a) * 235, 432 + 14 * (i % 2), -40 + math.sin(a) * 215), UP + P(math.cos(a), 0, math.sin(a)) * 0.6, P(math.cos(a), 0, math.sin(a)), (66, 16, 98), W.BLUE if i % 2 else DOLL, "she took off all her clothes and she put them on", 446, 1130)
    for a in np.linspace(0, math.tau, 14, endpoint=False):                   # and there was a little door in her
        for m in range(17):
            y = 330 - 41 * m; r = 418 + 40 * abs(m - 8) / 8 - 0.0; k = P(math.cos(a), 0, math.sin(a))
            if k[2] < -0.25 and abs(m - 8) < 7: continue
            p = k * (r + 34) + UP * y
            if np.linalg.norm(p) > 455: fill(w, p, k, UP, (54, 18, 39), W.BLUE if m % 8 == 0 else DOLL, "she was clockwork as well", 446, 1130)
    for i in range(34):
        a = math.tau * i / 34; p = P(math.cos(a) * 412, math.sin(a) * 412, -250)
        fill(w, p, P(math.cos(a), math.sin(a), -0.5), P(-math.sin(a), math.cos(a), 0), (38, 42, 72), W.BLUE if i % 5 == 0 else WIND, "she was clockwork as well", 446, 1130)
    d0 = W.unit(P(-0.9, 0.25, 0.35)); c0 = d0 * 500                            # she got the key
    ks = W.unit(np.cross(d0, UP)); kt = np.cross(ks, d0)
    for i in range(7): fill(w, c0 + d0 * 44 * i, ks, d0, (46, 46, 41), W.BLUE if i % 3 == 0 else WIND, "she got the key", 446, 1130)
    for e in (-1, 1):
        for i in range(16):
            a = math.tau * i / 16; v = kt * math.sin(a) + d0 * math.cos(a) * 0.8
            p = c0 + d0 * 390 + kt * e * 130 + v * 104
            if np.linalg.norm(p) < 1112: fill(w, p, v, np.cross(ks, v), (48, 40, 40), W.BLUE if i % 4 == 0 else WIND, "she got the key", 446, 1130)
    for m in range(9):                                                       # she sat in the chair
        r = 440 + 44 * m; y = -330 - 34 * m; n = round(math.tau * r / 78)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); fold = 30 * math.sin(12 * a)
            p = v * (r + fold) + UP * y
            if 520 < np.linalg.norm(p) < 1100: fill(w, p, v + UP * 1.1, UP - v * 0.9, (math.tau * r / n * 0.92, 16, 56), W.BLUE if m == 8 or fold > 26 else DOLL, "she took off all her clothes and she put them on", 446, 1130)
    bk = P(20, -400, -600); bu = W.unit(P(0, 0.75, -0.66)); bn = np.cross(X, bu)                      # and she reads a book
    if bn[2] > 0: bn = -bn
    for e in (-1, 1):
        for i in range(5):
            for j in range(-3, 4):
                p = bk + X * e * (30 + 46 * i) + bu * 44 * j + UP * (20 * math.sin(i * 0.8))
                fill(w, p, UP + Z * 0.4, X, (43, 18, 42), HOUSE if i == 4 or abs(j) == 3 else (WIND if j % 2 and i in (1, 2, 3) else W.BLUE), "she reads a book", 446, 1130)
        s0 = P(e * 330 + 40, 340, -120)
        tube(w, [s0, P(e * 520, 60, -240), P(e * 450, -250, -470), P(e * 270 + 20, -360, -600)], [78, 70, 58, 44], DOLL, "she started to move", 10, 48, lambda t, g: WIND if 0.9 < t < 1.15 or 1.9 < t < 2.1 else W.BLUE if g % 5 == 0 else DOLL)
    for i in range(-13, 14):                                                 # there is a girl who sits up on the balcony
        for k in range(3):
            a = -math.pi / 2 + i * 0.112; p = P(math.cos(a) * (820 + 60 * k), -700, math.sin(a) * (820 + 60 * k))
            if np.linalg.norm(p) < 1112: fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (92, 44, 58), W.BLUE if (i + k) % 5 == 0 else HOUSE, "there is a girl who sits up on the balcony", 446, 1130)
        a = -math.pi / 2 + i * 0.112; v = P(math.cos(a), 0, math.sin(a))
        for m in range(3): fill(w, v * 930 + UP * (-650 + 48 * m), v, UP, (26 + 14 * (m == 1), 26 + 14 * (m == 1), 47), HOUSE, "there is a girl who sits up on the balcony", 446, 1130)
        fill(w, v * 925 + UP * -506, UP, v, (102, 26, 50), W.BLUE if i % 4 else HOUSE, "there is a girl who sits up on the balcony", 446, 1130)
    for e in (-1, 1):                                                        # with shutters, and a house behind
        for i in range(5):
            for m in range(20):
                p = P(e * (700 + 58 * i), -620 + 62 * m, 330 - 30 * i)
                if np.linalg.norm(p) < 1112: fill(w, p, -Z, UP, (54, 30, 56), W.BLUE if (m % 5 == 0) else HOUSE if m % 2 or i in (0, 4) else WIND, "it was dark and it was full of people", 446, 1130)
    for n, (x, z, dm, act) in enumerate(((-560, -640, WIND, 0), (560, -640, HOUSE, 1), (330, -850, DOLL, 2))):      # and they were all just stood there
        c = P(x, -670 if n < 2 else -680, z) * 1.0; f = W.unit(P(-x * 0.7, 0, 500))
        q = np.linalg.norm(c); c = c * min(1, 1060 / q)
        man(w, c, UP, f, dm, 1.3, (((0.5, 0.5), (0.5, 0.5)), ((0.2, 1.5), (0.8, 0.2)), ((0.6, 1.1), (0.1, 0.2)))[act], 0.25, hat=W.BLUE if act == 1 else dm, part=("one had a drum", "he thought that he had made her come alive", "she poked one and it went")[act])
        if act == 0:
            for i in range(12):
                a = math.tau * i / 12
                fill(w, c + UP * 120 + f * 74 + P(math.cos(a) * 46, 0, math.sin(a) * 46), P(math.cos(a), 0, math.sin(a)), UP, (24, 14, 62), W.BLUE if i % 3 == 0 else DOLL, "one had a drum", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she never looked up", "she reads a book", "she is very pretty and she never looks at you", "one had a drum", "she poked one and it went", "he thought that he had made her come alive", "limb", "you could see her neck was a screw", "she started to move", "she got the key", "she was clockwork as well", "she took off all her clothes and she put them on", "there is a girl who sits up on the balcony", "it was dark and it was full of people")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "book": eye([200, 60, -1280], [20, -260, -400], 82),
    "key": eye([-1040, 380, -520], [-300, 120, 0], 96),
    "street": eye([700, -620, -1080], [60, -120, 0], 98),
}
PARTS = {"nucleus": "Almosthamlet", "membrane": "Newspaperoffice", "cytoplasm": ("Cog", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 5), ("ViolinBeetle", "Charge", 4), ("Corythosaurus", "Mass", 2), ("PeacockSpider", "Time", 4), ("SeaAngel", "Mass", 4))]
HIVES = []
