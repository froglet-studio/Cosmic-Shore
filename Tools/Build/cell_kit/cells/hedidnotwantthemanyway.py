"""It is a fox and he is jumping, and they are up there.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hedidnotwantthemanyway"
SEED = 3096
NAME = "They Were Probably Green"
DESCRIPTION = "He jumps, and he does not get them. And he goes back for a run. And he can smell them. They are purple, and they have got that dusty stuff on, and there is one that is so full that it has split. And he jumps, and his teeth go clack. And he does it until he is hot. And then he sits down. And he looks all round to see if there was anybody. And he says, they are sour anyway. And he walks off with his nose up. And that is where it comes from, when you say sour grapes! And I did it about the party. I said that it would be a rubbish one. And they have done it with children, and it is true. You give them two things that they like just the same, and they have to pick. And after that they do not like the other one. They really do not. It goes off, in your head. And a monkey did it as well, with sweets, and one that had been ill and could not remember which he picked, and he did it too. So it is not a fib. It is a kind thing that your head does so that you can go home. And I like it that he checked first if there was anybody looking. But there was. There was the man who wrote it down."
SUBJECT = "The Fox and the Grapes, Aesop, sour grapes, cognitive dissonance, rationalisation"
ORIGIN = {
    "maker": "a vine, a long way up",
    "today": "he goes back for a run",
    "needs": "to be sour",
}
VINE, GRAPE, FOX = W.TEAMS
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
    def ball(c, r, n, dom, part, hi=True):
        for q in W.fibonacci(n):
            s = 3.45 * r / math.sqrt(n)
            fill(w, c + q * r, q, W.tangent_pair(q)[0], (s, 12, s), W.BLUE if hi and q @ W.unit(P(-0.5, 0.6, -0.6)) > 0.82 else dom, part, 446, 1130)
    k = 0                                                                    # they are purple, and one is so full that it has split
    for j, (y, R, n) in enumerate(((430, 420, 9), (300, 560, 12), (150, 610, 13), (0, 600, 13), (-150, 560, 12), (-300, 470, 9), (-430, 330, 7), (-560, 180, 4), (-670, 0, 1))):
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(R * math.cos(g), y, R * math.sin(g))
            k += 1
            if g > math.pi and abs(o[0]) < 330 and -230 < y < 360:           # there is a gap, and you can see in
                continue
            split = j == 4 and i == 8
            ball(o, 118 + 10 * math.sin(k * 2.7), 40, VINE if split else GRAPE, "some grapes")
    for i in range(13):                                                      # and they are up there
        u = i / 12
        fill(w, P(70 * math.sin(3 * u), 520 + 36 * i, 40 * math.sin(4 * u)), X, UP + X * 0.4 * math.cos(3 * u), (42 - u * 6, 42 - u * 6, 37), VINE, "a vine", 446, 1130)
    tube(w, [P(-920, 460, 140), P(-560, 740, 60), P(-60, 880, 20), P(480, 770, 40), P(860, 520, -120)], [40, 44, 48, 42, 30], VINE, "a vine", 8, 48, lambda t, g: W.BLUE if g < 0.8 else VINE)
    for m, (c, n, s) in enumerate(((P(-560, 600, -330), P(-0.3, 0.45, -0.84), 1.25), (P(420, 640, -330), P(0.35, 0.5, -0.8), 1.35), (P(760, 330, -260), P(0.6, 0.2, -0.75), 1.0), (P(-820, 250, 60), P(-0.85, 0.2, -0.4), 1.0), (P(60, 700, 420), P(0, 0.6, 0.8), 1.3))):
        n = W.unit(n)
        a = W.unit(np.cross(UP, n))
        b = np.cross(n, a)
        for i in range(-6, 7):
            for j in range(-6, 7):
                x, y = 36 * i, 36 * j
                th = math.atan2(x, y + 1e-6)
                lim = 205 * (0.70 + 0.30 * abs(math.cos(2.5 * th)) ** 0.7)
                if math.hypot(x, y) > lim or (y < -100 and abs(x) < 30):
                    continue
                vein = abs(math.sin(2.5 * th)) < 0.16
                fill(w, c + (a * x + b * -y) * s - n * 0.0011 * (x * x + y * y), n, b, (33 * s, 12, 33 * s), W.BLUE if vein else VINE, "some leaves", 446, 1130)
    for (x, y, z, r) in ((620, 560, -480, 26), (-330, 720, -430, 24), (-760, 60, -380, 22)):         # with curly bits
        for i in range(26):
            a = 0.5 * i
            rr = r + 1.6 * i
            q = P(x + rr * math.cos(a), y - 9 * i, z + rr * math.sin(a))
            fill(w, q, P(math.cos(a), 0, math.sin(a)), P(-math.sin(a), -0.4, math.cos(a)), (9, 9, rr * 0.47), VINE, "a vine", 446, 1130)
    pts = [P(-640, -760, -420), P(-520, -620, -520), P(-380, -440, -610), P(-250, -270, -690), P(-190, -140, -720)]          # he jumps, and he does not get them
    tube(w, pts, [96, 104, 100, 98, 74], FOX, "a fox", 15, 46, lambda t, g: W.BLUE if 3.6 < g < 5.4 and t > 0.8 else FOX)
    d = W.unit(P(0.55, 0.78, -0.12))
    s = W.unit(np.cross(d, -Z))
    s = Z * -1 - d * (-Z @ d)
    s = W.unit(s)
    u = np.cross(s, d)
    if u[1] < 0:
        u = -u
    h = pts[-1] + d * 40
    for q in W.fibonacci(90):
        fill(w, h + (d * q[0] * 104 + u * q[1] * 84 + s * q[2] * 88), d * q[0] + u * q[1] + s * q[2], d, (32, 13, 32), W.BLUE if q[1] < -0.35 else FOX, "his face", 446, 1130)
    for e in (-1, 1):
        dd = W.unit(d + u * 0.42 * e)
        for m in range(6):
            wd = 50 - 6 * m
            for i in (-1, 0, 1):
                fill(w, h + dd * (92 + 27 * m) + s * i * wd * 0.62, u * e + s * 0.5 * i, dd, (wd * 0.62, 17, 25), FOX if e > 0 else W.BLUE, "his face", 446, 1130)
            if m in (2, 4):
                for i in (-1, 1):
                    fill(w, h + dd * (92 + 27 * m) + s * i * wd * 0.6 - u * 20 * e, s, u, (10, 10, 26), W.BLUE, "his teeth", 446, 1130)
        for m in range(4):                                                   # ears back
            fill(w, h - d * (46 + 28 * m) + s * e * (48 + 6 * m) + u * (66 + 18 * m), s, d - u * 0.6, (58 - 13 * m, 16, 30), FOX if m < 3 else GRAPE, "his face", 446, 1130)
        n = W.unit(d * 0.45 + s * e * 0.75 + u * 0.45)
        for m in range(2):
            fill(w, h + n * (96 + 11 * m), n, d, ((26, 13)[m], 10, (38, 14)[m]), (W.BLUE, GRAPE)[m], "his face", 446, 1130)
        a = pts[3] + s * 70 * e                                              # and his feet
        tube(w, [a, a + P(120, 40, 0) + s * 20 * e, a + P(210, 160 + 40 * e, 0) + s * 20 * e], [34, 28, 24], FOX, "his feet", 7, 34, lambda t, g: GRAPE if t > 1.4 else FOX)
        b = pts[1] + s * 74 * e
        tube(w, [b, b + P(-30, -120, 0) + s * 20 * e, b + P(-170, -150 - 30 * e, 0) + s * 24 * e, b + P(-200, -250 - 20 * e, 10)], [54, 40, 28, 24], FOX, "his feet", 8, 34, lambda t, g: GRAPE if t > 2.1 else FOX)
    ball(h + W.unit(d + u * 0.42) * 252, 21, 12, GRAPE, "his face", False)
    tube(w, [pts[0], P(-790, -700, -330), P(-900, -520, -240), P(-930, -330, -200)], [50, 84, 92, 36], FOX, "his tail", 12, 44, lambda t, g: W.BLUE if t > 2.3 else FOX)
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, z = 56 * i + (28 if j % 2 else 0), 56 * j
            q = P(x, -905 + 16 * math.sin(i * 0.9) + 0.0 * j, z)
            if np.linalg.norm(q) > 1095:
                continue
            fill(w, q, UP, X, (53, 10, 53), W.BLUE if (i + j) % 3 else VINE, "the ground", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his teeth", "his face", "his feet", "his tail", "a fox", "some leaves", "a vine", "some grapes", "the ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "fox": eye([-200, -200, -1165], [-300, -330, -640], 88),
    "leaves": eye([620, 760, -640], [0, 160, 0], 104),
    "back": eye([-400, 300, 1040], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Husk", "membrane": "Grapes", "cytoplasm": ("Warren", "even"), "sky": "Sunburst"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Ladybird", "Mass", 3), ("Swift", "Space", 4))]
HIVES = []
