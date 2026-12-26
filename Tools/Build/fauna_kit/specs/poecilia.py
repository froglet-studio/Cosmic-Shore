"""The Poecilia: two fancy guppies, lip to lip.

THE REAL ANIMAL (Poecilia reticulata): the plain one lives in a stream in Trinidad where something is always about to eat it. Above the waterfalls, where nothing is, the males turn orange and blue within a few years, and below them they go grey again. People took them home and removed the pike altogether, and what came of it is a tail three times the size of the fish. She can have a hundred young a month and will eat them if you do not feed her.
THE HYPERSEA'S: N = 2. Two slips of fish facing, thin as a finger, upturned lips at the heart, big eyes, one long scarf of a back fin, and behind each a tail like an opened fan, bigger than all the rest, rayed and spotted.

PRISMS: 4 along the belly of each (8) + 1 at the vent of each (2) + 1 sting = 11.
MOTION (science): shiver. Look at this. Shiver.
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

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 2.0), P(18.0, 4.6), P(30.0, 5.0), P(44.0, 2.0), P(58.0, -1.6), P(70.0, -3.0)], (2.4, 1.6), 5.0)          # a flat upturned head, a slip of a back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -6.0), P(13.0, -11.0), P(24.0, -14.6), P(35.0, -13.6), P(47.0, -10.6), P(59.0, -9.0), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # a small round belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.37, 0.50, 0.63), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.82,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(12.0 - 2.8 * math.cos(q * 2 * math.pi / 7), -2.4 + 2.8 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    fan = rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.93)[0], P(80.0, 7.0), P(94.0, 19.0), P(112.0, 28.0), P(128.0, 31.0)], (2.8, 1.4), 6.0, normal=out, sway=WAG)          # the fan opens
    foot = rib(f"WakeIn{k}", f"Hind{k}", [K.along(low, 0.92)[0], P(80.0, -18.0), P(94.0, -32.0), P(112.0, -43.0), P(128.0, -47.0)], (2.8, 1.4), 6.0, normal=out, sway=WAG)
    edge = rib(f"Claw{k}", f"Wake{k}", [K.along(fan, 0.985)[0], P(133.0, 18.0), P(135.0, 5.0), P(136.0, -8.0), P(135.0, -21.0), P(133.0, -34.0), K.along(foot, 0.985)[0]], (2.0, 2.0), 6.0, normal=out, sway=WAG)
    limbs += [fan, foot, edge]
    membranes.append(K.web(fan, foot, 2))
    for q, z in enumerate((17.0, 5.0, -8.0, -21.0, -34.0)):          # its rays
        limbs.append(rib(f"Quill{k}_{q}", f"Fore{k}", [K.along(top, 0.985)[0], P(88.0, (z + 6.0) * 0.36 - 6.0), P(112.0, (z + 6.0) * 0.74 - 6.0), P(133.0, z)], (1.8, 0.8), 8.0, normal=out, sway=WAG))
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.50)[0], P(46.0, 14.0), P(60.0, 20.0), P(80.0, 21.0), P(66.0, 11.0), K.along(top, 0.66)[0]], (2.4, 1.4), 5.0, normal=out))          # a scarf of a back fin
    limbs.append(rib(f"Barb{k}", f"Hind{k}", [K.along(low, 0.55)[0], P(48.0, -21.0), P(58.0, -26.0)], (3.0, 1.0), 4.0, normal=out))          # a small fin below
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.26)[0], V(26.0, 6.0 * up, -5.0), V(36.0, 13.0 * up, -5.0)], (3.0, 1.0), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Claw{k}"] + [f"Quill{{k}}_{q}" for q in range(5)] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "look at this.", grow=[("stream", "Crest{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "shiver.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a hundred a month.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nothing is about to eat it.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Poecilia",
    "premise": "Two fancy guppies, lip to lip.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fancy guppies (Poecilia reticulata)", "kept": ["two slips of fish facing, upturned lips touching, big eyes", "one long scarf of a back fin", "behind each a rayed tail like an opened fan, bigger than all the rest"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Shiver. Look at this. Shiver."},
}
