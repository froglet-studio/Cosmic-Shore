"""Eight fountains playing at once, no two in the same figure, and water that leaps from basin to basin between them.

Every jet is a thrown thing, so every line of water here is the same curve at some size: up slower and slower, over, and down. The figures
come only from where the nozzles stand and which way each one leans.
"""
import math

import numpy as np

import land
import world as W

KEY = "fountains"
SEED = 821
NAME = "Playing Fountains"
DESCRIPTION = "Eight great fountains at full play, each in its own figure. Fly up a crown of jets, dive under the bell of water, and run the arcades where the streams leap overhead."
ORIGIN = {
    "maker": "creatures that spit a line of prisms and let it fall where it will",
    "today": "nothing that is laid here ever flies an arc before it lands (ECOSYSTEM 41.3)",
    "needs": "a throw, and a line that remembers it",
}
H = W.frame([0.3, 0.5, 0.8], [0.9, -0.2, -0.2])
SITES = [W.unit(H @ d) for d in W.fibonacci(8)]
KIND = ("crown", "bell", "sheaf", "fan", "crown", "spiral", "bell", "sheaf")
G0 = 455.0


def jet(w, a, b, high, team, up, wide=13.0, share=(0.0, 1.0), break_from=0.8, n=None):
    """Water from a to b over a hill of the given height; toward its end it breaks into drops."""
    def at(q):
        return a + (b - a) * q + up * 4 * high * q * (1 - q)
    qs = np.linspace(*share, 200)
    pts = np.array([at(q) for q in qs])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    n = n or max(4, round(s[-1] / 42))
    edge = np.interp(np.linspace(0, s[-1], n + 1), s, qs)
    for i in range(n):
        p, q = at(edge[i]), at(edge[i + 1])
        m = (edge[i] + edge[i + 1]) / 2
        late = max(0.0, (m - break_from) / (1 - break_from)) if break_from < 1 else 0
        g = q - p
        out = np.cross(g, np.cross(up, g))
        if np.linalg.norm(out) < 1e-6:
            out = W.tangent_pair(W.unit(g))[0]
        w.plate((p + q) / 2, out, g, (wide * (0.75 + 0.5 * m) * (1 - 0.35 * late), 7, np.linalg.norm(g) * (0.92 - 0.45 * late)), team)


def basin(w, d, r, tall, team, trim, sides=30):
    """A round wall with a moulded lip, and water in it."""
    a, b = W.tangent_pair(d)
    w.part = "basin"
    for i in range(sides):
        e = math.tau * (i + 0.5) / sides
        o = a * math.cos(e) + b * math.sin(e)
        g = np.cross(d, o)
        L = 2 * r * math.tan(math.pi / sides)
        base = math.sqrt(G0 * G0 - r * r)
        w.plate(d * (base + tall / 2) + o * r, o, g, (tall, 11, L * 0.93), W.BLUE if i % 3 else trim)
        w.plate(d * (base + tall + 9) + o * (r + 5), d, g, (31, 11, L * 0.95), team)
        if i % 10 == 5:
            c = W.unit(d * base + o * (r + 62))
            w.sow(c * 457, c, (W.BED, W.CLIMB, W.LEDGE)[(i // 10) % 3])
    w.part = "pool"
    for ring in range(4):
        q = r * (0.2 + 0.2 * ring)
        m = max(6, round(math.tau * q / 46))
        for i in range(m):
            e = math.tau * (i + 0.5 * (ring % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (math.sqrt(G0 * G0 - r * r) + tall * 0.55 + 4) + o * q, d, np.cross(d, o), (r * 0.17, 5, math.tau * q / m * 0.88), W.BLUE)


def bowl(w, c, d, r, deep, team, trim, sides=18):
    a, b = W.tangent_pair(d)
    w.part = "bowl"
    for i in range(sides):
        e = math.tau * (i + 0.5) / sides
        o = a * math.cos(e) + b * math.sin(e)
        g = np.cross(d, o)
        for r0, h0, r1, h1, t in ((0.28 * r, -deep, 0.70 * r, -0.62 * deep, trim), (0.72 * r, -0.60 * deep, r, 0, team)):
            u = o * (r1 - r0) + d * (h1 - h0)
            m = (r0 + r1) / 2
            if r0 < 0.3 * r and i % 2:
                continue
            wide = math.tau * m / sides * (2 if r0 < 0.3 * r else 1)
            w.plate(c + o * m + d * (h0 + h1) / 2, W.unit(np.cross(g, u)), u, (wide * 0.86, 7, np.linalg.norm(u) * 0.95), t)


def shaft(w, d, r0, r1, team, trim):
    a, b = W.tangent_pair(d)
    w.part = "shaft"
    n = max(2, round((r1 - r0) / 36))
    for j in range(n):
        q = (j + 0.5) / n
        r = 17 + 11 * (1 - q) ** 2 + 5 * math.sin(3 * math.pi * q)
        for i in range(6):
            e = math.tau * (i + 0.5) / 6
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (r0 + (r1 - r0) * q) + o * r, o, d, (2 * r * math.tan(math.pi / 6) * 0.92, 7, (r1 - r0) / n * 0.9), trim if j % 3 == 1 else team)


def fountain(w, k):
    d = SITES[k]
    a, b = W.tangent_pair(d)
    team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    kind = KIND[k]
    r = (172, 150, 160, 158, 158, 164, 164, 150)[k]
    basin(w, d, r, 40, team, trim)
    base = math.sqrt(G0 * G0 - r * r) + 26

    def o(e):
        return a * math.cos(e) + b * math.sin(e)
    w.part = "jet"
    if kind == "crown":                                          # jets lean in from the rim and cross over a tiered stem
        for i in range(18):
            e = math.tau * i / 18
            jet(w, d * (base + 16) + o(e) * (r - 20), d * (base + 14) + o(e + 2.5) * r * 0.58, 235, third if i % 2 else team, d)
        for t, (h, q) in enumerate(((150, 84), (262, 54), (346, 31))):
            bowl(w, d * (base + h), d, q, 34 - 7 * t, trim, W.BLUE, 18 - 4 * t)
            w.part = "jet"
            m = (14, 10, 6)[t]
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                end = d * (base + (18, 152, 264)[t]) + o(e) * (q + (40, 22, 15)[t])
                jet(w, d * (base + h + 6) + o(e) * (q - 5), end, 14, W.BLUE, d, 10, break_from=0.7)
        shaft(w, d, base - 30, base + 330, team, trim)
        w.part = "jet"
        jet(w, d * (base + 356), d * (base + 370) + o(1) * 26, 105, third, d, 15)
    elif kind == "bell":                                         # one sheet thrown out flat from the top of a stem, falling all round
        top = base + 300
        shaft(w, d, base - 30, top - 14, trim, team)
        m = 26
        for i in range(m):
            e = math.tau * i / m
            w.part = "jet"
            for s in (0, 1):
                if s and i % 2:
                    continue
                if s == 0:
                    pts = [d * (top + 26 * q - 300 * q * q) + o(e) * (14 + 124 * q) for q in np.linspace(0.12, 1.0, 9)]
                    for j in range(8):
                        p, q = pts[j], pts[j + 1]
                        g = np.cross(d, o(e))
                        m_r = np.linalg.norm((p + q) / 2 - d * ((p + q) / 2 @ d))
                        w.plate((p + q) / 2, np.cross(g, q - p), q - p, (math.tau * m_r / m * 0.62, 6, np.linalg.norm(q - p) * 0.9), third if j % 3 == 1 else team if j > 5 else W.BLUE)
                else:
                    jet(w, d * (base + 14) + o(e + 0.12) * (r - 16), d * (base + 14) + o(e + 0.12) * 38, 88, trim, d, 11)
    elif kind == "sheaf":                                        # a hundred jets from one place, each a little further out than the last
        for ring, (m, out, high) in enumerate(((5, 26, 470), (9, 66, 370), (14, 104, 265), (19, 134, 160))):
            for i in range(m):
                e = math.tau * (i + 0.5 * (ring % 2)) / m
                jet(w, d * (base + 12) + o(e) * (13 + 15 * ring), d * (base + 14) + o(e) * (out + 6), high, (team, third, W.BLUE, trim)[ring], d, 12)
    elif kind == "fan":                                          # a peacock's tail: flat fans, one behind another
        x, y = o(0.6), np.cross(d, o(0.6))
        for g in (-1, 0, 1):
            for i in range(-7, 8):
                if g and abs(i) == 7:
                    continue
                lean = 0.13 * i
                reach = (430 if g == 0 else 300) * (1 - 0.18 * abs(lean))
                p = d * (base + 12) + y * g * 58 + x * i * 6.5
                v = d * math.cos(lean) + x * math.sin(lean) + y * g * 0.18
                q = p + v * reach
                w.part = "jet"
                m = 8
                for j in range(m):
                    f0, f1 = (j + 0.2) / m, (j + 1) / m
                    z0, z1 = (p + (q - p) * f - d * 60 * f * f * abs(lean) for f in (f0, f1))
                    w.plate((z0 + z1) / 2, y, z1 - z0, (7 + 13 * f1, 6, np.linalg.norm(z1 - z0) * (0.95 if j < 6 else 0.6)), (third if g == 0 else trim) if j in (5, 7) else team if j == 6 else W.BLUE)
    else:                                                        # the nozzles turn, so the water that left first has got furthest round
        for arm in range(6):
            for i in range(11):
                q = (i + 0.5) / 11
                e = math.tau * arm / 6 + 2.1 * q
                foot = d * (base + 12) + o(e) * (28 + 100 * q)
                jet(w, foot, foot + o(e + 0.5) * 32, 385 - 290 * q, (team, third, trim)[arm % 3], d, 11)
    if kind != "fan":
        w.sow(d * (base + (478 if kind == "crown" else 325 if kind == "bell" else 500)), d, W.BASKET)


def leaps(w):
    """Arcades: on the ground between two fountains a line of nozzles on each side throws across, and you fly beneath."""
    done = set()
    for k in range(8):
        near = sorted(range(8), key=lambda j: -SITES[j] @ SITES[k])[1:4]
        for j in near:
            if (min(j, k), max(j, k)) in done:
                continue
            done.add((min(j, k), max(j, k)))
            a, b = SITES[k], SITES[j]
            ang = math.acos(np.clip(a @ b, -1, 1))
            axis = W.unit(np.cross(a, b))
            free = ang - 2 * 200 / G0
            if free < 0.16:
                continue
            m = max(3, round(free * G0 / 50))
            for i in range(m):
                t = (ang - free) / 2 + free * (i + 0.5) / m
                c = a * math.cos(t) + np.cross(axis, a) * math.sin(t)
                g = np.cross(axis, c)
                w.part = "leap"
                s = 1 if i % 2 else -1
                p, q = (W.unit(c + axis * e * 0.17) * (G0 + 14) for e in (s, -s))
                jet(w, p, q, 150, W.TEAMS[(k + j) % 3], c, 13, break_from=0.85)
                w.part = "nozzle"
                w.plate(p - c * 4, c, g, (17, 17, 17), W.TEAMS[(k + j + 1) % 3])
                for e in (-1, 1):
                    kerb = W.unit(c + axis * e * 0.235)
                    w.plate(kerb * (G0 + 6), kerb, g, (17, 16, free * G0 / m * 0.9), W.TEAMS[(k + j + 1) % 3])


def floor(w):
    """The paving goes round each basin in rings, and meets the next one's rings half way."""
    w.part = "paving"
    for p in W.fibonacci(820):
        dots = [p @ s for s in SITES]
        k = int(np.argmax(dots))
        near = math.acos(np.clip(dots[k], -1, 1)) * G0
        if near < 186:
            continue
        g = W.unit(np.cross(SITES[k], p))
        w.plate(p * 450, p, g, (37, 6, 45), W.TEAMS[(k + 1) % 3] if int(near // 44) % 3 == 0 else W.BLUE)
        if int(p[1] * 7919) % 17 == 0:
            w.sow(p * 456, p, W.WATER)


def build(w):
    for k in range(8):
        fountain(w, k)
    leaps(w)
    floor(w)
    land.first(w, "nozzle", "bowl", "basin", "jet", "leap", "shaft")


def by(k, e, away, r, target, fov=88):
    d = SITES[k]
    a, b = W.tangent_pair(d)
    p = W.unit(d + (a * math.cos(e) + b * math.sin(e)) * away)
    return {"pos": (p * r).tolist(), "target": (d * target).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "crown": by(0, 0.5, 0.62, 760, 640),
    "bell": by(1, 2.0, 0.55, 700, 610),
    "sheaf": by(2, 3.4, 0.60, 780, 650),
    "fan": by(3, 2.2, 0.62, 760, 640),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Highdive", "cytoplasm": ("Leapyear", "streams"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Calla", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 6), ("Hummingbird", "Charge", 5), ("Swallow", "Space", 6), ("Crane", "Mass", 3), ("Silkmoth", "Space", 4), ("Firefly", "Charge", 5))]
HIVES = []
