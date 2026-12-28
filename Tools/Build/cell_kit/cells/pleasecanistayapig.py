"""It is some pigs and one of them does not want to go home.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "pleasecanistayapig"
SEED = 3134
NAME = "One of Them Asked If He Could Stay"
DESCRIPTION = "They got off the boat and they could smell cheese. And there was a lady singing, and she had got lions, but they were soft ones, they wagged. And she said come in, and she gave them cheese and honey and wine all mixed up. And they ate it. And then she got a stick and she said, go and lie down with the others. And they had got snouts. But they could still think! They knew that they were sailors. And they cried and she gave them some acorns. And one of them had stayed outside because he thought there was something funny about it, and he ran back and he told. So the captain came, and somebody had given him a flower to eat first, it was white and it had a black root, and so it did not work. She hit him with the stick and she said go on, and he just stood there. So she had to turn them back, and they were taller than before and better looking. And then there is another bit that somebody wrote after. And in that one the captain says, who wants to be a person again? And there is one pig that says, no thank you. He says that he has tried both. He says pigs do not have wars and they do not want each other's gold things, and the mud is lovely. And they had a big argument and the pig won. And my uncle keeps pigs. And he says that they know when it is Thursday."
SUBJECT = "Circe turning the sailors into pigs, Odysseus, moly, Gryllus the talking pig, Plutarch"
ORIGIN = {
    "maker": "a lady, with some cheese and a stick",
    "today": "there is one more bowl of it left",
    "needs": "to be asked, and not just turned back",
}
BOWL, PIG, SEA = W.TEAMS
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
    for m in range(11):                                                      # it was cheese and honey and wine
        g = -1.36 + 0.125 * m
        r = 600 * math.cos(g)
        n = max(9, round(math.tau * r / 72))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(a) * math.cos(g), math.sin(g), math.sin(a) * math.cos(g))
            band = m in (7, 8)
            fill(w, o * 545, o, P(-math.sin(a), 0, math.cos(a)), (66, 18, math.tau * 545 * math.cos(g) / n * 0.93), W.BLUE if band and (i + m) % 2 else BOWL, "all mixed up", 446, 1130)
    for i in range(52):
        a = math.tau * i / 52
        o = P(math.cos(a), 0, math.sin(a))
        fill(w, o * 548 - UP * 62, UP + o * 0.4, o, (62, 24, 74), W.BLUE if i % 4 == 0 else BOWL, "all mixed up", 446, 1130)
    for m in range(3):
        for i in range(26):
            a = math.tau * i / 26
            r = 200 + 40 * m
            fill(w, P(math.cos(a) * r, -640 - 60 * m, math.sin(a) * r), P(math.cos(a), 0.4, math.sin(a)), UP, (math.tau * r / 26 * 0.92, 18, 55), W.BLUE if m == 1 else BOWL, "all mixed up", 446, 1130)
    def pig(c, f, k, hat=False, tilt=0.0):
        f = W.unit(f); s = W.unit(np.cross(UP, f)); u = W.unit(UP + f * tilt); f = W.unit(np.cross(s, u)); f = f
        for q in W.fibonacci(int(96)):
            fill(w, c + (f * q[0] * 150 + u * q[1] * 98 + s * q[2] * 100) * k, f * q[0] / 150 + u * q[1] / 98 + s * q[2] / 100, f + u * 0.01, (42 * k, 14, 42 * k), W.BLUE if q[1] < -0.75 else PIG, "they had got snouts", 446, 1130)
        h = c + (f * 178 + u * 44) * k
        for q in W.fibonacci(34):
            fill(w, h + (f * q[0] * 66 + u * q[1] * 64 + s * q[2] * 66) * k, f * q[0] + u * q[1] + s * q[2], f + u * 0.01, (37 * k, 13, 37 * k), PIG, "they had got snouts", 446, 1130)
        for i in range(9):
            g = math.tau * i / 9
            v = u * math.sin(g) + s * math.cos(g)
            fill(w, h + (f * 82 - u * 8 + v * 30) * k, v, f, (20 * k, 12, 36 * k), PIG, "they had got snouts", 446, 1130)
        fill(w, h + (f * 102 - u * 8) * k, f, u, (50 * k, 12, 42 * k), W.BLUE, "they had got snouts", 446, 1130)
        for e in (-1, 1):
            fill(w, h + (f * 60 + s * e * 34 + u * 36) * k, f + s * e * 0.5 + u * 0.4, u, (13, 13, 18 * k), SEA, "they had got snouts", 446, 1130)
            fill(w, h + (s * e * 50 + u * 66 + f * 10) * k, f + u * 0.4, u + s * e * 0.7 + f * 0.4, (44 * k, 13, 56 * k), W.BLUE if hat else PIG, "they had got snouts", 446, 1130)
            for d in (-86, 76):
                for i in range(2):
                    fill(w, c + (f * d + s * e * 54 - u * (96 + 40 * i)) * k, f, u, (40 * k, 40 * k, 37 * k), W.BLUE if i else PIG, "they had got snouts", 446, 1130)
        for i in range(7):
            g = 1.1 * i
            fill(w, c + (-f * (152 + 10 * i) + u * (30 + 22 * math.sin(g)) + s * 22 * math.cos(g)) * k, f, u * math.cos(g) - s * math.sin(g), (12, 12, 25 * k), PIG, "they had got snouts", 446, 1130)
        if hat:                                                              # they knew that they were sailors
            for i in range(12):
                g = math.tau * i / 12
                v = f * math.cos(g) + s * math.sin(g)
                fill(w, h + (u * 78 + v * 52) * k, u + v * 0.3, v, (27 * k, 12, 44 * k), SEA if i % 3 else W.BLUE, "he was a sailor", 446, 1130)
            for j in range(3):
                fill(w, h + u * (92 + 24 * j) * k, f, u, ((70 - 16 * j) * k, (70 - 16 * j) * k, 22 * k), W.BLUE if j == 0 else SEA, "he was a sailor", 446, 1130)
    pig(P(150, -740, -560), P(-0.75, 0, -0.65), 1.35, True)                   # and one of them says, no thank you
    pig(P(-330, -760, -610), P(0.75, 0, 0.6), 1.2, True)
    pig(P(690, -760, -330), P(-0.9, 0, 0.35), 1.2)
    pig(P(690, 60, -380), P(-0.75, 0.0, 0.5), 1.0, True, 0.25)
    pig(P(-560, 330, 330), P(0.7, 0.0, -0.5), 1.0, False, 0.25)
    for (x, z, y) in ((690, -380, 60), (-560, 330, 330)):                    # some of them had got up on things
        for i in range(12):
            q = P(x, y - 165 - 62 * i, z)
            if q[1] > -850:
                fill(w, q, X, UP, (110, 110, 58), W.BLUE if i % 3 == 1 else BOWL, "a post", 446, 1130)
    c = P(-700, -810, -330)                                                  # there was a lady singing
    f = W.unit(P(0.85, 0, -0.35))
    man(w, c, UP, f, SEA, 3.1, ((0.8, 1.4), (0.7, 0.35)), 0.2, part="there was a lady singing")
    s = np.cross(UP, f)
    for m in range(11):
        r = 74 + 13 * m
        for i in range(13):
            g = math.tau * i / 13
            v = f * math.cos(g) + s * math.sin(g)
            fill(w, c + UP * (410 - 38 * m) + v * r, v, UP, (math.tau * r / 13 * 0.92, 13, 36), W.BLUE if (i + m) % 6 == 0 else SEA, "there was a lady singing", 446, 1130)
    hd = c + UP * 3.1 * 184
    for q in W.fibonacci(60):
        if q @ f < 0.25 or q[1] > 0.5:
            for h in range(3 if q[1] < 0 else 1):
                fill(w, hd + q * (104 + 6 * h) - UP * 50 * h, q, UP - q * q[1] + s * 0.01, (42, 14, 48), W.BLUE if h == 2 else BOWL, "there was a lady singing", 446, 1130)
    st = c + UP * 690 + f * 240                                              # and then she got a stick
    rod(st - UP * 120 - f * 60, st + UP * 130 + f * 80, 17, W.BLUE, "she got a stick", 40)
    for i in range(8):
        a = math.tau * i / 8
        v = f * math.cos(a) + UP * math.sin(a)
        fill(w, st + UP * 160 + f * 95 + v * 52, s, v, (14, 13, 44), BOWL, "she got a stick", 446, 1130)
    for i in range(-8, 9):                                                   # they got off the boat
        for j in range(5):
            t = i / 8
            wd = 120 * (1 - t ** 4) + 8
            for e in (-1, 1):
                q = P(250 + 52 * i, -560 + 40 * j + 130 * t ** 4, 880 - 100 + e * wd * (0.5 + 0.13 * j))
                fill(w, q, P(0, -0.2, e), X + UP * 0.6 * t ** 3, (38, 13, 50), W.BLUE if j == 4 or (j == 2 and i % 2) else SEA, "the boat", 446, 1130)
    for j in range(11):
        fill(w, P(250, -380 + 52 * j, 790), X, UP, (26, 26, 49), BOWL if j % 3 else W.BLUE, "the boat", 446, 1130)
    for i in range(-5, 6):
        for j in range(7):
            q = P(250 + 58 * i, -220 + 56 * j, 730 - 90 * math.cos(i * 0.28) * math.sin(math.pi * (j + 0.5) / 7))
            fill(w, q, -Z, UP, (54, 12, 52), W.BLUE if abs(i) % 2 == 0 else SEA, "the boat", 446, 1130)
    for i in range(30):                                                      # she gave them some acorns
        a = i * W.GOLDEN; r = 380 + 420 * ((i * 0.7549) % 1)
        q = P(math.cos(a) * r, -815, -abs(math.sin(a)) * r - 60)
        fill(w, q, UP, X, (34, 30, 34), BOWL, "acorns", 446, 1130)
        fill(w, q + UP * 32, UP, X, (42, 15, 42), W.BLUE, "acorns", 446, 1130)
    for i in range(-15, 16):
        for k in range(-14, 14):
            q = P(62 * i, -862 + 14 * math.sin(i * 0.9) * math.cos(k * 0.7), 62 * k)
            if np.linalg.norm(q) < 1100 and (i * 2 + k) % 5:
                fill(w, q, UP + X * 0.2 * math.sin(k), X, (58, 13, 58), W.BLUE if (i + 3 * k) % 3 == 0 else (SEA if k > 6 else BOWL), "the mud is lovely", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was a sailor", "she got a stick", "they had got snouts", "there was a lady singing", "limb", "all mixed up", "a post", "the boat", "acorns", "the mud is lovely")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "pig": eye([240, -480, -1170], [120, -660, -640], 86),
    "lady": eye([-300, -60, -1160], [-560, -260, -300], 90),
    "above": eye([460, 960, -460], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Feast", "membrane": "Onetopofanother", "cytoplasm": ("Acorn", "even"), "sky": "Pigsmight"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Swift", "Space", 4), ("Beetle", "Time", 3))]
HIVES = []
