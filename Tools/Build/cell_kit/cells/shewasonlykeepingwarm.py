"""It is a stove and she is putting somebody's book in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasonlykeepingwarm"
SEED = 3454
NAME = "She Did It a Few Pages at a Time So That It Would Catch"
DESCRIPTION = "She had been married for six months, and she was so bored. And her husband was very happy, because his auntie had found his slippers. And he was writing a book about brooms. And there was another man, and he used to like her, and he had written a book as well. And everybody said that it was the best one that there had ever been. And it was the only one that he had got. And he went to a party with it in his pocket, and he had too much to drink, and he dropped it in the road. And her husband found it. And he gave it to her to look after. And the man came round and he said, I have lost it. And she did not say, it is in my desk. She said, what are you going to do now. And she gave him one of her dad's pistols, she had got two, in a nice box. And then he had gone. And she got the parcel out. And she sat down in front of the stove. And she opened the little door. And she said, I am burning your baby. And she put the rest in. And her husband came in, and he said, where is it. And she said, I did it for you. And he was ever so pleased. And then he found out that somebody had got all of the notes."
SUBJECT = "Hedda Gabler by Henrik Ibsen, 1890: Hedda burns Eilert Lovborg's manuscript in the stove, General Gabler's pistols, George Tesman and his slippers, Thea Elvsted who kept the notes, Judge Brack."
ORIGIN = {
    "maker": "her husband's auntie, she chose everything in the room",
    "today": "she has got to the bit about the future",
    "needs": "somebody to ask her what she is doing",
}
STOVE, HEDDA, ROOM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    for h in range(17):                                                       # she sat down in front of the stove
        y = -780 + 88 * h; R = 640 if h in (0, 15) else 600 if h in (1, 14) else 560; R = 420 if h == 16 else R; k = 40 if R > 500 else 28; 
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; p = P(math.sin(a) * R, y, -math.cos(a) * R)
            if math.cos(a) > 0 and abs(p[0]) < 430 and -400 < y < 40 + 400 * math.sqrt(max(0, 1 - (p[0] / 430) ** 2)) or not 452 < np.linalg.norm(p) < 1085: continue
            fill(w, p, P(math.sin(a), 0, -math.cos(a)), UP, (math.tau * R / k * 0.94, 26, 83), W.BLUE if h in (1, 14) or (h % 4 == 2 and i % 4 == 0) else ROOM if (i + h) % 7 == 0 else STOVE, "she sat down in front of the stove", 446, 1130)
    for i in range(33): a = math.pi * i / 32; fill(w, P(math.cos(a) * 470, 30 + math.sin(a) * 440, -480 + 60 * math.cos(a) ** 2), P(0.3 * math.cos(a), 0.2, -1), P(-math.sin(a), math.cos(a), 0), (60, 40, 48), W.BLUE if i % 2 else HEDDA, "she opened the little door", 446, 1130)
    for i in range(-6, 7): fill(w, P(i * 76, -440, -500 + 0.0002 * (i * 76) ** 2), UP - Z * 0.5, X, (74, 40, 72), W.BLUE if i % 3 == 0 else HEDDA, "she opened the little door", 446, 1130)
    for g in (-1, 1): [fill(w, P(g * 470, 0 - 74 * h, -430), -Z, UP, (60, 40, 70), W.BLUE if h % 2 else HEDDA, "she opened the little door", 446, 1130) for h in range(6)]
    dr = W.unit(P(-0.72, 0, -0.69)); hg = P(-500, 0, -420); [fill(w, hg + dr * (50 + 84 * u) + UP * (-400 + 84 * m), np.cross(dr, UP), UP, (80, 24, 80), W.BLUE if (m in (0, 9) or u == 4) and (m + u) % 2 else STOVE if (u + m) % 4 else ROOM, "she opened the little door", 446, 1130) for u in range(5) for m in range(10) if (u - 0) < 6 and m < 9.6 - 0.35 * max(0, u - 1) ** 2 and np.linalg.norm(hg + dr * (50 + 84 * u) + UP * (-400 + 84 * m)) < 1085]
    for n in range(13): a = math.radians(-60 + 10 * n); hgt = 3 + (n * 5) % 4; [fill(w, P(math.sin(a) * 480, -380 + 80 * h, -math.cos(a) * 470) + P(20 * math.sin(h + n), 0, 0), P(math.sin(a), 0, -math.cos(a)), P(0.3 * math.sin(h * 1.2 + n), 1, 0), (62 * (1 - h / (hgt + 0.4)) + 12, 14, 76), W.BLUE if h == hgt - 1 else STOVE, "so that it would catch", 446, 1130) for h in range(hgt) if h < 2 or abs(math.sin(a)) > 0.72]
    am = [P(980, -330, -200), P(860, -240, -400), P(690, -160, -560), P(560, -130, -640)]; tube(w, am, [128, 108, 84, 58], HEDDA, "a few pages at a time", 14, 52, lambda t, k: W.BLUE if 0.62 < t < 0.7 else ROOM if t > 0.7 else HEDDA, 17); hd = P(500, -110, -660); ball(hd, (66, 44, 52), ROOM, "a few pages at a time", 27, 13); [tube(w, [hd + P(-40, 26 - 22 * v, -20), hd + P(-110, 30 - 24 * v, -14), hd + P(-160, 10 - 20 * v, 0)], [17, 16, 11], ROOM, "a few pages at a time", 6, 30) for v in range(3)]
    for n in range(11): t = n / 10; p = P(330 - 560 * t, -90 + 210 * math.sin(t * 5) * 0.8 - 60 * t, -640 + 60 * t); [fill(w, p + P(0, 0, 0) + W.unit(P(math.cos(n), 0.4 * math.sin(n * 2), 0)) * 33 * v, W.unit(P(math.sin(n * 1.3) * 0.6, 0.7 * math.cos(n), -1)), P(0.3 * math.sin(n * 2), 1, 0), (62, 8, 88), W.BLUE if v or n % 3 else STOVE, "and she put the rest in", 446, 1130) for v in (-1, 1)]
    bx = P(-330, -880, -600); [fill(w, bx + P(54 * x, 0, 50 * z), UP, X, (52, 34, 48), HEDDA if (x + z) % 2 else W.BLUE, "in a nice box", 446, 1130) for x in range(-3, 4) for z in (-1, 0, 1)]; [fill(w, bx + P(54 * x, 70, 90), P(0, 0.2, -1), X, (52, 20, 90), ROOM, "in a nice box", 446, 1130) for x in range(-3, 4)]; [(rod(bx + P(-120 + 170 * v, 40, -10), bx + P(20 + 170 * v, 40, -14), 26, STOVE, "she had got two, in a nice box", 34), rod(bx + P(-120 + 170 * v, 40, -10), bx + P(-140 + 170 * v, 40, -80), 30, STOVE, "she had got two, in a nice box", 34)) for v in (0, 1) if v == 0]
    for g in (-1, 1): sl = P(150 + 80 * g, -905, -640 + 30 * g); ball(sl, (38, 26, 88), HEDDA, "his auntie had found his slippers", 25, 13, lambda q: W.BLUE if q[2] > 0.3 and q[1] > 0.3 else HEDDA)
    ts = P(520, -905, -330); man(w, ts, UP, W.unit(P(-0.8, 0, -0.3)), ROOM, 2.0, ((1.0, 1.9), (1.1, 1.7)), 0.3, part="he was ever so pleased"); [rod(ts + P(-150, 330 + 0 * m, -40), ts + P(-150 + 30 * m, 440, -40), 10, STOVE, "he was writing a book about brooms", 30) for m in (-1, 0, 1)]
    pt = P(0, 830, -560); [fill(w, pt + P(66 * x, 66 * y - 30, 0), P(0, 0.4, -1), X, (62, 16, 62), W.BLUE if abs(x) == 2 or abs(y) == 2 else HEDDA if math.hypot(x, y - 0.4) < 1.1 else ROOM, "one of her dad's pistols", 446, 1130) for x in range(-2, 3) for y in range(-2, 3) if np.linalg.norm(pt + P(66 * x, 66 * y - 30, 0)) < 1090]
    for n in range(17):                                                       # everything in the room
        a = math.radians(4 + 172 * n / 16); c = P(math.cos(a) * 920, 0, math.sin(a) * 880); [fill(w, c + UP * (-900 + 88 * h), P(-math.cos(a), 0, -math.sin(a)), UP, (130 + 16 * (n % 2), 24, 84), W.BLUE if h == 0 or n % 4 == 0 and h % 3 == 0 else HEDDA if n in (3, 4, 12, 13) else ROOM, "she was so bored", 446, 1130) for h in range(14) if np.linalg.norm(c + UP * (-900 + 88 * h)) < 1085]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 13, 83), W.BLUE if (x + z * 2) % 5 == 0 else HEDDA if (x + z) % 2 else ROOM, "she had been married for six months", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a few pages at a time", "and she put the rest in", "she had got two, in a nice box", "in a nice box", "his auntie had found his slippers", "he was ever so pleased", "he was writing a book about brooms", "she opened the little door")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hand": eye([560, 60, -1560], [180, -40, 0], 72),
    "box": eye([-160, -560, -1640], [-60, -600, 0], 62),
    "above": eye([-820, 640, -1200], [0, 40, 0], 80),
}
PARTS = {"nucleus": "Books", "membrane": "Chandeliers", "cytoplasm": ("Envelope", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Platypus", "Mass", 1), ("Anteater", "Time", 4), ("Lepas", "Space", 4), ("Tapirus", "Charge", 2), ("Uroplatus", "Charge", 4))]
HIVES = []
