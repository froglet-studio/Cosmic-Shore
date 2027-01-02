"""Listen. Which one is it? Push the button. No, that is BACH.
"""
import math

import numpy as np

from figures import fill, man, on, tube, UP, Z
import floors
import land
import room
import things as T
import world as W

KEY = "thefishlistenedtotherecordandpushedthebutton"
SEED = 4306
NAME = "Her Name Was Beauty and She Liked It With a Guitar"
DESCRIPTION = "There were three fish, and they were koi, and one was called Beauty and one was called Oro and one was called Pepi. And they lived in a tank. And there was a loud speaker under the water, and there was a button. And a man put a record on. And it was the blues, it was a man with a guitar and somebody had left him. And if they pushed the button when it was the blues then they got a bit of dinner. And then he put on some Bach. And if you pushed it then, there was nothing, there was only Bach. And it took them ages. And then they did it! They hung there, with their mouths going. And it was oboes, and they did not do anything. And then it was a guitar and they all went for the button! And so he changed it. He put on a different man and he had been left by somebody else. And they still knew. And he played it backwards and they said, no, that is not anything. And Beauty would not come out to it if it was in a bad mood. And there was one fish next door, and nobody had asked him. And he had been listening the whole time. And when they turned off all the lights and went home, there were four of them in the dark, and they were going up and down, and up and down, all at once."
SUBJECT = "2001, koi carp Beauty, Oro and Pepi learn to tell blues from classical music with a button and food pellets"
ORIGIN = {
    "maker": "a fish who had been left by somebody",
    "today": "wah wah",
    "needs": "no, that is an oboe",
}
FISH, GUITAR, TANK = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def build(w):
    ball, hd = on(w, "ball", "hd")
    P = lambda a, b, c: np.array([a, b, c], float)


    # that is Beauty, she has come right up, and the core is the button and she has got it in her mouth
    FY = -800; PB = "that is Beauty and she is going to push it"
    # she is bent right round it, with her head at the front on the left
    N = 34; path = [P(-430, -120, -560), P(-640, 40, -330), P(-740, 150, 60), P(-560, 190, 480), P(-60, 170, 720), P(430, 200, 560), P(700, 300, 160), P(740, 470, -160)]
    def cr(t):
        t = min(max(t, 0), 0.9999) * (len(path) - 1); i = int(t); u = t - i; a, b, c, d = path[max(0, i - 1)], path[i], path[min(len(path) - 1, i + 1)], path[min(len(path) - 1, i + 2)]; return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    for i in range(N):
        a, b = cr(i / N), cr((i + 1) / N); q = (a + b) / 2; d = b - a; L = np.linalg.norm(d); d = d / L; s_ = W.unit(np.cross(d, UP)); b_ = np.cross(s_, d); t = i / N; R = 60 + 150 * math.sin(math.pi * min(1, (t + 0.07) * 0.98)) ** 0.7 * (1 - 0.35 * t); k = max(6, round(math.tau * R / 74))
        for m in range(k): g = math.tau * (m + 0.5 * (i % 2)) / k; o = s_ * math.cos(g) * 0.8 + b_ * math.sin(g); fill(w, q + o * R, W.unit(o - d * 0.18), d, (math.tau * R / k * 0.86, 16, L * 0.92), W.BLUE if math.sin(g) < -0.72 else FISH if math.sin(t * 19 + 2 * math.sin(g)) > -0.35 else W.BLUE if (i + m) % 5 == 0 else GUITAR, PB, 446, 1130) if np.linalg.norm(q + o * R) > 470 else None
    for e in (-1, 1): tl = cr(0.999); [fill(w, tl + P(30 + 44 * m, e * (40 + 62 * m) + 20, -60 - 34 * m), W.unit(P(0.5, 0, 0.8)), W.unit(P(0.55, e * 0.8, -0.3)), (74 - 6 * m, 13, 68), W.BLUE if m == 2 else FISH, "and that is her tail", 446, 1130) for m in range(3)]
    h = P(-400, -130, -590); [fill(w, h + P(66, 0, 10) + (UP * math.cos(b) + W.unit(P(0.5, 0, -1)) * math.sin(b)) * 56, W.unit(P(1, 0, 0.5)), -UP * math.sin(b) + W.unit(P(0.5, 0, -1)) * math.cos(b), (24, 22, 32), W.BLUE, "and that is her mouth and it is going", 446, 1130) for n in range(10) for b in [math.tau * n / 10]]; ball(P(-500, -40, -640), P(42, 42, 42), GUITAR, "and that is her eye", 24, 13, lambda v: W.BLUE if v[2] < -0.72 else GUITAR, None); [tube(w, [h + P(40, -40, e * 40), h + P(70, -110, e * 60), h + P(50, -160, e * 70)], [11, 10, 9], FISH, "and those are her whiskers", 4, 34) for e in (-1, 1)]
    # that is the button, and it is all round
    PU = "that is the button and you only push it if it is the blues"; [fill(w, P(math.cos(a) * r, math.sin(a) * r, 90), -Z, P(-math.sin(a), math.cos(a), 0), (58, 18, math.tau * r / k * 0.92), W.BLUE if r > 500 and i % 3 == 0 else TANK, PU, 446, 1130) for r, k in ((470, 40), (534, 46)) for i in range(k) for a in [math.tau * i / k]]
    # that is the loud speaker, and that is a man with a guitar and somebody has left him
    PS = "that is the loud speaker and it is under the water"; c = P(760, -430, -330); n_ = W.unit(P(-0.75, 0.1, -0.65)); a_, b_ = W.tangent_pair(n_); [fill(w, c + (a_ * math.cos(b) + b_ * math.sin(b)) * r + n_ * (r * 0.4), W.unit(n_ - (a_ * math.cos(b) + b_ * math.sin(b)) * 0.4), a_ * math.cos(b) + b_ * math.sin(b), (math.tau * r / k * 0.9, 14, 46), W.BLUE if r == 40 else GUITAR if r == 190 else TANK, PS, 446, 1130) for r, k in ((40, 5), (92, 10), (142, 15), (190, 20)) for i in range(k) for b in [math.tau * i / k]]
    for k_ in range(3): [fill(w, c + n_ * (170 + 84 * k_) + (a_ * math.cos(b) + b_ * math.sin(b)) * (120 + 40 * k_), n_, -a_ * math.sin(b) + b_ * math.cos(b), (18, 13, (120 + 40 * k_) * math.tau / 14 * 0.6), GUITAR, "and that is the blues coming out", 446, 1130) for i in range(14) for b in [math.tau * i / 14]]
    PG = "that is the guitar and it is a sad one"; c = P(-150, 740, -140); d = W.unit(P(0.9, 0.42, 0)); u_ = np.cross(P(0, 0, -1), d); n_ = P(0, 0, -1)
    for m in range(11):
        x = -330 + 48 * m; hw = (70, 122, 146, 150, 132, 100, 86, 100, 116, 104, 66)[m]; k = max(2, round(2 * hw / 58))
        [fill(w, c + d * x + u_ * ((i + 0.5) / k * 2 - 1) * hw + n_ * z * 50, n_ * z, d, (2 * hw / k * 0.93, 14, 45), TANK if 3 < m < 7 and abs((i + 0.5) / k * 2 - 1) < 0.4 and z > 0 else GUITAR, PG, 446, 1130) for i in range(k) for z in (-1, 1)]; [fill(w, c + d * x + u_ * e * (hw + 8), u_ * e, d, (92, 14, 45), W.BLUE, PG, 446, 1130) for e in (-1, 1)]
    [fill(w, c + d * (222 + 50 * m) + n_ * 40, n_, d, (46, 28, 47), FISH if m % 2 else W.BLUE, PG, 446, 1130) for m in range(9)]; [fill(w, c + d * (700) + n_ * 40 + u_ * e * 30, n_, d, (54, 26, 100), GUITAR, PG, 446, 1130) for e in (-1, 1)]
    # that is the one next door, and that is the man with the record
    PN = "that is the one next door and nobody has asked him"; c = P(-640, FY + 130, -480); f = W.unit(P(0.8, 0.2, -0.5)); s_ = W.unit(np.cross(UP, f)); ball(c, P(118, 64, 90), TANK, PN, 40, 14, lambda v: W.BLUE if v[1] < -0.5 else TANK, None); [fill(w, c - f * (140 + 34 * m) + UP * e * (18 + 24 * m), s_, W.unit(-f + UP * e * 0.8), (30, 13, 52), FISH, PN, 446, 1130) for e in (-1, 1) for m in range(2)]; [ball(c + f * 80 + s_ * e * 60 + UP * 20, P(18, 18, 18), GUITAR, PN, 14, 11, None, None) for e in (-1, 1)]
    PM = "that is the man and he is putting a record on"; c = P(250, FY + 14, -770); f = W.unit(P(-0.8, 0, -0.55)); s_ = np.cross(UP, f); man(w, c, UP, f, GUITAR, 1.9, ((1.0, 0.6), (0.9, 0.8)), 0.0, part=PM); hd(c + UP * 372, 54, W.unit(f - UP * 0.3), W.BLUE, TANK, PM); q = c + f * 200 + UP * 170; [fill(w, q + (f * math.cos(b) + s_ * math.sin(b)) * r, UP, f * math.cos(b) + s_ * math.sin(b), (math.tau * r / k * 0.9, 13, 42), W.BLUE if r < 40 else FISH, "and that is the record", 446, 1130) for r, k in ((26, 4), (72, 10), (118, 15)) for i in range(k) for b in [math.tau * i / k]]; [fill(w, q - UP * (46 + 66 * m), f, UP, (130, 110, 60), TANK if m else W.BLUE, PM, 446, 1130) for m in range(2)]

    floors.lay(w, "stones", FY - 6, "and that is the bottom of the tank and it is gravel", TANK, GUITAR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and that is her mouth and it is going", "and that is her eye", "and those are her whiskers", "that is the guitar and it is a sad one", "that is the loud speaker and it is under the water", "that is the one next door and nobody has asked him", "that is the man and he is putting a record on", "and that is the record")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "beauty": eye([-60, 160, -1950], [0, 60, 0], 98),
    "record": eye([0, -330, -1850], [0, -580, -740], 56),
    "side": eye([-1300, 550, -1450], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Fiddles", "cytoplasm": ("Note", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Charge", 4), ("Aurelia", "Space", 4), ("Wobbegong", "Time", 4), ("Solaster", "Mass", 4), ("Puffer", "Mass", 4))]
HIVES = []
