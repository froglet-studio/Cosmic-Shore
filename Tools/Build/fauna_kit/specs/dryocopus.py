"""The Dryocopus: two great black woodpeckers on one trunk, one each side, both knocking.

THE REAL ANIMAL (Dryocopus martius, the black woodpecker): as big as a crow. It hits the tree twenty times a second with its face, twelve thousand times a day, and does not get a headache: the skull is stiff and small and the brain has nowhere to slosh. The tongue is so long that it goes back round the outside of the skull and is fastened near the nostril. Two toes point forward and two back, and the tail feathers are stiff as a stool's third leg. The holes it leaves are houses for everybody: owls, martens, bats, bees.
THE HYPERSEA'S: N = 2. Two birds upright on opposite sides of one long straight trunk, chisel bills striking the same spot, a pointed crest swept back from each crown, a thin neck, a long body leaning away, folded wings, clawed feet gripping the bark, and a stiff tail propped against it.

PRISMS: 4 down the back of each (8) + 1 on one wing of each (2) + 1 sting = 11.
MOTION (science): knock knock knock knock. Listen.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 126.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -96.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

KNOCK = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.2, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 0.8), P(19.0, 3.2), P(26.0, 10.6), P(35.0, 12.0), P(44.0, 7.6), P(39.0, 1.0), P(36.0, -8.0), P(40.0, -22.0), P(40.0, -40.0), P(32.0, -58.0), P(19.0, -78.0), P(4.0, -98.0)], (2.2, 1.4), 4.4)          # a chisel bill, a crown, a crest swept back, a nape, a long back, a stiff tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -2.0), P(19.0, -3.0), P(27.0, -6.4), P(28.0, -13.0), P(23.0, -24.0), P(20.0, -40.0), P(21.0, -54.0), P(15.0, -72.0), P(3.4, -93.0)], (2.2, 1.4), 4.4)          # a chin, a thin neck, a breast, the tail propped on the trunk
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.50, 0.59, 0.68, 0.77), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(25.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 3.6 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.145)[0], P(28.0, 8.0), P(35.0, 8.4), K.along(top, 0.265)[0]], (2.2, 1.6), 3.6, normal=out))          # the edge of the red cap
    limbs.append(rib(f"Mask{k}", f"Hind{k}", [K.along(low, 0.145)[0], P(26.0, -1.0), P(33.0, -1.0), K.along(top, 0.37)[0]], (1.8, 1.8), 4.0, normal=out))          # a line through the cheek
    for i, up in enumerate((1.0, -1.0)):
        wing = rib(f"Sail{k}_{i}", f"Fore{k}", [K.along(top, 0.43)[0], V(37.0, 8.0 * up, -18.0), V(36.0, 10.0 * up, -34.0), V(29.0, 7.0 * up, -54.0), V(19.0, 3.0 * up, -73.0)], (2.4, 1.0), 5.0)
        hem = rib(f"Hem{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(30.0, 9.0 * up, -20.0), V(26.0, 10.0 * up, -36.0), V(23.0, 7.0 * up, -54.0), V(18.0, 3.2 * up, -71.0)], (1.8, 1.0), 6.0)
        limbs += [wing, hem]
        membranes.append(K.web(wing, hem, 2))
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.44)[0], V(17.0, 5.0 * up, -42.0), V(11.0, 5.0 * up, -34.0), V(5.0, 4.0 * up, -33.0)], (3.0, 1.8), 4.0, sway=KNOCK)          # a short leg to the bark
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        for w, dz, du in (("Claw", 11.0, 1.0), ("ClawB", 9.0, -2.0), ("Knob", -9.0, 0.6)):          # two toes up, one down
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(3.6, (4.0 + du) * up, -33.0 + dz * 0.6), V(2.2, (3.4 + du) * up, -33.0 + dz)], (1.8, 0.8), 3.6))
        tailf = rib(f"Fluke{k}_{i}", f"Fore{k}", [K.along(top, 0.85)[0], V(16.0, 5.0 * up, -76.0), V(4.0, 5.0 * up, -92.0)], (2.4, 0.9), 5.0)          # stiff outer tail feathers
        limbs.append(tailf)
        if i == 0:
            prisms += K.plates(wing, (0.55,), (0.5, 1.7, 4.2))
prisms.append(K.sting(tail, -LONG - 7.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}", "Mask{k}"] + [f"{w}{{k}}_{i}" for w in ("Hem", "Claw", "ClawB", "Knob", "Fluke") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "up the trunk in hops.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "twenty times a second, with the face.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Sail{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the tongue goes round the skull.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a house for an owl.", grow=[("thread", "Sail{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Dryocopus",
    "premise": "Two great woodpeckers on one trunk, both knocking.",
    "role": "predator",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Black woodpeckers (Dryocopus martius)", "kept": ["two birds upright on opposite sides of one long straight trunk", "chisel bills striking the same spot, a crest swept back from each crown", "clawed feet gripping, a stiff tail propped against the trunk"],
              "changed": ["the heart is the spot they strike", "the trunk is the sting"], "vessel": "no hull lives on a tree"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Knock knock knock knock. Listen."},
}
