"""The Upupa: a hoopoe, round striped wings one way, and a great fan of a crest the other.

THE REAL ANIMAL (Upupa epops): named for the only thing it says. A long thin bill for getting things out of lawns, broad butterfly wings in black and white bars, and a crest it opens like a fan when it lands, or is surprised, or feels like it.
THE HYPERSEA'S: N = 2. In one plane, two round wings barred across. In the other, a crest of five long feathers opened like a fan, and one opposite. A long thin bill, and a long square tail.

PRISMS: 4 along the wing's edge a side (8) + 1 on the crest a side (2) + 1 sting = 11.
MOTION (science): it flies like a butterfly that has changed its mind; the crest opens and half closes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 74.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

FLAP = {"dir": [0, 1, 0], "amp": 11.0, "waves": 0.25, "pow": 1.3}
OPEN = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the crest, and the depth of the body
    face = rib(f"Face{k}", None, [P(1.8, 14.4), P(5.4, 9.0), P(6.0, 13.0), P(3.4, 18.0), P(1.4, 21.4), P(1.0, 30.0), P(0.2, 40.0)], (1.9, 1.0), 2.0)          # the head and one edge of the long bill
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.26)[0]] + [P(*q) for q in loop(4.2, 13.4, 1.3, 1.5, 8)], (1.4, 1.4), 0.9))
    crown = rib(f"Brow{k}", None, [Q(1.8, 14.4), Q(5.0, 8.4), Q(6.0, 12.0), Q(3.6, 17.6), Q(1.0, 21.0)], (1.9, 1.3), 1.9)
    limbs.append(crown)
    for j in range(5):          # the crest, open
        u = j / 4.0
        b = math.radians(46.0 + 112.0 * u)
        long = 24.0 + 5.0 * math.sin(math.pi * u)
        q = K.along(crown, 0.62 - 0.44 * u)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Crest{k}_{j}", f"Brow{k}", [q, Q(r0 + 0.5 * long * math.sin(b), z0 + 0.5 * long * math.cos(b)), Q(r0 + long * math.sin(b), z0 + long * math.cos(b))], (1.2, 2.2), 4.0, sway=OPEN))
        if j:
            membranes.append(K.web(f"Crest{k}_{j - 1}", f"Crest{k}_{j}", 2))
        if j == 3:
            prisms += K.plates(limbs[-1], (0.88,), (0.5, 1.8, 3.8))
    side = rib(f"Side{k}", None, [P(1.8, 14.4), P(6.4, 4.0), P(8.0, -6.0), P(7.4, -20.0), P(4.6, -34.0), P(3.0, -42.0)], (2.0, 1.5), 3.0)
    keel = rib(f"Case{k}", None, [Q(1.8, 14.4), Q(6.0, 4.0), Q(8.4, -8.0), Q(7.4, -22.0), Q(4.0, -36.0), Q(1.0, -44.0)], (1.9, 1.4), 4.0)
    limbs += [side, keel]
    lead = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.20)[0], P(18.0, 9.0), P(32.0, 10.0), P(45.0, 3.0)], (2.4, 1.6), 3.2, sway=FLAP)
    limbs.append(lead)
    tips = ((55.0, -9.0), (56.0, -24.0), (47.0, -36.0), (32.0, -40.0), (16.0, -33.0))
    wing = []
    for j, (r, z) in enumerate(tips):          # round wing: five feathers from the one arm
        sh = 1.0 - 0.80 * j / 4.0
        q = K.along(lead, sh)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        wing.append(rib(f"Quill{k}_{j}", f"Fore{k}", [q, P((r0 + r) / 2 + 1.4, (z0 + z) / 2), P(r, z)], (1.7, 2.1), 4.4, sway=FLAP))
        if j:
            membranes.append(K.web(f"Quill{k}_{j - 1}", f"Quill{k}_{j}", 2))
        if j < 4:
            prisms += K.plates(wing[-1], (0.84,), (0.5, 1.9, 4.2))
    limbs += wing
    for j, s in enumerate((0.44, 0.66)):          # two bars across it
        limbs.append(rib(f"Bar{k}_{j}", f"Quill{k}_0", [K.along(w, s)[0] for w in wing], (2.0, 2.0), 4.0, sway=FLAP))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(side, 0.97)[0], P(6.0, -54.0), P(9.6, -72.0), P(5.0, -75.0), P(0.4, -73.0)], (1.8, 1.3), 2.6)
    limbs.append(fan)
membranes += [K.web("Side0", "Side1", 2), K.web("Fan0", "Fan1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}"] + ["Brow{k}"] + [f"Crest{{k}}_{j}" for j in range(5)] + [f"Quill{{k}}_{j}" for j in (1, 3)] + [f"Bar{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it has said its name again.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "the fan is open. It was surprised.", grow=[("blade", "Quill{k}_2", 0.6, (1.0, 0.0, -0.3), 7.0)], thorns=["Quill{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "there was something in every lawn.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the crest got there first.", grow=[("thread", "Crest{k}_2", 0.9, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Upupa",
    "premise": "It is named for the only thing it says.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 24.2,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eurasian hoopoe (Upupa epops)", "kept": ["a crest like an open fan", "round wings with bars across them", "a long thin bill"],
              "changed": ["a crest on both sides, because there is no up", "a sting behind the tail"], "vessel": "no hull opens a fan"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Flap. Change its mind. Open the fan."},
}
