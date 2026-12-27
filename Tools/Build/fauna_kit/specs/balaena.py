"""The Balaena: a bowhead whale, one third mouth, and it may be older than your grandmother's grandmother.

THE REAL ANIMAL (Balaena mysticetus): it lives two hundred years. One was taken with a harpoon point in it that nobody had made for a century. It never leaves the ice, and has no fin on its back, so it can slide along beneath a frozen sea and break up through it with its head. The jaws are bowed like a bridge, and between them hang six hundred plates of bristle, each taller than two people. It swims with its mouth open and lets the water leave.
THE HYPERSEA'S: N = 2. A narrow beam down the middle, two huge bowed lips standing off from it with a curtain of bristle between, a fat smooth body with no fin on it, two broad paddles, a thin waist, and a wide pair of pointed flukes.

PRISMS: 3 on each side (6) + 1 on each paddle (2) + 1 on each fluke (2) + 1 sting = 11.
MOTION (science): one slow beat of the flukes, and a long glide with the door open.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 156.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -126.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 15.0, "waves": 0.3, "pow": 1.3}
SCULL = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    beam = rib(f"Prop{k}", None, [P(1.8, 38.4), P(6.4, 44.0), P(6.0, 58.0), P(4.0, 72.0), P(0.6, 82.0)], (2.4, 1.6), 4.0)          # a narrow beam
    limbs.append(beam)
    side = rib(f"Side{k}", None, [P(1.8, 38.4), P(8.0, 33.0), P(18.0, 25.0), P(29.0, 16.0), P(33.0, -2.0), P(31.0, -24.0), P(23.0, -50.0), P(12.0, -76.0), P(5.4, -96.0), P(4.6, -108.0)], (3.0, 2.4), 5.0)          # fat, smooth, and no fin
    limbs.append(side)
    prisms += K.plates(side, (0.34, 0.50, 0.68), (0.5, 2.2, 5.4))
    lip = rib(f"Jaw{k}", f"Side{k}", [K.along(side, 0.17)[0], P(29.0, 28.0), P(33.0, 42.0), P(30.0, 58.0), P(20.0, 73.0), P(8.0, 82.0), P(0.6, 84.0)], (3.6, 2.6), 4.4)          # bowed like a bridge
    limbs.append(lip)
    for i in range(7):          # a curtain of bristle
        e = K.along(lip, 0.24 + 0.085 * i)[0]
        c = K.along(beam, 0.20 + 0.09 * i)[0]
        limbs.append(rib(f"Hair{k}_{i}", f"Jaw{k}", [e, [c[h] + 0.16 * (e[h] - c[h]) - (3.0 if h == 2 else 0.0) for h in range(3)]], (2.2, 0.5), 5.0))
    lampz = K.along(side, 0.21)[0]
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [lampz] + [P(*q) for q in loop(24.0, 14.0, 1.8, 2.4, 8)], (1.6, 1.6), 2.0))
    arm = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.36)[0], P(46.0, 2.0), P(58.0, -8.0), P(66.0, -22.0), P(64.0, -34.0)], (2.8, 1.8), 4.6, sway=SCULL)          # a broad paddle
    hem = rib(f"ForeHem{k}", f"Side{k}", [K.along(side, 0.46)[0], P(42.0, -18.0), P(50.0, -30.0), P(58.0, -36.0), P(63.0, -35.0)], (2.0, 1.4), 4.6, sway=SCULL)
    limbs += [arm, hem]
    prisms += K.plates(arm, (0.55,), (0.5, 2.0, 5.0))
    fluke = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.965)[0], P(20.0, -108.0), P(38.0, -116.0), P(54.0, -130.0), P(57.0, -136.0)], (2.8, 1.4), 4.6, sway=BEAT)          # wide and pointed
    fhem = rib(f"FlukeHem{k}", f"Side{k}", [K.along(side, 0.99)[0], P(5.0, -118.0), P(14.0, -126.0), P(30.0, -127.0), P(44.0, -131.0), P(56.0, -137.0)], (2.0, 1.2), 4.6, sway=BEAT)
    limbs += [fluke, fhem]
    prisms += K.plates(fluke, (0.60,), (0.5, 2.0, 5.0))
    membranes += [K.web(arm, hem, 2), K.web(fluke, fhem, 2)]
    dome = rib(f"Case{k}", None, [Q(1.8, 38.4), Q(12.0, 34.0), Q(20.0, 16.0), Q(24.0, -6.0), Q(20.0, -36.0), Q(12.0, -66.0), Q(5.0, -94.0), Q(1.0, -108.0)], (2.0, 1.6), 7.0)
    limbs.append(dome)
    limbs.append(rib(f"Arch{k}", None, [Q(1.8, 38.4), Q(11.0, 50.0), Q(13.0, 62.0), Q(9.0, 75.0), Q(0.6, 84.0)], (2.0, 1.4), 6.0))          # and how high the mouth is
membranes += [K.web("Side0", "Side1", 2), K.web("Prop0", "Prop1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Arch{k}", "ForeHem{k}", "FlukeHem{k}"] + [f"Hair{{k}}_{i}" for i in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "one beat, and then a mile.", grow=[("stream", "Fluke{k}", 0.9, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it breaks the ice with its head. You are not ice.", grow=[("blade", "Fore{k}", 0.9, (1.0, 0.0, -0.3), 7.0)], thorns=["Fluke{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two hundred years, and it has not hurried yet.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a third of it is door.", grow=[("thread", "Jaw{k}", 0.5, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Balaena",
    "premise": "One third mouth, and older than your grandmother's grandmother.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 44.5,
    "sway_hz": 2.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bowhead whale (Balaena mysticetus)", "kept": ["a mouth a third of its length, with bowed lips", "a curtain of bristle between them", "a fat smooth body with no fin on it"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the flukes"], "vessel": "no hull is one third door"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 17.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "One slow beat. Glide with the door open."},
}
