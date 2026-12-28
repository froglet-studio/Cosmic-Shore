"""A fleet under full sail: nine tall ships on one long swell, every sail bellied by the same wind.

A sail is a sheet of panels curved both ways, bright on the side the wind fills. Hulls are planked in strakes and open at the hatch. The
swell is drawn in long crests, lifted where a ship rides over it, with a wake of two arms behind each.
"""
import math

import numpy as np

import land
import setting
import world as W

KEY = "fleet"
SEED = 443
NAME = "Full Sail"
DESCRIPTION = "Nine tall ships run before one wind over a swell that goes right round the world. Cut between the masts, skim the belly of a great sail, and cross the wakes behind them."
ORIGIN = {
    "maker": "a colony that grows a skin across a frame, and is carried by whatever pushes on it",
    "today": "nothing in a cell pushes, so nothing is worth catching the push of (ECOSYSTEM 41.3.3)",
    "needs": "a current every creature can feel, and a body shaped to hold it",
}
F = W.frame([0.22, 0.90, 0.38], [0.95, -0.12, -0.27])
#        where on the ball (round, up), size, the wind's lean on it
SHIPS = [(0.2, 0.34, 1.34), (1.12, -0.52, 1.14), (2.05, 0.30, 1.38), (3.0, -0.38, 1.20), (3.95, 0.52, 1.24), (4.75, -0.28, 1.36), (5.6, -0.80, 1.06), (1.1, 1.02, 1.0), (4.2, -1.12, 0.96)]
SEA = 482.0


def at(lon, lat, r=1.0):
    return (F[:, 1] * math.sin(lat) + (F[:, 0] * math.cos(lon) + F[:, 2] * math.sin(lon)) * math.cos(lat)) * r


def axes(lon, lat):
    """Up, forward along the wind, and to the side, all as the ship has them, heeled a little."""
    d = at(lon, lat)
    go = W.unit(at(lon + 0.01, lat) - at(lon - 0.01, lat))
    go = W.unit(go + 0.22 * math.sin(3 * lon) * np.cross(d, go))
    x = np.cross(d, go)
    h = 0.10 * (1 if lat > 0 else -1)
    return W.unit(d + x * h), go, W.unit(x - d * h)


def sail(w, foot, up, go, x, wide, tall, belly, team, band):
    """A square sail: narrower at the head, bellied down the wind, with a band of colour across it."""
    nu, nv = max(5, round(wide / 23)) | 1, max(3, round(tall / 26))

    def pos(u, v):
        ww = wide * (1 - 0.16 * v)
        return foot + up * tall * v + x * (u - 0.5) * ww + go * belly * (4 * u * (1 - u)) ** 0.7 * math.sin(math.pi * (0.10 + 0.82 * v))
    for i in range(nu):
        for j in range(nv):
            u, v = (i + 0.5) / nu, (j + 0.5) / nv
            a, b = pos(u + 0.5 / nu, v) - pos(u - 0.5 / nu, v), pos(u, v + 0.5 / nv) - pos(u, v - 0.5 / nv)
            w.plate(pos(u, v), np.cross(a, b), b, (np.linalg.norm(a) * 0.94, 5, np.linalg.norm(b) * 0.94), W.BLUE if band and i == nu // 2 else team)
    return pos


def ship(w, n):
    lon, lat, S = SHIPS[n]
    up, go, x = axes(lon, lat)
    base = at(lon, lat) * SEA
    team, trim = W.TEAMS[n % 3], W.BLUE                         # one colour to a ship, with white rails, spars and bands
    half, beam, deep = 185 * S, 40 * S, 58 * S

    def rib(f, k):
        """Point on the side of the hull: f from stern -1 to bow 1, k from keel 0 to rail 1."""
        full = max(0.0, 1 - abs(f) ** (3.2 if f < 0 else 2.2))
        w0 = beam * (0.42 + 0.58 * full if f < 0 else full ** 0.72) * (0.35 + 0.65 * k ** 0.55)
        sheer = 20 * S * f * f + (16 * S if f < -0.62 else 0) * k
        rake = 26 * S * k * max(0, f) ** 3
        return base + go * (f * half + rake) + up * (6 + deep * k + sheer * (0.3 + 0.7 * k)), w0
    w.part = "hull"
    m = 13
    for k in range(4):
        for i in range(m):
            f0, f1 = -1 + 2 * i / m, -1 + 2 * (i + 1) / m
            (p0, a0), (p1, a1) = rib(f0, (k + 0.5) / 4), rib(f1, (k + 0.5) / 4)
            if k == 2 and i % 3 == 1 and 1 < i < m - 2:
                continue                                         # a gun port you can see through
            for s in (-1, 1):
                q0, q1 = p0 + x * s * a0, p1 + x * s * a1
                l = q1 - q0
                hi, lo = rib((f0 + f1) / 2, (k + 1) / 4), rib((f0 + f1) / 2, k / 4)
                rise = (hi[0] + x * s * hi[1]) - (lo[0] + x * s * lo[1])
                w.plate((q0 + q1) / 2, np.cross(l, rise), l, (np.linalg.norm(rise) * 0.90, 7, np.linalg.norm(l) * 0.95), trim if k == 3 else team)
    p, a0 = rib(-1, 0.75)                                        # the stern: a wall of windows
    for i in (-1, 0, 1):
        for j in (0, 1):
            w.plate(p + x * i * a0 * 0.62 + up * (j * 24 - 8) * S - go * 5, go, up, (a0 * 0.52, 7, 20 * S), W.BLUE if i == 0 else trim)
    w.part = "deck"
    for i in range(1, m - 1):
        f = -1 + 2 * (i + 0.5) / m
        if i in (5, 7):
            continue                                             # open hatches
        c, a0 = rib(f, 0.80)
        w.plate(c, up, go, (a0 * 1.70, 6, 2 * half / m * 0.94), W.BLUE)
    w.sow(rib(-0.72, 0.84)[0], up, W.BED)
    w.sow(rib(0.30, 0.84)[0], up, W.LEDGE)
    # masts and sails
    for j, (f, H, wide) in enumerate(((-0.55, 330, 128), (0.02, 410, 168), (0.55, 360, 146))):
        foot = rib(f, 0.8)[0]
        H, wide = H * S, wide * S
        w.part = "mast"
        w.rod([foot, foot + up * H], 11 * S, 11 * S, 58, team)
        z = 34 * S
        for q, (t, k) in enumerate(((0.37, 1.0), (0.30, 0.78), (0.19, 0.55))):
            tall = H * t * 0.86
            w.part = "yard"
            w.rod([foot + up * (z + tall + 6) - x * wide * k * 0.56 + go * 9, foot + up * (z + tall + 6) + x * wide * k * 0.56 + go * 9], 7, 7, 52, W.BLUE)
            w.part = "sail"
            sail(w, foot + up * z + go * 13, up, go, x, wide * k, tall, 40 * S * k, team, True)
            z += tall + 13 * S
        w.part = "flag"
        for q in range(4):
            w.plate(foot + up * (H - 8) + go * (17 + 19 * q) + x * 5 * math.sin(1.6 * q + j), W.unit(x + go * 0.3 * math.cos(1.6 * q)), go, (15 - 2 * q, 4, 18), team)
        if j == 1:
            w.sow(foot + up * (H + 6), up, W.BASKET)
            w.part = "nest"
            for g in range(6):
                e = math.tau * (g + 0.5) / 6
                o = go * math.cos(e) + x * math.sin(e)
                w.plate(foot + up * H * 0.60 + o * 21 * S, o, up, (21 * S, 5, 15 * S), trim)
    # the bowsprit and its three-cornered sails
    bow, tip = rib(0.96, 0.95)[0], rib(1.0, 1.0)[0] + go * 100 * S + up * 40 * S
    w.part = "mast"
    w.rod([bow, tip], 9, 9, 44, trim)
    w.part = "jib"
    top = rib(0.55, 0.8)[0] + up * 300 * S
    for s in range(2):
        a, b, c = bow + (tip - bow) * (0.95 - 0.5 * s), top + (bow - top) * 0.10 * s, bow + (tip - bow) * (0.05 - 0.4 * s) + up * 26 * S
        rows = 7
        for r in range(rows):
            v = (r + 0.5) / rows
            l, q = a + (b - a) * v, c + (b - c) * v
            wide = np.linalg.norm(q - l) * 0.80
            if wide < 9:
                continue
            nn = W.unit(np.cross(b - a, c - a))
            for h in range(max(1, round(wide / 46))):
                t = (h + 0.5) / max(1, round(wide / 46))
                w.plate(l + (q - l) * (0.1 + 0.8 * t) + nn * (1 if s else -1) * (9 + 13 * math.sin(math.pi * v)), nn, q - l, (np.linalg.norm(b - a) / rows * 0.88, 5, wide / max(1, round(wide / 46)) * 0.94), team)
    w.part = "wake"
    for s in (-1, 1):
        pts = []
        for q in range(12):
            f = q / 11
            p = base - go * half * (0.9 + 1.7 * f) + x * s * (beam * 0.7 + 92 * f ** 0.9)
            pts.append(W.unit(p) * (SEA - 6 + 5 * math.sin(3 * f)))
        w.rod(np.array(pts), 13, 7, 40, W.BLUE, normal=lambda c: c)


def swell(w):
    """Long crests across the wind: each a line of water that climbs and falls, broken where a hull stands in it."""
    rng = np.random.default_rng(SEED)
    H = [(at(lo, la), axes(lo, la)[1], S) for lo, la, S in SHIPS]
    rows = 46
    for j in range(rows):
        lon = math.tau * j / rows
        lift = math.sin(lon * 11)
        run = []
        for k in range(61):
            lat = -1.30 + 2.60 * k / 60
            d = at(lon + 0.055 * math.sin(4 * lat + 2 * lon), lat)
            r = 463 + 11 * lift + 6 * math.sin(7 * lat + 3 * lon)
            clear = all(abs((d - h) @ g) > 0.45 * S or np.linalg.norm(np.cross(d - h, g)) > 0.115 * S for h, g, S in H)
            if clear:
                run.append(d * r)
            if not clear or k == 60:
                if len(run) > 4:
                    w.part = "swell"
                    w.rod(np.array(run), 25, 6, 48, W.BLUE, normal=lambda c, l=lift, o=lon: W.unit(c) + 0.25 * math.cos(o * 11) * np.cross(F[:, 1], W.unit(c)))
                    if j % 3 == 0:
                        p = run[len(run) // 2]
                        w.sow(W.unit(p) * (np.linalg.norm(p) + 6), W.unit(p), W.WATER)
                run = []
    w.part = "spray"
    for h, g, S in H:
        x = np.cross(h, g)
        for q in range(16):
            p = h * (SEA + rng.uniform(4, 46)) + g * S * rng.uniform(190, 235) + x * rng.choice([-1, 1]) * rng.uniform(16, 60)
            nn = W.unit(rng.normal(size=3))
            w.plate(p, nn, W.tangent_pair(nn)[0], (12, 6, 15), W.BLUE)


def weather(w):
    """What the wind is carrying: small round clouds, all their flat feet turned to the sea."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 330)
    w.part = "cloud"
    for k, p in enumerate(e.places(52, 105, 245, low=640)):
        setting.cloud(w, p, W.unit(p), min(150, 0.92 * float(e.clear(p)[0])), W.TEAMS[2] if k % 5 == 0 else W.BLUE, W.TEAMS[0] if k % 2 else W.TEAMS[2], k)


def build(w):
    for n in range(len(SHIPS)):
        ship(w, n)
    weather(w)
    swell(w)
    land.first(w, "jib")


def by(n, f, s, z, tf, tz, fov=86):
    lon, lat, _S = SHIPS[n]
    up, go, x = axes(lon, lat)
    b = at(lon, lat) * SEA
    return {"pos": (b + go * f + x * s + up * z).tolist(), "target": (b + go * tf + up * tz).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "abeam": by(0, 200, 560, 260, 0, 240, 84),
    "bow": by(2, 500, -260, 160, 0, 240),
    "deck": by(5, -150, 74, 190, 160, 200, 96),
    "masthead": by(3, -190, -120, 520, 220, 40, 92),
}
PARTS = {"nucleus": "Lightship", "membrane": "Krakenattack", "cytoplasm": ("Boat", "streams"), "sky": "Rightout"}
FLORA = [
    {"species": "Cattail", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.45},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Albatross", "Space", 3), ("Tern", "Time", 5), ("Flyingfish", "Charge", 5), ("Marlin", "Mass", 3))]
HIVES = []
