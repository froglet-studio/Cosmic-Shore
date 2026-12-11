"""Procedural voxel targets for alpine cushion / moss / lichen flora.

Each species returns an RGBA volume (S,S,S,4) in [0,1], axis order (z=up, y, x).
Ground plane sits low in the volume; the NCA seed is placed at the occupied
voxel nearest the volume centre (see seed_pos).
"""
import math
import numpy as np


def grid(s):
    lin = np.linspace(-1.0, 1.0, s)
    z, y, x = np.meshgrid(lin, lin, lin, indexing="ij")
    return z, y, x


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def vnoise(s, freq, seed):
    """Smooth value noise in [-1,1] on an s^3 grid."""
    from scipy.ndimage import zoom
    rng = np.random.default_rng(seed)
    n = max(2, int(freq))
    base = rng.uniform(-1, 1, (n, n, n))
    return zoom(base, s / n, order=3)[:s, :s, :s]


def paint(occ, layers):
    """layers: list of (mask, colour) applied in order, later wins."""
    rgb = np.zeros(occ.shape + (3,), np.float32)
    for m, c in layers:
        rgb[m & occ] = c
    return np.concatenate([rgb * occ[..., None], occ[..., None].astype(np.float32)], -1)


GROUND = -0.35  # z of the ground surface


# 1 Moss campion: tight hemispherical dome dotted with pink flowers
def moss_campion(s):
    z, y, x = grid(s)
    zz = z - GROUND
    r = np.sqrt(x**2 + y**2 + (zz * 1.25) ** 2)
    occ = (r < 0.72) & (zz > -0.08)
    shell = r > 0.60
    rng = np.random.default_rng(1)
    flowers = np.zeros_like(occ)
    for _ in range(14):
        th, ph = rng.uniform(0, 2 * np.pi), rng.uniform(0.15, 1.35)
        cx, cy, cz = 0.66 * np.cos(th) * np.cos(ph), 0.66 * np.sin(th) * np.cos(ph), 0.66 * np.sin(ph) / 1.25
        flowers |= (x - cx) ** 2 + (y - cy) ** 2 + (zz - cz) ** 2 < 0.12**2
    return paint(occ, [(occ, hexc("2f5d2a")), (shell, hexc("4f8a3a")), (flowers & shell, hexc("e86fb0"))])


# 2 Saxifrage rosette mound: cluster of small rosette hemispheres
def saxifrage_cluster(s):
    z, y, x = grid(s)
    zz = z - GROUND
    occ = np.zeros_like(z, bool)
    rim = np.zeros_like(occ)
    centres = [(0, 0, 0.36), (0.42, 0.1, 0.26), (-0.38, 0.25, 0.27), (0.05, -0.45, 0.28),
               (-0.2, -0.3, 0.22), (0.3, 0.45, 0.22), (-0.45, -0.1, 0.2)]
    for cx, cy, rr in centres:
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (zz * 1.6) ** 2)
        m = (d < rr) & (zz > -0.06)
        occ |= m
        rim |= m & (d > rr * 0.7)
    return paint(occ, [(occ, hexc("5d7f6a")), (rim, hexc("b8d0c0"))])


# 3 Llareta: lumpy, noise-displaced dome mat
def llareta(s):
    z, y, x = grid(s)
    zz = z - GROUND
    n = vnoise(s, 6, 3)
    h = 0.55 * np.clip(1 - (x**2 + y**2) / 0.8**2, 0, None) ** 0.5 + 0.10 * n
    occ = (zz > -0.08) & (zz < h) & (x**2 + y**2 < 0.85**2)
    top = zz > h - 0.14
    return paint(occ, [(occ, hexc("3d5a1e")), (top, hexc("8fbf3a")), (top & (n > 0.45), hexc("c9e06a"))])


# 4 Haircap moss: field of thin stalks with brown capsules on a mat
def haircap_moss(s):
    z, y, x = grid(s)
    zz = z - GROUND
    mat = (zz > -0.08) & (zz < 0.08) & (x**2 + y**2 < 0.8**2)
    rng = np.random.default_rng(4)
    stalk = np.zeros_like(mat)
    cap = np.zeros_like(mat)
    for _ in range(13):
        cx, cy = rng.uniform(-0.6, 0.6, 2)
        hgt = rng.uniform(0.5, 1.0)
        rad = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        stalk |= (rad < 0.07) & (zz >= 0) & (zz < hgt)
        cap |= (rad**2 + (zz - hgt) ** 2) < 0.11**2
    occ = mat | stalk | cap
    return paint(occ, [(mat, hexc("2e6b2a")), (stalk, hexc("8a6a2a")), (cap, hexc("6b3a1a"))])


# 5 Star moss: stalks topped with star-shaped (6-armed) capitula
def star_moss(s):
    z, y, x = grid(s)
    zz = z - GROUND
    mat = (zz > -0.08) & (zz < 0.06) & (x**2 + y**2 < 0.75**2)
    occ = mat.copy()
    star = np.zeros_like(mat)
    for cx, cy, hgt in [(0, 0, 0.75), (0.42, 0.3, 0.55), (-0.4, 0.25, 0.6), (0.1, -0.45, 0.5), (-0.3, -0.35, 0.45)]:
        dx, dy = x - cx, y - cy
        rad = np.sqrt(dx**2 + dy**2)
        occ |= (rad < 0.06) & (zz >= 0) & (zz < hgt)
        ang = np.arctan2(dy, dx)
        arm = 0.12 + 0.12 * np.abs(np.cos(3 * ang)) ** 4
        st = (rad < arm) & (np.abs(zz - hgt) < 0.07)
        star |= st
        occ |= st
    return paint(occ, [(occ, hexc("6e8f2c")), (star, hexc("d6e85a"))])


# 6 Pixie-cup lichen: goblet stalks
def pixie_cup(s):
    z, y, x = grid(s)
    zz = z - GROUND
    crust = (zz > -0.08) & (zz < 0.05) & (x**2 + y**2 < 0.8**2)
    occ = crust.copy()
    cup = np.zeros_like(crust)
    rim = np.zeros_like(crust)
    for cx, cy, hgt in [(0, 0, 0.75), (0.45, 0.2, 0.55), (-0.4, 0.3, 0.6), (0.0, -0.45, 0.5)]:
        rad = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        occ |= (rad < 0.06) & (zz >= 0) & (zz < hgt - 0.2)
        t = (zz - (hgt - 0.25)) / 0.25
        inside = (t >= 0) & (t <= 1)
        rr = 0.06 + 0.18 * np.clip(t, 0, 1)
        c = inside & (np.abs(rad - rr) < 0.06) | ((t >= 0) & (t < 0.25) & (rad < rr))
        cup |= c
        rim |= inside & (t > 0.8) & c
    occ |= cup
    return paint(occ, [(crust, hexc("8a9a7a")), (occ & ~crust, hexc("a8b890")), (rim, hexc("b0402a"))])


# 7 Map lichen: thin crust slab on a boulder, voronoi tile colours with black rims
def map_lichen(s):
    z, y, x = grid(s)
    rock = (x**2 + y**2 + ((z + 0.6) * 1.4) ** 2) < 0.9**2
    rng = np.random.default_rng(7)
    pts = rng.uniform(-0.8, 0.8, (10, 2))
    d = np.stack([(x - px) ** 2 + (y - py) ** 2 for px, py in pts], -1)
    ds = np.sort(d, -1)
    lab = np.argmin(d, -1)
    edge = (np.sqrt(ds[..., 1]) - np.sqrt(ds[..., 0])) < 0.07
    rad = np.sqrt(x**2 + y**2 + ((z + 0.6) * 1.4) ** 2)
    crust = rock & (rad > 0.76)
    occ = rock
    cols = [hexc("c8d43a"), hexc("a6c22e"), hexc("dde05a")]
    layers = [(rock, hexc("6a6a6e"))]
    for i in range(3):
        layers.append((crust & (lab % 3 == i), cols[i]))
    layers.append((crust & edge, hexc("1a1a1a")))
    return paint(occ, layers)


# 8 Beard lichen: hanging strands from a twig
def beard_lichen(s):
    z, y, x = grid(s)
    twig = (np.sqrt(y**2 + (z - 0.55) ** 2) < 0.09) & (np.abs(x) < 0.85)
    rng = np.random.default_rng(8)
    strands = np.zeros_like(twig)
    for _ in range(11):
        cx = rng.uniform(-0.7, 0.7)
        L = rng.uniform(0.5, 1.2)
        sway = rng.uniform(-0.2, 0.2)
        t = (0.55 - z) / L
        px = cx + sway * np.clip(t, 0, 1) ** 2
        strands |= (np.sqrt((x - px) ** 2 + y**2) < 0.065) & (t >= 0) & (t <= 1)
    occ = twig | strands
    return paint(occ, [(twig, hexc("4a3626")), (strands, hexc("b9c98a"))])


# 9 Reindeer lichen: recursive branching cushion
def reindeer_lichen(s):
    z, y, x = grid(s)
    occ = np.zeros_like(z, bool)
    tips = np.zeros_like(occ)

    def seg(p, q, r):
        nonlocal occ
        p, q = np.array(p), np.array(q)
        v = q - p
        L2 = v @ v
        w = np.stack([z - p[0], y - p[1], x - p[2]], -1)
        t = np.clip((w @ v) / L2, 0, 1)
        d = w - t[..., None] * v
        occ |= (d**2).sum(-1) < r * r

    rng = np.random.default_rng(9)

    def branch(p, d, L, depth):
        q = p + d * L
        seg(p, q, 0.06)
        if depth == 0:
            tips[((z - q[0]) ** 2 + (y - q[1]) ** 2 + (x - q[2]) ** 2) < 0.08**2] = True
            return
        for k in range(2):
            a = rng.uniform(0, 2 * np.pi)
            nd = d + 0.65 * np.array([0.0, np.sin(a), np.cos(a)])
            nd /= np.linalg.norm(nd)
            branch(q, nd, L * 0.72, depth - 1)

    base = np.array([GROUND, 0, 0])
    for k in range(3):
        a = 2 * np.pi * k / 3
        d0 = np.array([1.0, 0.45 * np.sin(a), 0.45 * np.cos(a)])
        branch(base, d0 / np.linalg.norm(d0), 0.4, 3)
    occ |= tips
    return paint(occ, [(occ, hexc("d8dcc8")), (tips, hexc("a8b49a"))])


# 10 Rock jasmine: phyllotaxis dome (Fibonacci florets)
def rock_jasmine(s):
    z, y, x = grid(s)
    zz = z - GROUND
    r = np.sqrt(x**2 + y**2 + (zz * 1.4) ** 2)
    occ = (r < 0.7) & (zz > -0.08)
    shell = r > 0.56
    flo = np.zeros_like(occ)
    golden = np.pi * (3 - np.sqrt(5))
    N = 34
    for i in range(N):
        h = 1 - (i + 0.5) / N  # upper hemisphere only
        rad = np.sqrt(1 - h * h)
        th = golden * i
        cx, cy, cz = 0.66 * rad * np.cos(th), 0.66 * rad * np.sin(th), 0.66 * h / 1.4
        flo |= (x - cx) ** 2 + (y - cy) ** 2 + (zz - cz) ** 2 < 0.085**2
    return paint(occ, [(occ, hexc("3b6e3a")), (shell & flo, hexc("f4f0f6")), (shell & ~flo, hexc("5e9a4a"))])


# 11 Rock tripe: wavy leathery disc on a stub
def rock_tripe(s):
    z, y, x = grid(s)
    rad = np.sqrt(x**2 + y**2)
    ang = np.arctan2(y, x)
    surf = 0.05 + 0.18 * rad * np.sin(4 * ang) * rad
    disc = (rad < 0.82) & (np.abs(z - surf) < 0.09)
    under = disc & (z < surf)
    stub = (rad < 0.1) & (z < surf) & (z > -0.45)
    occ = disc | stub
    return paint(occ, [(occ, hexc("3a2e24")), (disc & ~under, hexc("6b5a44")), (under, hexc("1e1a16"))])


# 12 Glacier mouse: free-rolling moss ball, fuzzy green shell, brown core
def glacier_mouse(s):
    z, y, x = grid(s)
    n = vnoise(s, 8, 12)
    r = np.sqrt(x**2 + y**2 + (z * 1.15) ** 2) + 0.06 * n
    occ = r < 0.68
    shell = r > 0.5
    return paint(occ, [(occ, hexc("5a4128")), (shell, hexc("4f8f3a")), (shell & (n > 0.4), hexc("9fd06a"))])


SPECIES = {f.__name__: f for f in [moss_campion, saxifrage_cluster, llareta, haircap_moss, star_moss,
                                   pixie_cup, map_lichen, beard_lichen, reindeer_lichen, rock_jasmine,
                                   rock_tripe, glacier_mouse]}


def seed_pos(tgt):
    s = tgt.shape[0]
    occ = np.argwhere(tgt[..., 3] > 0.5)
    c = np.array([s // 2] * 3)
    return tuple(int(v) for v in occ[np.argmin(((occ - c) ** 2).sum(1))])
