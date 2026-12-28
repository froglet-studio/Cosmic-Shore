"""He found the bottom half of a man and the top half of another, and one of them was an orang-utan.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somebodyhadfiledtheteeth"
SEED = 2863
NAME = "They Were So Pleased With Him"
DESCRIPTION = "There was a hole beside a road where they dug up gravel, and a lawyer found some bits of a head in it. And it was just what everybody wanted. It had got a big round top to it, like a professor, and it had got a jaw like an ape. The French had one, and the Germans had one, and now there was an English one, and he was the oldest, and he was the cleverest. They found something beside him that had been cut out of an elephant, and it was the very shape of a cricket bat. You would have thought. They had their picture painted, all standing round him in their white coats. There was a dentist, and he said that is a funny way for teeth to wear down, and nobody asked him to tea. It was forty years. Then somebody looked at him down a microscope, and there were scratches. Somebody had been at him with a file. They had dyed him with tea, or something like it. The top was a man, from about the time of the Romans. The bottom was an orang-utan. Nobody knows who. They have still got the public house."
SUBJECT = "The Piltdown Man hoax, Charles Dawson 1912, Eoanthropus dawsoni, orangutan jaw, medieval human skull, filed teeth, cricket bat bone, gravel pit in Sussex, fluorine test"
ORIGIN = {
    "maker": "somebody with a file, and some tea",
    "today": "they are having their picture painted",
    "needs": "a dentist, and nobody has asked him",
}
MAN_BONE, APE, COATS = W.TEAMS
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

C = np.array([0.0, 60.0, 0.0])


def head(d):
    """How far out the top of him comes, that way."""
    x, y, z = d
    r = 625 + 60 * max(0.0, z) + 34 * y
    r += 46 * math.exp(-((y - 0.16) / 0.10) ** 2) * max(0.0, -z)            # his brow
    return r


def hole(d):
    x, y, z = d
    if z > -0.25:
        return False
    eyes = any(((x - e * 0.40) / 0.25) ** 2 + ((y + 0.10) / 0.22) ** 2 < 1 for e in (-1, 1))
    nose = abs(x) < 0.12 * (1 + (-0.30 - y) * 1.6) and -0.55 < y < -0.30
    return eyes or nose


def build(w):
    n = 760
    pts = W.fibonacci(n)
    for i, q in enumerate(pts):                                              # the top of him, which had been a man all right
        if q[1] < -0.62 or hole(q) or (q[1] < -0.30 and q[2] > 0.35):
            continue
        crack = abs(math.sin(5.1 * q[0] + 2.2 * math.sin(4 * q[1] + 1.0) + 1.4 * q[2])) < 0.13
        missing = math.sin(3.1 * q[0] + 1) * math.sin(4.3 * q[1]) * math.sin(3.7 * q[2] + 2) > 0.42
        if crack or missing:
            continue
        w.part = "skull"
        w.plate(C * 0.4 + q * head(q), q, W.tangent_pair(q)[0], (62, 13, 62), MAN_BONE if i % 3 == 0 else W.BLUE)
    for e in (-1, 1):                                                        # round his eyes
        for k in range(20):
            g = math.tau * k / 20
            q = W.unit(np.array([e * 0.40 + 0.285 * math.cos(g), -0.10 + 0.25 * math.sin(g), -0.90]))
            q2 = W.unit(np.array([e * 0.40 + 0.285 * math.cos(g + 0.1), -0.10 + 0.25 * math.sin(g + 0.1), -0.90]))
            w.part = "eye"
            w.plate(C * 0.4 + q * (head(q) + 16), q, q2 - q, (26, 30, 57), MAN_BONE)
    for k in range(13):                                                      # his own teeth, what there are of them
        a = -0.62 + 1.24 * k / 12
        if k in (2, 9):
            continue
        o = np.array([math.sin(a), 0, -math.cos(a)])
        for m in range(2):
            w.part = "tooth"
            w.plate(o * 545 + UP * (-352 - 27 * m), o, UP, (40 - 6 * m, 24, 26), W.BLUE if m else MAN_BONE)
    for k in range(33):                                                      # the jaw. It has been hung on, and it does not fit
        t = k / 32 * 2 - 1
        a = t * 1.45
        x, z = 620 * math.sin(a) + 40, -665 * math.cos(a) * (0.86 + 0.14 * math.cos(a)) - 30
        up = 330 * max(0.0, abs(t) - 0.62) / 0.38
        o = W.unit(np.array([math.sin(a), 0, -math.cos(a)]))
        for m in range(4):
            p = np.array([x, -640 + 41 * m + up * 0.9, z]) + o * (10 - 7 * m)
            if fits(p, 455, 1165):
                w.part = "jaw"
                w.plate(p, o, np.cross(UP, o) + UP * 1.0 * (0.8 * np.sign(t) if abs(t) > 0.62 else 0), (39, 26, 60), APE if m in (0, 3) or k % 3 else W.BLUE)
        if abs(t) < 0.66 and k % 2 == 0 or abs(t) < 0.5 and k in (15, 17):
            big = 2 if 0.18 < abs(t) < 0.32 else 1
            for m in range(1 + big):
                w.part = "ape tooth"
                w.plate(np.array([x, -462 + 27 * m, z]) - o * 14, o, UP, (43 - 11 * m, 34 - 9 * m, 26), APE if m or k % 4 else W.BLUE)
    s = W.unit(np.array([0.92, 0.30, 0.25]))                                 # and there is the file, still going
    f = np.array([-190.0, -372.0, -905.0])
    for m in range(-4, 5):
        w.part = "file"
        w.plate(f + s * 33 * m, np.cross(s, UP), s, (41, 17, 31), COATS if m % 2 else W.BLUE)
    for m in range(4):
        for i in range(6):
            g = math.tau * i / 6
            a, b = W.tangent_pair(s)
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(f + s * (-164 - 27 * m) + o * 21, o, s, (21, 11, 25), COATS)
    low = -880.0
    for i in range(8):                                                       # all standing round him, in their white coats
        g = 1.02 + (math.tau - 2.04) * (i + 0.5) / 8
        o = np.array([math.sin(g), 0, -math.cos(g)])
        man(w, o * 735 + UP * low, UP, -o, COATS, (1.6, 1.45, 1.7)[i % 3], ((0.6, 0.3), (0.3, -0.5)) if i % 2 else ((0.4, 0.0), (0.7, 0.5)), part="man")
    for i in range(44):                                                      # in a frame, because it is a picture
        t = (i % 11 + 0.5) / 11 * 2 - 1
        e = i // 11
        x, y = ((t * 640, 590), (t * 640, -430), (640, 80 + t * 510), (-640, 80 + t * 510))[e]
        p = np.array([x, y, 760.0])
        if fits(p, 480, 1165):
            w.part = "frame"
            w.plate(p, Z, X if e < 2 else UP, (52, 32, 108 if e < 2 else 88), COATS if i % 2 else W.BLUE)
    c = np.array([420.0, low + 60, -560.0])                                  # and a cricket bat, for him to play with
    u = W.unit(np.array([0.34, 0.92, 0.0]))
    t = np.cross(u, np.array([0.0, 0, -1.0]))
    for m in range(8):
        for x in ((-1, 1) if m < 5 else (0,)):
            w.part = "bat"
            w.plate(c + u * 41 * m + t * 23 * x, [0, 0, -1], u, (43 if m < 5 else 24, 24, 38), APE if (m + (x > 0)) % 2 else W.BLUE)
    for i in range(300):                                                     # gravel
        g = i * W.GOLDEN
        r = 800 * math.sqrt((i + 0.5) / 300)
        p = np.array([r * math.sin(g), low - 12 + 12 * math.sin(i * 1.7), -r * math.cos(g)])
        if fits(p, 480, 1165):
            w.part = "gravel"
            w.plate(p, [0.4 * math.sin(i), 1, 0.4 * math.cos(i * 1.3)], [math.cos(i), 0, math.sin(i)], (41, 21, 34), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "file", "ape tooth", "jaw", "eye", "tooth", "skull", "bat", "man", "frame", "gravel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -50, 0], 122),
    "file": eye([-520, -300, -1030], [-60, -430, -640], 96),
    "coats": eye([-760, -340, 860], [60, -420, 200], 108),
    "above": eye([360, 980, -520], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Hippopotamus", "membrane": "Crazing", "cytoplasm": ("Dig", "even"), "sky": "Smoke"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
