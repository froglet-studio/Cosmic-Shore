"""It is a foot and you will have to stand back.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theylefthimbecauseofthesmell"
SEED = 3373
NAME = "They Did Say Sorry When They Came Back"
DESCRIPTION = "They were all going to a war and they stopped on an island for a minute. And he trod on a snake. And it was only a little one. But it did not get better, and it went green, and it smelt so bad. And he shouted all night. And nobody could say their prayers. And they had a meeting on the boat, and it was a very small boat. And they said, he is asleep, let us just go. And they left him a blanket and a bit of food. And when he woke up he could see the sails. And he had not got anybody. He had got a cave with two doors, and he had got a bow, and it was a special one, it used to be a very strong man's and it never missed. So he had birds for his tea. And he used to have to crawl to get them. And it was ten years. And they had not won the war yet. And they asked somebody who knew about things, and he said, you will never win it without that bow. And they all went a bit quiet. And one of them said, well, who is going to ask him. And they sent a nice boy that he had not met. And he was so pleased to see somebody that he told him everything, and he said, hold this for me while I have a sleep. And he gave it to him. And the boy stood there and he held it. And there was a man behind a rock who was going, come on. And the boy said, I feel sick. And it was not the foot."
SUBJECT = "Philoctetes by Sophocles: the archer with the snake bitten festering foot abandoned on Lemnos, the bow of Heracles, Odysseus and Neoptolemus, the Trojan War."
ORIGIN = {
    "maker": "a snake, and it was only a little one",
    "today": "it is worse at night",
    "needs": "somebody to talk to",
}
FOOT, SMELL, BOW = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    sec = [(620, 150, 170), (520, 214, 215), (380, 250, 235), (200, 250, 250), (0, 226, 262), (-200, 190, 270), (-400, 150, 272), (-590, 118, 262)]      # it is a foot
    fl = -900
    for (x0, h0, w0), (x1, h1, w1) in zip(sec, sec[1:]):
        for m in range(3):
            t = (m + 0.5) / 3; x = x0 + (x1 - x0) * t; H = h0 + (h1 - h0) * t; WW = w0 + (w1 - w0) * t; k = 20
            for i in range(k):
                a = math.tau * i / k; c, sn = math.cos(a), math.sin(a); p = P(x, fl + H + sn * H * (1 if sn > 0 else 0.92), -120 + c * WW * abs(1) * (1 - 0.15 * max(0, sn))); fill(w, p, P(0.1, sn * WW / H, c), X, (math.tau * (H + WW) / 2 / k * 0.93, 10, 64), W.BLUE if (i + m) % 6 == 0 else FOOT, "it is a foot", 446, 1130) if 460 < np.linalg.norm(p) < 1100 else None
    for n in range(5):                                                        # and it was a big one
        z = -120 + (-220, -118, -20, 74, 160)[n]; R = (104, 72, 68, 62, 54)[n]; tube(w, [P(-590, fl + 92, z), P(-690, fl + 96 + 20 * (n == 0), z - 8), P(-770 + 14 * n, fl + 84 + 34 * (n == 0), z - 12)], [R * 0.9, R, R * 0.8], FOOT, "a big one", 11, 40, lambda t, k: W.BLUE if k % 3 == 0 else FOOT); ball(P(-776 + 14 * n, fl + 84 + 30 * (n == 0), z - 12), R * 0.8, FOOT, "a big one", 28, 13, None, lambda q: q[0] < 0.2); fill(w, P(-772 + 14 * n - R * 0.55, fl + 84 + R * 0.80 + 30 * (n == 0), z - 12), P(-0.7, 1, 0), Z, (R * 1.0, 14, R * 0.8), SMELL, "a big one", 446, 1130)
    for h in range(13):                                                       # it was not getting better
        y = -430 + 72 * h; R = 545 - 70 * (abs(h - 5.5) / 6) ** 2 * (1 if h < 6 else 0.6); 
        for i in range(38):
            a = math.tau * i / 38; e = P(math.cos(a), 0, math.sin(a)); yy = y + 44 * math.sin(a + h * 1.9) + 18 * math.sin(3 * a + h); 
            if (e[2] < -0.15 and abs(e[0]) < 0.62 and 3 < h < 9) or (h % 3 == 1 and i % 38 < 9): continue
            p = e * R + UP * yy; fill(w, p, e, P(-e[2], 0.10 * math.cos(a + h * 1.9), e[0]), (62, 18, math.tau * R / 38 * 0.94), W.BLUE if h % 2 else BOW, "it was not getting better", 446, 1130)
    tube(w, [P(560, 330, -230), P(700, 220, -330), P(760, 40, -350), P(700, -130, -330)], [40, 34, 28, 14], BOW, "it was not getting better", 6, 46, lambda t, k: W.BLUE if k % 3 == 0 else BOW)
    for h in range(8): y = 520 + 72 * h; R = 440 - 14 * h; k = 26; [fill(w, P(math.cos(a) * R + 20 * h, y, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.93, 10, 68), W.BLUE if (i * 2 + h * 3) % 9 == 0 else FOOT, "it is a foot", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R + 20 * h, y, math.sin(a) * R)) < 1085]
    for n in range(8):                                                        # it went green and it smelt so bad
        a = math.radians(-158 + 19 * n) if n < 7 else 0.2; b = P(math.cos(a) * 620, -230 + 60 * math.sin(n * 2), math.sin(a) * 620)
        if abs(b[0]) < 260: b[0] = 330 * (1 if n % 2 else -1)
        pts = [b + P(74 * math.sin(m * 1.05 + n), 86 * m, 26 * math.cos(m * 1.2)) + W.unit(b * P(1, 0, 1)) * 16 * m for m in range(10)]; tube(w, pts, [12, 20, 26, 28, 28, 26, 24, 20, 14, 8], SMELL, "it smelt so bad", 5, 40, lambda t, k: W.BLUE if k == 0 else SMELL)
    b0 = P(760, -330, -560); pts = [b0 + P(-60 + 170 * math.cos(q) * 1.0, 430 * math.sin(q), 0) for q in np.linspace(-1.35, 1.35, 13)]; tube(w, pts, [12, 18, 24, 28, 30, 30, 34, 30, 30, 28, 24, 18, 12], BOW, "he had got a bow", 7, 44, lambda t, k: W.BLUE if 0.44 < t < 0.56 else BOW); rod(pts[0], pts[-1], 11, W.BLUE, "he had got a bow", 50); rod(b0 + P(-120, 0, 0), b0 + P(170, 0, 0), 15, SMELL, "he had got a bow", 48)
    c = P(200, -872, -540); sit(w, c, P(-1, 0, -0.2), BOW, 1.9, ((1.2, 1.2), (0.6, 0.2)), "he was so pleased to see somebody"); c1 = P(-90, -880, -570); man(w, c1, UP, P(1, 0, 0.1), SMELL, 1.35, ((0.9, 0.1), (0.4, 1.1)), 0.2, part="they sent a nice boy")
    bt = P(-690, -430, -640)                                                  # when he woke up he could see the sails
    for i in range(9): t = (i + 0.5) / 9; wd = 74 * math.sin(math.pi * (0.1 + 0.8 * t)); [fill(w, bt + P(-210 + 420 * t, -20 * q + 60 * (2 * t - 1) ** 2, g * (wd - 14 * q)), P(0, -0.4 * q, g), X, (44, 14, 28), W.BLUE if q == 0 else BOW, "he could see the sails", 446, 1130) for q in range(2) for g in (-1, 1)]
    rod(bt, bt + UP * 330, 18, BOW, "he could see the sails", 48); [fill(w, bt + P(-100 + 50 * x + 0, 120 + 54 * y, -22 - 30 * math.cos((x - 2) * 0.7)), P(0.35 * (x - 2) * 0.5, 0, -1), UP, (47, 12, 51), W.BLUE if (x + y) % 3 == 0 else SMELL, "he could see the sails", 446, 1130) for x in range(5) for y in range(4)]
    for x in range(-11, 12): [fill(w, P(x * 88, -935 + 10 * math.sin(x + z), z * 88), P(0.15 * math.sin(x * 2 + z), 1, 0.15 * math.cos(z * 2)), X, (83, 20, 83), W.BLUE if (x * 2 + z) % 5 == 0 else SMELL if x < -5 or z < -6 else FOOT if (x + z) % 4 == 1 else BOW, "on an island for a minute", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(x * 88, -935, z * 88)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was so pleased to see somebody", "they sent a nice boy", "limb", "he had got a bow", "he could see the sails", "it smelt so bad", "a big one", "it was not getting better")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, -460, -1520], [0, -700, 0], 62),
    "toes": eye([-1330, -560, -330], [-200, -420, 0], 82),
    "above": eye([660, 620, -1120], [0, -60, 0], 86),
}
PARTS = {"nucleus": "Coral", "membrane": "Beetles", "cytoplasm": ("Arrow", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3), ("Beetle", "Time", 3))]
HIVES = []
