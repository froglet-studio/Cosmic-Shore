"""It is a skirt and there are spiders in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shedidnotreallycomefromspain"
SEED = 3381
NAME = "She Said That They Were in the Dance"
DESCRIPTION = "She was a dancer and she was from Spain, and she was not from Spain, she was from Ireland. And she could not really dance. And somebody shouted out, I know her, that is Betty. So she went to another country. And the king there said, is all of that real, and she got some scissors and she showed him. And he gave her a palace, and he made her a countess, and then everybody was so cross about it that he had to stop being king. So she went to the other side of the world, where they were digging for gold. And there were a lot of men there with very big boots, and they had not seen a lady for a year. And the music started. And she had got on about nine skirts and they were all different colours. And she stopped, and she looked down, and there was a spider on her. And she shook it, and it would not come off. And there was another one under that one. And there were spiders in all of them. They were made of cork and whalebone and rubber. And she had to look for every one, and she had to lift things up to do it. And then she jumped on them. And they threw gold at her, real gold, in lumps. And one man wrote in his newspaper that it was a disgrace. So she went round to see him, and she took her whip. And he had written that he had only stayed to the end to be sure."
SUBJECT = "Lola Montez and the Spider Dance, Tarantula: Eliza Gilbert from Ireland, Ludwig of Bavaria, Ballarat gold diggings, horsewhipped the editor Henry Seekamp."
ORIGIN = {
    "maker": "a man who sells cork",
    "today": "they are digging for gold here",
    "needs": "to be Spanish",
}
SKIRT, FRILL, BOOT = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    tiers = [(470, 300, 400), (520, 200, 470), (575, 92, 530), (650, -30, 600), (735, -160, 690)]
    for h, y in enumerate((330, 190, 40, -120, -290)):                        # she had got on about nine skirts
        R0, R1 = (330, 480, 545, 600, 670)[h], (500, 560, 625, 700, 800)[h]; dm = (SKIRT, FRILL, SKIRT, FRILL, SKIRT)[h]; k = 30 + 4 * h
        for i in range(k):
            a = math.tau * (i + 0.5) / k; e = P(math.cos(a), 0, math.sin(a)); wv = 1 + 0.02 * (-1) ** i
            if e[2] < -0.25 and abs(e[0]) < (0.10, 0.50, 0.66, 0.70, 0.58)[h]: continue
            for m in range(3): t = (m + 0.5) / 3; dn = W.unit(e * (R1 - R0) - UP * 185); p = (e * (R0 + (R1 - R0) * t) + UP * (y + 100 - 185 * t)) * wv; fill(w, p, e * 185 + UP * (R1 - R0), dn, (math.tau * (R0 + (R1 - R0) * t) / k * 0.95, 18, math.hypot(R1 - R0, 185) / 3 * 0.95), W.BLUE if m == 2 and i % 2 else dm, "nine skirts", 446, 1130)
    tube(w, [P(0, 420, 30), P(0, 500, 20), P(10, 600, 10), P(20, 690, 0)], [150, 96, 112, 128], SKIRT, "she could not really dance", 15, 46, lambda t, k: W.BLUE if k == 11 or 0.25 < t < 0.36 else SKIRT)      # she was from Spain, and she was not from Spain
    hd = P(-20, 860, -20); ball(hd, 92, BOOT, "she looked down", 34, 13, lambda q: SKIRT if q[1] > 0.2 or q[2] > 0.3 else BOOT); ball(hd + P(30, 90, 60), 52, SKIRT, "she looked down", 27, 12); [fill(w, hd + P(34 * q, 96 - 8 * abs(q), 10), Z, UP, (30, 13, 92), W.BLUE if q % 2 else FRILL, "she looked down", 446, 1130) for q in range(-2, 3) if np.linalg.norm(hd + P(34 * q, 140, 10)) < 1060]
    for g, pts in ((-1, [P(-120, 690, 0), P(-300, 720, -60), P(-420, 560, -170), P(-470, 380, -290)]), (1, [P(150, 690, 0), P(340, 740, -40), P(480, 850, -80), P(420, 960, -90)])): tube(w, pts, [44, 40, 36, 28], BOOT, "she could not really dance", 9, 42, lambda t, k: FRILL if t < 0.25 else W.BLUE if t > 0.9 else BOOT)
    tube(w, [P(180, -400, -330), P(300, -470, -470), P(420, -560, -600), P(470, -650, -640)], [74, 62, 46, 34], BOOT, "then she jumped on them", 11, 44, lambda t, k: W.BLUE if k % 4 == 0 else BOOT); tube(w, [P(470, -650, -640), P(500, -700, -690), P(560, -720, -720)], [36, 36, 20], FRILL, "then she jumped on them", 8, 34)
    tube(w, [P(-150, -430, -300), P(-170, -600, -330), P(-170, -800, -330), P(-170, -870, -400)], [74, 58, 40, 36], BOOT, "then she jumped on them", 11, 44, lambda t, k: W.BLUE if k % 4 == 0 else FRILL if t > 0.85 else BOOT)
    def spider(c, n, d, k, dm):                                               # they were made of cork
        n = W.unit(n); d = W.unit(d - n * (n @ d)); s = np.cross(n, d); ball(c + n * 26 * k, 34 * k, dm, "there was one under that one", 24 * k ** 0.6, 12, lambda q: W.BLUE if q @ n > 0.75 else dm); ball(c + n * 22 * k + d * 44 * k, 20 * k, dm, "there was one under that one", 18, 11)
        for g in (-1, 1):
            for q in range(4): v = W.unit(s * g + d * (0.75 - 0.5 * q)); a0 = c + n * 22 * k + v * 24 * k; a1 = c + n * 74 * k + v * 74 * k; a2 = c + n * 4 * k + v * 132 * k; rod(a0, a1, 12, dm, "there was one under that one", 40); rod(a1, a2, 11, dm, "there was one under that one", 40)
    for n, (a, y, R, k) in enumerate(((-142, 250, 600, 1.1), (-38, 100, 690, 1.3), (-150, 20, 720, 1.4), (-28, -170, 800, 1.35), (-156, -230, 830, 1.3), (20, 160, 680, 1.3), (170, 60, 720, 1.4), (90, 60, 720, 1.4), (130, -190, 830, 1.3), (60, -190, 830, 1.3))): b = math.radians(a); e = P(math.cos(b), 0, math.sin(b)); spider(e * R + UP * y, e + UP * 0.7, UP + e * -0.6 + P(-e[2], 0, e[0]) * 0.5 * (-1) ** n, k, (BOOT, FRILL, BOOT)[n % 3] if n in (0, 2, 4, 6, 8) else BOOT)
    for n, (x, z) in enumerate(((60, -640), (190, -560), (-20, -760), (-330, -640))): spider(P(x, -890, z), UP, P(math.cos(n * 2), 0, math.sin(n * 2)), 0.8, (FRILL, SKIRT)[n % 2])
    for n in range(12):                                                       # men with very big boots
        a = math.radians(-172 + 164 * n / 11) if n < 7 else math.radians(10 + 34 * (n - 7)); r = 800 if n < 7 else 860; c = P(math.cos(a) * r, -780 + 40 * (n >= 7), math.sin(a) * r * 0.92)
        if n < 7 and abs(c[0]) < 330: c = P(620 if n % 2 else -600, -860, -300 + 40 * n)
        if np.linalg.norm(c + UP * 200) > 1080: c = c * 0.92
        dm = (BOOT, SKIRT, FRILL)[n % 3]; man(w, c, UP, W.unit(P(-c[0], 0, -c[2])), dm, 1.05, ((1.0, 1.4), (0.7, 1.3)), 0.2, part="very big boots"); disc(c + UP * 214, UP, 62, W.BLUE, "very big boots", 27, 12); [fill(w, c + UP * 24 + P(26 * g, 0, -10), UP, X, (34, 46, 52), BOOT, "very big boots", 446, 1130) for g in (-1, 1)]
    for i in range(46): a = i * W.GOLDEN; t = (i * 0.7549) % 1; r = 840 - 120 * t; p = P(math.cos(a) * r, -520 + 430 * math.sin(math.pi * t), math.sin(a) * r); fill(w, p, P(math.cos(i), 1, math.sin(i)), P(math.sin(i), 0, math.cos(i)), (40, 30, 36), W.BLUE if i % 4 == 0 else FRILL, "real gold in lumps", 446, 1130)
    for i in range(210): a = i * W.GOLDEN; r = 880 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, -930, math.sin(a) * r); fill(w, p, UP, X, (82, 18, 84), W.BLUE if i % 4 == 0 else BOOT if i % 3 else FRILL, "the music started", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was one under that one", "she looked down", "then she jumped on them", "very big boots", "limb", "she could not really dance")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "feet": eye([-60, -520, -1560], [0, -700, 0], 62),
    "her": eye([620, 760, -1220], [0, 240, 0], 80),
    "side": eye([-1140, 60, -920], [0, -60, 0], 86),
}
PARTS = {"nucleus": "Web", "membrane": "Spiders", "cytoplasm": ("Bugle", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 4), ("Lantern", "Charge", 4))]
HIVES = []
