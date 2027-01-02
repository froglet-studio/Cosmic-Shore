"""It is a lake and they are only birds until it gets dark.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwastheotherone"
SEED = 3200
NAME = "He Said It to the Wrong One"
DESCRIPTION = "She was a swan in the day. And at night she could be a person, but only by the lake, and it was made out of crying. It was her mum's. And there were lots of them, and they had all got feathers in their hair. And it was because of a man, and he was an owl sometimes. And the prince had got a new crossbow for his birthday, and he was going to do it, and she put her arms out in front of the others. And he put it down. And she said that somebody has got to promise, and it has got to be somebody who never promised anybody else. And he said, I do. I do. And she said, not here, you have to say it at the party. And at the party there was a lady, and she looked just like her, only she was all in black. And she went round and round on one leg, and she did it thirty-two times, and everybody clapped. And he said it to her. He put his hand up and he said it. And there was a big bang, and he looked at the window. And she was outside. She was banging on the glass with her wings. She had been there for all of it. And we did it in the hall, and I was the owl, and my wings came off, and I did it with my arms."
SUBJECT = "Swan Lake, Tchaikovsky ballet, Odette and the black swan Odile, Rothbart the owl sorcerer, thirty-two fouettes, lake of tears"
ORIGIN = {
    "maker": "somebody crying, for a long time",
    "today": "she is banging on the glass",
    "needs": "him to look at the window first",
}
WHITE, BLACK, OWL = W.TEAMS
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
    def swan(e, dm):                                                         # she looked just like her, only she was all in black
        U = P(0, e, 0)
        part = "she was a swan in the day" if e > 0 else "she looked just like her, only all in black"
        for i in range(300):
            g = i * W.GOLDEN; t = (i + 0.5) / 300
            y = 0.10 + 0.90 * t
            r = math.sqrt(1 - y * y)
            q = P(math.cos(g) * r, y * e, math.sin(g) * r)
            if q[2] < -0.40 and abs(q[0]) < 0.72 and abs(q[1]) < 0.82: continue
            p = q * P(560, 500, 600)
            if 470 < np.linalg.norm(p):
                fill(w, p, q / P(560, 500, 600), Z - q * q[2] + X * 0.01, (62, 8, 72), W.BLUE if i % 5 == 0 else dm, part, 446, 1130)
        nk = [P(-330 * e, 230 * e, -430), P(-560 * e, 330 * e, -540), P(-640 * e, 560 * e, -430), P(-480 * e, 760 * e, -380), P(-280 * e, 800 * e, -480), P(-230 * e, 690 * e, -620)]
        tube(w, nk, [112, 84, 68, 60, 58, 60], dm, part, 10, 46, lambda t, g: W.BLUE if g == 0 else dm)
        h = nk[-1] + P(10 * e, -40 * e, -40); f = W.unit(P(0.45 * e, -0.75 * e, -0.5)); s = W.unit(np.cross(U, f)); u = np.cross(f, s) * e
        ball(h, (76, 72, 78), dm, part, 30, 14)
        for i in range(4):
            fill(w, h + f * (78 + 32 * i), u, f, (50 - 9 * i, 34 - 6 * i, 31), OWL if i else W.BLUE, part, 446, 1130)
        for g in (-1, 1):
            fill(w, h + f * 34 + s * g * 62 + u * 14, s * g, f, (24, 16, 26), OWL, part, 446, 1130)
        for i in range(7):                                                   # and she had got a crown on
            a = math.tau * i / 7; q = h - f * 40 + U * 62 + P(math.cos(a) * 34, 0, math.sin(a) * 34)
            if np.linalg.norm(q) < 1112:
                fill(w, q, P(math.cos(a), 0, math.sin(a)), U, (18, 13, 48), OWL if e < 0 else W.BLUE, part, 446, 1130)
        for sd in (-1, 1):                                                   # she was banging on the glass with her wings
            for r in range(4):
                nf = 10
                for i in range(nf):
                    t = i / (nf - 1)
                    root = P(sd * (470 + 60 * t + 26 * r), e * (120 + 330 * t), 240 - 470 * t + 40 * r)
                    dn = W.unit(P(sd * (0.95 - 0.60 * t), e * (0.10 + 1.0 * t), 0.35 - 0.35 * t))
                    L = 2 + r + (2 if r == 3 else 0)
                    for k in range(L):
                        q = root + dn * (40 + 60 * k + 20 * r) + P(sd * 0, e * 2.2 * k * k, 0)
                        if 560 < np.linalg.norm(q) < 1115:
                            fill(w, q, P(sd * 0.3, -0.3 * e, -1), dn, (56, 8, 57), W.BLUE if k == L - 1 or (r == 1 and k == 0) else dm, "she was banging on the glass with her wings" if e > 0 else "she went round and round on one leg", 446, 1130)
        for i in range(5):
            for j in range(-2, 3):
                q = P(60 * j, e * (160 + 52 * i), 600 + 40 * i)
                fill(w, q, P(0, 0.4 * e, 1), U, (54, 14, 56), W.BLUE if i == 4 else dm, part, 446, 1130)
    swan(1, WHITE); swan(-1, BLACK)
    for i in range(-17, 18):                                                 # it was made out of crying
        for k in range(-17, 18):
            q = P(62 * i, 0, 62 * k); r = math.hypot(q[0], q[2])
            if 650 < r < 860 and not (q[2] < -300 and abs(q[0]) < 330):
                ph = r / 46
                fill(w, q + UP * 15 * math.sin(ph), UP - 0.4 * math.cos(ph) * W.unit(q), P(-q[2], 0, q[0]), (56, 20, 56), W.BLUE if math.sin(ph) > 0.2 else (WHITE if (i + k) % 2 else BLACK), "it was made out of crying", 446, 1130)
    def girl(c, U, f, dm, k, arms, tilt):                                    # she did it thirty two times
        man(w, c, U, f, dm, k, arms, tilt, part="she could be a person, but only by the lake")
        f = W.unit(f); s = np.cross(U, f)
        for m in range(3):
            r = (46 + 26 * m) * k
            for i in range(15):
                a = math.tau * (i + 0.5 * (m % 2)) / 15; v = f * math.cos(a) + s * math.sin(a)
                q = c + U * (112 - 5 * m) * k + v * r
                if np.linalg.norm(q) < 1115:
                    fill(w, q, U + v * 0.2, v, (math.tau * r / 15 * 0.92, 13, 25 * k), W.BLUE if m == 2 or i % 4 == 0 else dm, "she could be a person, but only by the lake", 446, 1130)
    girl(P(450, 44, -580), UP, P(-0.1, 0, -1), WHITE, 1.35, ((0.2, 1.4), (0.2, 1.4)), 0.1)
    girl(P(-450, -44, -580), -UP, P(0.1, 0, -1), BLACK, 1.35, ((0.2, 1.4), (0.9, 0.6)), 0.6)
    pr = P(740, 40, -230)                                                    # and he said it to the wrong one
    man(w, pr, UP, P(-0.8, 0, -0.4), OWL, 1.6, ((0.3, 1.5), (0.6, 0.3)), 0.25, part="he put his hand up and he said it")
    for i in range(-4, 5):
        fill(w, pr + P(-40, 1.6 * 120, -90) + P(0.35 * 30 * i, 14 - 3 * abs(i) * 1.6, -30 * i * 0.9), P(-0.8, 0, -0.4), P(0.35, 0, -0.9), (18, 18, 28), W.BLUE, "he put his hand up and he said it", 446, 1130)
    o0 = P(0, 930, 330)                                                      # he was an owl sometimes
    def owl(c, k):
        ball(c, (120 * k, 150 * k, 100 * k), OWL, "he was an owl sometimes", 38, 26, lambda q: W.BLUE if q[2] < -0.4 and (round(q[1] * 7) % 2) else OWL)
        for g in (-1, 1):
            e0 = c + P(g * 52, 74, -96) * k
            for i in range(11):
                a = math.tau * i / 11
                fill(w, e0 + P(math.cos(a), math.sin(a), 0) * 40 * k, -Z, P(-math.sin(a), math.cos(a), 0), (20 * k, 22, 22 * k), W.BLUE, "he was an owl sometimes", 446, 1130)
            fill(w, e0, -Z, UP, (30 * k, 24, 30 * k), BLACK, "he was an owl sometimes", 446, 1130)
            fill(w, c + P(g * 80, 170, -40) * k, -Z, UP + X * 0.5 * g, (30 * k, 18, 70 * k), OWL, "he was an owl sometimes", 446, 1130)
            for r in range(3):
                for i in range(7):
                    d = W.unit(P(g * 0.55 + g * 0.09 * i, -0.75 + 0.13 * i, 0))
                    for j in range(2 + r):
                        q = c + P(g * (110 + 40 * i), 90 + 8 * i - 26 * r, 30 + 26 * r) * k + d * (30 + 54 * j) * k
                        if 520 < np.linalg.norm(q) < 1112:
                            fill(w, q, -Z, d, (50 * k, 22, 52 * k), W.BLUE if j == 1 + r else OWL, "he was an owl sometimes", 446, 1130)
        fill(w, c + P(0, 44, -112) * k, -Z, UP, (24 * k, 30, 40 * k), BLACK, "he was an owl sometimes", 446, 1130)
    owl(P(560, 640, 330), 1.35)
    for n in range(5):                                                       # there were lots of them
        a = 2.5 + 0.42 * n
        q = P(math.cos(a) * 900, 40, math.sin(a) * 900)
        for e, dm in ((1, WHITE), (-1, BLACK)):
            c = P(q[0], 40 * e, q[2]); f = P(-math.sin(a), 0, math.cos(a))
            ball(c, (62, 40, 62), dm, "there were lots of them", 28, 9)
            T.limb(w, [c + f * 50 + UP * 14 * e, c + f * 90 + UP * 80 * e, c + f * 60 + UP * 130 * e, c + f * 100 + UP * 140 * e], 20, dm, 28)
            fill(w, c + f * 134 + UP * 132 * e, UP, f, (16, 16, 32), OWL, "there were lots of them", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his hand up and he said it", "limb", "she could be a person, but only by the lake", "there were lots of them", "he was an owl sometimes", "she was a swan in the day", "she looked just like her, only all in black", "she was banging on the glass with her wings", "she went round and round on one leg", "it was made out of crying")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "both": eye([-520, 160, -1240], [-120, 40, -400], 92),
    "him": eye([860, 200, -980], [320, 120, -300], 88),
    "above": eye([240, 960, -680], [0, 100, 0], 102),
}
PARTS = {"nucleus": "Flock", "membrane": "Swans", "cytoplasm": ("Quietafternoon", "even"), "sky": "Anglers"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 5), ("Rhamphorhynchus", "Time", 4), ("SugarGlider", "Space", 3), ("Drongo", "Mass", 4), ("Tapejara", "Charge", 2))]
HIVES = []
