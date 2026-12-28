"""Light you home, sir? Mind the hole. That was the hole.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadatorchandhewentinfrontandhewasonlysmall"
SEED = 3983
NAME = "It Was a Farthing and He Took You Home in the Dark"
DESCRIPTION = "It is a street and it is the middle of the night and it is all black, and there is a boy with a torch. And they had not got any lamps in the street. And so if you were going home from a party you shouted, and a boy came, and he had a big stick with a rag on the end, and it was on fire. And he ran in front. And you gave him a farthing. And when you got home there was a thing by the door, it was like an ice cream cone upside down, it was iron, and he stuck his torch in it and it went out. And they are still there, on the old houses. And you had to pick a nice one. Because some of them took you down the wrong street, and there was a man waiting. And if there was a moon he did not get any money, and so he did not like the moon."
SUBJECT = "Link-boy, torchbearer in Georgian London, flambeau, iron link extinguisher beside the front door, moon cursers"
ORIGIN = {
    "maker": "a boy with a torch, he is running",
    "today": "a farthing, sir, and mind that, no, the other one",
    "needs": "a night with no moon, not even a bit of it",
}
HOUSE, STICK, FIRE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the torch, and the core is where it is burning, and the fire goes up round it
    FY = -800; PF = "it was a rag on a stick and it was on fire"
    for n in range(17):
        a = math.tau * n / 17; dd = P(math.cos(a), 0, math.sin(a))
        if math.sin(a) < -0.72: continue
        top = 940 + 110 * math.sin(n * 2.4)
        for i in range(12):
            y = -330 + (top + 330) * i / 11; t = (y + 330) / (top + 330); R = 500 * math.sin(min(1, 0.36 + 0.95 * t) * math.pi) ** 0.8 * (1 if t < 0.55 else 1 - 0.35 * (t - 0.55)) + 60; q = P(math.cos(a + 0.5 * t) * R, y, math.sin(a + 0.5 * t) * R)
            if np.linalg.norm(q) < 482: q = q * 492 / np.linalg.norm(q)
            if np.linalg.norm(q) > 1100: continue
            d2 = W.unit(P(q[0], 0, q[2])); fill(w, q, d2, W.unit(P(-0.5 * math.sin(a), 2, 0.5 * math.cos(a))), (max(34, 128 * (1 - 0.72 * t)), 13, 102), W.BLUE if (n + i) % 6 == 0 else FIRE, PF, 446, 1130)
    for m in range(6): R = 300 - 26 * m; y = -440 - 62 * m; [fill(w, P(math.cos(b) * R, y, math.sin(b) * R), W.unit(P(math.cos(b), -0.3, math.sin(b))), UP, (math.tau * R / 16 * 0.9, 20, 58), W.BLUE if (n + m) % 5 == 0 else STICK if m > 3 else FIRE if (n + m) % 2 else HOUSE, PF, 446, 1130) for n in range(16) for b in [math.tau * n / 16 + m * 0.2] if np.linalg.norm(P(math.cos(b) * R, y, math.sin(b) * R)) > 480]
    tube(w, [P(0, -800, 0), P(0, -1040, 0)], [104, 92], STICK, PF, 11, 62, lambda t, k: W.BLUE if k % 5 == 0 else STICK, th=14)
    # there he is, he is only small, and he has got one as well, and that is the man behind him with a wig on
    c = P(-250, FY + 14, -690); f = W.unit(P(-0.9, 0, -0.5)); PB = "the boy ran in front and he was only small"; man(w, c, W.unit(UP + f * 0.12), f, STICK, 1.6, ((0.9, 0.9), (-0.5, 0.3)), 0.7, part=PB); hd(c + f * 40 + UP * 292, 46, f, W.BLUE, FIRE, PB, False)
    a_, b_ = c + f * 160 + UP * 150, c + f * 200 + UP * 470; rod(a_, b_, 30, HOUSE, PB, 52, 3); [fill(w, b_ + P(math.cos(g * 1.26) * 30, 34 + 26 * (g % 3), math.sin(g * 1.26) * 30), P(math.cos(g * 1.26), 0, math.sin(g * 1.26)), UP, (44, 13, 92), FIRE if g % 3 else W.BLUE, PB, 446, 1130) for g in range(6)]
    c = P(170, FY + 14, -770); f = W.unit(P(-0.95, 0, -0.35)); PM = "that is the man, he has been at a party"; man(w, c, UP, f, FIRE, 1.75, ((0.9, 1.0), (0.3, 0.6)), 0.5, part=PM); hd(c + UP * 343, 48, f, W.BLUE, STICK, PM, True); disc(c + UP * 398, UP, 74, HOUSE, PM, 34, 16)
    # those are the houses, they are all shut, and there are the doors
    for i in range(10):
        a = math.radians(-198 + 24 * i) if i < 0 else math.radians(-22 + 25 * i); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); h = 8 + (i * 3) % 3
        for g in range(4):
            for m in range(h):
                q = d * 880 + T * (g - 1.5) * 92 + UP * (FY + 46 + 84 * m)
                if np.linalg.norm(q) > 1100: continue
                win = g in (0, 2) and m % 2 == 1; fill(w, q, -d, UP, (87, 14, 79), W.BLUE if win else STICK if (m == 0 or (g + m + i) % 9 == 0) else HOUSE, "it was all black and they were all shut", 446, 1130)
        [fill(w, d * 850 + T * e * 80 + UP * (FY + 46 + 84 * m) - T * 46, -d, UP, (22, 26, 79), FIRE, "it was all black and they were all shut", 446, 1130) for e in (-1, 1) for m in range(3)] if i % 2 else None
    # and that is the thing by the door, you put it in and it goes out
    o = P(690, -330, -330); PC = "you stick it in there and it goes out"
    for m in range(8):
        R = 176 - 20 * m; y = o[1] - 210 + 62 * m; k = max(6, round(math.tau * R / 62)); [fill(w, P(o[0] + math.cos(b) * R, y, o[2] + math.sin(b) * R), W.unit(P(math.cos(b), 0.3, math.sin(b))), W.unit(P(-0.32 * math.cos(b), 1, -0.32 * math.sin(b))), (math.tau * R / k * 0.9, 14, 58), W.BLUE if m == 1 or (n + m) % 7 == 0 else STICK, PC, 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    tube(w, [P(690, -20, -330), P(720, 90, -300), P(790, 120, -240)], [22, 22, 20], FIRE, PC, 6, 50, th=13); [fill(w, o + P(math.cos(b) * 60, -262 - 14 * (n % 2), math.sin(b) * 60), P(math.cos(b), 0, math.sin(b)), UP, (30, 13, 62), FIRE, PC, 446, 1130) for n in range(6) for b in [math.tau * n / 6]]
    # and he does not like the moon, and that is a hole
    o = P(-700, 640, -140); nn = W.unit(P(0.45, -0.1, -1)); u, v = W.tangent_pair(nn); PO = "he did not like the moon, it did it for nothing"
    for r in range(6): R = 24 + 38 * r; k = max(5, round(math.tau * R / 52)); [fill(w, o + (u * math.cos(b) + v * math.sin(b)) * R + nn * 40 * (1 - (r / 6) ** 2), W.unit(nn + (u * math.cos(b) + v * math.sin(b)) * 0.14 * r), -u * math.sin(b) + v * math.cos(b), (36, 14, math.tau * R / k * 0.9), STICK if (r + n) % 5 == 0 else W.BLUE if r % 2 else STICK, PO, 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    ux, uy = W.unit(np.cross(UP, nn)), UP; [fill(w, o + nn * 72 + ux * e * 70 + uy * 40, nn, W.unit(ux + uy * -0.5 * e), (24, 16, 76), HOUSE, PO, 446, 1130) for e in (-1, 1)]; [fill(w, o + nn * 72 + ux * 34 * g - uy * (92 - 9 * g * g * -1 + 0), nn, W.unit(ux + uy * -0.5 * g), (22, 16, 34), HOUSE, PO, 446, 1130) for g in range(-2, 3)]
    for r in range(12): R = 40 + 86 * r; k = max(5, round(math.tau * R / 86)); [fill(w, q, W.unit(P(0.12 * math.sin(n * 2.3 + r), 1, 0.12 * math.cos(n * 1.9))), P(-math.sin(a), 0, math.cos(a)), (74, 13, math.tau * R / k * 0.86), W.BLUE if (3 * n + r) % 13 == 0 else FIRE if R < 420 and (n + r) % 2 else HOUSE if (n + r) % 3 else STICK, "mind the hole, that was the hole", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 8, math.sin(a) * R)] if np.linalg.norm(q) < 1105 and R > 130 and np.linalg.norm(q - P(430, FY, -640)) > 110]
    [fill(w, P(430 + math.cos(b) * 116, FY - 44, -640 + math.sin(b) * 116), -P(math.cos(b), 0, math.sin(b)), UP, (56, 14, 84), W.BLUE if n % 3 == 0 else FIRE, "mind the hole, that was the hole", 446, 1130) for n in range(12) for b in [math.tau * n / 12] if np.linalg.norm(P(430 + math.cos(b) * 116, FY - 90, -640 + math.sin(b) * 116)) < 1110]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you stick it in there and it goes out", "the boy ran in front and he was only small", "he did not like the moon, it did it for nothing", "mind the hole, that was the hole")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "torch": eye([-150, 100, -1950], [0, 60, 0], 78),
    "boy": eye([-450, -350, -1850], [-120, -590, -700], 44),
    "cone": eye([1050, -100, -1650], [640, -260, -300], 48),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Zeus", "Mass", 4), ("Chauliodus", "Charge", 4), ("Tarsier", "Time", 4), ("Opabinia", "Charge", 4))]
HIVES = []
