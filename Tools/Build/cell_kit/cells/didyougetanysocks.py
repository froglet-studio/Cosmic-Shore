"""It is a cat and it is looking in at your window.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "didyougetanysocks"
SEED = 3265
NAME = "It Wants to Know if You Got Any Socks"
DESCRIPTION = "In Iceland there are thirteen of them, and they come down from the mountain one at a time, one every night. And one of them licks the spoons, and one of them slams the doors, all night, and one of them just looks in at the window. One steals the sausages. One has got stiff legs and he bothers the sheep. And their mum is a troll. And their mum has got a cat. And it is bigger than your house. It is black, and it has got eyes like lamps and big sharp whiskers, and it walks about in the snow on Christmas Eve, and it looks in at all of the windows to see what everybody got. And if you got something new to wear, that is all right. It goes to the next one. It can be anything. It can be socks. And if you did not get anything new to wear it eats your dinner. And then it eats you. So everybody has to finish the wool before Christmas, that was the idea. And that is why, when somebody gives you socks, you should say thank you, and mean it, and hold them up where it can see."
SUBJECT = "The Yule Cat, Jolakotturinn, of Iceland: the house-high black Christmas cat peering at farmhouse windows in the snow and eating anyone without new clothes, with the ogress Gryla and the thirteen Yule Lads: Spoon Licker, Door Slammer, Window Peeper, Sausage Swiper"
ORIGIN = {
    "maker": "a lady who was a troll, and her thirteen boys",
    "today": "it has got as far as the next farm",
    "needs": "one new sock",
}
SNOW, CAT, LAMP = W.TEAMS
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
    for i in range(-7, 8):                                                   # it looks in at all of the windows
        for m in range(11):
            x, y = 66 * i, -470 + 66 * m
            if abs(y) > 480 or abs(x) > 480: continue
            for z in (470,): fill(w, P(x, y, z), Z, UP, (63, 24, 63), W.BLUE if (i + m) % 6 == 0 else SNOW if m % 2 else LAMP, "it looks in at all of the windows", 446, 1130)
            for g in (-1, 1): fill(w, P(g * 490, y, x), X * g, UP, (63, 24, 63), W.BLUE if (i + 2 * m) % 7 == 0 else SNOW if m % 2 else LAMP, "it looks in at all of the windows", 446, 1130)
    for i in range(30):                                                      # a window
        t = i / 30; k = int(t * 4); u = (t * 4 - k) * 2 - 1; p = [P(u, 1, 0), P(1, -u, 0), P(-u, -1, 0), P(-1, u, 0)][k] * 430; fill(w, p - Z * 420, -Z, P(1, 0, 0) if k % 2 == 0 else UP, (74, 44, 110), W.BLUE if i % 3 == 0 else LAMP, "it looks in at all of the windows", 446, 1130)
        fill(w, p * 1.20 - Z * 380, -Z, P(1, 0, 0) if k % 2 == 0 else UP, (76, 30, 134), SNOW if i % 4 else W.BLUE, "it looks in at all of the windows", 446, 1130)
    for m in range(9): [fill(w, P(g * (590 - 66 * m), 440 + 40 * m, z), UP + X * g * 0.6, X * -g + UP * 0.6, (100, 34, 74), W.BLUE if m % 3 == 2 else SNOW, "there is snow on all of the roofs", 446, 1130) for g in (-1, 1) for z in range(-380, 481, 106)]
    bk = [P(560, -900, 60), P(790, -560, 60), P(860, -100, 40), P(700, 480, 40), P(330, 850, 20), P(-150, 930, 0), P(-560, 760, -60), P(-740, 480, -160)]      # and it is bigger than your house
    tube(w, bk, [150, 190, 170, 150, 140, 136, 130, 120], CAT, "their mum has got a cat and it is bigger than your house", 19, 62, lambda t, g: W.BLUE if (g * 5 + int(t * 34)) % 17 == 0 else CAT)
    h = P(-690, 210, -330); f = W.unit(P(0.62, -0.12, -0.78)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)      # it has got eyes like lamps
    for q in W.fibonacci(230): p = h + s * q[0] * 214 + u * q[1] * 176 + f * q[2] * 170; fill(w, p, W.unit(s * q[0] / 214 + u * q[1] / 176 + f * q[2] / 170), W.unit(np.cross(q[0] * s + q[1] * u + q[2] * f, s) + 0.01), (52, 20, 52), CAT, "it has got eyes like lamps", 446, 1130)
    for g in (-1, 1):
        e = h + s * g * 92 + u * 36 + f * 150
        for r in range(3): [fill(w, e + (s * math.cos(b) + u * math.sin(b) * 0.8) * (16 + 23 * r) + f * (14 - 4 * r), f + s * g * 0.2, s * math.cos(b) + u * math.sin(b), (math.tau * (16 + 23 * r) / (5 + 4 * r) * 0.94, 24, 21), W.BLUE if r == 2 else LAMP, "it has got eyes like lamps", 446, 1130) for b in [math.tau * j / (5 + 4 * r) for j in range(5 + 4 * r)]]
        fill(w, e + f * 32, f, u, (13, 20, 62), CAT, "it has got eyes like lamps", 446, 1130)
        for m in range(5): [fill(w, h + s * (g * (120 + 8 * m) + 40 * k * (1 - m / 5)) + u * (150 + 44 * m) + f * 20, f, u + s * g * 0.2, (40 * (1 - m / 6.5), 22, 42), SNOW if k == 0 and m < 3 else CAT, "it has got eyes like lamps", 446, 1130) for k in (-1, 0, 1)]
        for j in range(3):
            d = W.unit(s * g + u * (0.22 - 0.24 * j) + f * 0.25); [fill(w, h + s * g * 70 - u * (44 + 17 * j) + f * 160 + d * (40 + 42 * m) - UP * 0.9 * m * m, u, d, (13, 13, 40), W.BLUE, "and big sharp whiskers", 446, 1130) for m in range(7)]
        ball(h + s * g * 44 - u * 66 + f * 160, (52, 40, 44), CAT, "it has got eyes like lamps", 26, 13)
        [fill(w, h + s * g * 34 - u * (112 + 32 * m) + f * 164, f, u, (22 - 9 * m, 17, 30), W.BLUE, "and then it eats you", 446, 1130) for m in range(2)]
    fill(w, h - u * 26 + f * 196, f, u, (40, 26, 30), LAMP, "it has got eyes like lamps", 446, 1130)
    for (a0, a1, a2) in ((P(-700, 60, -160), P(-760, -330, -230), P(-640, -700, -330)), (P(-560, 700, -100), P(-150, 640, -430), P(230, 560, -480))): tube(w, [a0, a1, a2], [110, 92, 84], CAT, "it walks about in the snow", 13, 54, lambda t, g: W.BLUE if g % 8 == 0 else CAT); [fill(w, a2 + P(34 * k, -36, -76), -Z, UP, (28, 40, 54), W.BLUE if k else CAT, "it walks about in the snow", 446, 1130) for k in (-2, -1, 0, 1, 2)]
    tl = [P(640, -860, 60), P(560, -900, -330), P(330, -840, -640), P(0, -790, -760), P(-260, -700, -760), P(-330, -590, -700)]; tube(w, tl, [100, 88, 76, 66, 54, 36], CAT, "it walks about in the snow", 12, 52, lambda t, g: W.BLUE if t > 0.86 or g % 7 == 0 else CAT)
    for n in range(13):                                                      # there are thirteen of them and they come down one at a time
        a = -math.pi / 2 + 0.34 + 0.41 * n; R = 760 if n < 9 else 700; c = P(math.cos(a) * R, -800 + 6 * n, math.sin(a) * R)
        if n in (11, 12) or c[2] < -500 and c[0] < 330: c = P(440 + 90 * (n % 3), -700, -520)
        man(w, c, UP, W.unit(P(-c[0], 0, -c[2])), (SNOW, LAMP)[n % 2], 0.95 + 0.1 * (n % 3), ((0.9, 1.2), (0.4, 0.8)) if n % 3 else ((1.4, 0.6), (1.2, 0.7)), 0.2, hat=LAMP if n % 2 == 0 else SNOW, part="there are thirteen of them")
        if n % 3 == 0: d = W.unit(P(-c[0], 260, -c[2])); rod(c + UP * 170, c + UP * 170 + d * 150, 13, W.BLUE, "one of them licks the spoons", 40); ball(c + UP * 170 + d * 172, (24, 30, 24), W.BLUE, "one of them licks the spoons", 15, 13)
    for i in range(23):                                                      # it can be socks
        t = i / 22; x = -330 + 660 * t; y = 640 - 84 * math.sin(math.pi * t) * -1; p = P(560 * math.cos(0.4 + 2.3 * t) , -500 - 60 * math.sin(math.pi * t), -500 - 40 * math.sin(math.pi * t)); fill(w, p, UP, P(-math.sin(0.4 + 2.3 * t), -0.1 * math.cos(math.pi * t), 0), (13, 13, 50), W.BLUE, "it can be anything, it can be socks", 446, 1130)
        if i % 3 == 1: dm = LAMP if i % 2 else SNOW; [fill(w, p - UP * (30 + 34 * m), -Z, UP, (34, 24, 32), W.BLUE if m == 0 else dm, "it can be anything, it can be socks", 446, 1130) for m in range(3)]; [fill(w, p - UP * 110 + X * (12 + 28 * m), -Z, X, (32, 24, 27), dm if m < 1 else W.BLUE, "it can be anything, it can be socks", 446, 1130) for m in range(2)]
    for i in range(-15, 16):
        for k in range(-15, 16):
            p = P(68 * i, -900 + 24 * math.sin(i * 0.6) * math.cos(k * 0.5), 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP + X * 0.12 * math.cos(i * 0.6), X, (64, 18, 64), W.BLUE if (i * 2 + k) % 5 == 0 else SNOW, "it walks about in the snow", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it has got eyes like lamps", "and then it eats you", "and big sharp whiskers", "one of them licks the spoons", "it can be anything, it can be socks", "there are thirteen of them", "limb", "their mum has got a cat and it is bigger than your house", "it looks in at all of the windows", "there is snow on all of the roofs", "it walks about in the snow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-460, 330, -1240], [-420, 160, 0], 82),
    "lads": eye([780, -480, -1000], [200, -480, -200], 84),
    "back": eye([-420, 460, 1120], [0, 0, 0], 94),
}
PARTS = {"nucleus": "Hearts", "membrane": "Somebodythere", "cytoplasm": ("Sock", "even"), "sky": "Notafool"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Wolf", "Charge", 2), ("Poodle", "Mass", 4), ("Goose", "Time", 4), ("Musca", "Space", 4))]
HIVES = []
