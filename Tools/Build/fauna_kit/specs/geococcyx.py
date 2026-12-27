"""The Geococcyx: two roadrunners at a sprint, bill to bill.

THE REAL ANIMAL (Geococcyx californianus, the greater roadrunner): a cuckoo that gave up flying for running, thirty kilometres an hour with its body laid level and its tail out behind for a rudder. It eats rattlesnakes, two birds to a snake, one to flap and one to strike. Its feet have two toes forward and two back, so that its track is an X, and nobody can tell from it which way the bird went. On cold mornings it turns its back to the sun, lifts its feathers, and warms the black skin underneath.
THE HYPERSEA'S: N = 2. Two long lean birds facing, laid out level at a dead run, long stout bills touching at the heart, a ragged crest up on the crown, a neck stretched low, a slim body, a very long straight tail out behind, and two long legs in full stride, each foot an X.

PRISMS: 4 down the back and tail of each (8) + 1 under the body of each (2) + 1 sting = 11.
MOTION (science): sprint. Stop. Crest up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

RUN = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.2, "pow": 1.4}
STEER = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(11.0, 2.4), P(20.0, 5.0), P(25.0, 8.6), P(32.0, 8.0), P(37.0, 1.0), P(43.0, -6.0), P(54.0, -9.0), P(66.0, -10.0), P(76.0, -13.0)], (2.2, 2.0), 4.4)          # a long stout bill, a flat crown, a neck stretched low, a level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(11.0, -2.0), P(21.0, -1.4), P(28.0, -3.0), P(33.0, -10.0), P(41.0, -20.0), P(53.0, -25.0), P(65.0, -22.0), K.along(top, 0.985)[0]], (2.2, 2.0), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.64, 0.84), (0.5, 1.9, 4.6)) + K.plates(low, (0.66,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.27)[0]] + [P(25.0 - 1.4 * math.cos(q * 2 * math.pi / 6), 4.0 + 1.4 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for q, (t0, r1, z1, r2, z2) in enumerate(((0.27, 27.0, 16.0, 33.0, 22.0), (0.32, 33.0, 16.0, 40.0, 19.0), (0.37, 38.0, 12.0, 45.0, 13.0))):          # a ragged crest
        limbs.append(rib(f"{('Crest', 'CrestB', 'CrestC')[q]}{k}", f"Fore{k}", [K.along(top, t0)[0], P(r1, z1), P(r2, z2)], (3.4, 0.8), 3.4))
    t1 = rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.93)[0], P(90.0, -10.0), P(108.0, -8.0), P(126.0, -5.0)], (2.4, 1.4), 6.0, sway=STEER)          # a very long straight tail
    t2 = rib(f"Fluke{k}", f"Hind{k}", [K.along(low, 0.94)[0], P(90.0, -19.0), P(108.0, -18.0), P(123.0, -14.0)], (2.4, 1.4), 6.0, sway=STEER)
    limbs += [t1, t2]
    membranes.append(K.web(t1, t2, 2))
    prisms += K.plates(t1, (0.42, 0.74), (0.5, 1.9, 4.6))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.55)[0], V(48.0, 9.0 * up, -14.0), V(62.0, 9.6 * up, -17.0), V(80.0, 4.0 * up, -17.0)], (3.6, 1.2), 5.0))          # a short wing, shut
        far = (24.0, 34.0)[i]          # one leg flung forward, one behind
        kn, an, ft, z3 = ((50.0, 34.0, 25.0, -66.0), (74.0, 88.0, 98.0, -58.0))[i if k == 0 else i]
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.72)[0], V(kn, 4.0 * up, -37.0), V(an, 4.0 * up, -48.0), V(ft, 4.0 * up, z3)], (4.4, 2.0), 5.0, sway=RUN)
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        for w, dr, dz in (("Claw", -9.0, 0.0), ("ClawB", -7.0, -6.0), ("Knob", 8.0, -3.0), ("KnobB", 5.0, -8.0)):          # a foot like an X
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(ft + dr, 4.0 * up, z3 - 1.0 + dz)], (1.8, 0.8), 4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}", "CrestB{k}", "CrestC{k}", "Fluke{k}"] + [f"{w}{{k}}_{i}" for w in ("Sail", "Claw", "ClawB", "Knob", "KnobB") for i in range(2)]

K.stout_all(["Stride#_#", "Crest#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a cuckoo that would rather run.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "two birds to a snake.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "warms its back at the sun.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a track that does not say which way.", grow=[("thread", "Wake{k}", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Geococcyx",
    "premise": "Two roadrunners at a sprint, bill to bill.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Greater roadrunners (Geococcyx californianus)", "kept": ["two long lean birds facing, laid out level at a dead run, long bills touching", "a ragged crest, a neck stretched low, a very long straight tail out behind", "long legs in full stride, each foot an X"],
              "changed": ["the heart is where the bill tips touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Sprint. Stop. Crest up."},
}
