"""Procedural bioluminescent-fungi targets. Volume axes (D,H,W) = (z-up, y, x).
Each returns RGBA (4,S,S,S): body is dim, glow regions are bright saturated color."""
import math, numpy as np

def grid(s):
    lin = np.linspace(-1, 1, s)
    z, y, x = np.meshgrid(lin, lin, lin, indexing="ij")
    return z, y, x

def paint(occ, glow, body_rgb, glow_rgb):
    occ = occ.astype(np.float32); glow = (glow & occ.astype(bool)).astype(np.float32)
    rgb = np.zeros((3,) + occ.shape, np.float32)
    for c in range(3):
        rgb[c] = occ * (body_rgb[c] * (1 - glow) + glow_rgb[c] * glow)
    return np.concatenate([rgb, occ[None]], 0)

def cyl(x, y, z, cx, cy, r, z0, z1, lean=(0, 0)):
    dx = x - cx - lean[0] * (z - z0); dy = y - cy - lean[1] * (z - z0)
    return (dx**2 + dy**2 < r * r) & (z >= z0) & (z <= z1)

def cap(x, y, z, cx, cy, cz, R, h, thick=0.12):
    """dome cap: ellipsoid shell top half; returns (cap, underside)"""
    rr = ((x - cx) / R)**2 + ((y - cy) / R)**2
    top = cz + h * np.sqrt(np.clip(1 - rr, 0, 1))
    inside = (rr < 1) & (z >= cz) & (z <= top)
    under = inside & (z < cz + thick)
    return inside, under

G = -0.9  # ground plane (spore seeded here)

def lantern_cap(s):
    z, y, x = grid(s)
    stem = cyl(x, y, z, 0, 0, 0.13, G, 0.2)
    c, under = cap(x, y, z, 0, 0, 0.15, 0.62, 0.45)
    return paint(stem | c, under | (stem & (z > 0.0)), (0.25, 0.2, 0.3), (0.2, 1.0, 0.95))

def ghost_cluster(s):
    z, y, x = grid(s); occ = np.zeros_like(x, bool); glow = occ.copy()
    for cx, cy, top, R in [(0, 0, 0.55, 0.3), (-0.4, 0.25, 0.1, 0.24), (0.35, -0.3, -0.15, 0.22), (0.3, 0.4, 0.3, 0.2)]:
        st = cyl(x, y, z, cx * 0.3, cy * 0.3, 0.07, G, top, lean=(cx * 0.7 / (top - G), cy * 0.7 / (top - G)))
        c, u = cap(x, y, z, cx * 0.3 + cx * 0.7, cy * 0.3 + cy * 0.7, top, R, R * 0.9)
        occ |= st | c; glow |= c
    return paint(occ, glow, (0.3, 0.35, 0.3), (0.5, 1.0, 0.3))

def shelf_bracket(s):
    z, y, x = grid(s)
    trunk = cyl(x, y, z, -0.55, 0, 0.18, G, 0.9)
    occ = trunk.copy(); glow = np.zeros_like(occ)
    for zc, R in [(-0.45, 0.8), (0.05, 0.65), (0.5, 0.5)]:
        rr = (x + 0.55)**2 + y**2
        shelf = (rr < R * R) & (x > -0.55) & (np.abs(z - zc + 0.25 * rr) < 0.08)
        occ |= shelf; glow |= shelf & (rr > (R - 0.15)**2)
    return paint(occ, glow, (0.35, 0.22, 0.12), (1.0, 0.65, 0.1))

def coral_spire(s):
    z, y, x = grid(s); occ = np.zeros_like(x, bool); glow = occ.copy()
    def seg(p, q, r):
        p, q = np.array(p), np.array(q); d = q - p; L = (d**2).sum() + 1e-9
        t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1] + (z - p[2]) * d[2]) / L, 0, 1)
        return (x - p[0] - t * d[0])**2 + (y - p[1] - t * d[1])**2 + (z - p[2] - t * d[2])**2 < r * r
    def branch(p, ang, el, length, r, depth):
        nonlocal occ, glow
        q = (p[0] + length * math.cos(el) * math.cos(ang), p[1] + length * math.cos(el) * math.sin(ang), p[2] + length * math.sin(el))
        sg = seg(p, q, r); occ |= sg
        if depth == 0:
            glow |= seg(q, q, r * 1.6); occ |= seg(q, q, r * 1.6); return
        for da in (-1, 1):
            branch(q, ang + da * 1.4 + depth, max(0.5, el - 0.55), length * 0.95, max(0.1, r * 0.85), depth - 1)
    branch((0, 0, G), 0, math.pi / 2, 0.6, 0.15, 3)
    return paint(occ, glow, (0.3, 0.2, 0.35), (0.85, 0.3, 1.0))

def veil_lantern(s):
    z, y, x = grid(s)
    stem = cyl(x, y, z, 0, 0, 0.12, G, 0.55)
    c, _ = cap(x, y, z, 0, 0, 0.45, 0.3, 0.4)
    r = np.sqrt(x**2 + y**2); th = np.arctan2(y, x)
    skirt_r = 0.25 + 0.45 * np.clip((0.45 - z) / 1.1, 0, 1)
    shell = (np.abs(r - skirt_r) < 0.07) & (z < 0.45) & (z > -0.6)
    net = (np.abs(np.sin(6 * th)) < 0.45) | (np.abs(np.sin(9 * z)) < 0.4)
    veil = shell & net
    return paint(stem | c | veil, veil, (0.3, 0.3, 0.25), (0.1, 0.9, 1.0))

def puffball_orbs(s):
    z, y, x = grid(s); occ = np.zeros_like(x, bool); glow = occ.copy()
    for cx, cy, R in [(0, 0, 0.42), (0.5, 0.3, 0.28), (-0.45, 0.35, 0.25), (0.1, -0.55, 0.3), (-0.4, -0.35, 0.18)]:
        cz = G + R
        d2 = (x - cx)**2 + (y - cy)**2 + (z - cz)**2
        o = d2 < R * R; occ |= o
        glow |= o & (np.sin(14 * x) * np.sin(14 * y) * np.sin(14 * z) > 0.35)
    return paint(occ, glow, (0.4, 0.38, 0.3), (1.0, 0.95, 0.4))

def jelly_ear(s):
    z, y, x = grid(s)
    surf = y - 0.3 * np.sin(3 * z) * np.cos(2.5 * x) - 0.25 * (x**2)
    sheet = (np.abs(surf) < 0.09) & (x**2 + ((z + 0.1) / 1.0)**2 < 0.75)
    base = cyl(x, y, z, 0, 0, 0.1, G, -0.6)
    rim = sheet & (x**2 + (z + 0.1)**2 > 0.5)
    return paint(sheet | base, rim, (0.4, 0.15, 0.25), (1.0, 0.25, 0.55))

def lattice_cage(s):
    z, y, x = grid(s)
    cz = -0.15; r = np.sqrt(x**2 + y**2 + (z - cz)**2)
    shell = np.abs(r - 0.68) < 0.09
    holes = (np.cos(5 * np.arctan2(y, x)) * np.cos(5 * np.arccos(np.clip((z - cz) / (r + 1e-6), -1, 1)))) > 0.2
    cage = shell & ~holes & (z > G)
    core = r < 0.18
    stalk = cyl(x, y, z, 0, 0, 0.08, G, cz)
    return paint(cage | core | stalk, cage | core, (0.25, 0.1, 0.15), (1.0, 0.2, 0.6))

def pagoda_tiers(s):
    z, y, x = grid(s)
    stem = cyl(x, y, z, 0, 0, 0.09, G, 0.85)
    occ = stem.copy(); glow = np.zeros_like(occ)
    for zc, R in [(-0.45, 0.75), (0.0, 0.58), (0.4, 0.4), (0.72, 0.22)]:
        c, u = cap(x, y, z, 0, 0, zc, R, 0.18, thick=0.07)
        occ |= c; glow |= u
    return paint(occ, glow, (0.2, 0.25, 0.35), (0.3, 0.6, 1.0))

def fairy_ring(s):
    z, y, x = grid(s); occ = np.zeros_like(x, bool); glow = occ.copy()
    mat = (z < G + 0.1) & (np.abs(np.sqrt(x**2 + y**2) - 0.6) < 0.1)
    occ |= mat
    for k in range(7):
        a = 2 * math.pi * k / 7; cx, cy = 0.6 * math.cos(a), 0.6 * math.sin(a)
        top = -0.45 + 0.15 * math.sin(3 * a)
        occ |= cyl(x, y, z, cx, cy, 0.06, G, top)
        c, u = cap(x, y, z, cx, cy, top, 0.18, 0.15); occ |= c; glow |= c
    return paint(occ, glow | mat, (0.3, 0.3, 0.2), (0.6, 1.0, 0.5))

def trumpet(s):
    z, y, x = grid(s)
    r = np.sqrt(x**2 + y**2); t = np.clip((z - G) / 1.7, 0, 1)
    rad = 0.1 + 0.6 * t**2
    wall = (np.abs(r - rad) < 0.08 + 0.04 * (1 - t)) & (z > G) & (z < 0.8)
    solid = (r < 0.12) & (z > G) & (z < -0.4)
    ridges = wall & (np.sin(12 * np.arctan2(y, x)) > 0.3) & (t > 0.3)
    return paint(wall | solid, ridges, (0.35, 0.25, 0.1), (1.0, 0.8, 0.2))

def mycelium_web(s):
    z, y, x = grid(s); occ = np.zeros_like(x, bool); glow = occ.copy()
    rng = np.random.default_rng(7)
    nodes = [(0, 0, G + 0.05)] + [(rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), G + rng.uniform(0.02, 0.35)) for _ in range(9)]
    def seg(p, q, r):
        p, q = np.array(p), np.array(q); d = q - p; L = (d**2).sum() + 1e-9
        t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1] + (z - p[2]) * d[2]) / L, 0, 1)
        return (x - p[0] - t * d[0])**2 + (y - p[1] - t * d[1])**2 + (z - p[2] - t * d[2])**2 < r * r
    for i, n in enumerate(nodes[1:], 1):
        j = min(range(i), key=lambda k: sum((a - b)**2 for a, b in zip(nodes[k], n)))
        occ |= seg(nodes[j], n, 0.06)
        b = seg(n, n, 0.13); occ |= b; glow |= b
    # one fruiting body at the hub
    occ |= cyl(x, y, z, 0, 0, 0.07, G, -0.2); c, u = cap(x, y, z, 0, 0, -0.2, 0.25, 0.22); occ |= c; glow |= c
    return paint(occ, glow, (0.35, 0.35, 0.4), (0.4, 0.9, 1.0))

def anemone_stalk(s):
    """tall stalk crowned by a ring of glowing tendrils (sea-anemone mushroom)"""
    z, y, x = grid(s)
    stem = cyl(x, y, z, 0, 0, 0.11, G, 0.3)
    occ = stem.copy(); glow = np.zeros_like(occ)
    for k in range(8):
        a = 2 * math.pi * k / 8
        for t in np.linspace(0, 1, 10):
            px = 0.55 * t * math.cos(a); py = 0.55 * t * math.sin(a); pz = 0.3 + 0.5 * t - 0.6 * t * t
            ball = (x - px)**2 + (y - py)**2 + (z - pz)**2 < (0.11 - 0.04 * t)**2
            occ |= ball; glow |= ball & (t > 0.5)
    return paint(occ, glow, (0.3, 0.2, 0.3), (1.0, 0.4, 0.9))

def morel_honeycomb(s):
    z, y, x = grid(s)
    stem = cyl(x, y, z, 0, 0, 0.16, G, -0.2)
    head = (x**2 + y**2) / 0.38**2 + ((z - 0.25) / 0.6)**2 < 1
    pits = (np.sin(10 * x) + np.sin(10 * y) + np.sin(10 * z)) > 0.8
    hd = head & ~pits
    ridge = hd & ((np.sin(10 * x) + np.sin(10 * y) + np.sin(10 * z)) < -0.5)
    return paint(stem | hd, ridge, (0.4, 0.3, 0.2), (1.0, 0.5, 0.15))

SPECIES = {f.__name__: f for f in [lantern_cap, ghost_cluster, shelf_bracket, coral_spire, veil_lantern,
    puffball_orbs, jelly_ear, lattice_cage, pagoda_tiers, fairy_ring, trumpet, mycelium_web, anemone_stalk, morel_honeycomb]}
