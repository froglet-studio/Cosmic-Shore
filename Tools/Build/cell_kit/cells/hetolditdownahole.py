"""It is a king and he has got a very big hat on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hetolditdownahole"
SEED = 3358
NAME = "The Reeds Have Been Saying Things"
DESCRIPTION = "There was a music competition, and the king said that the wrong one had won. And the god was cross, and he said, well, there is something the matter with your ears. And there was, after that. They were long and they were grey, and they had fur in, and they went round when somebody came in. So he had a hat made. And it was a big one, and he had it on in the bath. And everybody else got hats. But you have to have your hair cut. And the barber took it off, and he did not say anything, and the king said, you are not going to say anything. And he said no. And he did not. He did not tell his wife. And it got bigger and bigger inside him, and he could not eat his tea. And he went down to the river, where there was nobody, and he dug a hole, and he put his mouth right in it, and he said it. And then he filled it in, and he patted it, and he felt so much better. And it was spring, and some reeds came up just there. And there was a wind. And there was a lady doing her washing, and she stopped, and she said, who has. And it went all the way down the river. And in the end he took it off. And a little girl said, can you hear better with them. And he said, yes, actually."
SUBJECT = "King Midas with the ass's ears, Ovid: Apollo gives him donkey ears after the contest with Pan, the tall Phrygian cap, the barber whispers the secret into a hole by the river, the reeds whisper it in the wind."
ORIGIN = {
    "maker": "a god who did not like losing",
    "today": "the reeds have not come up yet",
    "needs": "somebody to tell",
}
EAR, REED, HAT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for g in (-1, 1):                                                         # they were long and they were grey and they had fur in
        b0 = P(g * 400, 230, -60); ax = W.unit(P(g * 0.93, 0.62 if g < 0 else 0.24, -0.12)); s = W.unit(np.cross(ax, Z)); L = 660
        for m in range(13):
            t = m / 12; wd = 142 * math.sin(math.pi * (0.14 + 0.86 * t)) ** 0.75 + 12; c = b0 + ax * (60 + L * t) + P(0, -70 * t * t if g > 0 else 0, 0)
            for q in range(-3, 4): u = q / 3; p = c + s * u * wd + Z * (70 * (1 - u * u) * (1 - 0.5 * t)); fill(w, p, -Z + s * u * 0.9, ax, (wd * 0.31, 24, 53), W.BLUE if abs(q) < 2 and (m + q) % 2 else EAR if abs(q) > 1 else HAT, "they were long and they were grey", 446, 1130) if np.linalg.norm(p) < 1105 else None
        for m in range(8): c = b0 + ax * (120 + 58 * m); [fill(w, c + s * 40 * q - Z * 30, s * q - Z, ax + s * q * 0.7, (15, 12, 54), W.BLUE, "they had fur in", 446, 1130) for q in (-1, 1)]
    for h in range(10):                                                       # so he had a hat made and it was a big one
        t = h / 9; R = 330 * (1 - t) ** 0.8 + 66; cy = 470 + 58 * h - 40 * t * t * 3; cz = -40 - 330 * t ** 2.2; k = max(8, round(math.tau * R / 74)); [fill(w, P(math.cos(a) * R, cy, cz + math.sin(a) * R), P(math.cos(a), 0.5, math.sin(a)), UP - P(math.cos(a), 0, math.sin(a)) * 0.5, (math.tau * R / k * 0.93, 24, 64), W.BLUE if h == 2 or (h > 2 and (i + h) % 5 == 0) else HAT, "he had a hat made", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(R, cy, cz)) < 1105]
    for i in range(22): a = math.tau * i / 22; e = P(math.cos(a), 0, math.sin(a)); fill(w, e * 388 + UP * 412, e, UP, (100, 34, 76), W.BLUE if i % 4 == 0 else REED, "and a crown on it", 446, 1130); fill(w, e * 400 + UP * 480, e, UP + P(-math.sin(a), 0, math.cos(a)), (44, 26, 44), REED, "and a crown on it", 446, 1130) if i % 2 else None
    for g in (-1, 1):                                                         # you are not going to say anything
        disc(P(g * 170, 90, -440), P(g * 0.35, 0.2, -1), 78, W.BLUE, "you are not going to say anything", 38, 15); disc(P(g * 160 + 16, 78, -478), P(g * 0.35, 0.2, -1), 34, EAR, "you are not going to say anything", 24, 16); [fill(w, P(g * (90 + 52 * m), 212 + 14 * math.sin(m * 1.1) + (26 if g < 0 else -4), -452 + 14 * m), -Z, X, (34, 28, 48), HAT, "you are not going to say anything", 446, 1130) for m in range(4)]
    tube(w, [P(0, 100, -470), P(0, 0, -510), P(0, -70, -540)], [32, 44, 58], EAR, "you are not going to say anything", 11, 40, lambda t, k: EAR)
    for i in range(29):                                                       # a beard in curls
        a = math.radians(-172 + 164 * i / 28); v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (456 + 62 * m) + P(20 * math.sin(m * 1.9 + i * 2), 0, -190 + 34 * m), v * 0.4 - Z, v + P(-v[1], v[0], 0) * 0.7 * math.cos(m * 1.9 + i * 2), (38, 26, 58), W.BLUE if (i + m) % 5 == 0 else EAR if i % 2 else HAT, "his chin", 446, 1130) for m in range(3 + int(2.2 * abs(math.sin(a))))]
    [fill(w, P(38 * m, -190 - 7 * m * m * (1 if abs(m) < 3 else 0.6), -470), -Z, X, (22, 26, 36), HAT, "you are not going to say anything", 446, 1130) for m in range(-3, 4)]
    c = P(-60, -870, -620)                                                    # he dug a hole and he put his mouth right in it
    for r in range(3): R = 66 + 34 * r; k = round(math.tau * R / 40); [fill(w, c + P(-150 + math.cos(a) * R, 6 + 26 * (1 if r == 1 else 0.3), math.sin(a) * R), UP + P(math.cos(a), 0, math.sin(a)) * (r - 1) * 0.8, P(-math.sin(a), 0, math.cos(a)), (34, 16, math.tau * R / k * 0.92), W.BLUE if r == 0 else EAR, "he told it down a hole", 446, 1130) for a in [math.tau * z / k for z in range(k)] if np.linalg.norm(c + P(-150, 0, 0)) < 1090]
    tube(w, [c + P(200, 170, 0), c + P(120, 180, 0), c + P(20, 130, 0), c + P(-60, 84, 0)], [76, 72, 62, 48], REED, "he told it down a hole", 12, 40, lambda t, k: W.BLUE if k % 3 == 0 else REED); ball(c + P(-130, 56, 0), 46, HAT, "he told it down a hole", 23, 12); [rod(c + P(210, 120, 40 * g), c + P(150, 16, 44 * g), 34, HAT, "he told it down a hole", 32) for g in (-1, 1)]; [rod(c + P(150, 12, 44 * g), c + P(290, 10, 50 * g), 28, HAT, "he told it down a hole", 34) for g in (-1, 1)]; [rod(c + P(10, 120, 46 * g), c + P(-110, 24, 96 * g), 22, REED, "he told it down a hole", 32) for g in (-1, 1)]
    for n in range(46):                                                       # some reeds came up just there, and there was a wind
        a = math.radians(-205 + 230 * ((n * 0.618) % 1)); r = 620 + 260 * ((n * 0.7549) % 1); b = P(math.cos(a) * r, -790, math.sin(a) * r * 0.9); L = 330 + 330 * ((n * 0.5698) % 1)
        if (abs(b[0]) < 430 and b[2] < -200): L = 0
        if L == 0 or np.linalg.norm(b) > 1100: continue
        pts = [b + P(170 * (q / 7) ** 2, L * q / 7, 0) for q in range(8)]
        for q in range(7): d = pts[q + 1] - pts[q]; fill(w, (pts[q] + pts[q + 1]) / 2, -Z, d, (18, 14, np.linalg.norm(d) * 0.92), W.BLUE if q % 3 == 2 else REED, "the reeds have been saying things", 446, 1130)
        [fill(w, pts[-1] + P(18 * m, 24 * m, 0), P(0.3, 0, -1), UP + X * 0.7, (30 - 5 * m, 22, 30), HAT if n % 2 else REED, "the reeds have been saying things", 446, 1130) for m in range(4)]
    for i in range(190): a = i * W.GOLDEN; r = 800 * math.sqrt((i + 0.5) / 190); p = P(math.cos(a) * r, -905 + 10 * math.sin(i), -120 + math.sin(a) * r * 0.9); fill(w, p, UP + P(0.2 * math.sin(i * 3), 0, 0.2 * math.cos(i)), X, (84, 18, 70), W.BLUE if i % 3 == 0 else REED if p[0] > 100 else EAR, "down by the river", 446, 1130) if np.linalg.norm(p) < 1110 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he told it down a hole", "you are not going to say anything", "they had fur in", "the reeds have been saying things", "and a crown on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "barber": eye([-260, -460, -1480], [-60, -640, 0], 62),
    "ears": eye([-900, 520, -1180], [0, 160, 0], 86),
    "reeds": eye([1140, -200, -960], [120, -260, 0], 84),
}
PARTS = {"nucleus": "Onlyahat", "membrane": "Bulrushes", "cytoplasm": ("Scissors", "even"), "sky": "Rushes"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Time", 4), ("Spoonbill", "Charge", 5), ("Shoebill", "Mass", 4), ("Clawfish", "Space", 4), ("Butterfly", "Space", 3))]
HIVES = []
