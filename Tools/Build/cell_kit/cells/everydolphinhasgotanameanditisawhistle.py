"""Say yours. Weee-oop. Now I say it, and you come.
"""
import math

import numpy as np

from figures import fill, man, on, UP, X, Z
import floors
import land
import room
import things as T
import world as W

KEY = "everydolphinhasgotanameanditisawhistle"
SEED = 4367
NAME = "She Made It Up Herself When She Was Four Months"
DESCRIPTION = "And you did not choose yours. But a dolphin does. When she is very small she lies next to her mum, and there are whistles all over the place. And she tries one, and she tries another one. And then she has got one! And it goes up and down like a hill with a hut on it. And nobody else has got it. And she says it all the time, it is me, it is me, it is me. And if she is lost then her mum says it. And she comes! And some people in a boat had a speaker under the water, and they recorded everybody's, and they played one of them. And nobody looked up. Only one of them. And she turned right round and she said it back. And that is only you and me and her in the whole world who have got names. And there was one who had not seen her friend for twenty years, and they had been in a different pool. And they played it. And she came all the way over, and she put her face on the speaker. And she stopped there. And she would not go away for her fish."
SUBJECT = "Bottlenose dolphin signature whistles, Stephanie King and Vincent Janik 2013, Jason Bruck 2013 twenty year memory"
ORIGIN = {
    "maker": "a boat with a microphone on a string",
    "today": "a friend from a different pool",
    "needs": "a hill with a hut on it, but in a whistle",
}
DOLPH, WHISTLE, BOAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def build(w):
    ball, rod, hd = on(w, "ball", "rod", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is her and she goes all the way round, and the core is her name
    FY = -800; PD = "that is her and she is saying who she is"; PW = "and that is the whistle and it goes up and down like a hill"
    A = [math.radians(d) for d in np.linspace(196, -34, 26)]; n = len(A); prev = None
    for m, a in enumerate(A):
        t = m / (n - 1); R = 720; c = P(math.cos(a) * R, math.sin(a) * R + 10, 40); o = P(math.cos(a), math.sin(a), 0); d = P(math.sin(a), -math.cos(a), 0); rr = 175 * min(1, (0.12 + t * 1.9)) * (1 if t < 0.72 else 1 - 1.9 * (t - 0.72)) + 8; k = max(7, round(math.tau * rr / 78))
        for i in range(k):
            b = math.tau * (i + 0.5 * (m % 2)) / k; v = o * math.cos(b) + Z * math.sin(b); q = c + v * rr
            if np.linalg.norm(q) > 478: fill(w, q, v, d, (math.tau * rr / k * 0.92, 13, 106 if rr > 60 else 90), W.BLUE if math.cos(b) < -0.45 else DOLPH, PD, 446, 1130)
    a = A[-1]; e0 = P(math.cos(a) * 720, math.sin(a) * 720 + 10, 40); d = P(math.sin(a), -math.cos(a), 0); [ball(e0 + d * (50 + 44 * m), P(44 - 6 * m, 44 - 6 * m, 40), W.BLUE if m == 0 else DOLPH, "and that is her nose", 24, 12, None, None) for m in range(3)]
    o = P(math.cos(A[14]), math.sin(A[14]), 0); d = P(math.sin(A[14]), -math.cos(A[14]), 0); [fill(w, o * (890 + 54 * m) - d * (40 * m) + Z * 40, Z, o, (190 - 58 * m, 22, 52), BOAT if m == 1 else DOLPH, "and that is her fin", 446, 1130) for m in range(3)]
    a = A[0]; e0 = P(math.cos(a) * 720, math.sin(a) * 720 + 10, 40); d = P(-math.sin(a), math.cos(a), 0); [fill(w, e0 + d * (40 + 34 * m) + Z * e * (60 + 62 * m), P(math.cos(a), math.sin(a), 0), W.unit(d * 0.5 + Z * e), (96 - 22 * m, 20, 70), DOLPH, "and that is her tail", 446, 1130) for e in (-1, 1) for m in range(3)]
    q = P(math.cos(A[21]) * 760, math.sin(A[21]) * 760, -130); ball(q, P(36, 36, 30), BOAT, "and that is her eye and it is looking at the boat", 20, 14, None, None)
    # that is what she says, written down in the air, and nobody else has got it
    for h in range(3):
        pts = []
        for t in np.linspace(0, 1, 34): x = -930 + 1860 * t; y = -500 + 60 * h + 300 * math.exp(-((t - 0.36) / 0.12) ** 2) + (190 if 0.60 < t < 0.76 else 0) ; pts.append(P(x, y, -330 - 70 * h - 200 * math.sin(math.pi * t)))
        for a_, b_ in zip(pts, pts[1:]):
            d = b_ - a_; L = np.linalg.norm(d); q = (a_ + b_) / 2; parts = max(1, round(L / 92))
            [fill(w, a_ + d * ((u + 0.5) / parts), W.unit(np.cross(d, X if abs(d[1]) > abs(d[0]) else UP)) if abs(d[1]) > abs(d[0]) else P(0, 0, -1), W.unit(d), (34, 13, L / parts * 0.88), W.BLUE if h == 1 else WHISTLE, PW, 446, 1130) for u in range(parts) if 500 < np.linalg.norm(a_ + d * ((u + 0.5) / parts)) < 1090]
    # that is the boat, and that is the friend with her face on the speaker
    PB = "that is the boat and there is a man with a string"; c = P(-330, FY + 14, -680)
    for m in range(-3, 4): h = 74 - 7 * abs(m); [fill(w, c + P(m * 70, 66 + 5 * m * m, e * h), P(0, -0.35, e), X, (92, 15, 67), W.BLUE if m % 3 == 0 else BOAT, PB, 446, 1130) for e in (-1, 1)]; fill(w, c + P(m * 70, 26 + 5 * m * m, 0), UP, X, (110 - 12 * abs(m), 15, 67), BOAT, PB, 446, 1130)
    man(w, c + UP * 40, UP, W.unit(P(0.8, 0, -0.4)), WHISTLE, 1.7, ((1.0, 1.5), (0.2, 0.2)), 0.0, part=PB); hd(c + UP * 372, 50, W.unit(P(0.8, -0.2, -0.4)), W.BLUE, BOAT, PB); PS = "and that is the speaker and it is saying it"; rod(c + P(170, 250, -70), c + P(330, 60, -100), 8, W.BLUE, PS, 40); s0 = c + P(350, 0, -100); [fill(w, s0 + UP * (40 + 74 * m) , P(0.7, 0, -0.7), UP, (120, 34, 68), W.BLUE if m else BOAT, PS, 446, 1130) for m in range(2)]
    PF = "and that is her friend and it is twenty years"; c = P(300, FY + 110, -680); f = W.unit(P(-0.95, 0, -0.25)); s_ = np.cross(UP, f)
    for m in range(8): rr = (54, 84, 96, 94, 82, 62, 40, 22)[m]; k = max(6, round(math.tau * rr / 58)); [fill(w, c + f * (200 - 62 * m) + (UP * math.cos(b) + s_ * math.sin(b)) * rr, UP * math.cos(b) + s_ * math.sin(b), f, (math.tau * rr / k * 0.92, 12, 57), W.BLUE if math.cos(b) < -0.4 else DOLPH, PF, 446, 1130) for i in range(k) for b in [math.tau * (i + 0.5 * (m % 2)) / k]]
    ball(c + f * 262, P(34, 28, 40), DOLPH, PF, 20, 12, None, None); [fill(w, c - f * 20 + UP * (120 + 44 * m) - f * 24 * m, s_, UP, (86 - 34 * m, 15, 42), BOAT, PF, 446, 1130) for m in range(2)]; [fill(w, c - f * 270 + s_ * e * 58, UP, W.unit(s_ * e - f * 0.4), (62, 13, 96), DOLPH, PF, 446, 1130) for e in (-1, 1)]
    PO = "those are all the others and it is not their name"
    for g in range(9):
        a = math.radians(0 + 22.5 * g); o = P(math.cos(a), 0, math.sin(a)); t_ = P(-o[2], 0, o[0]) * (1 if g % 2 else -1); c = o * 810 + UP * (FY + 100 + 60 * (g % 3))
        for m in range(6): rr = (46, 74, 82, 70, 46, 24)[m]; k = max(6, round(math.tau * rr / 62)); [fill(w, c + t_ * (150 - 62 * m) + (UP * math.cos(b) + o * math.sin(b)) * rr, UP * math.cos(b) + o * math.sin(b), t_, (math.tau * rr / k * 0.92, 12, 57), W.BLUE if math.cos(b) < -0.4 else (BOAT, DOLPH)[g % 2], PO, 446, 1130) for i in range(k) for b in [math.tau * (i + 0.5 * (m % 2)) / k]]
        fill(w, c + UP * 112, o, UP, (70, 14, 62), W.BLUE, PO, 446, 1130); [fill(w, c - t_ * 226 + o * e * 44, UP, W.unit(o * e - t_ * 0.5), (48, 12, 78), WHISTLE, PO, 446, 1130) for e in (-1, 1)]

    floors.lay(w, "ripples", FY - 6, "and that is the sea from on top", WHISTLE, BOAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is the speaker and it is saying it", "and that is her eye and it is looking at the boat", "and that is her nose", "and that is her fin", "and that is her tail", "that is the boat and there is a man with a string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "whistle": eye([-60, 160, -1950], [0, 60, 0], 98),
    "friend": eye([0, -330, -1850], [40, -580, -680], 60),
    "side": eye([1300, 650, -1450], [0, 60, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Signals", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Osprey", "Charge", 3), ("Balistoides", "Mass", 4), ("Pagurus", "Mass", 4), ("Thunnus", "Time", 4), ("Stingray", "Charge", 2))]
HIVES = []
