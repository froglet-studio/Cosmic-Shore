"""The inside of a bottle with a ship in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "howdidthat"
SEED = 607
NAME = "How Did That Get in There"
DESCRIPTION = "The inside of a bottle with a ship in it. The ship is bigger than the neck of the bottle by a very long way, and everybody who has ever been shown it has said so. There is a thread. There was always a thread, and it goes from the tops of the masts out through the neck to somebody's finger and thumb, and is being pulled, extremely slowly, by a person who has stopped breathing."
ORIGIN = {
    "maker": "made over one winter by a sailor with no ship, for a child who asked how",
    "today": "a wall in a cell hides what is behind it; this wall has only ever kept the dust off",
    "needs": "a structure that lies folded flat, and stands up all together when one line is pulled",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)

def ball_of(w, c, r, up, colour, pane=30, thick=11, skip=None, tall=1.0):
    """A ball in level courses. `tall` stretches it along `up`."""
    u, v = W.tangent_pair(up)
    rows = max(4, int(round(math.pi * r * (0.5 + tall / 2) / pane)))
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * r / pane)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            across = v * math.cos(f) - u * math.sin(f)
            side = u * math.cos(f) + v * math.sin(f)
            o = up * math.sin(la) + side * math.cos(la)
            if skip and skip(o):
                continue
            go = side * -math.sin(la) + up * math.cos(la) * tall
            w.plate(c + side * r * math.cos(la) + up * r * tall * math.sin(la), W.unit(np.cross(across, go)), across,
                    (math.pi * r / rows * np.linalg.norm(go) * 0.93, thick, math.tau * math.cos(la) * r / n * 0.93), colour(o) if callable(colour) else colour)


def limb(w, pts, r, colour, step=34):
    """A round arm or leg along a bent line."""
    p = np.array(pts, float)
    for a, b in zip(p, p[1:]):
        g, L = W.unit(b - a), np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        for k in range(n):
            w.ring(a + g * L * (k + 0.5) / n, g, r, L / n * 0.92, 11, max(6, int(r / 4.4)), colour, fill=0.93)


NECK = at(0.36, 0.0)
UP = AXIS                                                       # the ship stands on the top of the sea, bows to the neck


def P(x, y, z=0.0):
    return UP * (FLOOR + y) + _x * x + _y * z


def beam_at(t):
    """How wide she is, from the stern (-1) to the bows (1)."""
    return 118 * (1 - max(0.0, t) ** 2.4) * (1 - 0.30 * max(0.0, -t) ** 2)


def sheer(t):
    return 150 + 62 * t * t + (52 if t < -0.55 else 0)


def ship(w):
    L = 430
    w.part = "hull"
    n = 21
    ts = np.linspace(-1, 1, n + 1)
    for k in range(n):
        t0, t1 = ts[k], ts[k + 1]
        tm = (t0 + t1) / 2
        for e in (-1, 1):
            for j in range(4):
                h0, h1 = j / 4, (j + 1) / 4
                q = lambda t, h: P(t * L * (0.90 + 0.10 * h), 26 + 60 * t * t * (1 - h) + (sheer(t) - 26) * h, e * beam_at(t) * (0.42 + 0.58 * math.sqrt(h)))
                a_, b_, c_, d_ = q(t0, h0), q(t1, h0), q(t0, h1), q(t1, h1)
                g, u = (b_ + d_ - a_ - c_) / 2, (c_ + d_ - a_ - b_) / 2
                m = W.unit(np.cross(g, u))
                gun = j == 2 and k % 3 == 1 and 2 < k < 18
                w.part = "gunport" if gun else "hull"
                w.plate((a_ + b_ + c_ + d_) / 4, m, W.unit(g), (np.linalg.norm(u) * 0.90, 13, np.linalg.norm(g) * 0.95), RUBY if gun else GOLD if j == 3 else JADE)
        w.part = "deck"
        for z in (-0.6, 0.0, 0.6) if beam_at(tm) > 60 else (0.0,):
            wide = beam_at(tm) * (0.56 if beam_at(tm) > 60 else 1.4)
            w.plate(P(tm * L, sheer(tm) - 34, z * beam_at(tm)), UP, _x, (wide, 13, 2 * L / n * 0.93), W.BLUE)
    for j in range(3):                                         # the stern, with its windows lit
        for z in (-1, 0, 1):
            w.part = "window"
            w.plate(P(-L * 1.0, 110 + 46 * j, z * 50), -_x, _y, (40, 14, 45), GOLD if j else JADE)
    w.part = "spar"
    w.rod([P(L * 0.93, 190), P(L * 1.42, 292)], 22, 22, 46, GOLD, normal=_y, taper=lambda t: 1 - 0.5 * t, fill=0.95)
    for i, (x, tall, big) in enumerate(((-250, 470, 0.78), (10, 590, 1.0), (240, 520, 0.88))):
        base = sheer(x / L) - 30
        w.part = "mast"
        w.rod([P(x, base), P(x, tall)], 24, 24, 48, GOLD, normal=_y, taper=lambda t: 1 - 0.45 * t, fill=0.95)
        w.part = "flag"
        w.rod([P(x, tall - 6), P(x - 46, tall + 4), P(x - 96, tall - 8)], 32, 9, 34, JADE, normal=_y, taper=lambda t: 1 - 0.6 * t, fill=0.95)
        # three square sails, full of a wind that there is not
        low = 236
        span = (tall - 40 - low) / 3
        for s in range(3):
            y0 = low + span * s
            half = (178 - 34 * s) * big
            w.part = "yard"
            w.rod([P(x + 10, y0 + span * 0.93, z) for z in np.linspace(-half * 1.08, half * 1.08, 7)], 13, 13, 50, GOLD, normal=UP, fill=0.94)
            w.part = "sail"
            cols = 5
            for c in range(cols):
                for r in range(3):
                    z = ((c + 0.5) / cols * 2 - 1)
                    v = (r + 0.5) / 3
                    belly = 58 * big * (1 - z * z * 0.8) * math.sin(math.pi * (0.12 + 0.8 * v))
                    m = W.unit(_x + _y * z * 0.55 + UP * (v - 0.5) * 0.9)
                    w.plate(P(x + 16 + belly, y0 + span * 0.90 * v, z * half), m, _y, (span * 0.90 / 3 * 0.94, 9, 2 * half / cols * 0.94), RUBY)
    w.part = "rigging"
    for x, y, tall in ((-250, 118, 440), (10, 122, 560), (240, 98, 490)):
        for e in (-1, 1):
            for k in (-1, 1):
                w.rod([P(x + k * 44, sheer(x / L), e * beam_at(x / L)), P(x, tall)], 8, 8, 56, GOLD, normal=_y, fill=0.88)
    w.part = "thread"
    out = NECK * 1165
    for x, tall in ((-250, 470), (10, 590), (240, 520)):
        w.rod([P(x, tall), out], 10, 10, 58, JADE, normal=_y, fill=0.9)


def waves(w):
    """Painted putty, combed while it was wet."""
    w.part = "wave"
    for k in range(9):
        th = 0.95 + 0.235 * k
        r = (FLOOR + 16) * math.sin(th)
        n = max(8, int(round(math.tau * r / 92)))
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            o = _x * math.cos(f) + _y * math.sin(f)
            d = UP * math.cos(th) + o * math.sin(th)
            if not rest(d, 0.33, [LIGHT, TOWN, SERPENT]):
                continue
            t = np.cross(d, W.unit(np.cross(UP, d)))
            lift = 1 + 0.5 * math.sin(3 * f + k)
            w.plate(d * (FLOOR + 18 + 14 * lift), W.unit(d - t * 0.75), W.unit(np.cross(UP, d)), (38 + 16 * lift, 13, 86), JADE if (j + k) % 4 == 0 else W.BLUE)


def lighthouse(w, d):
    w.part = "lighthouse"
    turned(w, d * (FLOOR + 6), d, [(0, 118), (34, 84), (40, 60), (264, 40)], lambda t, g: GOLD if t < 0.14 else (RUBY if int((t - 0.14) * 7) % 2 else JADE), course=32, pane=36, thick=13)
    w.ring(d * (FLOOR + 284), d, 58, 22, 24, 13, GOLD, fill=0.95)
    for k in range(6):
        o = line(d, math.tau * k / 6)
        w.rod([d * (FLOOR + 296) + o * 34, d * (FLOOR + 356) + o * 34], 13, 13, 30, GOLD, normal=o, fill=0.95)
    turned(w, d * (FLOOR + 362), d, [(0, 52), (56, 8)], lambda t, g: RUBY, course=26, pane=28, thick=11)
    w.part = "ray"
    for e in (-1, 1):
        o = line(d, 0.6) * e
        for k in (-1, 0, 1):
            w.rod([d * (FLOOR + 326) + W.unit(o + d * 0.16 * k) * r for r in np.linspace(70, 420, 7)], 11, 11, 56, GOLD, normal=d, fill=0.85)


def town(w, d):
    """Where he came from, more or less."""
    a = line(d, 0.2)
    s = np.cross(d, a)
    w.part = "house"
    for k in range(6):
        q = W.unit(d + a * (k % 3 - 1) * 0.36 + s * (0.19 if k > 2 else -0.19))
        b = W.unit(a - q * float(a @ q))
        c = np.cross(q, b)
        tall = 70 + 22 * (k * 3 % 4)
        tone = (JADE, RUBY, JADE)[k % 3]
        box(w, q * (FLOOR + 6 + tall / 2), b, c, q, (108, 84, tall), tone)
        for e in (-1, 1):
            w.plate(q * (FLOOR + 24 + tall) + c * e * 24 - b * 24, W.unit(c * e + q * 0.8), b, (62, 12, 45), GOLD)
            w.plate(q * (FLOOR + 24 + tall) + c * e * 24 + b * 24, W.unit(c * e + q * 0.8), b, (62, 12, 43), GOLD)
        w.rod([q * (FLOOR + 26 + tall) + b * 28, q * (FLOOR + 78 + tall) + b * 28], 20, 20, 28, tone, normal=b, fill=0.95)


def serpent(w, d):
    """He put one in. There is always room."""
    a = line(d, 1.1)
    w.part = "serpent"
    for i in range(3):
        q0 = W.unit(d + a * (0.36 * i - 0.36))
        b = W.unit(a - q0 * float(a @ q0))
        r = 41 - 4.5 * i
        for k in range(8):
            f = math.pi * (k + 0.5) / 8
            c = q0 * (FLOOR + 100 * math.sin(f)) + b * 62 * -math.cos(f)
            w.ring(c, W.unit(b * math.sin(f) + q0 * math.cos(f) * 1.5), r, 36, 13, 9, RUBY if k % 2 else JADE, fill=0.95)
    h0 = W.unit(d + a * 0.70)
    b = W.unit(a - h0 * float(a @ h0))
    limb(w, [h0 * (FLOOR + 6) - b * 20, h0 * (FLOOR + 120) - b * 30, h0 * (FLOOR + 206) + b * 10], 34, RUBY, 32)
    head = h0 * (FLOOR + 226) + b * 46
    ball_of(w, head, 42, b, JADE, 23, 11, tall=1.5)
    s = np.cross(h0, b)
    for e in (-1, 1):
        w.ring(head + h0 * 34 + s * e * 22, W.unit(h0 + s * e), 11, 13, 10, 7, GOLD, fill=0.95)
        w.rod([head - b * 40 + s * e * 26 + h0 * 20, head - b * 78 + s * e * 46 + h0 * 52], 20, 9, 30, RUBY, normal=h0, taper=lambda t: 1 - 0.6 * t, fill=0.95)


def gull(w, c, g, i):
    """On a wire each, if you look."""
    d = W.unit(c)
    g = W.unit(g - d * float(g @ d))
    s = np.cross(d, g)
    w.part = "gull"
    w.rod([c - g * 44, c, c + g * 46], 24, 22, 44, JADE, normal=d, fill=0.95)
    w.rod([c + g * 50, c + g * 74], 12, 11, 24, GOLD, normal=d, fill=0.95)
    lift = 0.35 + 0.3 * math.sin(2 * i)
    for e in (-1, 1):
        w.rod([c + s * e * 14, c + s * e * 74 + d * 74 * lift - g * 4, c + s * e * 150 + d * 46 * lift - g * 40], 34, 9, 40, JADE if i % 2 else RUBY, normal=d, taper=lambda t: 1 - 0.55 * t, fill=0.94)


def looker(w, m):
    """On the other side of the glass, and very large."""
    up = W.unit(AXIS - m * float(AXIS @ m))
    s = np.cross(up, m)
    w.part = "eye"
    c = m * 1128
    for r, thick, tone in ((34, 34, W.BLUE), (92, 44, JADE), (140, 44, JADE), (186, 26, RUBY)):
        w.ring(c, m, r, thick, 16, int(max(8, r / 7.5)), tone, face="axis", fill=0.96)
    for e in (-1, 1):
        pts = [W.unit(m + s * x * 0.42 + up * e * (0.255 * (1 - x * x) + 0.01)) * 1122 for x in np.linspace(-1, 1, 15)]
        w.rod(pts, 40, 26, 52, GOLD, normal=m, fill=0.95)
        if e > 0:
            for x in np.linspace(-0.72, 0.72, 7):
                q = W.unit(m + s * x * 0.42 + up * (0.255 * (1 - x * x) + 0.05)) * 1116
                w.rod([q, q + up * 84 + s * x * 60], 16, 10, 40, RUBY, normal=m, taper=lambda t: 1 - 0.6 * t, fill=0.95)


LIGHT = at(-0.62, 2.3)
TOWN = at(-0.80, 5.1)
SERPENT = at(-0.35, 0.65)
LOOK = at(0.10, 3.95)


def cut(d, more=0.0):
    return angle(d, NECK) < 0.23 + more


def build(w):
    ship(w)
    waves(w)
    lighthouse(w, LIGHT)
    town(w, TOWN)
    serpent(w, SERPENT)
    looker(w, LOOK)
    for i, (x, y, z) in enumerate(((-420, 360, 210), (-120, 480, 330), (330, 420, 300), (520, 260, -240), (120, 540, -300), (-360, 300, -330), (640, -60, 420), (-640, 60, 120), (-560, -40, -420), (60, 120, 640), (260, 60, -640))):
        gull(w, P(x, y, z), np.cross(UP, P(x, 0, z)) * (1 if i % 3 else -1) + 0.001 * _x, i)
    w.part = "neck"                                            # and the way that it did not come in by
    for k in range(5):
        r = 1126 - 46 * k
        w.ring(NECK * r * math.cos(0.2), NECK, 246 + (24 if k in (0, 4) else 0), 36, 24, 34, RUBY if k in (0, 4) else GOLD, fill=0.95)
    w.part = "glass"                                           # drawn as the light on it, for there is nothing else to see
    for k in range(26):
        la = -1.42 + 2.84 * k / 25
        n = max(5, int(round(math.tau * math.cos(la) * WALL / 104)))
        for b in range(n):
            lo = math.tau * (b + 0.5 * (k % 2)) / n
            d = at(la, lo)
            shine = math.sin(2 * lo + 1.3 * la) + 0.6 * math.sin(5 * lo - 2.2 * la)
            if cut(d, 0.02) or angle(d, LOOK) < 0.33 or shine < -0.25:
                continue
            w.plate(d * (WALL + 14), d, W.unit(np.cross(AXIS, d)), (34 + 38 * min(1.0, shine + 0.3), 12, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.80, [UP]) and rest(d, 0.40, [LIGHT, TOWN, SERPENT])]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.16) and angle(x, LOOK) > 0.42][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "rigging", "thread", "gull", "flag", "eye", "ray")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(P(120, 330, 760) - UP * 60, P(40, 300, 0), UP, 92),
    "bows": eye(P(720, 200, 330), P(80, 300, 0), UP, 88),
    "neck": eye(P(-330, 540, 300), NECK * 1000, UP, 92),
    "light": eye(at(-0.25, 1.75) * 880, LIGHT * 640, AXIS, 92),
    "looker": eye(at(-0.10, 3.3) * 700, LOOK * 1100, AXIS, 92),
    "serpent": eye(at(-0.75, 0.15) * 900, SERPENT * 560, AXIS, 92),
    "town": eye(at(-0.30, 5.55) * 830, TOWN * 540, AXIS, 88),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Onetallgentleman", "cytoplasm": ("Bone", "clumps"), "sky": "Everythingup"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Minnow", "element": "Time", "count": 4},
    {"species": "Crab", "element": "Charge", "count": 4},
    {"species": "Octopus", "element": "Space", "count": 4},
    {"species": "StagBeetle", "element": "Mass", "count": 3},
]
HIVES = []
