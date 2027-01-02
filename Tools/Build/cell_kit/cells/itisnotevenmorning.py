"""She is upstairs and he is not meant to be here.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisnotevenmorning"
SEED = 3225
NAME = "She Said It Was Not a Lark"
DESCRIPTION = "There was a party and he was not invited, and he went. He had a mask on. And he saw her, and afterwards he did not go home, he climbed over the wall into the garden, and her family would have killed him, they really would. And there was a light, and it was her, and she was on the balcony and she was talking to herself. And she was saying his name. And he was stood right there underneath. And he did not know if he should say something. And then he said something, and she nearly fell off. And they talked all night, and she kept going in and coming out again. And then it was getting light and there was a bird. And he said, that is a lark, it is morning, I have got to go. And she said, it is not, it is a nightingale, it is still night. And she knew that it was a lark. And it was only four days. That is all of it, they met on Sunday. And there was a letter that would have made it all right, and the man could not deliver it because somebody in the house was poorly."
SUBJECT = "Romeo and Juliet, the balcony, orchard wall, moonlit garden in Verona, the lark and the nightingale, undelivered letter"
ORIGIN = {
    "maker": "a party that he was not asked to",
    "today": "it is getting light and they are not saying so",
    "needs": "it to be a nightingale",
}
HIM, HER, NIGHT = W.TEAMS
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
    def face(e, dm):                                                         # and they talked all night
        prof = [(620, 640, 0), (470, 610, 1), (400, 500, 2), (372, 400, 2), (380, 330, 2), (350, 290, 3), (300, 215, 3), (262, 140, 3), (300, 96, 3), (356, 74, 2), (330, 36, 4), (346, 0, 4), (326, -40, 4), (366, -82, 2), (352, -140, 2), (392, -212, 2), (500, -260, 1), (600, -290, 0)]
        for (x0, y0, k0), (x1, y1, k1) in zip(prof, prof[1:]):
            L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / 46))
            for j in range(n):
                t = (j + 0.5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; d = P(e * (x1 - x0), y1 - y0, 0); nn = np.cross(d, Z); nn = W.unit(nn) * (1 if nn[0] * -e > 0 else -1)
                for g in range(-3, 4):
                    zz = 58 * g; back = (abs(g) / 3) ** 2 * (110 if k0 != 3 else 230); p = P(e * (x + 212 + back), y, zz - 120)
                    if k0 in (3,) and abs(g) > 1: continue
                    if k0 == 4 and abs(g) > 2: continue
                    if 470 < np.linalg.norm(p) < 1112: fill(w, p, nn + Z * 0.28 * g, d, (56, 30, L / n * 0.95), NIGHT if k0 == 4 else W.BLUE if g == 0 or k0 == 3 else dm, "they talked all night", 446, 1130)
        for q in W.fibonacci(150):
            if q[0] * e > -0.25:
                p = P(e * 800, 260, -40) + q * P(270, 380, 300)
                if 480 < np.linalg.norm(p) < 1112: fill(w, p, q, UP - q * q[1], (62, 18, 66), W.BLUE if (round(q[1] * 7 + q[2] * 3)) % 4 == 0 else dm, "she had got her hair down" if e > 0 else "he had a mask on", 446, 1130)
        for g in (-1, 1):
            ec = P(e * 690, 268, -120 + g * 190)
            for i in range(6): t = i / 5; fill(w, ec + P(e * (-66 + 120 * t), 30 * math.sin(math.pi * t) * (1 if e < 0 else -1), g * 24), Z * g, X, (22, 26, 26), NIGHT, "he did not know if he should say something", 446, 1130)
            for i in range(5): fill(w, ec + P(e * (-60 + 30 * i), 90 - 5 * i, g * 24), Z * g, X, (22, 26, 30), dm, "he did not know if he should say something", 446, 1130)
        tube(w, [P(e * 800, -230, -60), P(e * 830, -420, -40)], [150, 170], W.BLUE, "they talked all night", 12, 56, lambda t, k: dm if k % 4 == 0 else W.BLUE)
    face(-1, HIM); face(1, HER)
    for s0 in range(7):                                                      # her hair
        pts = [P(690 + 40 * s0 * 0.6, 560 - 50 * s0 * 0.4, -230 + 96 * s0 * 0.8), P(960 - 10 * s0, 340, -250 + 80 * s0), P(930, 20, -300 + 84 * s0), P(960 - 10 * abs(s0 - 3), -280, -260 + 70 * s0), P(820, -520, -330 + 70 * s0)]
        pts = [p * min(1, 1040 / np.linalg.norm(p)) for p in pts]; tube(w, pts, [40, 46, 44, 40, 20], HER, "she had got her hair down", 7, 46, lambda t, g: W.BLUE if g == s0 % 7 else HER)
    for i in range(11):                                                      # he had a mask on
        for m in range(2): 
            t = i / 10; p = P(-640 - 260 * t, 380 + 40 * m + 50 * t, -120 - 300 * math.sin(math.pi * (0.1 + 0.55 * t))); fill(w, p, W.unit(P(0.2 - t, 0, -1)), X, (38, 18, 30), NIGHT if m else W.BLUE, "he had a mask on", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i in range(9):                                                       # and a hat with a feather
        p = P(-760 - 24 * i, 700 + 26 * i - 3 * i * i, -120 + 26 * i)
        if np.linalg.norm(p) < 1112: fill(w, p, Z, X * -1 + UP * (0.9 - 0.25 * i), (46 - 3 * i, 13, 38), W.BLUE if i % 2 else HIM, "he had a mask on", 446, 1130)
    bl = P(120, -640, -360)                                                   # there was a light, and it was her, and she was on the balcony
    for i in range(-6, 7):
        a = -math.pi / 2 + i * 0.2; v = P(math.cos(a), 0, math.sin(a))
        for m in range(3): fill(w, bl + v * (70 + 60 * m), UP, v, (0.2 * (70 + 60 * m) * 0.95 + 2, 30, 56), W.BLUE if i % 3 == 0 else NIGHT, "she was on the balcony", 446, 1130)
        fill(w, bl + v * 200 + UP * 50, v, UP, (20, 20, 74), W.BLUE, "she was on the balcony", 446, 1130); fill(w, bl + v * 200 + UP * 100, UP, v, (44, 22, 40), HER, "she was on the balcony", 446, 1130)
    for m in range(4):
        for i in range(-2, 3): fill(w, bl + P(34 * i * (1 - 0.18 * m), -44 - 44 * m, -40 + 20 * m), -Z, UP, (32, 90 - 16 * m, 42), W.BLUE if (i + m) % 2 else NIGHT, "she was on the balcony", 446, 1130)
    man(w, bl + UP * 18 + P(0, 0, -70), UP, W.unit(P(-0.5, 0, -0.8)), W.BLUE, 1.35, ((0.5, 1.0), (0.6, 1.3)), 0.1, hat=HER, part="there was a light and it was her")
    for m in range(3):
        for i in range(10): a = math.tau * i / 10; r = 42 + 14 * m; fill(w, bl + P(math.cos(a) * r, 140 - 46 * m, -70 + math.sin(a) * r), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * r / 10 * 0.9, 13, 44), HER if i % 3 else W.BLUE, "there was a light and it was her", 446, 1130)
    c = P(-300, -880, -560); f = W.unit(P(0.8, 0, 0.3)); man(w, c, UP, f, HIM, 1.45, ((0.8, 1.3), (0.6, 1.1)), 0.25, hat=NIGHT, part="he was stood right there underneath")
    for i in range(-13, 14):                                                 # he climbed over the wall into the garden
        a = -math.pi / 2 + i * 0.098 
        if abs(i) < 6: continue
        for m in range(5):
            R = 860; p = P(math.cos(a) * R, -880 + 48 * m, math.sin(a) * R); p = p * min(1, 1090 / np.linalg.norm(p)); fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (80, 34, 45), W.BLUE if m == 4 or (i + 2 * m) % 6 == 0 else NIGHT, "he climbed over the wall into the garden", 446, 1130)
    for (x, y, dm, up2) in ((-40, 640, HIM, 1), (150, 720, HER, 0)):          # that is a lark, it is a nightingale
        c = P(x, y, -200 if up2 else -260); f = W.unit(P(0.4 if up2 else -0.7, 0.5 * up2, -0.5)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
        ball(c, (40, 38, 56), dm, "there was a bird", 22, 13, lambda q: W.BLUE if q[1] < -0.3 else dm); ball(c + f * 62 + u * 26, 30, dm, "there was a bird", 13, 13); fill(w, c + f * 102 + u * 24, u, f, (14, 13, 32), NIGHT, "there was a bird", 446, 1130)
        for g in (-1, 1):
            for j in range(4): fill(w, c + s * g * (48 + 36 * j) + u * (14 + 22 * j) * (1 if up2 else -0.5) - f * 10 * j, u, -f + s * g * 0.6, (34, 13, 62 - 6 * j), W.BLUE if j == 2 else dm, "there was a bird", 446, 1130)
        for j in range(3): fill(w, c - f * (76 + 36 * j), u, f, (26, 13, 35), dm, "there was a bird", 446, 1130)
    for i in range(-14, 15):
        for kk in range(-14, 13):
            p = P(66 * i, -925, 66 * kk)
            if np.linalg.norm(p) < 1112 and (i * 3 + kk) % 5: fill(w, p, UP, X, (62, 14, 62), W.BLUE if (i + kk) % 4 == 0 else NIGHT if i % 2 else HIM if i < 0 else HER, "into the garden", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a light and it was her", "he was stood right there underneath", "there was a bird", "he did not know if he should say something", "he had a mask on", "limb", "they talked all night", "she had got her hair down", "she was on the balcony", "he climbed over the wall into the garden", "into the garden")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "balcony": eye([260, -420, -1290], [40, -540, -200], 80),
    "him": eye([-60, 160, -1300], [-420, 160, 0], 86),
    "birds": eye([420, 820, -900], [40, 460, -60], 92),
}
PARTS = {"nucleus": "Cupid", "membrane": "Trellis", "cytoplasm": ("Rose", "even"), "sky": "Window"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MorningGlory", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("StarMole", "Time", 4), ("SeaAngel", "Space", 4), ("Whale", "Mass", 2), ("Opabinia", "Charge", 4), ("Anglerfish", "Charge", 2))]
HIVES = []
