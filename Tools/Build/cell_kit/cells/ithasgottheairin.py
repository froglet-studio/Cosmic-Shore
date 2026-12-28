"""You do not have to do anything. It will do it for you.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithasgottheairin"
SEED = 2881
NAME = "It Is Only Breathing You"
DESCRIPTION = "You breathe in by getting bigger. You do not suck. You make some room in there, and the air comes in by itself to see what is going on. There are some muscles that do it, and you never have to ask. But there was an illness, and it was children, mostly, and in the summer. It could stop them asking. So somebody made a tin box out of two vacuum cleaners and a bed. You lie down in it, and your head comes out at the end through a rubber collar. And they pump some of the air out of the box. So now you are the biggest thing in there, and out you go, and in it comes, through your nose. And then they let the air back, and you get smaller. Whoosh, it says. And whoosh. You could talk, but only on the way out. There were great big rooms with nothing in them but those, in rows, with a mirror over every one of them so that you could see who was coming. When the lights went out everybody ran in and did it by hand. And then there was a drop on a lump of sugar, and they all went to a museum. One lady had hers for sixty years. She was a lawyer. She painted, with her mouth."
SUBJECT = "Iron lung, negative pressure ventilator, Philip Drinker 1928, polio wards, bellows, diaphragm breathing, Salk and Sabin vaccine, sugar lump"
ORIGIN = {
    "maker": "two vacuum cleaners, a bed, and a tin box",
    "today": "whoosh, it says",
    "needs": "a drop on a lump of sugar",
}
TIN, PERSON, AIR = W.TEAMS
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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

R = 590.0


def build(w):
    n = 40
    for i in range(n):                                                       # the tin box. You are inside of it
        g = math.tau * i / n
        o = np.array([0.0, math.sin(g), -math.cos(g)])
        t = np.array([0.0, math.cos(g), math.sin(g)])
        for m in range(-10, 11):
            x = 70.0 * m
            p = X * x + o * R
            a = (g + math.pi) % math.tau - math.pi                           # nought is the front
            port = any(((x - c) / 215) ** 2 + ((a - 0.06) * R / 250) ** 2 < 1 for c in (-440, 0, 440))
            if port or (abs(a) > 2.2 and (m + i) % 2 and abs(m) < 9):
                continue
            band = abs(m) in (3, 10)
            w.part = "band" if band else "tin"
            w.plate(p + o * (9 if band else 0), o, X, (math.tau * R / n * 0.93, 6 if band else 13, 64), TIN if band else W.BLUE)
    for c in (-440, 0, 440):                                                 # little round windows. They are not very little
        for i in range(30):
            g = math.tau * i / 30
            a = 0.06 + 250 / R * math.sin(g)
            x = c + 215 * math.cos(g)
            o = np.array([0.0, math.sin(a), -math.cos(a)])
            a2, x2 = 0.06 + 250 / R * math.sin(g + 0.1), c + 215 * math.cos(g + 0.1)
            o2 = np.array([0.0, math.sin(a2), -math.cos(a2)])
            w.part = "port"
            w.plate(X * x + o * (R + 16), o, X * x2 + o2 * R - X * x - o * R, (30, 8, 47), TIN if i % 4 == 1 else W.BLUE)
            if i % 5 == 0:
                w.part = "nut"
                w.plate(X * (c + 262 * math.cos(g)) + np.array([0.0, math.sin(0.06 + 300 / R * math.sin(g)), -math.cos(0.06 + 300 / R * math.sin(g))]) * (R + 20), o, X, (24, 24, 24), AIR)
    for e in (-1, 1):                                                        # the two ends of it
        for r in range(9):
            rr = 62.0 * (r + 0.5) + 24
            if e > 0 and rr < 170:
                continue
            k = max(6, round(math.tau * rr / 74))
            for i in range(k):
                g = math.tau * (i + 0.5 * (r % 2)) / k
                o = np.array([0.0, math.sin(g), -math.cos(g)])
                w.part = "end"
                w.plate(X * e * 752 + o * rr, X * e, o, (math.tau * rr / k * 0.92, 9 if r == 8 else 14, 56), TIN if r == 8 else W.BLUE)
    for r, dom in ((150, AIR), (120, W.BLUE)):                               # a rubber collar
        for i in range(18):
            g = math.tau * i / 18
            o = np.array([0.0, math.sin(g), -math.cos(g)])
            w.part = "collar"
            w.plate(X * 772 + o * r, X + o * 0.4, np.cross(X, o), (31, 17, math.tau * r / 18 * 0.92), dom)
    h = np.array([915.0, 0.0, -10.0])                                        # and your head comes out at the end
    for q in W.fibonacci(90):
        p = h + q * np.array([128.0, 104, 100])
        if fits(p, 440, 1172):
            w.part = "head"
            hair = q[0] > 0.45 or (q[0] > -0.1 and q[1] < -0.35)
            w.plate(p, q, W.tangent_pair(q)[0], (36, 24, 36), PERSON if hair else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        w.plate(h + np.array([22.0, 106, 38 * e]), UP, X, (15, 14, 25), PERSON)
        w.plate(h + np.array([-46.0, 98, 15 * e]), UP, Z, (14, 13, 27), PERSON)
    for m in range(2):
        w.plate(h + np.array([-14.0 + 18 * m, 116 - 4 * m, 0]), UP, X, (17, 20, 19), W.BLUE)
    c = np.array([900.0, 330.0, -20.0])                                      # with a mirror, so that you can see who is coming
    d = W.unit(np.array([0.55, -1.0, -0.35]))
    a = W.unit(np.cross(d, Z))
    b = np.cross(d, a)
    for x in range(-2, 3):
        for y in range(-3, 4):
            p = c + a * 46 * x + b * 46 * y
            if fits(p, 440, 1172):
                w.part = "mirror"
                edge = abs(x) == 2 or abs(y) == 3
                w.plate(p, d, a, (43, 21 if edge else 10, 43), AIR if edge else W.BLUE)
    for m in range(10):                                                      # underneath there is a leather bag, going in and out
        y = -640 - 25 * m
        r = 250 + 26 * (1 if m % 2 else -1)
        for i in range(26):
            g = math.tau * i / 26
            o = np.array([math.cos(g) * 1.35, 0, math.sin(g)])
            p = np.array([-120.0, y, 0]) + o * r
            if fits(p, 440, 1172):
                w.part = "bellows"
                w.plate(p, o + UP * (0.8 if m % 2 else -0.8), np.cross(UP, o), (39, 13, math.tau * r * 1.17 / 26 * 0.9), AIR if m % 2 else W.BLUE)
    for x in (-640, 420):                                                    # legs, with wheels on
        for z in (-300, 300):
            for m in range(6):
                p = np.array([x, -540 - 47 * m, z])
                if fits(p, 440, 1172):
                    w.part = "leg"
                    w.plate(p, Z, UP, (34, 34, 45), TIN if m == 5 else W.BLUE)
            for i in range(9):
                g = math.tau * i / 9
                p = np.array([x + 38 * math.cos(g), -836 + 38 * math.sin(g), z])
                if fits(p, 440, 1172):
                    w.part = "castor"
                    w.plate(p, [math.cos(g), math.sin(g), 0], [-math.sin(g), math.cos(g), 0], (30, 13, 25), TIN)
    for i in range(130):                                                     # in it comes, by itself, to see what is going on
        t = ((i * 0.7549) % 1)
        g = i * W.GOLDEN
        r = 40 + 330 * t ** 1.4 * ((i * 0.5698) % 1) ** 0.5
        p = h + np.array([110 + 60 * t + 90 * t * math.cos(g), 90 + 330 * t, -60 - 300 * t]) + np.array([0.3 * math.cos(g), math.sin(g) * 0.5, math.cos(g)]) * r * 0.6
        if fits(p, 440, 1165):
            w.part = "breath"
            w.plate(p, Z, h + np.array([-10.0, 116, 0]) - p, (13, 11, 40), AIR if i % 3 else W.BLUE)
    man(w, np.array([700.0, -840.0, -330.0]), UP, np.array([0.3, 0, 0.9]), PERSON, 1.75, ((0.7, 0.6), (0.5, 0.9)), part="nurse")
    for m in range(2):
        for x in (-1, 0, 1):
            w.part = "nurse"
            w.plate(np.array([700.0 + 26 * x, -444.0 + 25 * m, -330.0]), Z, UP, (24, 40 - 10 * m, 23), W.BLUE if x else PERSON)
    for i in range(7):                                                       # rows and rows of them
        g = 2.0 + (math.tau - 4.0) * (i + 0.5) / 7
        c = np.array([math.sin(g) * 960, -430.0, -math.cos(g) * 960])
        o = W.unit(c * np.array([1.0, 0, 1.0]))
        t = np.cross(UP, o)
        for m in range(6):
            for j in range(9):
                a = math.tau * j / 9
                q = t * math.cos(a) + UP * math.sin(a)
                p = c + o * (36 * m - 170) + q * 62
                if fits(p, 610, 1165):
                    w.part = "others"
                    w.plate(p, q, o, (40, 11, 33), PERSON if m == 1 else TIN if m == 5 else W.BLUE)
        for q in W.fibonacci(14):
            p = c - o * 222 + q * 31
            if fits(p, 610, 1165):
                w.plate(p, q, W.tangent_pair(q)[0], (27, 19, 27), PERSON)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "face", "head", "nut", "port", "collar", "mirror", "band", "tin", "end", "bellows", "castor", "leg", "nurse", "others", "breath")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 80, -1172], [60, -50, 0], 122),
    "you": eye([1060, 480, -160], [860, 0, 0], 96),
    "under": eye([-560, -760, -640], [-60, -420, 0], 104),
    "along": eye([-1130, 160, -260], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "PaperChains", "cytoplasm": ("Pappus", "streams"), "sky": "Frost"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
