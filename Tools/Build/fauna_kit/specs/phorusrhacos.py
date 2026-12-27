"""The Phorusrhacos: two terror birds, back to back.

THE REAL ANIMAL (Phorusrhacos longissimus): for sixty million years after the dinosaurs South America was an island, and the thing at the top of it was a bird. It was taller than a man, could not fly, and could outrun a horse over a short distance. The skull is as long as a horse's and the beak on it is an axe. When it was found, the first piece was a jaw, and it was written up as a mammal's.
THE HYPERSEA'S: N = 2. Two great running birds standing with their tails to the heart, facing out: a head that is mostly beak, deep as an axe and hooked over at the tip, on a thick curved neck, stubs for wings, and long heavy legs with claws.

PRISMS: 4 along the breast of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): walk. Look down at it. Once.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 0.0), P(26.0, 4.0), P(41.0, 3.0), P(52.0, 2.0), P(59.0, 10.0), P(62.0, 21.0), P(69.0, 30.0), P(80.0, 32.0), P(90.0, 31.0)], (3.0, 1.8), 5.0)          # a short tail, a back, a thick neck, a flat crown
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -7.0), P(26.0, -17.0), P(42.0, -23.0), P(57.0, -20.0), P(67.0, -10.0), P(73.0, 1.0), P(78.0, 9.0), P(87.0, 13.0), K.along(top, 0.985)[0]], (3.0, 1.8), 5.0)          # a deep breast, a throat, a jaw
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.28, 0.38, 0.48, 0.58), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.14,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.90)[0]] + [P(79.0 + 2.0 * math.cos(q * 2 * math.pi / 6), 24.6 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    axe = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.97)[0], P(100.0, 32.0), P(112.0, 30.0), P(121.0, 23.0), P(124.0, 12.0), P(121.0, 3.0)], (3.0, 1.8), 5.0, normal=out)          # an axe of a beak, hooked over
    edge = rib(f"CrestIn{k}", f"Hind{k}", [K.along(low, 0.93)[0], P(98.0, 15.6), P(108.0, 16.0), P(114.0, 13.0), P(119.6, 4.4)], (2.4, 1.6), 5.0, normal=out)
    jaw = rib(f"Claw{k}", f"Hind{k}", [K.along(low, 0.85)[0], P(92.0, 5.0), P(104.0, 4.6), P(112.0, 7.0), P(103.0, 9.6), K.along(low, 0.93)[0]], (2.6, 1.4), 5.0, normal=out)          # a lower jaw, open a little
    limbs += [axe, edge, jaw]
    membranes.append(K.web(axe, edge, 2))
    limbs.append(rib(f"Barb{k}", f"Crest{k}", [K.along(axe, 0.10)[0], P(98.0, 24.0), P(104.0, 23.0)], (2.0, 1.0), 4.0, normal=out))          # a nostril
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(48.0, 9.0 * up, -3.0), V(37.0, 13.0 * up, -10.0), V(26.0, 11.0 * up, -7.0)], (3.6, 1.4), 5.0, sway=WALK))          # a stub of a wing
        shift = 9.0 * up
        thigh = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.36)[0], V(43.0 + shift, 9.0 * up, -34.0), V(37.0 + shift, 10.0 * up, -51.0), V(40.0 + shift, 10.0 * up, -68.0), V(42.0 + shift, 10.0 * up, -84.0)], (5.4, 2.4), 6.0, sway=WALK)          # a long heavy leg
        limbs.append(thigh)
        for q, r1 in enumerate((58.0, 34.0)):
            limbs.append(rib(f"Prop{k}_{i}_{q}", f"Stride{k}_{i}", [K.along(thigh, 0.985)[0], V((42.0 + r1) / 2 + shift, 11.0 * up, -87.0), V(r1 + shift, 12.0 * up, -89.0)], (2.6, 1.0), 5.0, sway=WALK))          # its claws
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Barb{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]

K.stout_all(["Stride#_#", "Mask#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "once.", grow=[("stream", "Claw{k}", 0.4, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "walk.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "written up as a mammal.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "look down at it.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Phorusrhacos",
    "premise": "Two terror birds, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Phorusrhacos, terror birds (Phorusrhacos longissimus)", "kept": ["two great running birds standing, tails to the heart, facing out", "a head that is mostly beak, deep as an axe and hooked over at the tip", "a thick curved neck, stubs for wings, long heavy legs with claws"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Walk. Look down at it. Once."},
}
