"""It is the best bed in the whole world.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasaroundwindow"
SEED = 3231
NAME = "You Could See the Stars Without Getting Up"
DESCRIPTION = "Her auntie had got a job so she took her up the mountain and she left her there, with her grandad. And everybody was scared of him. He had got eyebrows that went all the way across and he did not talk to anybody. And it was hot, and she had got all of her dresses on, all at the same time, so that she did not have to carry them, and she took them off and she left them in a pile. And she said, where am I going to sleep. And he said, wherever you like. And there was a ladder, and there was the hay. And it had got a round window, and you could see all the way down, and the trees were going whoosh. And he got her a sheet, and it was really thick, and they tucked it in. And he did not say it but he was pleased. And he toasted some cheese on a long fork until it was gold, and there was a bowl of milk from a goat, and that was all, that was tea. And then she had to go and live in the town and there were no windows that she could reach. And she walked in her sleep. She was trying to get back up the ladder."
SUBJECT = "Heidi by Johanna Spyri, the hay loft bed with a round window in grandfather's Alpine hut, toasted cheese, goats, Frankfurt sleepwalking"
ORIGIN = {
    "maker": "all of her dresses on at the same time",
    "today": "she can hear the trees",
    "needs": "to be let back up the ladder",
}
HUT, HAY, NIGHT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for (r, z, s0, dm) in ((452, -60, 92, HAY), (520, 0, 60, HUT)):           # it had got a round window
        n = round(math.tau * r / 66)
        for i in range(n):
            a = math.tau * i / n; v = P(math.cos(a), math.sin(a), 0); fill(w, v * r + Z * z, v if dm is HAY else -Z, P(-math.sin(a), math.cos(a), 0), (s0, 36, 62), W.BLUE if i % 5 == 0 else dm, "it had got a round window", 446, 1130)
    for k in range(-13, 14):                                                 # all planks
        x = 68 * k; top = 930 - 0.80 * abs(x)
        for m in range(24):
            y = -560 + 64 * m
            if y > top: break
            if math.hypot(x, y) < 590: continue
            p = P(x, y, 30)
            if np.linalg.norm(p) < 1112: fill(w, p, -Z, UP, (64, 26, 61), W.BLUE if (k * 3 + m) % 11 == 0 else HUT if k % 2 else HAY if (k + m) % 9 == 0 else HUT, "she went up to her grandad's hut", 446, 1130)
    for e in (-1, 1):                                                        # and a roof
        for i in range(15):
            for k in range(-2, 7):
                p = P(e * (30 + 66 * i), 985 - 53 * i, -70 * k + 60); 
                if 520 < np.linalg.norm(p) < 1112: fill(w, p, UP + X * e * 0.8, X * e - UP * 0.8, (66, 24, 82), W.BLUE if (i + k) % 6 == 0 else HUT if i % 2 else NIGHT, "she went up to her grandad's hut", 446, 1130)
    for i in range(420):                                                     # and there was the hay
        a = i * W.GOLDEN; r = math.sqrt((i + 0.5) / 420); x, z = 690 * r * math.cos(a), -430 + 400 * r * math.sin(a); h = -520 + 130 * (1 - r * r) + 26 * math.sin(3 * a)
        p = P(x, h, z)
        if 480 < np.linalg.norm(p) < 1112: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.7 * r, P(math.cos(2.7 * i), 0.35 * math.sin(i), math.sin(2.7 * i)), (24, 17, 118), W.BLUE if i % 6 == 0 else HAY, "there was the hay", 446, 1130)
    for i in range(90):
        a = -math.pi * ((i * 0.7549) % 1); x = 700 * math.cos(a); p = P(x, -580 - 60 * ((i * 0.5698) % 1), -430 + 430 * math.sin(a))
        if 480 < np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0.2, math.sin(a)), UP + X * 0.6 * math.sin(i), (17, 15, 130), W.BLUE if i % 5 == 0 else HAY, "there was the hay", 446, 1130)
    bd = P(20, -365, -520)                                                   # he got her a sheet and they tucked it in
    for i in range(-4, 5):
        for m in range(-3, 4):
            y = bd[1] + 56 * math.exp(-(m / 1.6) ** 2) * (1 if i > -3 else 0.6); p = P(bd[0] + 58 * i, y, bd[2] + 50 * m * 0.8); fill(w, p, UP + Z * 0.5 * m / 3, X, (40, 16, 55), W.BLUE if (i + m) % 2 else NIGHT, "he got her a sheet and they tucked it in", 446, 1130)
    h = P(-290, -280, -520); ball(h, (56, 54, 54), W.BLUE, "she could see the stars without getting up", 26, 14, lambda q: HUT if q[0] < -0.2 or q[2] > 0.6 else W.BLUE)
    for i in range(3): fill(w, h + P(-70 - 20 * i, -20, 0), X, Z, (84, 30, 110), W.BLUE if i % 2 else HAY, "she could see the stars without getting up", 446, 1130)
    for g in (-1, 1): T.limb(w, [P(-200, -290, -520 + 50 * g), P(-250, -200, -520 + 90 * g), P(-300, -230, -520 + 60 * g)], 17, W.BLUE, 28)
    for g in (-1, 1):                                                        # there was a ladder
        rod(P(430 + 62 * g, -900, -640), P(410 + 56 * g, -380, -560), 26, HUT, "there was a ladder", 50)
    for i in range(8): fill(w, P(430 - 2.5 * i, -870 + 66 * i, -636 + 10 * i), -Z, X, (26, 26, 100), W.BLUE if i % 3 == 0 else HAY, "there was a ladder", 446, 1130)
    for m in range(4):                                                       # she left them in a pile
        for i in range(9): a = math.tau * i / 9; fill(w, P(600 + math.cos(a) * (84 - 15 * m), -880 + 26 * m, -500 + math.sin(a) * (70 - 12 * m)), UP + P(math.cos(a), 0, math.sin(a)) * 0.5, P(-math.sin(a), 0, math.cos(a)), (44, 18, 50), (NIGHT, HAY, HUT, W.BLUE)[m], "she took them off and she left them in a pile", 446, 1130)
    c = P(-400, -850, -540); f = W.unit(P(0.85, 0, -0.2)); g1 = sit(w, c + UP * 60, f, HUT, 2.1, ((0.85, 0.7), (0.6, 0.4)), "everybody was scared of him")      # he had got eyebrows that went all the way across
    for i in range(3): fill(w, c + P(-30 + 40 * i, 10, 0), UP, Z, (38, 70, 100), W.BLUE if i == 1 else HAY, "everybody was scared of him", 446, 1130)
    s = np.cross(UP, f)
    for i in range(-3, 4): fill(w, g1 + f * 66 + UP * 22 + s * 15 * i, f, s, (17, 16, 14), W.BLUE, "he had got eyebrows that went all the way across", 446, 1130)
    for i in range(-3, 4):
        for m in range(4 - abs(i) // 2): fill(w, g1 + f * (62 - 2 * abs(i)) + UP * (-34 - 28 * m) + s * 17 * i, f, UP, (15.5, 14, 27), W.BLUE if (i + m) % 3 else NIGHT, "he had got eyebrows that went all the way across", 446, 1130)
    fk = c + UP * 190 + f * 190; rod(fk - f * 30, fk + f * 170 - UP * 30, 15, NIGHT, "he toasted some cheese on a long fork", 42)
    for m in range(3): fill(w, fk + f * 200 - UP * (30 + 0 * m) + s * (30 * m - 30), UP, f, (29, 40, 66), HAY if m % 2 == 0 else W.BLUE, "he toasted some cheese on a long fork", 446, 1130)
    fr = fk + f * 200 - UP * 230
    for i in range(16):
        a = i * W.GOLDEN; r = 15 * math.sqrt(i + 0.5)
        for m in range(3): fill(w, fr + P(math.cos(a) * r * 1.3, 50 * m - 20, math.sin(a) * r * 1.3), P(math.cos(a), 0, math.sin(a)), UP + X * 0.2 * math.sin(i + m), (24 - 5 * m, 13, 46), HAY if m < 2 else W.BLUE, "he toasted some cheese on a long fork", 446, 1130)
    for (x, z) in ((760, -300), (180, -860)):                                # there was a bowl of milk from a goat
        q = P(x, -845, z); q = q * min(1, 1030 / np.linalg.norm(q)); beast(w, q, UP, W.unit(P(-0.9, 0, -0.3)), W.BLUE, 1.0, legs=46, neck=(26, 26), ears=14, nose=24, tail=((-12, 8), (-16, 18)), horns=HAY, trim=NIGHT, part="milk from a goat", head_turn=0.0)
    for n in range(11):                                                      # and the trees were going whoosh
        a = 0.10 + (math.pi - 0.2) * n / 10; b = P(math.cos(a) * 850, -860, 140 + math.sin(a) * 640); b = b * min(1, 1030 / np.linalg.norm(b)); H = 9 + n % 3
        for m in range(H):
            y = b[1] + 90 + 92 * m; r = 150 * (1 - m / H) + 26; nn = max(5, round(math.tau * r / 80)); lean = 0.7 * m * m
            for i in range(nn):
                t = math.tau * (i + 0.5 * (m % 2)) / nn; v = P(math.cos(t), 0, math.sin(t)); p = P(b[0] + lean, y, b[2]) + v * r * 0.6
                if p[2] < 110 or not 520 < np.linalg.norm(p) < 1112: continue
                fill(w, p, v + UP * 0.8, UP * 0.8 - v, (math.tau * r / nn * 0.72, 15, 100), W.BLUE if m == H - 1 or (i + m) % 6 == 0 else NIGHT, "the trees were going whoosh", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 13):
            p = P(66 * i, -935, 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, Z, (62, 13, 62), W.BLUE if i % 4 == 0 else HUT if k < 1 else NIGHT, "that was all, that was tea", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she could see the stars without getting up", "he got her a sheet and they tucked it in", "he had got eyebrows that went all the way across", "everybody was scared of him", "he toasted some cheese on a long fork", "there was a ladder", "milk from a goat", "limb", "it had got a round window", "there was the hay", "she took them off and she left them in a pile", "she went up to her grandad's hut", "the trees were going whoosh", "that was all, that was tea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-120, 60, -1300], [0, -260, -300], 80),
    "him": eye([260, -560, -1190], [-160, -620, -300], 84),
    "trees": eye([520, 420, 1080], [0, 0, 0], 100),
}
PARTS = {"nucleus": "Nearlyon", "membrane": "Underthebed", "cytoplasm": ("Star", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Hedgehog", "Mass", 4), ("Caligo", "Space", 4), ("Anglerfish", "Charge", 2), ("Raccoon", "Charge", 3))]
HIVES = []
