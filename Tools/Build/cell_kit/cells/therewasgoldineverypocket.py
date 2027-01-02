"""It is a man and he is not allowed to have a bath.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasgoldineverypocket"
SEED = 3395
NAME = "He Was Not to Comb His Hair for Seven Years"
DESCRIPTION = "The war was over and nobody wanted a soldier. And he was sitting under some trees and somebody came, and he had a green coat on, and he had one foot that was not a foot. And he said, I will give you a lot of money, but I have to see if you are brave. And he said, look behind you. And there was a bear. And the soldier shot it. And the one with the foot said, good. Now, you have got to wear that bear. And you are to sleep in it. And you are not to wash, and you are not to comb your hair, and you are not to cut your nails, and it is for seven years. And you can have my coat to go under it. And when you put your hand in the pocket, there is always some money. So he did. And the first year was not too bad. And the second year he looked like a monster, and his hair was all over his face, and his beard was like a doormat, and there was cress coming up on him. And they made him sleep in the shed. And he gave everybody money. And there was an old man and he had not got any, and he was crying, and he paid for him. And the old man said, I have got three daughters, you can have one. And the first one ran off, and the second one said, I would sooner have a real bear. And the little one said, he was kind to dad. So he broke a ring in half, and he gave her one bit. And then it was the last day. And the one with the foot had to wash him. And he had to do his nails. And he was not very happy about it."
SUBJECT = "Bearskin, Grimm fairy tale: discharged soldier makes a pact with the devil in a green coat, wears a bear's hide unwashed seven years, bottomless pocket, half a ring, youngest daughter."
ORIGIN = {
    "maker": "somebody with one foot that is not a foot",
    "today": "it is the seventh year",
    "needs": "a comb",
}
BEAR, COAT, GOLD = W.TEAMS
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
    def hide(q, m, i): return W.BLUE if (i * 5 + m * 3) % 13 == 0 else GOLD if q[2] < -0.55 and (m + i) % 9 == 0 else BEAR
    rows(P(0, -60, 90), (700, 700, 560), 84, 11, "you have got to wear that bear", hide, lambda q: not (q[2] < 0.1 and (q[0] / 0.70) ** 2 + ((q[1] - 0.05) / 0.76) ** 2 < 1) and q[1] > -0.86)
    for i in range(200):                                                      # and it has not been brushed
        q = W.unit(P(math.sin(i * 2.399) * math.sqrt(1 - (1 - i / 125.0) ** 2), 1 - i / 125.0, math.cos(i * 2.399) * math.sqrt(1 - (1 - i / 125.0) ** 2)))
        if q[2] < 0.1 and (q[0] / 0.78) ** 2 + ((q[1] - 0.05) / 0.84) ** 2 < 1: continue
        b = P(0, -60, 90) + q * P(716, 716, 576); d = W.unit(q * 0.55 - UP * 0.85); [fill(w, b + d * (30 + 44 * m), q, d, (44 - 14 * m, 11, 44), W.BLUE if m == 1 and i % 4 == 0 else BEAR, "it has not been brushed", 446, 1130) for m in range(2) if np.linalg.norm(b + d * (30 + 44 * m)) < 1100]
    for i in range(32): a = math.tau * i / 32; e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, -10, -330) + e * P(490, 500, 0), W.unit(-Z + e * 0.3), e, (84, 34, 78), W.BLUE if i % 4 == 0 else COAT, "you can have my coat to go under it", 446, 1130)
    hb = P(0, 700, -200); rows(hb, (270, 200, 230), 52, 12, "he said look behind you and there was a bear", lambda q, m, i: W.BLUE if (i + 2 * m) % 9 == 0 else BEAR)
    tube(w, [hb + P(0, -40, -170), hb + P(0, -66, -290), hb + P(0, -74, -390)], [128, 106, 84], BEAR, "he said look behind you and there was a bear", 14, 44, lambda t, k: GOLD if t > 0.7 else BEAR, 17); disc(hb + P(0, -74, -404), -Z, 78, GOLD, "he said look behind you and there was a bear", 30, 14); ball(hb + P(0, -30, -424), (46, 32, 22), COAT, "he said look behind you and there was a bear", 22, 14)
    for g in (-1, 1): ball(hb + P(g * 110, 60, -196), 34, W.BLUE, "he said look behind you and there was a bear", 20, 13); ball(hb + P(g * 114, 60, -224), 17, COAT, "he said look behind you and there was a bear", 13, 11); er = hb + P(g * 200, 170, 10); disc(er, P(g * 0.2, 0.2, -1), 86, BEAR, "he said look behind you and there was a bear", 32, 26, lambda t: GOLD if t < 0.5 else BEAR)
    for m in range(9): x = (m - 4) * 24; [fill(w, hb + P(x, -150 - 26 * q, -380 + 4 * abs(m - 4) ** 1.5), P(0, 0, -1), UP, (18 - 5 * q, 16, 25), W.BLUE, "he said look behind you and there was a bear", 446, 1130) for q in range(3 if m % 2 == 0 else 2)]
    for g in (-1, 1):                                                         # you are not to cut your nails
        ar = [P(g * 650, 160, -60), P(g * 740, -60, -270), P(g * 640, -270, -480), P(g * 500, -330, -640)]; tube(w, ar, [150, 126, 104, 92], BEAR, "you are not to cut your nails", 15, 52, lambda t, k: W.BLUE if k % 4 == 3 else BEAR, 12); pw = P(g * 450, -340, -700); ball(pw, (108, 84, 92), BEAR, "you are not to cut your nails", 40, 16)
        for z in range(5): d = W.unit(P(-g * 0.45 + 0.28 * (z - 2) * 0.9, -0.1 - 0.12 * abs(z - 2), -1)); b = pw + P((z - 2) * 42, 16, -60); tube(w, [b, b + d * 70, b + d * 130 - UP * 34, b + d * 170 - UP * 84], [19, 17, 13, 8], COAT, "you are not to cut your nails", 6, 34, lambda t, k: W.BLUE if k == 0 else COAT)
    for m in range(13):                                                       # his beard was like a doormat
        x = (m - 6) * 62; L = 8 - abs(m - 6) // 2; [fill(w, P(x + 18 * math.sin(h * 1.1 + m), -440 - 62 * h - 0.0, -430 + 0.0016 * x * x - 22 * math.sin(h * 0.6)), P(0.25 * math.sin(m), 0.1, -1), P(0.25 * math.cos(h * 1.1 + m), -1, 0), (48 - 2.5 * h, 24, 58), GOLD if (h + m) % 6 == 0 else W.BLUE if (h * 2 + m) % 5 == 0 else COAT, "his beard was like a doormat", 446, 1130) for h in range(L) if np.linalg.norm(P(x, -440 - 62 * h, -430)) > 470]
    for n in range(10): x = (n - 5) * 84 + 30; b = P(x, -470 - 40 * (n % 3), -500); [fill(w, b + P(math.cos(q) * 24, 30, math.sin(q) * 24 - 20), P(math.cos(q) * 0.5, 1, math.sin(q) * 0.5 - 0.4), P(math.cos(q), 0, math.sin(q)), (26, 12, 36), BEAR, "there was cress coming up on him", 446, 1130) for q in (0.4, 2.5, 4.6)]
    for i in range(70): a = i * W.GOLDEN; r = 250 * math.sqrt((i + 0.5) / 70); p = P(-430 + math.cos(a) * r, -900 + 90 * (1 - r / 250) ** 1.5, -420 + math.sin(a) * r); fill(w, p, W.unit(P(0.4 * math.sin(i * 2), 1, 0.4 * math.cos(i * 3))), X, (44, 15, 44), W.BLUE if i % 6 == 0 else GOLD, "there is always some money", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i in range(9): fill(w, P(-450 + 14 * math.sin(i * 2), -470 - 46 * i, -760 + 26 * i), P(0.5 * math.sin(i * 2), 0.6, -1), X, (44, 13, 44), GOLD, "there is always some money", 446, 1130)
    dv = P(560, -850, -520); f = W.unit(P(-1, 0, -0.55)); s = np.cross(UP, f); tube(w, [dv + UP * 110, dv + UP * 210, dv + UP * 310], [78, 62, 48], COAT, "he was not very happy about it", 11, 40, lambda t, k: W.BLUE if k == 1 else COAT); ball(dv + UP * 368, 52, GOLD, "he was not very happy about it", 25, 13, lambda q: COAT if q[1] > 0.6 else GOLD)
    for g in (-1, 1): tube(w, [dv + UP * 404 + s * g * 26, dv + UP * 446 + s * g * 52, dv + UP * 490 + s * g * 46], [15, 12, 7], COAT, "he was not very happy about it", 6, 28); tube(w, [dv + UP * 110 + s * g * 34, dv + UP * 56 + s * g * 38 + f * 12, dv + s * g * 38], [26, 20, 24 if g > 0 else 14], COAT if g < 0 else GOLD, "he was not very happy about it", 7, 32); tube(w, [dv + UP * 290 + s * g * 54, dv + UP * 240 + s * g * 84 + f * 50, dv + UP * (262 if g > 0 else 200) + s * g * 60 + f * 130], [20, 17, 14], COAT, "he was not very happy about it", 7, 32)
    cm = dv + UP * 280 + f * 170 + s * 60; rod(cm - UP * 80, cm + UP * 90, 26, W.BLUE, "a comb", 34); [fill(w, cm + UP * (-70 + 24 * z) + f * 40, s, f, (13, 13, 56), GOLD, "a comb", 446, 1130) for z in range(7)]
    for n in range(3): c = P(-120 + 130 * n, -905, -640 - 10 * n); tube(w, [c, c + UP * 60, c + UP * 126], [58, 40, 24], (GOLD, COAT, BEAR)[n], "i have got three daughters", 10, 38, lambda t, k, n=n: W.BLUE if k == 0 else (GOLD, COAT, BEAR)[n]); ball(c + UP * 164, 30, (GOLD, COAT, BEAR)[n], "i have got three daughters", 18, 11)
    rg = P(300, -560, -760); [fill(w, rg + P(math.cos(a), math.sin(a), 0) * 84, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (34, 20, 26), W.BLUE if z % 4 == 0 else GOLD, "he gave her one bit", 446, 1130) for z, a in enumerate([math.radians(100 + 160 * v / 9) for v in range(10)])]
    for x in range(-12, 13): [fill(w, P(x * 88, -945, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else COAT if (x + z) % 2 else GOLD, "sleep in the shed", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -945, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said look behind you and there was a bear", "you are not to cut your nails", "he gave her one bit", "a comb", "his beard was like a doormat", "he was not very happy about it", "i have got three daughters", "there is always some money", "you have got to wear that bear")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bear": eye([-700, 640, -1300], [0, 340, -60], 74),
    "money": eye([-120, -620, -1620], [-60, -700, 0], 62),
    "side": eye([1180, 60, -760], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Hearts", "membrane": "Brambles", "cytoplasm": ("Coin", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lampris", "Mass", 4), ("Buceros", "Time", 4), ("Casuarius", "Charge", 2), ("Skunk", "Mass", 2), ("LaceBug", "Space", 4))]
HIVES = []
