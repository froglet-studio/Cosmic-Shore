"""He is playing the organ and there is a squid.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyaskedhimtostop"
SEED = 3213
NAME = "He Only Used the Black Ones"
DESCRIPTION = "They were in a submarine and it was not a whale. They had thought it was a whale and they had gone to shoot it. And they fell off, and they were standing on it, and it was made out of iron. And inside there was a library and there was a fountain with a big shell, and it had got carpets. And there was a window. It was a round window and it was as big as a garage door, and a lid slid back and there was all the sea with the light on. And he was called nobody. That is what it means. And he was never going to go home, ever, and he would not say why. And at night he played the organ. And he only played the black notes, and it was so sad, and you could hear it all through the pipes. And then there was a big squid, and it had got its arms down the hatch, and everybody had axes. And he cried after that one. And nobody has ever said to him do you want to come up and have your tea with us. I would have asked him."
SUBJECT = "Captain Nemo plays the organ aboard the Nautilus submarine, Twenty Thousand Leagues under the Sea, giant squid at the great round window"
ORIGIN = {
    "maker": "a man who is never going home",
    "today": "it is looking in at the window",
    "needs": "somebody to ask him up for his tea",
}
ORGAN, SQUID, SHIP = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for m, (r, z, s0) in enumerate(((470, -330, 60), (540, -290, 84), (610, -230, 60))):      # there was a round window
        n = round(math.tau * r / 72)
        for i in range(n):
            a = math.tau * i / n; v = P(math.cos(a), math.sin(a), 0)
            fill(w, v * r + Z * z, v * 0.5 * (m - 1) - Z, P(-math.sin(a), math.cos(a), 0), (s0, 44, 66), W.BLUE if m == 1 and i % 3 == 0 else SHIP, "it was a round window and it was as big as a garage door", 446, 1130)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12; v = P(math.cos(a), math.sin(a), 0)
        ball(v * 545 - Z * 352, 24, W.BLUE, "it was a round window and it was as big as a garage door", 10, 13)
    for e in (-1, 1):                                                        # and at night he played the organ
        for i in range(7):
            x = e * (700 + 54 * i); H = 640 - 90 * abs(i - 2); z = -190 + 34 * i
            top = min(H, math.sqrt(max(0, 1090 ** 2 - x * x - z * z)))
            for m in range(30):
                y = -470 + 56 * m
                if y > top: break
                p = P(x, y, z)
                if np.linalg.norm(p) < 1112: fill(w, p, -Z, UP, (44, 44, 54), W.BLUE if m in (2, 3) else ORGAN, "you could hear it all through the pipes", 446, 1130)
            for g in (-1, 1): fill(w, P(x + 13 * g, -350, z - 34), -Z, UP - X * 0.5 * g, (12.5, 14, 60), SHIP, "you could hear it all through the pipes", 446, 1130)
    for i in range(-5, 6):
        x = 88 * i; H = 1010 - 24 * abs(i) * 1.6; y0 = 665 - 9 * i * i * 0.6
        for m in range(8):
            p = P(x, y0 + 52 * m, -120)
            if p[1] < H and np.linalg.norm(p) < 1112 and math.hypot(x, p[1]) > 655: fill(w, p, -Z, UP, (66, 60, 50), W.BLUE if m == 1 else ORGAN, "you could hear it all through the pipes", 446, 1130)
    for r in range(3):                                                       # and he only played the black notes
        for i in range(-12, 13):
            p = P(34 * i, -640 + 50 * r, -500 + 60 * r)
            fill(w, p, UP - Z * 0.3, Z, (30, 18, 58), W.BLUE, "he only played the black notes", 446, 1130)
            if i % 7 not in (2, 6): fill(w, p + P(17, 24, 16), UP - Z * 0.3, Z, (16, 16, 36), ORGAN, "he only played the black notes", 446, 1130)
    for i in range(-7, 8):
        for m in range(4): fill(w, P(64 * i, -870 + 54 * m, -420), -Z, UP, (61, 36, 51), W.BLUE if i % 7 == 0 else ORGAN if (i + m) % 2 else SHIP, "he only played the black notes", 446, 1130)
    sit(w, P(0, -790, -690), W.unit(P(0.0, 0, 1)), W.BLUE, 2.0, ((0.95, 0.55), (0.9, 0.75)), "he was called nobody")
    for i in range(10): fill(w, P(-90 + 20 * i, -830, -690), UP, Z, (18, 40, 90), SHIP if i % 2 else W.BLUE, "he was called nobody", 446, 1130)
    for n, (a0, tw, r1, lift, k) in enumerate(((0.35, 1.3, 760, 330, 1.0), (1.05, -1.2, 820, 560, 0.95), (2.25, 1.0, 800, 520, 1.0), (2.95, -1.5, 780, 300, 1.0), (3.9, 0.9, 760, -330, 0.9), (5.4, -0.9, 760, -350, 0.95))):      # and then there was a big squid
        pts = []; rr = []
        for i in range(24):
            t = i / 23; a = a0 + 0.35 * tw * t * t; r = 430 + (r1 - 430) * min(1, 2.1 * t)
            z = 330 - 760 * math.sin(math.pi * 0.5 * min(1, 1.5 * t)) - 150 * max(0, t - 0.6)
            if t > 0.6: a += (t - 0.6) * 2.4 * (1 if tw > 0 else -1); r -= 420 * (t - 0.6) ** 1.5
            p = P(math.cos(a) * r, math.sin(a) * r, z); q = np.linalg.norm(p)
            pts.append(p * (min(1, 1040 / q) if q > 560 else 560 / q)); rr.append((74 - 50 * t) * k)
        tube(w, pts, rr, SQUID, "it had got its arms down the hatch", 9, 44, lambda t, g: W.BLUE if g in (0, 1) and int(t * 2) % 2 else SQUID)
    for q in W.fibonacci(190):                                                # and it was looking in
        if q[2] > -0.15:
            p = q * P(520, 520, 760) + Z * 60
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, q, Z - q * q[2] + X * 0.01, (78, 18, 88), W.BLUE if (round(q[2] * 9)) % 4 == 0 else SQUID, "there was a big squid", 446, 1130)
    for e in (-1, 1):
        for i in range(7): 
            p = P(e * (300 + 44 * i), 0, 760 + 0 * i)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X * e, (150 - 20 * i, 18, 42), SQUID, "there was a big squid", 446, 1130)
    for i in range(-13, 14):                                                 # and it had got carpets
        for kk in range(-13, 6):
            p = P(66 * i, -920, 66 * kk)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (62, 16, 62), W.BLUE if abs(i) % 4 == 0 else SHIP if (i + kk) % 2 else ORGAN, "it had got carpets", 446, 1130)
    for (x, z) in ((-400, -610), (410, -610)):                               # everybody had axes
        c = P(x, -880, z); man(w, c, UP, W.unit(P(-x, 0, 300)), SHIP, 1.35, ((0.3, 1.4), (0.5, 1.2)), 0.4, hat=W.BLUE, part="everybody had axes")
        rod(c + P(20, 200, -10), c + P(60, 400, -30), 16, W.BLUE, "everybody had axes", 40); fill(w, c + P(74, 392, -34), Z, UP, (70, 14, 50), SHIP, "everybody had axes", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was called nobody", "he only played the black notes", "everybody had axes", "limb", "it was a round window and it was as big as a garage door", "it had got its arms down the hatch", "you could hear it all through the pipes", "there was a big squid", "it had got carpets")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-420, -420, -1230], [0, -560, -400], 82),
    "arms": eye([940, 460, -720], [200, 60, -100], 94),
    "keys": eye([60, 20, -1290], [0, -420, -300], 92),
}
PARTS = {"nucleus": "Bagpiper", "membrane": "Whales", "cytoplasm": ("Concerto", "even"), "sky": "Portholes"}
FLORA = [
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Trilobite", "Charge", 4), ("Cotylorhiza", "Space", 4), ("Pagurus", "Mass", 4), ("Flyingfish", "Charge", 5), ("Haliclystus", "Time", 4))]
HIVES = []
