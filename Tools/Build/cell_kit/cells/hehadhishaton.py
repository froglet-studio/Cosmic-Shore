"""They could only see his back, and he had been there for some time.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadhishaton"
SEED = 2905
NAME = "They Thought That He Was a Skier"
DESCRIPTION = "Two people were walking in the mountains, and they had gone a bit the wrong way, and there was somebody lying in the ice. They could only see his back. They thought, poor man, he has been skiing. And they told the police, and the police came with a drill. And somebody else had a go with a ski stick. And then they found his axe. And the axe was made of copper. So somebody came who knew about axes, and he took one look and he went quite white, and he said, this man is five thousand years old. He was older than the pyramids. He had got a hat on, made of bear, and shoes with grass in, and a bag with some mushrooms for if he was not well. He had got a bad knee, and somebody had drawn little lines on it for him to make it better. He had had his dinner not an hour before, and it was goat. And they looked at him for ten years before anybody saw that there was an arrow in his shoulder. So then they knew that he had been in a hurry. They have got him in a fridge now, and they squirt him with water. It is just the right amount of cold. And nineteen people who live down in the valley are his cousins."
SUBJECT = "Otzi the Iceman, Tyrolean ice mummy, copper axe, Similaun glacier 1991, Chalcolithic, arrowhead, tattoos"
ORIGIN = {
    "maker": "a mountain, some ice, and somebody with a bow",
    "today": "two people have gone a bit the wrong way",
    "needs": "to be kept just cold enough",
}
FUR, AXE, ICE = W.TEAMS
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

R = 640.0                                        # he is lying on his front, over the top of the core, as you would over a hill


def on(g, side=0.0, up=0.0):
    """A place on him. g goes along him, from his feet (left) to his hat (right)."""
    o = np.array([math.sin(g), math.cos(g), 0.0])
    return o * (R + up) + Z * (side - 90.0)


def tube(w, pts, radii, dom, part, stripe=0, bare=W.BLUE, around=12):
    for i in range(len(pts) - 1):
        d = pts[i + 1] - pts[i]
        L = np.linalg.norm(d)
        d = d / L
        n = max(1, round(L / 44))
        e1, e2 = W.tangent_pair(d)
        for m in range(n):
            t = (m + 0.5) / n
            r = radii[i] * (1 - t) + radii[i + 1] * t
            k = max(5, round(math.tau * r / 42))
            for j in range(k):
                g = math.tau * (j + 0.5 * (m % 2)) / k
                o = e1 * math.cos(g) + e2 * math.sin(g)
                p = pts[i] + d * L * t + o * r
                if fits(p, 435, 1172):
                    w.part = part
                    w.plate(p, o, d, (math.tau * r / k * 0.9, 12, L / n * 0.9), dom if not stripe or (m % stripe == 0) else bare)


def build(w):
    k = 26                                                                   # a coat, in stripes, dark goat and light goat
    for i in range(k):
        g = -0.42 + 0.98 * (i + 0.5) / k
        half = 165 + 46 * math.sin(math.pi * (i + 0.5) / k)
        for j in range(12):
            a = -1.45 + 2.9 * (j + 0.5) / 12
            p = on(g, half * math.sin(a), 128 * math.cos(a) - 20)
            n = W.unit(np.array([math.sin(g), math.cos(g), 0]) * math.cos(a) * 1.4 + Z * math.sin(a))
            if fits(p, 470, 1172):
                w.part = "coat"
                w.plate(p, n, np.array([math.cos(g), -math.sin(g), 0]), (half * 0.235, 13, 27), FUR if i % 3 == 0 else W.BLUE)
    c = on(0.72, 0, 62)                                                      # his head, and his hat, made of bear
    f = np.array([math.cos(0.72), -math.sin(0.72), 0])
    u = np.array([math.sin(0.72), math.cos(0.72), 0])
    for q in W.fibonacci(130):
        v = f * q[0] * 112 + u * q[1] * 98 + Z * q[2] * 96
        up = q[1] * 0.8 + 0.35 * q[0] > -0.15
        if fits(c + v, 440, 1172):
            w.part = "hat" if up else "face"
            w.plate(c + v * (1.10 if up else 1.0), f * q[0] / 112 + u * q[1] / 98 + Z * q[2] / 96, W.tangent_pair(q)[0], (35, 22 if up else 12, 35), FUR if up else W.BLUE)
    tube(w, [on(0.46, -120, 40), on(0.62, -300, 10), on(0.98, -330, -20)], [54, 42, 32], FUR, "arm", 3)
    tube(w, [on(0.46, 130, 40), on(0.74, 260, 0), on(1.14, 210, -10)], [54, 42, 32], FUR, "arm", 3)
    for e, z, z2 in ((-1, -85, -170), (1, 85, 120)):
        tube(w, [on(-0.44, z, 40), on(-0.86, z2, 30), on(-1.24, z2 * 0.8, -10)], [70, 50, 40], FUR, "leg", 4)
        for m in range(3):                                                   # somebody had drawn little lines on it for him, to make it better
            w.part = "line"
            w.plate(on(-0.90 - 0.045 * m, z2, 92), [math.sin(-0.9), math.cos(-0.9), 0], Z, (8, 12, 50), AXE)
        tube(w, [on(-1.26, z2 * 0.8, -16), on(-1.42, z2 * 0.8, 46)], [50, 42], AXE, "shoe")
    a, b = on(1.02, -335, 40), np.array([1010.0, -60.0, -420.0])             # and the axe was made of copper
    tube(w, [a, (a + b) / 2, b], [17, 17, 20], W.BLUE, "axe")
    d = W.unit(b - a)
    s = W.unit(np.cross(d, Z))
    for m in range(5):
        for j in range(-2, 3):
            p = b - d * 26 + s * (34 + 30 * m) * (1 if s[1] > 0 else 1) + d * j * (11 + 6.5 * m)
            if fits(p, 440, 1174):
                w.part = "blade"
                w.plate(p, Z, s, (10.2 + 6 * m, 24, 28), AXE)
    p0 = on(0.36, 75, 122)                                                   # and there was an arrow in his shoulder
    q0 = W.unit(np.array([0.05, 1.0, 0.42]))
    for m in range(7):
        w.part = "arrow"
        if fits(p0 + q0 * (18 + 33 * m), 440, 1172):
            w.plate(p0 + q0 * (18 + 33 * m), Z, q0, (12, 12, 31), AXE)
    for e in range(3):
        g = math.tau * e / 3
        e1, e2 = W.tangent_pair(q0)
        o = e1 * math.cos(g) + e2 * math.sin(g)
        w.plate(p0 + q0 * 215 + o * 22, np.cross(o, q0), q0 + o * 0.4, (29, 7, 50), AXE)
    for i in range(1150):                                                    # they could only see his back
        g = i * W.GOLDEN
        h = 1 - 2 * (i + 0.5) / 1150
        q = np.array([math.sqrt(1 - h * h) * math.cos(g), h, math.sqrt(1 - h * h) * math.sin(g)])
        band = abs(q[2] * R + 90) < 330 and q[1] > -0.10
        rr = 640 + 70 * math.sin(4 * q[0] + 2) * math.cos(5 * q[2]) + 130 * max(0, abs(q[2]) - 0.35)
        if band and abs(q[2] * R + 90) < 290 or q[1] < -0.72 or q[2] < 0.20 and q[1] > -0.42:
            continue
        p = q * rr
        n = W.unit(q + 0.42 * np.array([math.sin(7.7 * i), math.sin(5.1 * i), math.sin(3.3 * i)]))
        if fits(p, 480, 1165):
            w.part = "ice"
            w.plate(p, n, W.tangent_pair(n)[i % 2], (74, 22, 56), ICE if i % 6 == 0 else W.BLUE)
    for i in range(16):                                                      # the mountains
        g = math.tau * i / 16 + 0.2
        o = np.array([math.sin(g), 0, -math.cos(g)])
        if o[2] < -0.72:
            continue
        top = 250 + 190 * abs(math.sin(2.7 * i))
        for m in range(8):
            half = 125 * (1 - m / 8)
            for x in range(-2, 3):
                p = o * 930 + UP * (-560 + top * (m + 0.5) / 8 * 1.35) + np.cross(UP, o) * half * x / 2
                if fits(p, 640, 1165) and (abs(x) < 2 or m < 6):
                    w.part = "mountain"
                    w.plate(p, -o + UP * 0.35, np.cross(UP, o), (top * 0.155, 14, half * 0.46 + 5), ICE if m > 5 else W.BLUE)
    for x, dom, hat, arms in ((-250.0, AXE, FUR, ((0.9, 0.3), (0.2, -0.4))), (-390.0, ICE, AXE, ((0.8, 0.8), (0.2, -0.4)))):                         # two people were walking in the mountains
        base = np.array([x, 0.0, -430.0])
        base[1] = math.sqrt(max(0, 742.0 ** 2 - x * x - 430.0 ** 2))
        man(w, base, UP, np.array([0.8, 0, 0.5]), dom, 1.35, arms, hat=hat, part="man")
        tube(w, [base + np.array([95.0, 100, 15]), base + np.array([128.0, -48, 30])], [8, 7], AXE, "stick")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "arrow", "blade", "axe", "line", "shoe", "hat", "face", "man", "arm", "leg", "coat", "stick", "ice", "mountain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 330, -1120], [0, 60, 0], 122),
    "him": eye([420, 780, -720], [120, 560, -40], 100),
    "axe": eye([900, 260, -700], [780, 40, -260], 92),
    "above": eye([-160, 1130, -160], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Crazing", "cytoplasm": ("Bone", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
