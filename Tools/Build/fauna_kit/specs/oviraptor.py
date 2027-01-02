"""The Oviraptor: two crested egg-guarders, tail to tail.

THE REAL ANIMAL (Oviraptor philoceratops): it was found lying on a nest, and was named egg thief for it. Seventy years later the same eggs were opened, and the chicks inside were its own kind. It had died sitting on them in a sandstorm with its arms spread round the edge. The name could not be changed.

THE HYPERSEA'S: N = 2. Two tall birds that are not birds, standing on two long legs with their tails to the heart, facing out, a curved neck, a short deep head with a parrot's beak and a tall round crest, and long arms hung with feathers.

PRISMS: 4 along the belly of each (8) + 1 under each tail (2) + 1 sting = 11.
MOTION (science): sit. Spread the arms. Stay.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(18.0, 0.0), P(34.0, 3.0), P(50.0, 7.0), P(66.0, 9.0), P(82.0, 7.0), P(94.0, 9.0), P(101.0, 18.0), P(107.0, 29.0), P(116.0, 34.0), P(125.0, 31.0), P(130.0, 20.0), P(137.0, 13.0), P(139.0, 4.0)], (2.8, 1.8), 5.0)          # a tail, a back, a neck, a tall crest, a beak
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(18.0, -6.0), P(34.0, -10.0), P(50.0, -15.0), P(66.0, -18.0), P(82.0, -16.0), P(94.0, -9.0), P(103.0, 0.0), P(111.0, 12.0), P(121.0, 9.0), P(130.0, 5.0), P(134.0, 7.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a belly, a throat, a deep jaw
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.30, 0.38, 0.46, 0.54), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.86)[0]] + [P(121.0 + 2.6 * math.cos(q * 2 * math.pi / 7), 19.0 + 2.6 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.36)[0], V(66.0 + 7.0 * up, 9.0 * up, -20.0), V(72.0 + 7.0 * up, 10.0 * up, -34.0), V(57.0 + 7.0 * up, 9.0 * up, -48.0), V(61.0 + 7.0 * up, 9.0 * up, -68.0), V(74.0 + 7.0 * up, 10.0 * up, -70.0)], (7.0, 2.4), 6.0, sway=WALK))          # a long bird's leg
        limbs.append(rib(f"Claw{k}_{i}", f"Prop{k}_{i}", [V(61.0 + 7.0 * up, 9.0 * up, -67.0), V(66.0 + 7.0 * up, 16.0 * up, -70.0), V(71.0 + 7.0 * up, 19.0 * up, -70.0)], (2.2, 1.4), 5.0, sway=WALK))
        a = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.60)[0], V(98.0, 10.0 * up, -18.0), V(88.0, 15.0 * up, -26.0), V(98.0, 18.0 * up, -32.0), V(112.0, 18.0 * up, -34.0)], (3.4, 1.6), 5.0, sway=WALK)          # an arm folded like a wing
        b = rib(f"Tab{k}_{i}", f"Stride{k}_{i}", [K.along(a, 0.36)[0], V(78.0, 16.0 * up, -34.0), V(80.0, 19.0 * up, -44.0), V(92.0, 20.0 * up, -46.0), V(108.0, 18.6 * up, -36.0)], (2.4, 1.4), 5.0, sway=WALK)          # the feathers hung from it
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Claw",) for i in range(2)]

K.stout_all(["Prop#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "spread the arms.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "not a thief.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Prop{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "sit.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "stay.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Oviraptor",
    "premise": "Two crested egg-guarders, tail to tail.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 34.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Oviraptor (Oviraptor philoceratops)", "kept": ["two bird-like beasts on two long legs, tails to the heart, facing out", "a short deep head with a parrot's beak and a tall round crest", "long arms hung with feathers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit. Spread the arms. Stay."},
}
