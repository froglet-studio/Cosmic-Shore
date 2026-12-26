"""The Chalicotherium: two horses that walk like gorillas, back to back.

THE REAL ANIMAL (Chalicotherium goldfussi): a cousin of the horse with arms so long and claws so big that it folded them up and walked on its knuckles. When the claws were first found, by themselves, they were taken for an anteater's; the teeth, by themselves, for a rhinoceros's. It took years to believe they were one animal. It sat down to eat, and pulled the branches to it.

THE HYPERSEA'S: N = 2. Two tall beasts standing with their rumps to the heart, facing out, a back that slopes up steeply to the shoulder, a long neck and a horse's head, thick arms longer than the legs ending in great claws turned in under the wrist, and short bent hind legs.

PRISMS: 4 along the belly of each (8) + 1 at the root of each back (2) + 1 sting = 11.
MOTION (science): sit down. Pull the tree over. Eat it.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 6.0), P(14.0, 5.0), P(30.0, 6.0), P(46.0, 12.0), P(60.0, 18.0), P(74.0, 20.0), P(88.0, 25.0), P(100.0, 33.6), P(108.0, 32.0), P(119.0, 21.0), P(131.0, 9.0), P(139.0, 3.0), P(139.0, -4.0)], (3.0, 2.0), 5.0)          # a back sloping up to the shoulders, a peaked crown, a brow
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -12.0), P(16.0, -23.0), P(30.0, -29.0), P(46.0, -27.0), P(60.0, -18.0), P(72.0, -6.0), P(84.0, 3.0), P(96.0, 13.0), P(105.0, 14.0), P(112.0, 6.0), P(123.0, 1.0), P(133.0, -5.0), K.along(top, 0.985)[0]], (3.0, 2.0), 5.0)          # a great belly, a chin, a muzzle
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.26, 0.33, 0.40, 0.47), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.76)[0]] + [P(109.0 + 2.2 * math.cos(q * 2 * math.pi / 6), 21.0 + 2.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    limbs.append(rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.66)[0], P(93.0, 34.8), P(86.0, 34.6), P(91.0, 28.6)], (2.2, 1.4), 3.0, normal=out))          # a horse's ear
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.16)[0], V(25.0 + 4.0 * up, 11.0 * up, -27.0), V(31.0 + 4.0 * up, 14.0 * up, -40.0), V(20.0 + 4.0 * up, 13.0 * up, -51.0), V(21.0 + 4.0 * up, 13.0 * up, -61.0), V(36.0 + 4.0 * up, 14.0 * up, -63.0)], (8.0, 4.0), 6.0, sway=WALK))          # a short bent leg, a flat foot
        a = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.62)[0], V(80.0 + 5.0 * up, 14.0 * up, -16.0), V(82.0 + 5.0 * up, 16.0 * up, -30.0), V(81.0 + 5.0 * up, 16.0 * up, -46.0), V(81.0 + 5.0 * up, 16.0 * up, -60.0), V(80.0 + 5.0 * up, 16.0 * up, -67.0)], (2.8, 1.8), 6.0, sway=WALK)          # a thick arm, standing on its knuckles
        b = rib(f"Tab{k}_{i}", f"Hind{k}", [K.along(low, 0.50)[0], V(60.0 + 5.0 * up, 13.0 * up, -22.0), V(63.0 + 5.0 * up, 16.0 * up, -34.0), V(66.0 + 5.0 * up, 16.0 * up, -47.0), V(68.0 + 5.0 * up, 16.0 * up, -60.0), V(69.0 + 5.0 * up, 16.0 * up, -66.0)], (2.8, 1.8), 6.0, sway=WALK)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
        for q, (h, sh, z) in enumerate(((a, 0.985, 0.0), (b, 0.96, 6.0))):          # two great claws, turned in
            limbs.append(rib(f"Claw{k}_{i}_{q}", h["name"], [K.along(h, sh)[0], V(68.0 - z + 5.0 * up, (16.0 + 5.0 * q) * up, -76.0 + z), V(53.0 - z + 5.0 * up, (17.0 + 7.0 * q) * up, -76.0 + 1.6 * z), V(41.0 - z + 5.0 * up, (17.0 + 7.0 * q) * up, -66.0 + 1.8 * z)], (4.2, 0.6), 5.0, sway=WALK))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Tab",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "pull the tree over.", grow=[("stream", "Prop{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "mind the claws.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "sit down.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "two animals, they said.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Chalicotherium",
    "premise": "Two horses that walk like gorillas, back to back.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 35.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chalicotherium (Chalicotherium goldfussi)", "kept": ["two tall beasts standing on their knuckles, rumps to the heart, facing out", "a back sloping up to a long neck and a horse's head", "thick arms longer than the legs, with great claws turned in"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit down. Pull the tree over. Eat it."},
}
