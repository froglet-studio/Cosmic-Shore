"""Who let the dog on? Ow! OW! Ref! Keep the clock going!
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "thedogbithislegandtheystayedup"
SEED = 4110
NAME = "They Bought the Dog a Steak and It Was a Very Big One"
DESCRIPTION = "It is a dog, he is a policeman, and he is called Bryn, and he is going to bite somebody. And there was a football match, and if they lost then they were out of everything, for ever. And they were losing. And it was nearly the end. And there was a man, he was the back one, and he ran to get the ball, right by the edge. And there was a policeman there with the dog. And the dog thought, he is running at my friend. And so he bit him, on the leg, up at the top. And everybody stopped. And they had to put a bandage on it, and it took four minutes. And the man with the whistle said, I will have to put those four minutes on the end. And in the four minutes they got a goal. It was in the very last one. And so they stayed in, and the other town went out, and it was only because of one tiny bit of a goal. And the man had seventeen stitches and he was cheering. And they all went to see the dog and they brought him a steak. And he did not know why. And he lived for a long time, and there is a picture of him in the pub."
SUBJECT = "Bryn the police dog bites a defender, Torquay United v Crewe Alexandra 1987, injury time equaliser"
ORIGIN = {
    "maker": "the leg, it has had seventeen stitches, thank you",
    "today": "woof, chomp, OW, wheep, four minutes, GOAL",
    "needs": "a longer lead, and a bigger steak",
}
DOG, PITCH, TEAM = W.TEAMS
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    # that is the dog, that is his mouth, it is wide open, the core is what he is going to bite, he is only being good
    PD = "that is the dog and he is only doing his job"; FY = -800
    for (s_, y0) in ((1, 150), (-1, -190)):
        for r in range(6):
            t = r / 5; rx, rz, y = 640 - 40 * t * t, 640, y0 + s_ * (230 * math.sin(t * 1.4))
            k = 26
            for n in range(k):
                a = math.radians(-196 + 212 * (n + 0.5) / k) if False else math.radians(168 + 204 * (n + 0.5) / k); sh = 1 - 0.55 * t * (0.5 if s_ > 0 else 1); q = P(math.cos(a) * rx * sh, y, math.sin(a) * rz * sh * 1.18 + 60)
                if 508 < np.linalg.norm(q) < 1090: fill(w, q, W.unit(P(math.cos(a), s_ * (0.3 + 1.4 * t), math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (70, 14, math.radians(204) / k * 690 * sh * 0.9), W.BLUE if r == 0 and n % 2 else DOG, PD, 446, 1130)
        for n in range(19): a = math.radians(176 + 188 * n / 18); [fill(w, P(math.cos(a) * 610, y0 - s_ * (34 + 52 * g), math.sin(a) * 610 * 1.18 + 60), P(math.cos(a), 0, math.sin(a)), UP, ((58 - 26 * g) * (1.5 if n in (6, 12) else 1), 26 - 9 * g, 50), W.BLUE, "those are his teeth and he cleans them", 446, 1130) for g in range(3 if n in (6, 12) else 2) if 508 < np.linalg.norm(P(math.cos(a) * 610, y0 - s_ * (34 + 52 * g), math.sin(a) * 610 * 1.18 + 60)) < 1085]
    ball(P(0, 380, -700), P(130, 84, 74), PITCH, PD, 38, 14); [ball(P(e * 270, 620, -330), P(76, 80, 50), W.BLUE, PD, 28, 13) for e in (-1, 1)]; [ball(P(e * 258, 610, -382), P(32, 36, 18), PITCH, PD, 12, 11) for e in (-1, 1)]
    for e in (-1, 1): [fill(w, P(e * (430 + 40 * g), 760 + 92 * g - 0 * g, -60), W.unit(P(0, 0, -1)), W.unit(P(e * 0.4, 1, 0)), (190 - 56 * g, 22, 86), W.BLUE if g == 1 else DOG, "and those are his ears and they are listening for the whistle", 446, 1130) for g in range(3) if np.linalg.norm(P(e * (430 + 40 * g), 760 + 92 * g, -60)) < 1085]; [fill(w, P(e * (240 + 84 * g), 430 + 60 * g - 0, 30 + 100 * h_), W.unit(P(e * 0.4, 1, -0.2)), Z, (100, 14, 94), DOG if (g + h_) % 4 else W.BLUE, PD, 446, 1130) for g in range(4) for h_ in range(4) if 508 < np.linalg.norm(P(e * (240 + 84 * g), 430 + 60 * g, 30 + 100 * h_)) < 1085]
    # that is the man, he only wanted the ball, and that is the policeman, and that is the one with the whistle, he is counting
    PM = "that is the man and he only wanted the ball"; c = P(-60, FY + 20, -770); f = W.unit(P(0.85, 0, -0.3)); up = W.unit(UP + f * 0.3); man(w, c, up, f, TEAM, 1.7, ((1.0, 2.4), (0.8, 2.6)), 0.9, part=PM); hd(c + up * 333, 47, W.unit(f - Z * 0.4), W.BLUE, PITCH, PM, False); ball(P(250, FY + 60, -790), P(48, 48, 48), W.BLUE, PM, 19, 13)
    PP = "that is the policeman and he is saying sorry"; c = P(-420, FY + 14, -690); f = W.unit(P(0.8, 0, -0.4)); man(w, c, UP, f, PITCH, 1.8, ((0.9, 1.5), (0.8, 1.2)), 0.1, part=PP); hd(c + UP * 353, 49, f, W.BLUE, PITCH, PP, False); [fill(w, c + UP * (410 + 44 * g), UP, X, (96 - 26 * g, 40, 96 - 26 * g), W.BLUE if g == 1 else PITCH, PP, 446, 1130) for g in range(3)]
    PW = "and that is the one with the whistle and it is four minutes"; c = P(440, FY + 14, -660); f = W.unit(P(-0.7, 0, -0.5)); man(w, c, UP, f, DOG, 1.7, ((0.9, 1.9), (0.8, 2.9)), 0.0, part=PW); hd(c + UP * 333, 47, f, W.BLUE, PITCH, PW, False); [fill(w, c + UP * (470 + 70 * (g // 2)) + X * (g % 2 - 0.5) * 80, -Z, UP, (68, 14, 64), W.BLUE if g % 3 == 0 else TEAM, PW, 446, 1130) for g in range(4)]
    for e in (-1, 1): [fill(w, P(e * 230, FY + 50 + 80 * g, 760), Z, UP, (30, 30, 76), W.BLUE, "that is the goal and it was only a tiny bit of one", 446, 1130) for g in range(5)]
    [fill(w, P((g - 2.5) * 88, FY + 440, 760), Z, X, (30, 30, 82), W.BLUE if g % 2 else TEAM, "that is the goal and it was only a tiny bit of one", 446, 1130) for g in range(6)]

    for i in range(16):
        a = math.radians(14 + (166 - (14)) * i / max(1, 16 - 1)); c = P(math.cos(a) * 860, FY + 10, math.sin(a) * 860); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TEAM, PITCH, TEAM)[i % len((TEAM, PITCH, TEAM))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.35, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="and those are all the people and they are crying and cheering"); hd(c + UP * 1.35 * 196, 27 * 1.35, W.unit(f + UP * 0.3), W.BLUE, (TEAM, PITCH, TEAM)[(i + 1) % len((TEAM, PITCH, TEAM))], "and those are all the people and they are crying and cheering", i % 3 == 0)

    floors.lay(w, "herringbone", FY - 6, "stones", TEAM, PITCH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the dog and he is only doing his job", "those are his teeth and he cleans them", "that is the man and he only wanted the ball")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dog": eye([-60, 160, -1950], [0, 80, 0], 90),
    "man": eye([-60, -350, -1950], [-40, -600, -740], 50),
    "mouth": eye([-900, 250, -1600], [0, 0, -200], 56),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Compasses", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Space", 2), ("StickInsect", "Time", 2), ("Hylobates", "Charge", 4), ("Lepas", "Mass", 4), ("Phyllosoma", "Time", 4))]
HIVES = []
