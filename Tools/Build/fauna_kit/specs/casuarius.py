"""The Casuarius: a cassowary, a tall bird in a black haystack, with a helmet on and a dagger in each boot.

THE REAL ANIMAL (Casuarius casuarius): a bird as tall as a person, from the rainforests of New Guinea and north Queensland. Its feathers hang like coarse hair. On its bare blue head stands a tall casque, spongy inside, that may shed heat or may carry a voice too low for us to hear well. The inner toe of each foot is a spike as long as a hand. It eats fallen fruit whole, and plants forests by walking about.
THE HYPERSEA'S: N = 2. In one plane, a wedge of a bill, a tall blade of a casque, a bare neck with wattles, and a great humped shaggy back of drooping quills. In the other, two heavy legs with three toes each, the inner one a dagger.

PRISMS: 3 on the quills of each side (6) + 2 on each leg (4) + 1 sting = 11.
MOTION (science): a stride with a long wait in it. The haystack swings after.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 114.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -60.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

SWING = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.3, "pow": 1.4}
STRIDE = {"dir": [0, 0, 1], "amp": 10.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 25.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the legs
    face = rib(f"Face{k}", None, [P(1.8, 23.4), P(4.4, 32.0), P(5.4, 38.0), P(4.6, 44.0), P(2.6, 48.0), P(1.6, 54.0), P(0.3, 57.4)], (2.1, 1.5), 2.2)
    casque = rib(f"Casque{k}", f"Face{k}", [K.along(face, 0.70)[0], P(7.6, 42.4), P(11.4, 37.6), P(13.0, 32.0), P(11.4, 29.4), P(6.0, 31.4), K.along(face, 0.22)[0]], (2.8, 1.8), 2.4)          # the helmet: one low blade seated on the skull
    limbs += [face, casque]
    inner = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.48)[0]] + [P(*q) for q in loop(2.7, 39.4, 1.3, 1.6, 8)], (1.6, 1.6), 1.2)
    limbs.append(inner)
    neck = rib(f"Neck{k}", None, [P(1.8, 23.4), P(3.0, 10.0), P(3.6, -10.0), P(8.0, -20.0), P(21.0, -31.0), P(25.0, -48.0), P(17.0, -66.0), P(4.0, -76.0)], (2.4, 1.6), 3.4)
    limbs.append(neck)
    for j, t in enumerate((0.05, 0.10)):          # wattles
        q = K.along(neck, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Wattle{k}_{j}", f"Neck{k}", [q, P(r0 + 5.0, z0 - 2.0), P(r0 + 7.6, z0 - 8.0)], (1.4, 1.2), 2.8, sway=SWING))
    quills = []
    for j in range(8):          # the haystack
        t = 0.46 + 0.066 * j
        q = K.along(neck, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = (18.0, 24.0, 28.0, 30.0, 30.0, 28.0, 25.0, 22.0)[j]
        quills.append(rib(f"Quill{k}_{j}", f"Neck{k}", [q, P(r0 + 0.34 * L, z0 - 0.42 * L), P(r0 + 0.30 * L, z0 - L)], (2.0, 0.4), 4.0, sway=dict(SWING, phase=0.4 * j)))
    limbs += quills
    for j in (1, 3, 5):
        prisms += K.plates(quills[j], (0.46,), (0.5, 1.8, 4.2))
    flank = rib(f"Case{k}", None, [Q(1.8, 23.4), Q(2.6, 0.0), Q(8.0, -20.0), Q(13.0, -36.0), Q(11.0, -54.0), Q(3.0, -74.0)], (2.0, 1.5), 4.0)
    limbs.append(flank)
    leg = rib(f"Stride{k}", f"Case{k}", [K.along(flank, 0.56)[0], Q(24.0, -46.0), Q(38.0, -56.0), Q(58.0, -42.0), Q(70.0, -38.0)], (3.6, 1.6), 3.0, sway=STRIDE)
    limbs.append(leg)
    prisms += K.plates(leg, (0.30, 0.66), (0.5, 2.0, 4.6))
    w = K.along(leg, 0.985)[0]
    for j, pts in enumerate((((75.0, -28.0), (77.0, -16.0)), ((78.0, -34.0), (86.0, -26.0)), ((76.0, -44.0), (82.0, -48.0)))):          # the dagger first
        limbs.append(rib(f"Toe{k}_{j}", f"Stride{k}", [w] + [Q(*q) for q in pts], (2.4, 0.3 if j == 0 else 0.9), 3.0, sway=STRIDE))
membranes += [K.web("Neck0", "Neck1", 2), K.web("Case0", "Case1", 2), K.web("Casque0", "Casque1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Wattle{k}_0", "Wattle{k}_1"] + [f"Quill{{k}}_{j}" for j in (0, 2, 4, 6, 7)]

K.stout_all(["Stride#", "Toe#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it has stopped. The haystack has not been told.", grow=[("stream", "Quill{k}_4", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the inner toe is the one to know about.", grow=[("blade", "Toe{k}_0", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Toe{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "it ate the fruit whole. There will be a tree.", grow=[("prop", "Neck{k}", 0.55, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the voice is too low for you. You have felt it.", grow=[("thread", "Casque{k}", 0.45, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Casuarius",
    "premise": "A tall bird in a black haystack. Helmet on. A dagger in each boot.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 32.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Southern cassowary (Casuarius casuarius)", "kept": ["a tall casque on a bare head", "a shaggy back of drooping quills", "three toes, the inner one a dagger"],
              "changed": ["the casque both ways up, because there is no up", "a sting out of the haystack"], "vessel": "no hull wears its helmet indoors"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Stride. Wait. Boom."},
}
