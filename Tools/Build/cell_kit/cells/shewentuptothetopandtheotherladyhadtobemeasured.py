"""She is on the top of a mountain and she is holding up a newspaper.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewentuptothetopandtheotherladyhadtobemeasured"
SEED = 3739
NAME = "She Had Got a Skirt On and a Newspaper and Some Nails"
DESCRIPTION = "She was rich, and she had got a bicycle, and she had gone right across India on it with a kettle. And then she saw the mountains, and she left the bicycle at the bottom. And she went up in a long skirt, and there was a little bit of string, and you pulled it, and the skirt went up like a blind. And she had nails in her boots, and she had a tin hat. And she went up higher than any lady had ever been. And she got out a newspaper. And it said on it, Votes for Women. And she held it up, and she said to her husband, take it now, before I fall off. And he took it. And there was not anybody there to read it, only a big bird. And there was another lady, and she said that she had been up a higher one, and it was in Peru. And they were not friends. And so the first lady sent some men to Peru, and they had a tape measure and a lot of chains, and it cost her thirteen thousand dollars. And they measured it. And it was not. And she had it printed. And all of that was a long time ago, and the mountain has not said which of them it liked. And there is a bit of newspaper up there, I should think, under the snow, and it still says so."
SUBJECT = "Fanny Bullock Workman holding up a Votes for Women newspaper on the Silver Throne plateau in the Karakoram in 1912, and her row with Annie Peck."
ORIGIN = {
    "maker": "a rich lady, who had left her bicycle at the bottom",
    "today": "as high as it goes, and he is getting the camera out",
    "needs": "somebody to read it, there is only a big bird",
}
ROCK, SKIRT, SNOW = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # there were mountains, and she had left the bicycle at the bottom
    def peak(c, H, R, sl=0.0, sd=0, cap=0.34, part="there were mountains"):
        rows = max(4, round(H / 66))
        for m in range(rows):
            t = (m + 0.5) / rows; rr = R * (1 - t) ** 0.85 + 10; k = max(4, round(math.tau * rr / 88))
            for n in range(k):
                a = math.tau * (n + 0.5 * (m % 2)) / k + sd; o = P(math.cos(a), 0, math.sin(a)); j_ = 1 + 0.16 * math.sin(3 * a + sd) + 0.09 * math.sin(7 * a + 2 * m); q = c + UP * H * t + o * rr * j_; nn = W.unit(o + UP * (R / H) * 0.8); fill(w, q, nn, W.unit(np.cross(UP, o)), (H / rows * 1.05, 14, math.tau * rr / k * 0.9), (W.BLUE if n % 3 else SNOW) if t > 1 - cap + 0.09 * math.sin(3 * a) else SKIRT if m % 4 == 2 else ROCK if (n + m) % 5 else SNOW, part, 446, 1130)
    c = P(330, -900, -500); peak(c, 380, 290, sd=0.4, cap=0.42)
    for n, (a0, R, y, H, r_) in enumerate(((8, 820, -640, 700, 250), (50, 800, -620, 900, 260), (92, 790, -600, 760, 270), (134, 800, -620, 980, 260), (176, 830, -640, 660, 240))): a = math.radians(a0); peak(P(math.cos(a) * R, y, math.sin(a) * R), H, r_, sd=n * 1.3)
    # she held it up, and she said take it now before I fall off
    b = c + UP * 392; g = W.unit(P(-0.3, 0, -1)); s_ = np.cross(UP, g); man(w, b, UP, g, SKIRT, 1.7, ((0.7, 2.6), (0.7, 2.6)), 0.0, part="she had got a skirt on"); h = b + UP * 334; hd(h, 60, g, W.BLUE, SKIRT, "she had got a skirt on"); ball(h + UP * 40, P(82, 34, 82), SNOW, "and she had a tin hat", 24, 10, lambda q: W.BLUE if q[1] < -0.2 else SNOW)
    for m in range(6): R = 60 + 19 * m; [fill(w, b + UP * (190 - 31 * m) + (g * math.cos(v) + s_ * math.sin(v)) * R, W.unit(g * math.cos(v) + s_ * math.sin(v) + UP * 0.4), UP, (math.tau * R / 11 * 0.88, 11, 30), W.BLUE if m == 5 else SKIRT, "she had got a skirt on", 446, 1130) for v in np.linspace(0, math.tau, 11, endpoint=False)]
    LT = {"V": ("101", "101", "101", "101", "010"), "O": ("111", "101", "101", "101", "111"), "T": ("111", "010", "010", "010", "010"), "E": ("111", "100", "110", "100", "111"), "S": ("111", "100", "111", "001", "111")}
    q = b + UP * 540 + g * 84; r_ = -s_ if s_[0] < 0 else s_
    for i in range(-10, 11):
        for j_ in range(-3, 4):
            x = i + 9; on = 0 <= x < 19 and x % 4 != 3 and -2 <= j_ <= 2 and LT["VOTES"[x // 4]][2 - j_][x % 4] == "1"
            fill(w, q + r_ * 26 * i + UP * 31 * j_ + g * (9 if on else 0), g, UP, (24, 15 if on else 9, 29), ROCK if on else W.BLUE, "it said votes for women", 446, 1130)
    # and he took it
    e0 = P(-430, -640, -640); g2 = W.unit(P(0.75, 0, 0.1)); peak(P(-430, -900, -560), 250, 200, sd=2, cap=0.3); man(w, e0, UP, g2, SNOW, 1.6, ((1.4, 1.9), (0.5, 0.6)), 0.0, part="he took it now before she fell off"); hd(e0 + UP * 314, 54, W.unit(g2 + UP * 0.4), W.BLUE, ROCK, "he took it now before she fell off"); z = e0 + g2 * 175 + UP * 270; [fill(w, z + UP * 38 * m + np.cross(UP, g2) * 38 * i, g2, UP, (35, 64, 35), W.BLUE if m == 0 and i == 0 else SKIRT, "he took it now before she fell off", 446, 1130) for m in (-1, 0, 1) for i in (-1, 0, 1)]; [rod(z - UP * 60, z - UP * 290 + P(60 * math.cos(v), 0, 60 * math.sin(v)), 11, SKIRT, "he took it now before she fell off", 48) for v in (0.3, 2.4, 4.5)]
    # there was another lady, and they were not friends, and it had to be measured
    top = P(math.cos(math.radians(50)) * 800, 300, math.sin(math.radians(50)) * 800); b = top; g3 = W.unit(P(-0.6, 0, -0.8)); man(w, b, UP, g3, SNOW, 1.35, ((0.8, 2.5), (0.5, 1.2)), 0.0, part="there was another lady and they were not friends"); hd(b + UP * 265, 46, g3, W.BLUE, ROCK, "there was another lady and they were not friends")
    A = P(math.cos(math.radians(134)) * 800, 400, math.sin(math.radians(134)) * 800); last = None
    for n in range(41):
        t = n / 40; q = A + (top + UP * 60 - A) * t - UP * 150 * math.sin(math.pi * t) + P(0, 0, 190) * math.sin(math.pi * t); q = q * max(1, 540 / np.linalg.norm(q))
        if last is not None: fill(w, (q + last) / 2, -Z, W.unit(q - last), (34, 9, np.linalg.norm(q - last) * 0.9), SKIRT if n % 5 == 0 else W.BLUE, "they had a tape measure and it was not", 446, 1130)
        last = q
    # there was not anybody there to read it, only a big bird
    B = P(-420, 440, -420); f = W.unit(P(0.5, 0.03, -0.86)); u = np.cross(UP, f); tube(w, [B + f * 120, B + f * 60, B, B - f * 90, B - f * 170], [16, 32, 44, 34, 60], ROCK, "only a big bird", 8, 40, lambda t, k: W.BLUE if t < 0.2 else ROCK)
    for e in (-1, 1): [fill(w, B + u * e * (56 + 42 * m) + UP * (46 * math.sin(m * 0.36)) - f * (6 + 7 * m) - f * 36 * g_, W.unit(UP - u * e * 0.25), f, (38, 10, 70 - 6 * m if g_ == 0 else 44), ROCK if (m + g_) % 3 else W.BLUE, "only a big bird", 446, 1130) for m in range(7) for g_ in (0, 1.6)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it said votes for women", "she had got a skirt on", "he took it now before she fell off", "there was another lady and they were not friends")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-50, 0, -1800], [270, -140, -560], 46),
    "bird": eye([100, 250, -1600], [-330, 400, -430], 56),
    "other": eye([-500, 420, -1200], [380, 300, 560], 60),
}
PARTS = {"nucleus": "Snowglobe", "membrane": "Kites", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stag", "Time", 2), ("Styracosaurus", "Charge", 2), ("Kudu", "Space", 2), ("Diplodocus", "Mass", 2), ("Weta", "Time", 4))]
HIVES = []
