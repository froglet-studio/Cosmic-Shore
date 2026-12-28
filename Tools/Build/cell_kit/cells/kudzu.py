"""A field in the south with something green all over it. You can still see what it was. There is a house, it has got one window left, and there is a car, with its lights on. Those tall ones were trees. And it is coming up over the core on the telephone wires.

It was brought in to hold the soil on. It has.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "kudzu"
SEED = 5628
NAME = "The Mower Is Under There Somewhere"
DESCRIPTION = "It does a foot a day. You can hear it if it is quiet. It was from Japan and it was at a big fair, and everybody said, that is a nice shade for the porch. And then the government gave it out. They paid you eight dollars a field. There was a man on the radio, and he had a club for it, with a queen. And it did what it was asked, and then it did the shed. You must shut the windows at night. A man went in for a glass of water, and when he came out he had not got a car. It has got a flower on it that smells of grape, right down inside, it is embarrassed about that. And you can eat it. You could have it with a bit of salt, but you would have to be quick. The only thing that has ever got the better of it was some goats. Fly low, over the top of everything, and round the light, and keep going. Do not park. It has just seen you. It is thinking about your left wing."
ORIGIN = {
    "maker": "a car with its lights on",
    "today": "a flora has done the shed",
    "needs": "a flora is thinking about your left wing",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


def build(w):
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def solid(at, frame, size, n, plate, dom, tag, keep=lambda e: True):
        """An egg of small tiles. `frame` is across, up, along."""
        w.part = tag; x, y, z = frame
        for i, e in enumerate(W.fibonacci(n)):
            e = np.asarray(e); o = W.unit(x * e[0] / size[0] + y * e[1] / size[1] + z * e[2] / size[2]); p = at + x * e[0] * size[0] + y * e[1] * size[1] + z * e[2] * size[2]
            if ok(p) and keep(e):
                w.plate(p, o, W.unit(z - o * (z @ o) + 0.01 * x), plate, dom(e) if callable(dom) else dom)
    def line(pts, step, wide, thick, dom, tag):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], step)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                w.plate(m, W.unit(m), W.unit(b - a), (wide, thick, np.linalg.norm(b - a) * 0.93), dom)
    def rod_(pts, wd, th, dom, tag, st=30):
        w.part = tag; run = W.resample([np.asarray(p, float) for p in pts], st)
        for a, b in zip(run, run[1:]):
            m = (a + b) / 2
            if ok(m):
                t = W.unit(b - a); nm = W.unit(m - t * (m @ t)); w.plate(m, nm, t, (wd, th, np.linalg.norm(b - a) * 0.93), dom)
    def person(hip, up, f, Q, arms, legs, hat, mouth, body, skin, trous, tag, hatkind=0):
        """arms, legs: pairs of (across, up, along) from the hip, in the person's own frame, before Q."""
        up = W.unit(up); f = W.unit(f - up * (f @ up)); x = np.cross(up, f); at = lambda v: hip + (x * v[0] + up * v[1] + f * v[2]) * Q
        solid(at((0, 66, 0)), (x, up, f), (54 * Q, 86 * Q, 42 * Q), 44, (31 * Q, 26, 33 * Q), body, tag + " body")
        c = at((0, 198, 8)); solid(c, (x, up, f), (46 * Q, 50 * Q, 46 * Q), 44, (26 * Q, 15, 27 * Q), skin, tag + " head")
        w.part = tag + " hat"
        if hatkind == 0:
            solid(c + up * 14 * Q, (x, up, f), (57 * Q, 60 * Q, 57 * Q), 44, (33 * Q, 16, 33 * Q), hat, tag + " hat", keep=lambda e: e[1] > 0.32)
        else:
            for m in range(12):
                b = math.tau * m / 12; o = x * math.cos(b) + f * math.sin(b); w.part = tag + " hat"; w.plate(c + up * 40 * Q + o * 74 * Q, up, o, (34 * Q, 15, 50 * Q), hat); w.plate(c + up * 72 * Q + o * 42 * Q, o, up, (20 * Q, 15, 46 * Q), hat)
        w.part = tag + " face"
        for s in (-1, 1):
            w.plate(c + f * 54 * Q + x * s * 17 * Q + up * 6 * Q, f, up, (15 * Q, 14, 18 * Q), hat)
        w.plate(c + f * 54 * Q - up * 20 * Q, f, up, (24 * Q, 14, (24 if mouth else 9) * Q), hat)
        for s, (el, hd) in zip((-1, 1), arms):
            rod_([at((52 * s, 122, 0)), at(el), at(hd)], 27 * Q, 25 * Q, body, tag + " arms", 40); w.part = tag + " hands"; w.plate(at(hd) + W.unit(at(hd) - at(el)) * 22 * Q, f, up, (32 * Q, 30, 34 * Q), skin)
        for s, (kn, ft) in zip((-1, 1), legs):
            rod_([at((30 * s, -4, 0)), at(kn), at(ft)], 34 * Q, 31 * Q, trous, tag + " legs", 42); d = W.unit(at(ft) - at(kn)); w.part = tag + " boots"; w.plate(at(ft) + d * 16 + f * 22 * Q, d, f, (34 * Q, 30, 66 * Q), hat)
        return at
    def pine(b, n, x, H, Wd, k, dom, trunk):                    # one small pine, standing whichever way `n` is
        z = np.cross(n, x); w.part = "pine trunks"
        for i in range(2):
            w.plate(b + n * (H * 0.10 + H * 0.17 * i), x, n, (15, 15, H * 0.16), trunk)
        for i in range(3):
            c = b + n * H * (0.36 + 0.22 * i); q = Wd * (1 - 0.27 * i)
            for j in range(5):
                v = math.tau * (j + 0.5 * (i % 2)) / 5 + k; o = x * math.cos(v) + z * math.sin(v); w.part = "pines"; w.plate(c + o * q * 0.52, W.unit(n * 0.8 + o * 0.6), W.unit(o * 0.8 - n * 0.6), (math.tau * q / 5 * 0.62, 9, q * 0.86), dom)
        w.part = "pines"; w.plate(b + n * H * 0.97, x, n, (15, 15, H * 0.15), dom)
    def hut(b, n, x, L):                                        # and one cottage, with the lamp lit
        z = np.cross(n, x); w.part = "cottage"
        for s in (-1, 1):
            for i in range(2):
                w.plate(b + x * s * L * 0.42 + z * L * 0.36 * (i - 0.5) * 2 * 0.62 + n * L * 0.26, x, n, (L * 0.42, 11, L * 0.46), leaf_); w.plate(b + z * s * L * 0.46 + x * L * 0.40 * (i - 0.5) + n * L * 0.26, z, n, (L * 0.36, 11, L * 0.46), leaf_)
            w.part = "cottage roof"
            for i in range(3):
                w.plate(b + z * s * L * 0.30 + x * L * 0.36 * (i - 1) + n * L * 0.70, W.unit(z * s * 0.7 + n * 0.72), W.unit(n * 0.7 - z * s * 0.72), (L * 0.34, 12, L * 0.80), second)
            w.part = "cottage"
        w.part = "cottage roof"; w.plate(b + x * L * 0.3 + n * L * 1.10, x, n, (L * 0.16, L * 0.16, L * 0.4), second)
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    X = -S; at = lambda x, y, z: X * x + U * y + G * z; ring = lambda v: X * math.cos(v) + G * math.sin(v)
    PICS = {
        "stag": ("............#...#..#.", "..........#.#..#..#..", "...........###.#.##..", ".............####....", ".............####....", "............######...", "............########.", "...........#####.###.", "..........#####......", "#..............#.....", "##############.......", "###############......", "###############......", ".##############......", ".######..######......", ".###.......####......", ".##.#.......#.##.....", ".#..#.......#..#.....", ".#..##......#..#.....", ".#...#......#..#.....", ".##..##.....##.##...."),
        "doe": ("............##.......", "............###......", "............#####....", "............###.##...", "...........####......", "..........####.......", "#########.###........", "#############........", "#############........", ".############........", ".#####..#####........", ".##.......###........", ".#.#......#.#........", ".#.#......#.#........", ".#.##.....#.#........", ".##.##....##.##......"),
        "fox": ("....................#.#..", "....................###..", "....................#####", "###......................", "######...###########.####", ".#######.###############.", "...#####.##############..", ".........############....", ".........###....###......", ".........#.#....#.#......", ".........#.##...#.##....."),
        "badger": (".....########.......", "...############.....", "..##############.##.", ".####################", ".################.###", "..###############....", "..###.......###.....", "..##........##......"),
        "hedgehog": ("...######....", ".##########..", "############.", "#############", ".##########..", "..##...##...."),
    }
    def cut(pic, foot, along, up, c, dom, tag, thick=16):      # an animal cut out in one flat piece, seen from the side
        rows = PICS[pic] if isinstance(pic, str) else pic; up = W.unit(up); along = W.unit(along - up * (along @ up)); n = np.cross(along, up); wide = max(map(len, rows))
        used = set(); w.part = tag
        for i, r in enumerate(rows):
            j = 0
            while j < len(r):
                if r[j] == "." or (i, j) in used: j += 1; continue
                e = j
                while e < len(r) and r[e] == r[j] and (i, e) not in used and e - j < 4: e += 1
                h = 1
                while i + h < len(rows) and h < (5 if e - j == 1 else 2) and all(k < len(rows[i + h]) and rows[i + h][k] == r[j] and (i + h, k) not in used for k in range(j, e)): h += 1
                used |= {(i + a, k) for a in range(h) for k in range(j, e)}
                p = foot + along * ((j + e) / 2 - wide / 2) * c + up * (len(rows) - i - h / 2) * c
                if ok(p): w.plate(p, n, up, ((e - j) * c * 0.95, thick, h * c * 0.95), dom[r[j]] if isinstance(dom, dict) else dom)
                j = e
    def crown(lumps, n, plate, dom, tag):                       # leaves on the outside only
        for i, (c, r) in enumerate(lumps):
            near = [q for k, q in enumerate(lumps) if k != i and np.linalg.norm(q[0] - c) < q[1] + r]
            for e in W.fibonacci(int(n * (r / 150) ** 2) + 6):
                e = np.asarray(e); p = c + e * r
                if ok(p) and all(np.linalg.norm(p - a) > b * 0.93 for a, b in near):
                    w.part = tag; w.plate(p, W.unit(e + 0.22 * np.array([math.sin(p[0]), math.sin(p[1]), math.sin(p[2])])), T.round_about(W.unit(e), p[0]), plate, dom)
    def folk(g, up, f, k, a, b, Q=1.0):                         # somebody, standing about
        f = W.unit(f - up * (f @ up)); sd = np.cross(up, f); solid(g + up * 58 * Q, (sd, up, f), (27 * Q, 52 * Q, 22 * Q), 24, (19 * Q, 12, 23 * Q), a, "small people"); solid(g + up * 132 * Q, (sd, up, f), (22 * Q, 23 * Q, 22 * Q), 14, (16 * Q, 11, 17 * Q), b, "small people")
        for e in (-1, 1):
            h = (70, 128, 40)[(k + (e > 0)) % 3]; rod_([g + up * 88 * Q + sd * e * 26 * Q, g + up * (66 + h * 0.2) * Q + sd * e * 52 * Q + f * 16 * Q, g + up * h * Q + sd * e * 50 * Q + f * 44 * Q], 13, 12, a, "small people", 28)
    Y = -610; hum = [(math.pi / 2 + 0.66, 720, 720, 118), (math.pi / 2 + 1.35, 780, 960, 128), (math.pi / 2 + 2.05, 740, 640, 122), (math.pi / 2 + 2.75, 790, 1040, 126), (math.pi / 2 - 2.70, 740, 760, 122), (math.pi / 2 - 1.95, 790, 900, 124), (math.pi / 2 - 1.30, 760, 560, 118)]
    HA = math.pi / 2 - 0.50; ho = ring(HA) * 700; hf = X; hg = G
    def H(x, g):                                                # you can still see what it was
        p = X * x + G * g; h = 22 + 16 * math.sin(x / 71) * math.cos(g / 63)
        for a, r_, H_, R in hum:
            d = np.linalg.norm(p - ring(a) * r_); th = math.atan2((p - ring(a) * r_) @ G, (p - ring(a) * r_) @ X); q = d / (R * (1 + 0.13 * math.sin(3 * th + r_)))
            if q < 1.7: h = max(h, 120 * (1.7 - q))
        dx, dg = (p - ho) @ hf, (p - ho) @ hg
        cx, cg = (p - cq) @ X, (p - cq) @ G
        if abs(cx) < 150 and abs(cg) < 66: h = max(h, 78 + (62 if -75 < cx < 70 else 0))
        return h
    cq = X * 300 * -1 * (1 if ho @ X > 0 else -1) + G * 690; SP = 47; k_ = 0
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, g = i * SP + 23 * (j % 2), j * SP; rr = math.hypot(x, g)
            if rr > 905: continue
            h = H(x, g); e = 12; gx, gg = (H(x + e, g) - H(x - e, g)) / (2 * e), (H(x, g + e) - H(x, g - e)) / (2 * e); steep = math.hypot(gx, gg); lo = min(H(x + SP, g), H(x - SP, g), H(x, g + SP), H(x, g - SP)); n = W.unit(U - X * max(-1.6, min(1.6, gx)) - G * max(-1.6, min(1.6, gg)))
            for q in range(max(1, min(22, int((h - lo) / 46)))):
                k_ += 1; y = h - 46 * q; out = W.unit(np.array(n) - U * (n @ U) + 1e-6 * X); nn = W.unit(n if q == 0 else out + 0.45 * U + 0.3 * ring(2.4 * k_)); p = X * x + G * g + U * (Y + y) + 12 * math.sin(2.1 * k_) * nn; w.part = "great vine"; ok(p) and np.linalg.norm(p) > 470 and w.plate(p, W.unit(nn + 0.16 * ring(1.7 * k_)), T.round_about(nn, k_), (48, 2.4, 50), leaf_)
                if k_ % 9 == 0 and q and np.linalg.norm(p) > 520:
                    for z in range(3): c = p + nn * 34 - U * 24 * z; w.part = "small grapes"; ok(c) and w.plate(c, nn, U, (26 - 6 * z, 15, 21), subject)
    lumps = []                                                  # those tall ones were trees
    for m, (a, r_, H_, R) in enumerate(hum):
        n = int(H_ / 105)
        for q in range(n):
            t = q / max(1, n - 1); c = ring(a) * r_ + ring(2.1 * q + m) * 30 * t + U * (Y + 70 + (H_ - 90) * t); rr = R * (1.02 - 0.48 * t + 0.16 * math.sin(2.7 * q + m)); lumps.append((c, rr))
            if q in (n // 2, n - 2): s = ring(a + (1.571 if (m + q) % 2 else -1.571)); lumps.append((c + s * (rr + 34) - U * 26, 66)); lumps.append((c + s * (rr + 62) - U * 118, 44))
    lumps = [(c, q) for c, q in lumps if np.linalg.norm(c) - q > 450 and np.linalg.norm(c) + q < 1100]; crown(lumps, 74, (48, 2.4, 52), leaf_, "great vine")
    for q, (c, rr) in enumerate(lumps):
        for z in range(5):
            o = ring(2.4 * z + q); b = c + o * (rr + 38) + U * (0.3 * rr * math.sin(3 * z + q))
            if any(np.linalg.norm(b - a) < s + 24 for a, s in lumps): continue
            for y in range(5): p = b - U * 25 * y; w.part = "small grapes"; ok(p) and np.linalg.norm(p) > 480 and w.plate(p, o, U, (40 - 7 * y, 15, 22), subject)
    def wall(o_, a_, b_, na, nb, n_, tri=False):                # and the house
        global_ = 0
        for i in range(na):
            for j in range(nb):
                u_, v_ = (i + 0.5) / na, (j + 0.5) / nb
                if tri and abs(u_ - 0.5) * 2 > 1 - v_ + 0.06: continue
                p = o_ + a_ * u_ + b_ * v_; w.part = "great house"; ok(p) and w.plate(p, W.unit(n_ + 0.13 * ring(2.3 * i + 3.1 * j)), W.unit(b_), (np.linalg.norm(a_) / na * 0.93, 4, np.linalg.norm(b_) / nb * 0.93), leaf_)
    hy = Y + 24; W2, D2 = 190, 120
    for z in (-1, 1): wall(ho + X * W2 * z - G * D2 + U * hy, G * 2 * D2, U * 210, 5, 4, X * z); wall(ho + X * W2 * z - G * D2 + U * (hy + 210), G * 2 * D2, U * 130, 5, 3, X * z, True); wall(ho - X * (W2 + 24) + G * (D2 + 26) * z + U * (hy + 192), X * 2 * (W2 + 24), G * -(D2 + 26) * z + U * 158, 8, 4, W.unit(U * D2 + G * 150 * z)); wall(ho - X * W2 + G * D2 * z + U * hy, X * 2 * W2, U * 200, 8, 4, G * z)
    def pane(c, wd, ht):
        for z in (-1, 1):
            for v in (-1, 1): w.part = "great window"; w.plate(c + X * z * wd * 0.27 + U * v * ht * 0.27, G, U, (wd * 0.44, 22, ht * 0.44), subject)
    pane(ho + G * 150 + X * 76 + U * (Y + 142), 96, 104)
    for i in range(4): w.part = "great window"; w.plate(ho + G * 150 - X * 78 + U * (Y + 26 + 46 * i), G, U, (74, 20, 42), subject)
    w.part = "great window"; w.plate(ho + X * 96 + U * (Y + 372), G, U, (52, 52, 84), subject)
    for z in (-1, 1): w.part = "great lamps"; w.plate(cq + G * 96 + X * z * 92 + U * (Y + 62), G, U, (46, 26, 40), subject)
    for i in range(3): w.part = "great lamps"; w.plate(cq + G * 98 + X * (i - 1) * 40 + U * (Y + 30), G, X, (18, 20, 36), second)
    man = ["..hhhhhh....","....ff......","....ff......","...bbbb.a...","..bbbbbaa...","..bbbb......","..bbbb......","..dddd......","..dddd......","..dd.dd.....","..dd..dd....","..bb..bb...."]
    cut(man, P(0, Y + 34, 720), X, U, 21, dict(h=subject, f=second, b=second, a=second, d=subject), "great man", 44)
    ends = []
    for m, a in enumerate((math.pi / 2 + 0.98, math.pi / 2 - 0.98)):   # and up over the core on the telephone wires
        b = ring(a) * 800; top = b + U * 400; w.part = "great poles"; T.stem(w, [b + U * (Y - 5), b + U * -100, top + U * 40], lambda t: 25 - 6 * t, 7, 48, second, thick=18); s = ring(a) ; ends.append((top, s))
        for z in range(-2, 3): w.plate(top + s * z * 44, U, s, (24, 24, 42), second)
    for q in (-1, 1):
        A_, B_ = ends[0][0] + ends[0][1] * 80 * q, ends[1][0] + ends[1][1] * 80 * q
        for i in range(30):
            t = (i + 0.5) / 30; sag = 110 * 4 * t * (1 - t); c = A_ * (1 - t) + B_ * t + U * (185 * 4 * t * (1 - t)) ; d = W.unit(B_ - A_); w.part = "small wires"; ok(c) and np.linalg.norm(c) > 480 and w.plate(c, U, d, (12, 12, np.linalg.norm(B_ - A_) / 30), second)
            for z in range(1 + int(3 * abs(math.sin(2.3 * i + q)))): p = c - U * (34 + 40 * z) + ring(2.4 * i) * 12; w.part = "great vine"; ok(p) and np.linalg.norm(p) > 480 and w.plate(p, W.unit(G + 0.5 * ring(1.9 * i + z)), U, (44 - 7 * z, 9, 42), leaf_)
    for i in range(26):
        e = np.asarray(W.fibonacci(26)[i]); q = W.unit(e[0] * X + e[1] * U + e[2] * G); w.sow(q * 1130, q, W.BED)
    first(w, "great window", "great lamps", "great man", "great poles")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(30, 20, 1095).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-560, 120, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(200, 880, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -420, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Phonebox", "membrane": "Riceterraces", "cytoplasm": ("Crowsdontmind", "even"), "sky": "Borrowedcow"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Time"), ("Beetle", "Mass"), ("Mouse", "Time"), ("Duskbat", "Space"), ("Moth", "Space"), ("Hummingbird", "Charge"))]
HIVES = []
