"""It is a boy and he looks nice in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadonlycomeinwiththesamples"
SEED = 3558
NAME = "He Tried On a Shirt and They Said That He Was the King"
DESCRIPTION = "He worked for a man who sold silk. And it is no good just having it in a box, somebody has got to walk about in it. So that was his job. And they went to Ireland on a boat, and he went up the street and down the street, and he had got gold on, and he had got feathers. And nobody had ever seen anybody like it. And they said, he must be somebody. And they said, you are the earl. And he said, I am not. And they said, well then you are the other one. And he said, I am not him either. And they said, you are one of the two that went missing. And he said, no. And they said, we will teach you English. And in the end he said, all right. And he went to see the king of France, and he had a guard. And he went to see a duchess, and she said, oh, it is my nephew, and she cried. And he went to see the king of Scotland, and he got a wife, and she was lovely. And it was eight years. And he had three goes at England, and one time he did not get out of the boat. And when they caught him he said, my dad is called John, and he is in Tournai, and he does boats."
SUBJECT = "Perkin Warbeck, the Flemish pretender from Tournai who modelled silks for the merchant Pregent Meno in Cork in 1491 and claimed to be Richard of Shrewsbury, one of the Princes in the Tower; Margaret of Burgundy, James IV, Lady Catherine Gordon."
ORIGIN = {
    "maker": "a man who sold silk, and wanted people to see it",
    "today": "he has said no three times",
    "needs": "somebody to ask his dad",
}
SILK, DUCHESS, GOLD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for r in range(15):                                                       # and he had to walk about in it, and it goes round the core
        u = r / 14; R = 470 + 120 * math.sin(u * math.pi) + 70 * max(0, u - 0.75) * 4; y = 470 - 1050 * u; k = round(math.tau * R / 84)
        for j in range(k):
            a = math.tau * (j + 0.5 * (r % 2)) / k; da = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            if da < 0.72 - 0.25 * u and 0.03 < u < 0.86: continue
            p = P(math.cos(a) * R, y, math.sin(a) * R * 0.94); p = p * max(1, 500 / np.linalg.norm(p)); ed = da < 0.90 - 0.25 * u and u < 0.88; fill(w, p, P(math.cos(a), 0.15, math.sin(a)), UP, (82, 24 if ed else 14, 78), (W.BLUE if r % 2 else GOLD) if ed else GOLD if (j + r) % 6 == 0 else W.BLUE if (j - r) % 6 == 0 else SILK, "he had to walk about in it", 446, 1130)
    for e in (-1, 1):
        sl = [P(440 * e, 470, 0), P(700 * e, 420, -30), P(830 * e, 170, -90), P(790 * e, -90, -190), P(660 * e, -250, -330)]; tube(w, sl, [120, 186, 160, 104, 74], SILK, "he had got gold on", 20, 58, lambda t, k: W.BLUE if t > 0.92 else GOLD if k % 4 == 0 else DUCHESS if k % 4 == 2 and t < 0.6 else SILK)
        ball(P(620 * e, -300, -400), 60, W.BLUE, "he had got gold on", 28, 13)
    for z in range(24): q = math.tau * z / 24; [fill(w, P(math.cos(q) * (190 + 60 * v), 560 + 24 * (z % 2) - 16 * v, math.sin(q) * (180 + 60 * v) - 20), P(0.4 * (-1) ** z, 1, 0), P(math.cos(q), 0, math.sin(q)), (50, 12, 66), W.BLUE if z % 2 else GOLD, "he had got gold on", 446, 1130) for v in (0, 1)]
    hc = P(0, 726, -20); hd(hc, 146, P(0.1, -0.12, -1), SILK, GOLD, "he said that he was not", 1.1); [fill(w, hc + P(math.cos(q) * (90 + 60 * v), 118 + 10 * v, math.sin(q) * (90 + 60 * v)), UP, P(math.cos(q), 0, math.sin(q)), (58 + 12 * v, 20, 58), W.BLUE if (z + v) % 5 == 0 else DUCHESS, "he had got feathers", 446, 1130) for v in (0, 1) for z in range(12) for q in [math.tau * z / 12]]
    for f_ in range(3): tube(w, [hc + P(80, 150, 0), hc + P(200 + 40 * f_, 260 - 40 * f_, 20 * f_), hc + P(360 + 30 * f_, 230 - 90 * f_, 30 * f_), hc + P(450 + 10 * f_, 110 - 110 * f_, 30 * f_)], [18, 44, 48, 17], DUCHESS, "he had got feathers", 7, 40, lambda t, k: W.BLUE if k % 3 == 0 else DUCHESS)
    cr = P(-420, 860, -220); [fill(w, cr + P(math.cos(q) * 118, 50 * h + 20 * (h and z % 2), math.sin(q) * 118), P(math.cos(q), 0, math.sin(q)), UP, (44, 15, 46 + 44 * (h and z % 2)), W.BLUE if z % 4 == 0 else GOLD, "they said that he was the king", 446, 1130) for h in (0, 1) for z in range(16) for q in [math.tau * z / 16]]
    du = P(-560, -760, -520)                                                  # and she said, oh, it is my nephew
    for h in range(6): R = 200 - 24 * h; k = round(math.tau * R / 58); [fill(w, du + P(math.cos(a) * R, 54 * h, math.sin(a) * R * 0.8), P(math.cos(a), 0.42, math.sin(a)), P(-math.cos(a) * 0.42, 1, -math.sin(a) * 0.42), (54, 15, 58), W.BLUE if i % 5 == 0 else DUCHESS, "she said that he was her nephew", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(du + P(math.cos(a) * R, 54 * h, math.sin(a) * R * 0.8)) < 1115]
    tube(w, [du + UP * 310, du + UP * 400], [72, 78], DUCHESS, "she said that he was her nephew", 10, 40); hd(du + UP * 480, 78, P(0.4, 0.4, -1), DUCHESS, GOLD, "she said that he was her nephew"); [tube(w, [du + P(66 * e, 380, 0), du + P(150 * e + 60, 440, -40), du + P(100 * e + 170, 520, -20)], [30, 27, 19], DUCHESS, "she said that he was her nephew", 8, 36, lambda t, k: W.BLUE if t > 0.86 else DUCHESS) for e in (-1, 1)]; tube(w, [du + UP * 540, du + P(-20, 640, 0), du + P(-60, 730, 20)], [66, 38, 10], W.BLUE, "she said that he was her nephew", 9, 40, lambda t, k: DUCHESS if k % 3 == 0 else W.BLUE)
    for n, (x, z, dm) in enumerate(((280, -720, "S"), (500, -590, "G"), (690, -430, "D"))):   # and it is no good just having it in a box
        dd = {"S": SILK, "G": GOLD, "D": DUCHESS}[dm]; c = P(x, -720, z); tube(w, [c - X * 80, c, c + X * 80], [58, 58, 58], dd, "it is no good just having it in a box", 11, 42, lambda t, k, dd=dd: W.BLUE if k % 4 == 0 else dd); [fill(w, c + P(-60 + 60 * i, -70 - 34 * math.sin(0.6 * m), -60 - 56 * m), P(0, 1, 0.3 * math.cos(0.6 * m)), X, (52, 11, 56), W.BLUE if (i + m) % 4 == 0 else dd, "it is no good just having it in a box", 446, 1130) for i in range(3) for m in range(5) if np.linalg.norm(c + P(-60 + 60 * i, -100, -60 - 56 * m)) < 1115]
    bt = P(850, -440, 60); [fill(w, bt + P(46 * i, 0.004 * (46 * i) ** 2 * 1.0 + 40 * m, 60 * e), P(0, -0.3, e), X, (38, 17, 44), W.BLUE if m else GOLD, "he did not get out of the boat", 446, 1130) for i in range(-3, 4) for m in (0, 1) for e in (-1, 1) if np.linalg.norm(bt + P(46 * i, 100, 60 * e)) < 1110]; rod(bt + UP * 20, bt + UP * 330, 17, GOLD, "he did not get out of the boat", 44); [fill(w, bt + P(-60 + 40 * i, 130 + 52 * m, -20), P(0, 0, -1), UP, (37, 10, 48), W.BLUE if (i + m) % 2 else SILK, "he did not get out of the boat", 446, 1130) for i in range(4) for m in range(4)]
    for x in range(-12, 13): [fill(w, P(x * 92, -850, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else DUCHESS if (x + z) % 2 else GOLD, "he went up the street and down the street", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -850, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they said that he was the king", "he did not get out of the boat", "she said that he was her nephew", "he said that he was not", "he had got feathers", "it is no good just having it in a box")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "coat": eye([0, 140, -2050], [0, 20, 0], 78),
    "duchess": eye([-700, -100, -1550], [-240, -140, -40], 70),
    "silk": eye([620, -300, -1500], [160, -220, -40], 72),
}
PARTS = {"nucleus": "Hats", "membrane": "Suits", "cytoplasm": ("Button", "even"), "sky": "Dockside"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "TableCoral", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Delphinapterus", "Time", 2), ("Cotylorhiza", "Mass", 4), ("Otter", "Mass", 2), ("Enhydra", "Charge", 4), ("Egret", "Space", 4))]
HIVES = []
