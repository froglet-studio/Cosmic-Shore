"""It is a wooden horse and it has got a peg in its neck.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thereisonetogodown"
SEED = 3361
NAME = "He Did Not Ask Where Down Was"
DESCRIPTION = "A man brought a horse for the king, and it was made of black wood, and it did not eat. And he said, it flies. And the king said, what do you want for it. And he said, your daughter. And she had a look round the curtain at him and he was a hundred, and he had got teeth like a rake. And her brother said, I will have a go of it first. And he got on, and he kicked it. And the man said, there is a peg, you just turn that. And he turned it. And it went straight up. And they all watched, and he got smaller, and the king said, that is very good, now make him come down. And the man said, he did not ask me about down. And they put him in prison. And up there it was cold, and he could not hear anybody. And the sun was getting bigger. And he thought, whoever made this has made a way to stop it. And he felt all over it, behind the ears and under the mane, and on the left side there was another peg, and it was as small as a chicken's eye. And he turned that. And it went down so soft, like a leaf. And he landed on a roof, and it was a palace, and it was not his. And there was a princess, and she was asleep, and she said, how did you get up here. And he said, do you want to see something."
SUBJECT = "The Ebony Horse, Enchanted Horse, Thousand and One Nights Arabian Nights: the Persian sage, a mechanical flying horse with one pin to rise and one to descend, Prince Kamar al-Akmar, the princess of Sana'a."
ORIGIN = {
    "maker": "a man with teeth like a rake",
    "today": "it is going up",
    "needs": "to turn the other one",
}
HORSE, BRASS, CITY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(-5, 6):                                                    # it was made of black wood and it did not eat
        x = i * 104; R = 545 - 6 * abs(i) ** 1.7; 
        for j in range(22):
            a = math.tau * j / 22; v = P(0, math.sin(a), math.cos(a)); 
            if v[2] < -0.28 and abs(math.sin(a)) < 0.80 and abs(i) < 5: continue
            p = P(x, 0, 0) + v * R * P(1, 0.86, 0.80); fill(w, p, v, X, (math.tau * R / 22 * 0.80, 9, 98), W.BLUE if (j + i * 2) % 3 == 0 else HORSE, "it was made of black wood", 446, 1130)
    for s in (-1, 1):
        for r in range(4): R = 110 + 100 * r; k = round(math.tau * R / 92); [fill(w, P(s * (640 - 26 * r), math.sin(a) * R * 0.9, math.cos(a) * R * 0.8), P(s, 0, 0), P(0, math.cos(a), -math.sin(a)), (88, 8, math.tau * R / k * 0.86), W.BLUE if r == 1 else HORSE, "it was made of black wood", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    nk = [P(600, 200, -40), P(760, 330, -90), P(850, 470, -130)]; tube(w, nk, [150, 118, 92], HORSE, "it was made of black wood", 14, 62, lambda t, k: W.BLUE if k % 3 == 2 else HORSE, 8)      # a horse for the king
    tube(w, [P(840, 540, -140), P(930, 430, -170), P(985, 290, -190)], [98, 84, 60], HORSE, "a horse for the king", 12, 50, lambda t, k: BRASS if k in (3, 4) else HORSE); [fill(w, P(800, 655, -140 + g * 44), P(0.4, 0, g), UP, (46, 11, 76), HORSE, "a horse for the king", 446, 1130) for g in (-1, 1)]; [disc(P(880, 510, -150 + g * 98), P(0.1, 0.1, g), 26, W.BLUE, "a horse for the king", 24, 14) for g in (-1, 1)]
    for m in range(9): t = m / 8; p = P(520 + 200 * t, 350 + 290 * t, -40 - 90 * t); [fill(w, p + P(-52 - 40 * q, 26 - 18 * q, 0), Z, P(-0.8, 0.6, 0), (30, 54, 48), BRASS if q else W.BLUE, "a horse for the king", 446, 1130) for q in (0, 1) if np.linalg.norm(p) < 1060]
    for x, z, kn, hf in ((520, -330, P(820, -520, -380), P(680, -760, -400)), (520, 330, P(700, -640, 380), P(900, -560, 400)), (-520, -330, P(-740, -500, -360), P(-900, -640, -360)), (-520, 330, P(-640, -640, 360), P(-840, -620, 380))): tube(w, [P(x, -330, z), P(x * 1.06, -430, z), kn, hf], [92, 80, 52, 44], HORSE, "it did not eat", 10, 54, lambda t, k: BRASS if t > 0.93 else W.BLUE if k % 5 == 4 else HORSE, 8)
    for q in range(5): tube(w, [P(-620, 220, -60 + 30 * q), P(-800, 330 + 20 * q, -90 + 45 * q), P(-940, 200 + 40 * q, -110 + 56 * q), P(-1010, -40 + 50 * q, -120 + 60 * q)], [22, 26, 22, 14], BRASS, "a horse for the king", 6, 46, lambda t, k, q=q: W.BLUE if (k + q) % 3 == 0 else BRASS, 26)
    for c, S in ((P(560, 60, -480), 0.9), (P(-430, 330, -430), 0.5)):        # there is a peg, you just turn that
        n = W.unit(P(-0.1, 0.25, -1)); rod(c, c + n * 130 * S, 44 * S, BRASS, "there is a peg", 44 * S); disc(c + n * 140 * S, n, 108 * S, BRASS, "there is a peg", 38 * S, 50, lambda t: W.BLUE if 0.3 < t < 0.8 else BRASS); [fill(w, c + n * 164 * S + W.unit(P(1, 0.6 * (1 if S > 0.8 else -1), 0)) * 40 * q * S, n, W.unit(P(1, 0.6 * (1 if S > 0.8 else -1), 0)), (30 * S, 24, 37 * S), CITY, "there is a peg", 446, 1130) for q in (-2, -1, 0, 1, 2)]
    c = P(40, 500, -30); sit(w, c + UP * 30, P(1, 0, -0.35), CITY, 2.0, ((1.1, 0.5), (1.2, 0.9)), "he did not ask me about down"); hd = c + UP * (30 + 248); [fill(w, hd + UP * (34 + 24 * h) + P(math.cos(a), 0, math.sin(a)) * (58 - 9 * abs(h - 1)), P(math.cos(a), 0.3 * h, math.sin(a)), UP, (36, 18, 24), W.BLUE if h == 1 else BRASS, "he did not ask me about down", 446, 1130) for h in range(4) for a in [math.tau * z / 9 for z in range(9)]]
    for x in range(-2, 3): [fill(w, P(x * 88, 505 - 5 * x * x - 30 * abs(z) ** 1.4, -20 + 92 * z), P(0, 1, 0.42 * z), X, (84, 20, 86), W.BLUE if (x + z) % 2 else CITY, "a horse for the king", 446, 1130) for z in (-2, -1, 0, 1, 2) if x * x + z * z > 1]
    for n in range(17):                                                       # and he got smaller, and there was a palace, and it was not his
        a = n * W.GOLDEN; r = 520 * math.sqrt((n + 0.5) / 17); c = P(math.cos(a) * r, -960 + 0.0002 * r * r * 0, math.sin(a) * r * 0.9 - 60); c = c * min(1, 1060 / np.linalg.norm(c)); H = 60 + 90 * ((n * 0.7549) % 1); R = 40 + 20 * ((n * 0.618) % 1)
        [fill(w, c + UP * (H * (h + 0.5) / 2) + P(dx, 0, dz) * R, P(dx, 0, dz), UP, (R * 1.8, 28, H / 2 * 0.93), W.BLUE if (h + n) % 3 == 0 else CITY, "a palace, and it was not his", 446, 1130) for h in range(2) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        ball(c + UP * (H + 10), (R, R * 1.15, R), BRASS if n % 3 else CITY, "a palace, and it was not his", 24, 12, lambda q: W.BLUE if q[1] > 0.85 else BRASS if n % 3 else CITY, lambda q: q[1] > -0.2); rod(c + UP * (H + R * 1.15 + 10), c + UP * (H + R * 1.15 + 50), 11, BRASS, "a palace, and it was not his", 36)
    for i in range(110): a = i * W.GOLDEN; r = 600 * math.sqrt((i + 0.5) / 110); p = P(math.cos(a) * r, -985 + 0.00005 * r * r, math.sin(a) * r * 0.9 - 40); fill(w, p, UP, X, (84, 26, 84), W.BLUE if i % 3 == 0 else CITY, "they all watched and he got smaller", 446, 1130) if np.linalg.norm(p) < 1118 else None
    for n, (cx, cy, cz) in enumerate(((-700, -330, -560), (760, -60, -560), (-560, 560, -520))): [ball(P(cx + 70 * q, cy + 20 * math.sin(q * 2), cz), 52 - 9 * abs(q), W.BLUE, "up there it was cold", 26, 12) for q in (-2, -1, 0, 1, 2) if np.linalg.norm(P(cx + 70 * q, cy, cz)) > 520]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is a peg", "he did not ask me about down", "limb", "up there it was cold", "a horse for the king", "it did not eat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "peg": eye([620, 300, -1480], [440, 200, 0], 70),
    "under": eye([-700, -620, -1140], [0, -100, 0], 86),
    "side": eye([1180, 60, -880], [60, 0, 0], 86),
}
PARTS = {"nucleus": "Gears", "membrane": "Dryingweather", "cytoplasm": ("Scroll", "even"), "sky": "Domes"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 6), ("Beetle", "Time", 3))]
HIVES = []
