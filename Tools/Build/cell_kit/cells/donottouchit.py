"""A theremin: a cabinet, a tall rod and a loop, and the hands that play it without touching, drawn only by the shape of the air between, with the note standing out from the core in long trembling lines.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "donottouchit"
SEED = 2311
NAME = "You Do Not Touch It"
DESCRIPTION = "Hold very still. No, stiller than that, it can hear you breathing in. The core is the note, and it has nothing to stand on. There is a rod, and a loop, and in between them there is a field that you cannot see, and when a hand goes into it the whole thing bends and the sound goes up like a cold spoon down your back. Nobody has ever touched it. That is how you play it. The lines are the note, look, they shake when he shakes. Fly through them and it will notice you. In the third row there is a man with a cough and he is being so brave. It is that tune with the swan in it. They only ever use it for films with saucers in, and it only ever wanted to sing. Do not touch it. You can put your hand out, though. Go on. There."
ORIGIN = {
    "maker": "a young man in Petrograd who was trying to build something to weigh gas",
    "today": "the slow part, and no one has moved for four minutes",
    "needs": "something that everybody leans in to, and nobody can put a finger on",
}
FIELD, CABINET, HAND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
F = W.unit([0.22, 0.0, 0.975])
X = np.cross(UP, F)


def at(x, y, z):
    return X * x + UP * y + F * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


ROD = at(560, 0, 0)


def lines(w):
    """The field: loops that leave the rod, go out round the core and come home, pressed flat where the hand is."""
    for k in range(17):
        f = -2.9 + 5.8 * k / 16
        d = X * math.cos(f + math.pi) + F * math.sin(f + math.pi)
        if 0.35 < float(d @ F) < 0.97:                                       # none across the pilot's first sight of the core
            continue
        for n, (wide, tall) in enumerate(((560, 640), (860, 820), (1180, 930))):
            pts = []
            for t in np.linspace(-1, 1, 44):
                h = t * math.pi / 2
                shake = 13 * math.sin(26 * t + k) * math.cos(h)
                p = ROD + d * (wide * math.cos(h) ** 1.2 + shake + 30) + UP * (tall * math.sin(h) * (1 - 0.22 * math.cos(h)) + 40)
                m = np.linalg.norm(p)
                if m < 500:
                    p = p * (500 / m)
                pts.append(p)
            run = []
            for p in pts + [None]:
                if p is not None and ok(p, 470, 1130):
                    run.append(p)
                else:
                    if len(run) > 5:
                        w.part = "field"
                        w.rod(run, 15 + 3 * n, 13, 52, W.BLUE if (k + n) % 3 == 0 else FIELD)
                    run = []


def machine(w):
    """The rod, tall and thin with a bright tip, the loop on the other side, and the wooden cabinet with its little doors."""
    for i in range(27):
        for j in range(4):
            a = math.tau * j / 4
            p = ROD + UP * (-560 + 58 * i) + (X * math.cos(a) + F * math.sin(a)) * 24
            if ok(p):
                w.part = "rod"
                w.plate(p, X * math.cos(a) + F * math.sin(a), UP, (34, 13, 54), W.BLUE if i % 9 == 0 else HAND)
    c = at(-690, -330, 60)
    for j in range(40):
        a = math.tau * j / 40
        p = c + (X * math.cos(a) * 1.35 + F * math.sin(a)) * 200
        q = -X * math.sin(a) * 1.35 + F * math.cos(a)
        for s in (0, 1):
            if ok(p + UP * 28 * s):
                w.part = "loop"
                w.plate(p + UP * 28 * s, UP * (1 if s else -1) + (p - c) / 500, q, (34, 16, 36), W.BLUE if j % 10 == 0 else HAND)
    for s, q in ((-1, F), (1, F)):                                           # the cabinet, with a front that opens like a cupboard
        for i in range(-8, 9):
            for j in range(5):
                x = i * 78
                p = at(x, -600 - 78 * j, s * 250)
                door = s > 0 and abs(i) < 3 and 0 < j < 4
                if ok(p) and not door:
                    w.part = "cabinet"
                    w.plate(p, F * s, X, (72, 13, 73), W.BLUE if j == 0 or abs(i) == 8 else CABINET)
    for i in range(-8, 9):
        for k in range(-3, 4):
            p = at(i * 78, -572, k * 74)
            if ok(p) and not (abs(i) < 2 and abs(k) < 2):
                w.part = "lid"
                w.plate(p, UP, X, (68, 13, 73), W.BLUE if (abs(k) == 3) else CABINET)
    for s in (-1, 1):                                                        # the doors, open, and four glowing valves inside
        for i in range(3):
            for j in range(3):
                g = W.unit(X * s * 0.45 + F * 0.9)
                p = at(s * 200, -680 - 78 * j, 268) + g * (40 + 76 * i)
                if ok(p):
                    w.part = "door"
                    w.plate(p, np.cross(UP, g), g, (72, 12, 71), CABINET)
    for v in range(4):
        q = at(-150 + 100 * v, -800, 90)
        for i in range(4):
            for j in range(6):
                a = math.tau * j / 6
                r = (30, 40, 40, 22)[i]
                p = q + UP * 50 * i + (X * math.cos(a) + F * math.sin(a)) * r
                if ok(p):
                    w.part = "valve"
                    w.plate(p, X * math.cos(a) + F * math.sin(a), UP, (r * 0.92, 11, 46), HAND if i in (1, 2) else W.BLUE)


def hand(w, wrist, along, palm, size, curl):
    """A hand: a palm of plates, four fingers in three bones each and a thumb, long and careful."""
    along, palm = W.unit(along), W.unit(palm)
    palm = W.unit(palm - along * float(palm @ along))
    side = np.cross(along, palm)
    for i in range(4):
        for j in range(-2, 2):
            for s in (-1, 1):
                p = wrist + along * (30 + 46 * i) * size + side * (j + 0.5) * (30 + 4 * i) * size + palm * s * 17 * size
                if ok(p):
                    w.part = "hand"
                    w.plate(p, palm * s, along, ((27 + 4 * i) * size, 13, 43 * size), HAND)
    for k in range(5):                                                       # the cuff, a starched one
        for j in range(9):
            a = math.tau * j / 9
            d = side * math.cos(a) * 1.25 + palm * math.sin(a) * 0.85
            p = wrist - along * (20 + 50 * k) * size + d * (62 + 7 * k) * size
            if ok(p):
                w.part = "cuff"
                w.plate(p, d, along, (46 * size, 13, 46 * size), W.BLUE if k == 0 else CABINET)
    for f in range(5):
        thumb = f == 4
        base = wrist + along * ((205 if not thumb else 60) * size) + side * ((f - 1.5) * 38 if not thumb else 86) * size
        g = W.unit(along + side * ((f - 1.5) * 0.10 if not thumb else 0.95))
        bend = curl * (0.7 + 0.25 * f) if not thumb else 0.25
        p = base
        for b in range(3):
            long = ((84, 60, 46)[b] - (10 if f in (0, 3) else 0)) * size
            for h in range(2):
                q = p + g * long * (h + 0.5) / 2
                for s in (-1, 1):
                    if ok(q + palm * s * 13 * size):
                        w.part = "finger"
                        w.plate(q + palm * s * 13 * size, palm * s, g, ((31 - 4 * b) * size, 14, long / 2 * 0.90), W.BLUE if b == 2 and h == 1 and s < 0 else HAND)
            p = p + g * long
            g = W.unit(g + palm * bend)


def build(w):
    hand(w, at(350, 420, 690), at(0.42, 0.12, -0.62), at(-0.3, -1.0, 0.1), 1.25, 0.32)
    hand(w, at(-820, -40, 420), at(0.25, -0.15, -0.9), at(0, -1, 0), 1.15, 0.12)
    machine(w)
    lines(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "finger", "hand", "cuff", "rod", "loop", "valve", "door", "lid", "cabinet", "field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-180, 60, 1120), at(40, -40, 0), 116),
    "hand": eye(at(-100, 560, 900), at(500, 420, 420), 104),
    "field": eye(at(-1000, 330, -300), at(200, 60, 0), 112),
    "above": eye(at(160, 1060, 200), at(100, 0, 0), 112),
}
PARTS = {"nucleus": "Jukebox", "membrane": "Lightning", "cytoplasm": ("Sherd", "streams"), "sky": "Controlroom"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Firefly", "Charge", 4), ("Koi", "Time", 3), ("Hedgehog", "Mass", 2))]
HIVES = []
