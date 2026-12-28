"""It is a pair of shoes and there is somebody in them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "leftwhenshesaidright"
SEED = 3189
NAME = "They Would Not Come Off"
DESCRIPTION = "They were in the window, and they were red, and they were shiny. And the old lady could not see very well, so she did not know that they were red. And she wore them to church. And everybody looked at her feet, and all of the pictures did, and she did not sing, she only thought about her shoes. And there was an old soldier by the gate with a long beard. And he tapped them on the bottom, and he said, what pretty dancing shoes. Stick on tight. And she did one step. She only did one. And then she could not stop. She wanted to go right and they went left. And they went down the steps, and out of the gate, and out in the dark wood, and across the fields, and it rained, and it was sunny, and they went past her own house. And she could not even go in. There were thorns and it did not matter. And I am not going to say how they got them off. It is very bad. But she did, and she looked, and they were still going. They went off by themselves, over the field. And I had some new ones and they lit up. And they did it in assembly when it was the quiet bit."
SUBJECT = "The Red Shoes, Hans Christian Andersen, enchanted shoes that cannot stop dancing, old soldier with a red beard"
ORIGIN = {
    "maker": "a shop window, and somebody who could not see very well",
    "today": "they have gone past her own house",
    "needs": "the quiet bit",
}
SHOE, GIRL, THORN = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    sk = lambda t, a: 200 + 700 * t ** 0.8 + 0 * a                           # she only did one step
    for m in range(9):
        t = m / 8
        r = 190 + 390 * t ** 0.85
        n = max(12, round(math.tau * r / 86))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            fold = math.sin(7 * a + 3.0 * t)
            v = P(math.cos(a), 0, math.sin(a))
            y = 650 - 290 * t + 50 * fold * t - 60 * t * math.sin(a - 0.6)
            q = v * r + UP * y
            if 500 < np.linalg.norm(q) < 1115:
                fill(w, q, UP + v * (0.35 - 0.5 * fold * 0), v + UP * (-0.25 + 0.3 * fold), (math.tau * r / n * 0.92, 15, 92), W.BLUE if m == 8 or fold > 0.70 else GIRL, "and then she could not stop", 446, 1130)
    for m in range(8):                                                       # and there were more of them underneath
        t = m / 7
        r = 450 + 80 * t
        n = round(math.tau * r / 70)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            fold = math.sin(11 * a - 2 * t)
            v = P(math.cos(a), 0, math.sin(a))
            q = v * r + UP * (350 - 90 * t + 30 * fold * t)
            if v[2] < -0.25 and abs(v[0]) < 0.62 and r < 700:
                continue
            if 500 < np.linalg.norm(q) < 1115:
                fill(w, q, UP * 1.2 + v, v - UP * 0.5, (math.tau * r / n * 0.9, 13, 54), W.BLUE if fold > -0.05 else GIRL, "and then she could not stop", 446, 1130)
    w0 = P(0, 560, 0)
    tube(w, [P(0, 540, 20), P(10, 690, 10), P(30, 800, -10)], [150, 116, 134], GIRL, "she only thought about her shoes", 13, 46, lambda t, g: W.BLUE if t < 0.4 else GIRL)
    hd = P(70, 950, -40)
    ball(hd, (96, 104, 98), W.BLUE, "she only thought about her shoes", 40, 14, lambda q: SHOE if q[1] > 0.15 or q[2] > 0.25 else W.BLUE)
    for e in (-1, 1):                                                        # her hair went out too
        tube(w, [hd + P(70 * e, 10, 60), hd + P(190 * e, 0, 110), hd + P(300 * e, -90, 80)], [30, 26, 16], SHOE, "she only thought about her shoes", 7, 36, lambda t, g: W.BLUE if g == 0 else SHOE)
        fill(w, hd + P(36 * e, 0, -104), -Z, UP, (20, 20, 28), GIRL, "she only thought about her shoes", 446, 1130)
    tube(w, [P(-130, 780, 0), P(-330, 860, -90), P(-520, 800, -200), P(-640, 640, -330)], [54, 46, 40, 36], W.BLUE, "she wanted to go right and they went left", 8, 44, lambda t, g: GIRL if t < 0.6 else W.BLUE)
    tube(w, [P(150, 780, 0), P(360, 800, -110), P(560, 860, -160), P(690, 760, -250)], [54, 46, 40, 36], W.BLUE, "she wanted to go right and they went left", 8, 44, lambda t, g: GIRL if t < 0.6 else W.BLUE)
    def shoe(ank, toe, up, k):                                               # they were red and they were shiny
        f = W.unit(toe); u = W.unit(up - f * (up @ f)); s = np.cross(u, f)
        for i in range(17):
            t = i / 16
            x = (-110 + 460 * t) * k
            hw = (62 + 34 * math.sin(math.pi * (0.10 + 0.72 * t)) - 60 * max(0, t - 0.72) ** 1.3 * 2.2) * k
            top = (92 - 66 * min(1, max(0, (t - 0.10) / 0.45)) + (24 if t > 0.5 else 0) * math.sin(math.pi * min(1, (t - 0.5) * 2))) * k
            bot = -(6 + 26 * math.sin(math.pi * min(1, t * 1.2)) * -1) * k * 0.5
            for j in range(-5, 6):
                a = math.pi * (j / 10)
                q = ank + f * x + s * math.sin(a) * hw + u * (top * math.cos(a) + bot)
                if t < 0.52 and abs(j) < 3 and t > 0.08:                     # you put your foot in here
                    continue
                if np.linalg.norm(q) < 1115:
                    fill(w, q, s * math.sin(a) + u * (math.cos(a) + 0.05), f, (0.33 * hw + 9, 18, 28 * k), W.BLUE if (j, i % 5) == (3, 2) else SHOE, "they were red and they were shiny", 446, 1130)
            q = ank + f * x + u * (bot - 16 * k)
            if np.linalg.norm(q) < 1115:
                fill(w, q, u, f, (hw * 1.7, 14, 27 * k), GIRL, "they were red and they were shiny", 446, 1130)
        for m in range(4):
            fill(w, ank - f * 78 * k - u * (30 + 34 * m) * k, f, u, ((62 - 8 * m) * k, (56 - 8 * m) * k, 32 * k), W.BLUE if m == 3 else SHOE, "they were red and they were shiny", 446, 1130)
        for i in range(-3, 4):                                               # with a bow on
            for e in (-1, 1):
                fill(w, ank + f * 168 * k + u * (66 + 12 * abs(i)) * k + s * i * 24 * k, u, s, (44 * k, 15, 22 * k), W.BLUE if i == 0 else SHOE, "they were red and they were shiny", 446, 1130) if e > 0 else None
    a1 = P(-260, -650, -330); a2 = P(520, -350, -470)
    shoe(a1, P(-0.42, -0.35, -0.84), UP, 1.45); shoe(a2, P(0.86, 0.30, -0.42), UP + X * -0.3, 1.45)
    tube(w, [P(-180, 230, 480) * 1.02, P(-470, -90, 250), P(-480, -420, -60), a1 + UP * 60], [104, 92, 82, 62], W.BLUE, "she wanted to go right and they went left", 11, 52, lambda t, g: GIRL if int(t * 6) % 2 else W.BLUE)
    tube(w, [P(190, 230, 480) * 1.02, P(520, 40, 230), P(640, -120, -140), a2 + UP * 60], [104, 92, 82, 62], W.BLUE, "she wanted to go right and they went left", 11, 52, lambda t, g: GIRL if int(t * 6) % 2 else W.BLUE)
    for k in range(3):                                                       # out of the gate, and out in the dark wood
        for i in range(62):
            t = i / 61
            a = 0.8 + math.tau * (1.15 * t) + math.tau * k / 3
            r = 560 + 330 * math.sin(math.pi * t) ** 0.8 * (0.8 + 0.1 * k)
            q = P(math.cos(a) * r, -800 + 0 * t + 110 * math.sin(2 * math.pi * t + k) * (t if t < 0.8 else 0.8) - 40 * k, math.sin(a) * r)
            if 480 < np.linalg.norm(q) < 1112:
                tg = P(-math.sin(a), 0.1 * math.cos(6 * t), math.cos(a))
                fill(w, q, P(math.cos(a), 0.3, math.sin(a)), tg, (42, 38, 66), THORN if i % 7 else W.BLUE, "there were thorns and it did not matter", 446, 1130)
                if i % 3 == 0:
                    for e in (-1, 1):
                        v = W.unit(UP * e + P(math.cos(a), 0, math.sin(a)) * math.sin(i))
                        fill(w, q + v * 56, P(math.cos(a), 0, math.sin(a)), v, (17, 17, 62), W.BLUE if e > 0 else THORN, "there were thorns and it did not matter", 446, 1130)
    for n, (x, z, h) in enumerate(((-700, 330, 620), (-430, 640, 760), (420, 680, 700), (740, 330, 560))):       # the dark wood
        b = P(x, -830, z) * 0.98
        tube(w, [b, b + UP * h * 0.5 + X * 30 * math.sin(n), b + UP * h], [62, 46, 30], THORN, "out in the dark wood", 9, 52, lambda t, g: W.BLUE if g % 4 == 0 else THORN)
        for k in range(6):
            g = 2.4 * k + n
            p0 = b + UP * h * (0.45 + 0.10 * k)
            d = P(math.cos(g), 0.45, math.sin(g))
            q1 = p0 + d * 170
            if 520 < np.linalg.norm(q1) < 1090:
                T.limb(w, [p0, p0 + d * 90 + UP * 20, q1], 24, THORN, 44)
                for e in (-1, 1):
                    fill(w, q1 + P(math.sin(g) * 30 * e, 40, -math.cos(g) * 30 * e), Z, d + UP * e, (17, 17, 84), W.BLUE, "out in the dark wood", 446, 1130)
    for n in range(13):                                                      # they went off by themselves, over the field
        t = n / 12
        a = -2.7 + 2.35 * t
        q = P(math.cos(a) * 760, -900, math.sin(a) * 760)
        f = P(-math.sin(a), 0, math.cos(a)); s = P(math.cos(a), 0, math.sin(a)) * (34 if n % 2 else -34)
        for i in range(4):
            fill(w, q * 0.97 + s + f * 27 * i, UP, f, ((40, 50, 46, 26)[i], 22, 25), SHOE if i else W.BLUE, "they went off by themselves", 446, 1130)
    c = P(-60, -905, -690) * 0.98                                            # there was an old soldier by the gate
    c = P(130, -870, -640)
    man(w, c, UP, P(-0.9, 0, -0.3), THORN, 1.35, ((0.7, -0.2), (0.6, 0.5)), 0.15, hat=THORN, part="stick on tight, he said")
    for m in range(6):
        for i in range(-1, 2):
            fill(w, c + UP * 1.35 * (166 - 20 * m) + W.unit(P(-0.9, 0, -0.3)) * (58 + 3 * m) + P(-0.3, 0, 0.9) * i * (24 - 3 * m), P(-0.9, 0, -0.3), UP, (23 - 2 * m, 13, 26), SHOE, "stick on tight, he said", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they were red and they were shiny", "stick on tight, he said", "limb", "she only thought about her shoes", "they went off by themselves", "she wanted to go right and they went left", "there were thorns and it did not matter", "out in the dark wood", "and then she could not stop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "shoes": eye([120, -420, -1320], [100, -480, -300], 90),
    "above": eye([-420, 980, -640], [0, 420, 0], 100),
    "soldier": eye([-520, -700, -1120], [0, -640, -400], 86),
}
PARTS = {"nucleus": "Threeofthem", "membrane": "Horseshoes", "cytoplasm": ("Shoe", "even"), "sky": "Whosnext"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Alucita", "Mass", 4), ("Lacewing", "Space", 4), ("Colinus", "Charge", 4), ("Grasshopper", "Time", 4), ("OrchidMantis", "Mass", 4))]
HIVES = []
