"""Sign here, please. No, sorry, it is him. He is the letter.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heputastamponhisheadandhewentinthepostbox"
SEED = 4027
NAME = "He Posted Himself and His Mum Had to Sign for Him"
DESCRIPTION = "It is a postman and he has got a letter and the letter is a man. And he had read the rules, all of them, and the rules said that you could not send anything bigger than this, and they did not say anything about a person. And he thought, I wonder. And so he posted an onion, with the stamp on the onion. And he posted a turnip and he put the address on it with a knife. And a rabbit's skull, and the stamps were on the back and you had to read its nose. And his dog. And they all came. And a shirt collar, and seaweed, and a frying pan. And then he posted himself, and he went by bicycle, there was a man on a bicycle and he went next to it. And he did it again, and once it was dark and foggy. And he did it by registered post, so that he would not get lost. And his father had to sign for him. And he had got forty thousand autographs."
SUBJECT = "W Reginald Bray, Edwardian postal pranks, posted himself 1900, turnip and rabbit skull and Irish terrier"
ORIGIN = {
    "maker": "a postman, and he has got to carry him",
    "today": "sign here, and here, and mind his head",
    "needs": "forty more stamps, and a bigger letter box",
}
BOX, POST, ONION = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # that is the letter box, it is red, and it is ever so big, and the core is in the slot, it is him, he is going in
    PB = "it was an ordinary letter box and he was a letter"; FY = -800
    for r in range(17):
        y = -760 + 88 * r; R = 520 + 14 * math.cos(r)
        if r in (15, 16): R = 600 if r == 15 else 470
        k = round(math.tau * R / 86)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k
            if math.sin(a) < -0.36 and abs(y) < 470: continue
            q = P(math.cos(a) * R, y, 60 + math.sin(a) * R); fill(w, q, W.unit(P(math.cos(a), 0.9 if r == 16 else 0, math.sin(a))), UP, (math.tau * R / k * 0.9, 14, 83), W.BLUE if r in (1, 14) and n % 2 else POST if r in (1, 14, 15) else BOX, PB, 446, 1130) if 498 < np.linalg.norm(q) < 1085 else None
    for r in range(5): R = 60 + 86 * r; k = max(5, round(math.tau * R / 84)); [fill(w, q, W.unit(P(0.4 * math.cos(a), 1, 0.4 * math.sin(a))), P(math.cos(a), 0, math.sin(a)), (math.tau * R / k * 0.88, 14, 82), W.BLUE if (n + r) % 9 == 0 else BOX, PB, 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] for q in [P(math.cos(a) * R, 790 - 0.00055 * R * R, 60 + math.sin(a) * R)] if np.linalg.norm(q) < 1085]
    for i in range(15): x = (i - 7) * 72; [fill(w, P(x, y, -440 - 90 + 0.00042 * x * x), W.unit(P(0.0009 * -x, 0.5 * s_, -1)), X, (48, 34, 67), W.BLUE if i % 3 == 0 else POST, PB, 446, 1130) for (y, s_) in ((452, 1), (-452, -1))]
    # that is him, he has got a stamp on his hat, and there is the address, and his feet are out
    PF = "that is his face and it had got a stamp on it"
    for e in (-1, 1): ball(P(e * 135, 110, -490), P(44, 38, 24), W.BLUE, PF, 20, 13); ball(P(e * 128, 104, -514), P(18, 20, 13), BOX, PF, 12, 11); [fill(w, P(e * (64 + 40 * g), -84 - 12 * g + 26 * (g == 3), -512 + 10 * g), W.unit(P(0, 0.2, -1)), W.unit(P(e, -0.3 + 0.9 * (g == 3), 0)), (36 - 5 * g, 24, 40), ONION, PF, 446, 1130) for g in range(4)]
    [fill(w, P(0, 50 - 46 * g, -506 - 8 * g), -Z, UP, (28 + 10 * g, 26, 42), POST, PF, 446, 1130) for g in range(3)]; [fill(w, P((g - 2) * 40, -160 - 8 * (2 - abs(g - 2)), -498), -Z, X, (15, 24, 37), POST, PF, 446, 1130) for g in range(5)]
    for i in range(6):
        for m in range(5): q = P(330 + (i - 2.5) * 30, 330 + (m - 2) * 38, -300); fill(w, q * (520 / np.linalg.norm(q)), W.unit(q), UP, (27, 16, 35), W.BLUE if i in (0, 5) or m in (0, 4) else ONION if (i + m) % 2 else BOX, "that is the stamp and it is a penny one", 446, 1130)
    # and those are the other things, he posted an onion, and a turnip, and a rabbit's skull, and his dog, and they all came
    PT_ = "he posted an onion and a turnip and they came in the morning"
    tr = P(-560, FY + 130, -560); ball(tr, P(126, 118, 126), ONION, PT_, 84, 14, lambda d: W.BLUE if d[1] < -0.5 or abs(d[2] + 0.75) < 0.12 else ONION); [tube(w, [tr + UP * 116, tr + UP * 210 + P(math.cos(b), 0, math.sin(b)) * 44, tr + UP * 290 + P(math.cos(b), 0, math.sin(b)) * 120], [16, 14, 20], POST, PT_, 5, 48, th=11) for b in [math.tau * n / 5 for n in range(5)]]
    on = P(-240, FY + 84, -760); ball(on, P(78, 72, 78), POST, PT_, 46, 13, lambda d: W.BLUE if (math.atan2(d[2], d[0]) * 3) % 2 < 0.5 else POST); [fill(w, on + UP * (92 + 26 * g), Z, UP, (24 - 6 * g, 13, 30), W.BLUE, PT_, 446, 1130) for g in range(3)]
    beast(w, P(540, FY + 110, -640), UP, W.unit(P(-0.8, 0, -0.55)), POST, 1.6, legs=52, neck=(46, 40), ears=20, nose=34, tail=((-26, 40), (-30, 80)), trim=W.BLUE, part="that is his dog and he has got a label on"); sk = P(180, FY + 70, -800); ball(sk, P(44, 40, 66), W.BLUE, PT_, 26, 13); [fill(w, sk + P(e * 24, 60 + 40 * g, 40), X * e, W.unit(P(0.2 * e, 1, 0.3)), (26, 12, 38), W.BLUE, PT_, 446, 1130) for e in (-1, 1) for g in range(2)]
    # that is the postman, he is on a bicycle, and there is his dad, he has got to sign
    PP = "he went by registered post and his dad had to sign for him"; bk = P(720, FY + 100, -200); u = W.unit(P(-0.4, 0, -0.9)); v = P(-u[2], 0, u[0]); [fill(w, bk + u * e * 130 + (u * math.cos(b) + UP * math.sin(b)) * 82, u * math.cos(b) + UP * math.sin(b), -u * math.sin(b) + UP * math.cos(b), (15, 13, 40), W.BLUE if n % 4 == 0 else ONION, PP, 446, 1130) for e in (-1, 1) for n in range(12) for b in [math.tau * n / 12]]; [tube(w, [bk + a_, bk + b_], [12, 12], BOX, PP, 5, 48, th=10) for (a_, b_) in ((u * 130, u * 50 + UP * 110), (u * -130, u * -30 + UP * 110), (u * 50 + UP * 110, u * -30 + UP * 110))]; man(w, bk + UP * 96 - u * 20, UP, u, BOX, 1.3, ((0.9, 1.0), (0.9, 1.0)), 0.4, part=PP); hd(bk + UP * 352 - u * 20, 38, u, W.BLUE, POST, PP, False)
    c = P(-740, FY + 14, -150); f = W.unit(P(0.75, 0, -0.5)); man(w, c, UP, f, POST, 1.75, ((0.9, 1.0), (0.1, 0.1)), 0.0, part=PP); hd(c + UP * 343, 48, f, W.BLUE, ONION, PP, False)
    for i in range(70): b = i * W.GOLDEN; r = 560 + 440 * ((i * 0.7549) % 1); y = -560 + 1300 * ((i * 0.5698) % 1); q = P(math.cos(b) * r, y, math.sin(b) * r); fill(w, q, W.unit(P(math.sin(i), 0.8, math.cos(2 * i))), W.unit(P(math.cos(i), 0, math.sin(i))), (66, 11, 96), W.BLUE if i % 3 == 0 else (ONION, POST)[i % 2], "and there was the rest of the post and nobody was in that", 446, 1130) if 720 < np.linalg.norm(q) < 1085 and not (q[2] < -300 and abs(q[0]) < 560) else None
    floors.lay(w, "street", FY - 6, "that is the pavement and it was a foggy night", POST, ONION)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he posted an onion and a turnip and they came in the morning", "he went by registered post and his dad had to sign for him", "that is his face and it had got a stamp on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "box": eye([-120, 100, -1950], [0, 10, 0], 84),
    "things": eye([-250, -300, -1950], [-120, -640, -620], 46),
    "bicycle": eye([1200, -200, -1550], [560, -580, -330], 46),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Telegraph", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Charge", 2), ("Apteryx", "Mass", 4), ("Harvestman", "Time", 4), ("Olm", "Space", 4), ("Greyhound", "Space", 4))]
HIVES = []
