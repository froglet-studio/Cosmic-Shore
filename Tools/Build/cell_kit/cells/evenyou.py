"""It is a net and there is a lion in it, and there is a mouse.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "evenyou"
SEED = 3101
NAME = "I Said That I Would"
DESCRIPTION = "He was asleep, and a mouse ran over his nose. And he put his paw on it. And it said, let me go and I will help you one day. And he laughed! It was so funny that he let it go. And that is the nice bit, nobody ever says. He did not think that it was true. He only did it because it made him laugh. And then he was in a net. And he pulled, and every time that he pulled it got tighter, because that is how they are made. And you could hear him in the next country. And the mouse said, I know that voice. And it did not come and pull. It did one string. And then it did the next one. And teeth like that never stop growing, so it has got to chew something, it was not even a bother. And my grandad was a fisherman and he says that you do not need to cut all of it. A net is only one string. It goes in and out, and in and out, and if you know which one it is then the whole thing lets go. And there was a man who had a bad heart, and they gave him some stuff to stop his blood, and it was rat poison. It is the same one. So you never know who it is going to be. And the mouse said, you laughed. And he said, I know. I am sorry about that."
SUBJECT = "The Lion and the Mouse, Aesop, gnawing the ropes of a net, reciprocity, kindness repaid"
ORIGIN = {
    "maker": "somebody with a very good net",
    "today": "it has done nine and there are two to go",
    "needs": "a small thing, but not to be laughed at",
}
NET, LION, MOUSE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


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
    pts = []                                                                 # and there is a lion in it
    for i in range(12):
        g = 0.05 + 0.40 * i
        r = 585 + 14 * math.sin(i)
        pts.append(P(r * math.cos(g), -330 + 26 * math.sin(i * 0.7), r * math.sin(g)))
    tube(w, pts[::-1], [60, 120, 150, 162, 165, 165, 160, 156, 156, 160, 156, 130], LION, "a lion", 18, 54, lambda t, g: W.BLUE if int(t * 3 + g) % 5 < 4 else LION)
    h = P(420, -300, -560)
    f = W.unit(P(-0.42, 0.10, -0.90))
    s = np.cross(UP, f)
    u = np.cross(f, s)
    for m in range(4):                                                       # and it was so funny that he let it go
        r = 150 + 48 * m
        n = round(math.tau * r / 50)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            v = s * math.cos(g) + u * math.sin(g)
            fill(w, h - f * (10 + 34 * m) + v * r, f + v * 0.55, v - f * 0.5 + 0.2 * s * math.sin(i * 2.3), (math.tau * r / n * 0.9, 14, 82), MOUSE if (i + m) % 4 else W.BLUE, "his hair", 446, 1130)
    for q in W.fibonacci(120):
        if q @ f > -0.3:
            fill(w, h + q * 132, q, u + s * 0.01, (39, 5, 39), LION if abs(q @ s) > 0.22 or q @ u > 0.1 else W.BLUE, "his face", 446, 1130)
    for e in (-1, 1):
        n = W.unit(f + s * 0.42 * e + u * 0.28)
        for m in range(2):
            fill(w, h + n * (146 + 11 * m), n, s + u * 0.2 * -e, ((38, 20)[m], 11, (58, 20)[m]), (MOUSE, W.BLUE)[m], "his face", 446, 1130)
        for q in W.fibonacci(26):
            if q @ f > -0.1:
                fill(w, h + f * 124 + s * 50 * e - u * 54 + q * 62, q, W.tangent_pair(q)[0], (34, 12, 34), W.BLUE, "his face", 446, 1130)
        for i in range(3):
            fill(w, h + f * (176 - 9 * i) + s * e * (112 + 42 * i) - u * (46 - 12 * (i - 1) * 0.4), f, s * e, (7, 9, 44), NET, "his face", 446, 1130)
    for i in range(3):
        fill(w, h + f * (192 - 3 * i) + u * (20 - 25 * i), f, s, (25, 16, 84 - 26 * i), MOUSE, "his face", 446, 1130)
    for e in (-1, 1):                                                        # and he put his paw on it
        a = h - u * 150 + s * 130 * e - f * 60
        tube(w, [a, a + f * 120 - UP * 90 + s * 20 * e, a + f * 240 - UP * 130 + s * 10 * e], [62, 54, 60], LION, "his paws", 10, 40, lambda t, g: W.BLUE if int(t * 4) % 2 else LION)
        for i in range(-1, 2):
            for k in range(2):
                fill(w, a + f * (290 + 20 * k) - UP * (134 + 16 * k) + s * (10 * e + 38 * i), f, UP, (30, 24, 26), W.BLUE if k else LION, "his paws", 446, 1130)
    tl = [pts[-1], pts[-1] + P(-90, 130, -120), pts[-1] + P(-190, 330, -190), pts[-1] + P(-120, 470, -210)]
    tl = [p * min(1, 1010 / np.linalg.norm(p)) for p in tl]
    tube(w, tl, [30, 24, 20, 18], LION, "his tail", 7, 36, lambda t, g: W.BLUE if int(t * 4) % 2 else LION)
    for q in W.fibonacci(28):
        fill(w, tl[-1] + UP * 40 + q * P(44, 66, 44), q, UP + X * 0.01, (26, 13, 36), MOUSE, "his tail", 446, 1130)
    N, M = 14, 11                                                            # and that is how they are made
    top = P(-40, 1000, 60)
    def nt(i, m):
        g = math.tau * i / N
        v = m / M
        y = 940 - 1640 * v
        r = 40 + 800 * math.sin(math.pi * min(1.0, 0.02 + v * 0.86)) ** 0.75
        q = P(r * math.cos(g), y, r * math.sin(g))
        k = np.linalg.norm(q)
        return q * min(1.0, 1085 / k)
    cut = lambda q: q[0] < -120 and q[2] < -330 and q[1] > -420              # it did one string, and then it did the next one
    for i in range(N):
        for m in range(M):
            for e in (-1, 1):
                a, b = nt(i + 0.5 * m * e, m), nt(i + 0.5 * (m + 1) * e, m + 1)
                d = b - a
                L = np.linalg.norm(d)
                mid = (a + b) / 2
                if L < 30 or cut(mid) or (mid[2] < -350 and abs(mid[0]) < 330 and abs(mid[1]) < 330) or np.linalg.norm(mid - P(400, -300, -640)) < 340:
                    continue
                o = W.unit(mid)
                k = max(1, round(L / 48))
                for j in range(k):
                    fill(w, a + d * (j + 0.5) / k + o * 12 * e, o, d, (22, 15, L / k * 0.88), W.BLUE if (j + m) % 5 < 3 else NET, "a net", 446, 1130)
            q = nt(i + 0.5 * m, m)
            if not cut(q):
                for u2 in W.fibonacci(8):
                    fill(w, q + u2 * 26, u2, W.tangent_pair(u2)[0], (24, 12, 24), NET, "a net", 446, 1130)
    for k, (x, y, z) in enumerate(((-170, 420, -760), (-190, 180, -900), (-330, -40, -880), (-200, -330, -880))):            # the ends of it
        for i in range(6):
            fill(w, P(x - 26 * i, y - 10 * i * (1 + 0.3 * i), z), Z, P(-1, -0.4 - 0.25 * i, 0), (22 - i, 18, 30), W.BLUE if i == 5 else NET, "the ends", 446, 1130)
    r0, r1 = P(-640, 520, -560), P(-300, -470, -860)                         # and it did not come and pull
    d = r1 - r0
    L = np.linalg.norm(d)
    d = d / L
    for i in range(int(L / 40)):
        fill(w, r0 + d * (40 * i + 20), Z, d, (28, 24, 37), W.BLUE if i % 3 == 0 else NET, "one string", 446, 1130)
    c = r0 + d * 560 + P(-86, 60, -60)
    f = W.unit(P(0.80, -0.30, -0.10))
    s = W.unit(np.cross(d * -1, f))
    b = W.unit(-d - f * (-d @ f))
    for q in W.fibonacci(130):
        fill(w, c - b * 60 + f * q[0] * 82 + b * q[1] * 120 + s * q[2] * 82, f * q[0] / 82 + b * q[1] / 120 + s * q[2] / 82, b + f * 0.01, (32, 19, 34), W.BLUE if q[0] > 0.75 else MOUSE, "a mouse", 446, 1130)
    h2 = c + b * 92 + f * 34
    for q in W.fibonacci(56):
        fill(w, h2 + f * q[0] * 84 + b * q[1] * 58 + s * q[2] * 58, f * q[0] / 84 + b * q[1] / 58 + s * q[2] / 58, f + b * 0.01, (26, 17, 26), MOUSE, "a mouse", 446, 1130)
    for e in (-1, 1):
        for m in range(3):
            r = 12 + 22 * m
            k = max(4, round(math.tau * r / 26))
            for i in range(k):
                g = math.tau * i / k
                fill(w, h2 - f * 34 + b * (72 + r * math.sin(g)) + s * (62 * e + r * math.cos(g)), f, b * math.cos(g) - s * math.sin(g), (22, 11, math.tau * r / k * 0.9), W.BLUE if m < 2 else MOUSE, "a mouse", 446, 1130)
        fill(w, h2 + f * 44 + b * 30 + s * 46 * e, s * e + f * 0.4, b, (18, 12, 18), NET, "a mouse", 446, 1130)
        fill(w, h2 + f * 92 + s * 8 * e - b * 14, f, b, (13, 13, 32), W.BLUE, "its teeth", 446, 1130)
        for i in range(3):
            fill(w, c + f * (74 + 18 * i) + s * 44 * e + b * (30 - 70 * (i == 9)), s, f, (18, 18, 21), W.BLUE, "a mouse", 446, 1130)
            fill(w, h2 + f * (62 + 4 * i) + s * e * (50 + 34 * i) + b * (4 - 7 * i), f, s * e, (6, 9, 33), W.BLUE, "a mouse", 446, 1130)
    tube(w, [c - b * 176, c - b * 230 - f * 90, c - b * 180 - f * 210, c - b * 60 - f * 250], [14, 12, 10, 8], W.BLUE, "a mouse", 5, 28, None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "its teeth", "a mouse", "his face", "his paws", "one string", "his hair", "his tail", "a lion", "the ends", "a net")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mouse": eye([-620, 240, -1000], [-480, -60, -620], 88),
    "lion": eye([260, -160, -1130], [400, -320, -560], 84),
    "above": eye([-300, 1080, -300], [0, -160, 0], 106),
}
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Guestsfordinner", "cytoplasm": ("Tooth", "even"), "sky": "Giraffes"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Beetle", "Time", 4), ("Bee", "Mass", 3))]
HIVES = []
