"""A volcano in the middle of its great eruption, and the five lesser ones it has woken.

The mountain is a shell: its crater opens on a hall with a column of fire in it, and tubes lead out through the flanks. Above the crater
stands the cloud, built of domes that swell out of one another, spreading under the roof of the world into an anvil. Lightning
runs up inside it, bombs fly over it on long arcs, and lava runs down between the ribs of the mountain and round the core.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "eruption"
SEED = 233
NAME = "Eruption"
DESCRIPTION = "A volcano at the height of its fury. Dive through the crater into the hall of fire, burst out of a lava tube in the mountain's side, then climb the cloud among the falling bombs."
ORIGIN = {
    "maker": "a nucleus that held too much and split its own ground",
    "today": "a nucleus gives nothing off, and mass that is thrown does not fly (ECOSYSTEM 41.3.3)",
    "needs": "pressure under the ground that builds as a cell fills, and prisms that are thrown and fall back",
}
POLE = W.unit([0.2, 1.0, 0.3])
U, V = W.tangent_pair(POLE)
BASE, TOP = 436.0, 668.0
LESSER = [W.unit(np.array(d, float)) for d in ((1, -0.15, 0.35), (-0.9, -0.05, 0.75), (-0.5, -0.3, -1), (0.85, -0.65, -0.8), (-0.1, -1, 0.35))]


def off(axis, a, wide, high):
    """A place `wide` units from `axis` towards bearing a, `high` units over the core's middle, bent to follow the ground."""
    u, v = W.tangent_pair(axis)
    g = u * math.cos(a) + v * math.sin(a)
    th = wide / high
    return (axis * math.cos(th) + g * math.sin(th)) * high


def flank(t):
    """How wide the mountain is at t, 0 at the foot and 1 at the rim of the crater."""
    return 118 + 372 * (1 - t) ** 1.9


def mountain(w):
    """Ribs of rock from the crater to the ground, with lava in every third gully; then the crater's rim and the hall inside."""
    ribs = 42
    for k in range(ribs):
        a0 = math.tau * k / ribs
        lava = k % 3 == 0
        sector = W.TEAMS[(k // 6) % 2]
        w.part = "lava" if lava else "rib"
        stop = 0.0 if lava else 0.05 * (k % 4)
        pts = []
        for t in np.linspace(1, stop, 40):
            a = a0 + 0.13 * math.sin(5 * t + k * 1.7) * (1 - t)
            pts.append(off(POLE, a, flank(t) * (0.95 if lava else 1.03 + 0.03 * (k % 3)), BASE + 8 + (TOP - BASE) * t ** 1.12))
        gone = k % 14 == 4                                      # three gullies are open: the mouths of the lava tubes
        width = lambda t: 0.52 + 1.55 * t ** 1.25
        if gone:
            pts = pts[:14]
            w.rod(pts, 21, 7, 34, sector, normal=lambda c: W.unit(c - POLE * 520), taper=lambda t: 0.52 + 0.4 * t)
            continue
        w.rod(pts, 24 if lava else 21, 5 if lava else 8, 36, (lambda j, n: W.GOLD) if lava else (lambda j, n, k=k, s=sector: W.BLUE if (j + k) % 5 == 0 else s),
              normal=lambda c: W.unit(c - POLE * 520), taper=width)
    w.part = "rim"
    for ring, (wide, high, n) in enumerate(((112, 678, 22), (92, 662, 18), (72, 638, 14))):
        for j in range(n):
            a = math.tau * (j + ring * 0.5) / n
            up = 9 * math.sin(3 * a + ring)
            p = off(POLE, a, wide, high + up)
            q = off(POLE, a + 0.05, wide, high + up)
            w.plate(p, W.unit(p - POLE * (high - 70)), q - p, (26, 8, math.tau * wide / n * 0.84), W.GOLD if ring else W.RUBY if j % 2 else W.BLUE)
    w.part = "hall"
    for s in range(3):                                          # the fire that climbs from the ground out through the crater
        pts = [POLE * h + (U * math.cos(s * math.tau / 3 + h / 60) + V * math.sin(s * math.tau / 3 + h / 60)) * (20 + 12 * math.sin(h / 50)) for h in np.linspace(456, 730, 34)]
        w.rod(pts, 20, 7, 32, W.GOLD if s else W.BLUE, normal=lambda c: c - POLE * (c @ POLE))
    for ring, wide in enumerate((95, 145, 195)):
        n = round(math.tau * wide / 40)
        for j in range(n):
            p, q = off(POLE, math.tau * j / n, wide, 440), off(POLE, math.tau * j / n + 0.05, wide, 440)
            w.plate(p, p, q - p, (30, 6, math.tau * wide / n * 0.86), W.GOLD if ring % 2 == 0 else W.RUBY)


def dome(w, c, out, size, team, other):
    """One swelling of the cloud: rings that close over a dome, open towards the inside."""
    u, v = W.tangent_pair(out)
    for i, th in enumerate((1.42, 1.11, 0.80, 0.49, 0.18)):
        n = max(4, round(math.tau * size * math.sin(th) / (0.44 * size + 6)))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            g = u * math.cos(a) + v * math.sin(a)
            d = out * math.cos(th) + g * math.sin(th)
            w.plate(c + d * size, d, np.cross(out, g), (0.27 * size, 6, math.tau * size * math.sin(th) / n * 0.84), W.BLUE if i == 1 else other if i == 4 else team)


def cloud(w):
    """The column, whorl over whorl of domes, each larger than the last, and the anvil it spreads into."""
    w.part = "cloud"
    whorls = ((765, 66, 4, 56), (838, 98, 5, 74), (922, 150, 6, 92), (1000, 245, 7, 104), (1052, 410, 11, 104), (1062, 590, 17, 98), (1066, 770, 22, 84), (1066, 940, 19, 62))
    for i, (high, wide, n, size) in enumerate(whorls):
        for j in range(n):
            if i > 5 and (j * 7 + i) % 5 < i - 5:               # the edge of the anvil is ragged
                continue
            a = math.tau * (j + 0.5 * (i % 2)) / n + 0.3 * i
            s = size * (1 + 0.16 * math.sin(j * 2.3 + i))
            p = off(POLE, a, wide, high)
            up = W.unit(p)
            side = W.unit(p - POLE * (p @ POLE))
            out = W.unit(side * (1.0 if i < 4 else 0.3) + up * (0.25 if i < 3 else -0.45 if i < 4 else -1))
            team = W.TEAMS[(j * 3 // n + i // 3) % 3]
            dome(w, p, out, s, team, W.TEAMS[(j * 3 // n + i // 3 + 1) % 3])
    w.part = "ash"                                              # what falls out of the anvil hangs under it in veils
    for k in range(34):
        a = math.tau * k / 34 + 0.04 * (k % 3)
        wide = 520 + 330 * ((k * 5) % 9) / 9
        long = 140 + 130 * abs(math.sin(k * 1.7))
        pts = [off(POLE, a + 0.12 * t, wide + 40 * t, 955 - long * t) for t in np.linspace(0, 1, 9)]
        w.rod(pts, 15, 4, 33, W.BLUE if k % 3 == 1 else W.TEAMS[(k // 5) % 3], normal=lambda c: c - POLE * (c @ POLE), taper=lambda t: 1.1 - 0.7 * t)


def lightning(w):
    w.part = "lightning"
    rng = np.random.default_rng(SEED + 2)
    for k in range(7):
        a = math.tau * k / 7 + 0.3
        p = off(POLE, a, 150, 700)
        pts = [p]
        for j in range(11):
            wide, high = 150 + 36 * (j + 1), 700 + 19 * (j + 1)
            a += rng.uniform(-0.11, 0.11)
            pts.append(off(POLE, a, wide, high + rng.uniform(-22, 22)))
        for x, y in zip(pts[:-1], pts[1:]):
            w.plate((x + y) / 2, W.unit(x), y - x, (9 - 0.4 * k % 3, 6, np.linalg.norm(y - x) * 0.88), W.BLUE)


def bombs(w):
    """Rocks on long arcs, each with the trail it leaves, thrown clear of the cloud."""
    w.part = "bomb"
    rng = np.random.default_rng(SEED + 3)
    for k in range(17):
        a, far = math.tau * k / 17 + rng.uniform(-0.1, 0.1), rng.uniform(560, 1250)
        peak = rng.uniform(70, 190)
        last = rng.uniform(0.62, 0.96)
        path = lambda t: off(POLE, a, 150 + (far - 150) * t, 690 + 4 * peak * t * (1 - t) - 190 * t * t)
        pts = [path(t) for t in np.linspace(max(0.18, last - 0.42), last, 18)]
        w.rod(pts, 13, 5, 27, W.GOLD if k % 2 else W.RUBY, normal=lambda c: c, taper=lambda t: 0.35 + 0.85 * t)
        c = path(last + 0.04)
        for i, d in enumerate(W.fibonacci(9)):
            w.plate(c + d * 17, d, W.tangent_pair(d)[0], (17, 6, 17), W.TEAMS[k % 3] if i % 3 else W.BLUE)


def lesser(w):
    for k, d in enumerate(LESSER):
        own = W.TEAMS[k % 3]
        tall = 120 + 26 * (k % 3)
        w.part = "small cone"
        for i in range(18):
            pts = [off(d, math.tau * i / 18 + 0.12 * math.sin(4 * t + i), 34 + 130 * (1 - t) ** 1.7, BASE + 8 + tall * t) for t in np.linspace(1, 0, 14)]
            w.rod(pts, 11, 6, 32, W.GOLD if i % 3 == 0 else own if i % 3 == 1 else W.BLUE, normal=lambda c, d=d: W.unit(c - d * 460), taper=lambda t: 0.8 + 2.0 * t)
        w.part = "fountain"
        for i in range(15):                                     # a fountain of fire: strands that rise together and part
            a, far, high = math.tau * i / 15, 90 + 170 * ((i * 4) % 7) / 6, 250 + 120 * ((i * 3) % 5) / 4
            end = 0.74 + 0.05 * (i % 4)
            pts = [off(d, a, 10 + far * t ** 1.2, BASE + tall + 14 + high * 4 * 0.9 * (t * (1 - t) + 0.12 * t)) for t in np.linspace(0.03, end, 26)]
            w.rod(pts, 9, 5, 28, W.GOLD if i % 3 == 0 else own if i % 3 == 1 else W.BLUE, normal=lambda c, d=d: c - d * (c @ d), taper=lambda t: 0.7 + 0.6 * t)
        w.sow(off(d, 0.4, 190, 446), d, W.BED)


def ground(w):
    """Lava that has run down from every cone, rope beside rope, until it met another's."""
    w.part = "flow"
    cones = np.array([POLE] + LESSER)
    drift = detail.wander(SEED + 6, 2.2)

    def field(d):
        a = np.arccos(np.clip(cones @ d, -1, 1))
        push = sum(W.unit(d * (c @ d) - c) * math.exp(-(x / 0.55) ** 2) * (1.6 if i == 0 else 1) for i, (c, x) in enumerate(zip(cones, a)))
        return W.unit(push + 0.55 * drift(d) - d * (d @ (push + 0.55 * drift(d))))

    foot = lambda d: d @ POLE > math.cos(1.02) or (cones[1:] @ d).max() > math.cos(0.38)
    for k, run in enumerate(detail.streams(field, 0.056, longest=90, shortest=7, tries=1500, seed=SEED, stop=foot)):
        own = int((cones @ run[0]).argmax())
        w.rod(run * (BASE + 2), 19 if k % 4 else 11, 5 if k % 4 else 10, 38, W.BLUE if k % 4 == 0 else W.GOLD if k % 4 == 2 else W.TEAMS[own % 3], normal=lambda c: c)
        if k % 3 == 0:
            d = run[len(run) // 2]
            w.sow(d * (BASE + 10), d, W.BED if k % 2 else W.CLIMB)


def around(w):
    """Every bird on the mountain, leaving."""
    e = setting.Empty(w, None)
    x, y = W.tangent_pair(POLE)
    away = lambda p: W.unit(p - POLE * (p @ POLE)) * 0.55 + np.cross(POLE, W.unit(p)) + POLE * 0.25 * math.sin(p @ x / 200)
    for k, L in enumerate(e.lines(26, away, 640, 80, 200, 230)):
        for i in range(2, len(L) - 2, 4):
            g = W.unit(L[i + 1] - L[i - 1])
            u = W.unit(W.unit(L[i]) - g * (W.unit(L[i]) @ g))
            s = np.cross(u, g)
            setting.gull(w, L[i] + s * 34 * math.sin(2.3 * i + k) + u * 22 * math.cos(1.7 * i), g, u, 62 + 14 * math.sin(i + k), W.TEAMS[0], W.BLUE)


def build(w):
    mountain(w)
    lesser(w)
    cloud(w)
    bombs(w)
    lightning(w)
    ground(w)
    stone, smoke, fire = W.TEAMS
    lit = lambda at, _i: fire if np.linalg.norm(at - POLE * float(at @ POLE)) < 300 else smoke      # the column glows, the anvil does not
    detail.paint(w, cloud=lit, ash=smoke, rib=stone, rim=stone, hall=fire, lava=fire, flow=fire, fountain=fire, bomb=fire, **{"small cone": stone})
    for k in range(16):
        a = math.tau * k / 16 + 0.1
        p = off(POLE, a, flank(0.3 + 0.3 * (k % 2)) + 14, BASE + 10 + (TOP - BASE) * (0.3 + 0.3 * (k % 2)) ** 1.12)
        w.sow(p, W.unit(p - POLE * 560), W.LEDGE)
    around(w)


def seen(a, wide, high, a2, wide2, high2, fov=82):
    p = off(POLE, a, wide, high)
    return {"pos": p.tolist(), "target": off(POLE, a2, wide2, high2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 8, "radius": 980, "distance": 1.15, "centreOrigin": True, "fov": 48},
    "mountain": seen(0.6, 780, 640, 0.6, 40, 800, 92),
    "crater": {"pos": off(POLE, 1.0, 300, 730).tolist(), "target": (POLE * 640).tolist(), "fov": 88, "up": POLE.tolist()},
    "hall": {"pos": off(POLE, 2.0, 165, 500).tolist(), "target": (POLE * 640).tolist(), "fov": 96, "up": POLE.tolist()},
    "fountain": {"pos": off(LESSER[0], 2.2, 330, 560).tolist(), "target": (LESSER[0] * 690).tolist(), "fov": 80, "up": LESSER[0].tolist()},
}
PARTS = {"nucleus": "Pterosaurs", "membrane": "Firemountain", "cytoplasm": ("Meteors", "fountain"), "sky": "Volcanoes"}
FLORA = [
    {"species": "DragonTree", "element": "Charge", "count": 5, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Llareta", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Spire", "element": "Charge", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Earthstar", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Charge"), ("FrilledLizard", "Time"), ("Tern", "Space"), ("Beetle", "Mass"), ("Deathstalker", "Charge"), ("Spore", "Time"))]
HIVES = []
