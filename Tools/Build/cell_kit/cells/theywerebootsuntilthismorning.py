"""It is the lawn and there is a war on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywerebootsuntilthismorning"
SEED = 3411
NAME = "My Uncle Got the News on a Thursday and Lost by Tea"
DESCRIPTION = "My uncle had been in the war and he got hurt in it, and it was somewhere that he did not like to say. And people used to ask him where, and he said, by the gate, on the left as you go in. And they did not mean that. So he got a map to show them. And then he got a lot of maps. And his table was not big enough. And his man said, sir, there is the bowling green. And my uncle went red, because he was so happy. So they went down to the country. And his man dug it, and he had got only the one good knee. And they had a town, with gates, and there was a drawbridge that went, and there were walls the shape of a star. And every time there was something in the paper about the real one, they did it as well. So if they had knocked a hole in it over there on the Tuesday, then there was a hole in it here on the Saturday, when the post came. And they had some little cannons, and they had a whole lot more when his man cut up my grandad's best boots. And he had two pipes that went to all of them at once, and he puffed, and they all went off. And there was a widow next door, and she used to come over and look at his map. And her finger went along next to his finger. And he did not notice. He was looking for a ditch. And he had got a fly once, and it had been at him all through dinner. And he opened the window and he said, go on, there is plenty of room in the world for both of us."
SUBJECT = "Uncle Toby and Corporal Trim's bowling green fortifications, The Life and Opinions of Tristram Shandy by Laurence Sterne: siege of Namur, Vauban star fort, jackboot mortars, Widow Wadman."
ORIGIN = {
    "maker": "my uncle, and his man with the bad knee",
    "today": "there has been something in the paper",
    "needs": "the post",
}
BOOT, WALL, LAWN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def star(a, R): return R * (1 + 0.20 * abs(((a * 6 / math.tau) % 1) * 2 - 1) ** 1.0)                      # there were walls the shape of a star
    for q, (R, y0, H, th) in enumerate(((500, -430, 4, 34), (690, -600, 3, 30), (850, -720, 2, 28))):
        n = 60 + 18 * q
        for i in range(n):
            a = math.tau * (i + 0.5) / n; b = math.tau * (i + 1.5) / n; pa = P(math.cos(a), 0, math.sin(a)) * star(a, R); pb = P(math.cos(b), 0, math.sin(b)) * star(b, R); d = W.unit(pb - pa); nn = W.unit(np.cross(UP, d)); nn = nn if nn @ pa > 0 else -nn
            if q == 0 and pa[2] < -0.80 * star(a, R) and 0: continue
            for h in range(H): p = (pa + pb) / 2 + UP * (y0 + 76 * h) - nn * 10 * h; fill(w, p, nn + UP * 0.15, d, (73, th, np.linalg.norm(pb - pa) * 0.95), W.BLUE if h == H - 1 and i % 2 else LAWN if (i * 3 + h * 5) % 13 == 0 else WALL, "walls the shape of a star", 446, 1130) if 440 < np.linalg.norm(p) < 1095 else None
            p = (pa + pb) / 2 + UP * (y0 + 76 * H - 28) - nn * 46; fill(w, p, UP, d, (70, 20, np.linalg.norm(pb - pa) * 0.95), LAWN, "there is the bowling green", 446, 1130) if 440 < np.linalg.norm(p) < 1095 else None
            p = (pa + pb) / 2 + UP * (y0 - 36) + nn * 70; fill(w, p, UP + nn * 0.2, d, (100, 20, np.linalg.norm(pb - pa) * 0.95), W.BLUE if i % 5 == 0 else LAWN, "there is the bowling green", 446, 1130) if 440 < np.linalg.norm(p) < 1095 else None
    for g in range(6):                                                        # they had a town, with gates
        a = math.tau * g / 6 + math.tau / 12; c = P(math.cos(a), 0, math.sin(a)) * 500; c[1] = -160
        [fill(w, c + UP * (52 * h) + P(math.cos(q), 0, math.sin(q)) * 52, P(math.cos(q), 0, math.sin(q)), UP, (36, 16, 49), W.BLUE if h == 1 else WALL, "they had a town, with gates", 446, 1130) for h in range(3) for q in [math.tau * z / 8 for z in range(8)] if np.linalg.norm(c + UP * 52 * h + P(math.cos(q), 0, math.sin(q)) * 52) > 440]; [fill(w, c + UP * (170 + 40 * m) + P(math.cos(q), 0, math.sin(q)) * (40 - 14 * m), P(math.cos(q), 0.7, math.sin(q)), UP - P(math.cos(q), 0, math.sin(q)) * 0.7, (36 - 12 * m, 13, 44), BOOT, "they had a town, with gates", 446, 1130) for m in range(2) for q in [math.tau * z / 7 for z in range(7)]]
    for i in range(48):                                                       # he puffed and they all went off
        a = math.tau * i / 48; e = P(math.cos(a), math.sin(a), 0); [ball(e * (560 + 50 * math.sin(i * 1.9)) + Z * (120 * math.cos(i * 2.7)) , 62 + 18 * math.sin(i * 1.3), W.BLUE if i % 5 == 0 else LAWN if i % 2 else BOOT, "and they all went off", 38, 13)] if e[1] > 0.12 else None
    def boot(c, f, k, dom, part):                                             # my grandad's best boots
        f = W.unit(f); s = W.unit(np.cross(UP, f)); u = W.unit(UP * 0.55 + f * 0.85); 
        for h in range(7):
            R = (62 + 6 * h) * k; [fill(w, c + u * (40 + 54 * h) * k + (s * math.cos(q) + np.cross(u, s) * math.sin(q)) * R, s * math.cos(q) + np.cross(u, s) * math.sin(q), u, (math.tau * R / 12 * 0.94, 17, 51 * k), W.BLUE if h == 6 or (h == 3 and z % 2) else WALL if h == 5 else dom, part, 446, 1130) for z, q in enumerate([math.tau * v / 12 for v in range(12)])]
        d2 = W.unit(np.cross(s, u)); d2 = d2 if d2[1] < 0 else -d2; t = c - f * 20 * k; tube(w, [c + u * 30 * k, c + d2 * 60 * k + f * 0, c + d2 * 140 * k + u * 10 * k, c + d2 * 210 * k + u * 30 * k], [66 * k, 66 * k, 58 * k, 38 * k], dom, part, 11, 40 * k, lambda tt, z: W.BLUE if tt > 0.86 else dom)
        [fill(w, c - u * 58 * k + d2 * (30 + 46 * z) * k, -u, d2, (96 * k, 22, 43 * k), WALL if z else W.BLUE, part, 446, 1130) for z in range(4)]
    boot(P(-640, -420, -470), P(-0.1, 0, -1), 1.15, BOOT, "my grandad's best boots"); boot(P(620, -420, -480), P(0.1, 0, -1), 1.15, BOOT, "my grandad's best boots"); boot(P(-300, -760, -640), P(-0.35, 0, -1), 0.75, BOOT, "my grandad's best boots"); boot(P(360, -760, -640), P(0.35, 0, -1), 0.75, BOOT, "my grandad's best boots")
    un = P(-40, -950, -560); man(w, un, UP, W.unit(P(0.15, 0, 1)), WALL, 1.5, ((1.2, 1.0), (0.8, 1.6)), 0.0, hat=BOOT, part="my uncle went red"); rod(un + P(-80, 200, 60), un + P(-150, 40, 100), 13, BOOT, "my uncle went red", 40); tr = P(150, -950, -590); man(w, tr, UP, W.unit(P(-0.4, 0, 1)), LAWN, 1.45, ((0.6, 1.2), (1.0, 0.6)), 0.5, hat=BOOT, part="his man had only got the one good knee")
    for g in (-1, 1): tube(w, [un + P(20 + 30 * g, 260, 60), un + P(120 * g, 330, 40), un + P(260 * g, 250, 10), un + P(400 * g, 330, 30)], [9, 9, 9, 9], W.BLUE, "he had two pipes that went to all of them", 5, 38, lambda t, k: WALL if k % 3 == 0 else W.BLUE)
    wd = P(740, -900, -200); tube(w, [wd, wd + UP * 90, wd + UP * 200, wd + UP * 280], [130, 92, 48, 42], BOOT, "there was a widow next door", 13, 44, lambda t, k: W.BLUE if k in (1, 4) else BOOT); ball(wd + UP * 336, 50, WALL, "there was a widow next door", 24, 13, lambda q: W.BLUE if q[1] > 0.4 else WALL)
    mp = P(-700, -760, -120); [fill(w, mp + P(x * 62, 30 * math.cos(x * 0.8), z * 62), UP + P(0.35 * math.sin(x * 0.8), 0, 0), X, (59, 13, 59), W.BLUE if (x + z) % 3 == 0 else WALL if (x * z) % 2 else LAWN, "so he got a map to show them", 446, 1130) for x in range(-3, 4) for z in range(-2, 3) if np.linalg.norm(mp + P(x * 62, 0, z * 62)) < 1095]
    fl = P(330, 640, -480); ball(fl, (30, 28, 62), BOOT, "there is plenty of room in the world for both of us", 22, 12); [fill(w, fl + P(g * (40 + 44 * m), 22 + 8 * m, 30 + 20 * m), UP, P(g, 0.2, 0.4), (40 - 6 * m, 11, 42), W.BLUE, "there is plenty of room in the world for both of us", 446, 1130) for g in (-1, 1) for m in range(3)]; [ball(fl + P(g * 16, 6, -66), 15, WALL, "there is plenty of room in the world for both of us", 12, 10) for g in (-1, 1)]
    for i in range(260): a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 260); p = P(math.cos(a) * r, -940 + 0.00009 * 0, math.sin(a) * r); fill(w, p, UP, X, (72, 16, 84), W.BLUE if i % 6 == 0 else LAWN, "there is the bowling green", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there is plenty of room in the world for both of us", "my uncle went red", "his man had only got the one good knee", "he had two pipes that went to all of them", "my grandad's best boots", "there was a widow next door", "they had a town, with gates")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "uncle": eye([40, -560, -1680], [0, -720, 0], 60),
    "star": eye([-300, 1080, -700], [0, -200, 0], 84),
    "side": eye([1180, 60, -720], [0, -60, 0], 88),
}
PARTS = {"nucleus": "Castle", "membrane": "Nextdoor", "cytoplasm": ("Bugle", "streams"), "sky": "Hamlet"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 4), ("Bee", "Mass", 3))]
HIVES = []
