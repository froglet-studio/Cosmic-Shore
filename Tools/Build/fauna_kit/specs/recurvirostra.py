"""The Recurvirostra: two pied avocets, back to back.

THE REAL ANIMAL (Recurvirostra avosetta): it scythes. Head down, it walks into the wind and swings its bill from side to side through the top of the mud, and the bill curves up so that a good length of it lies flat. It was gone from Britain for a hundred years, and came back in 1947 to a marsh that had been flooded to keep out tanks. It will drive off anything that walks, a cow included.
THE HYPERSEA'S: N = 2. Two neat birds standing with their tails to the heart, facing out, folded wings, a slender S of a neck and a small round head, a bill like a needle that curves up at the end, and very long straight legs with a knob for a knee.

PRISMS: 4 along the breast of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): step. Sweep left. Step. Sweep right.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 1.0), P(25.0, 6.0), P(40.0, 8.0), P(51.0, 6.0), P(57.0, 11.0), P(60.0, 20.0), P(65.0, 27.0), P(73.0, 29.0), P(80.0, 24.0)], (2.6, 1.6), 5.0)          # a tail, a level back, an S of a neck, a small round head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -5.0), P(26.0, -12.0), P(40.0, -16.0), P(53.0, -13.0), P(62.0, -4.0), P(66.0, 6.0), P(68.0, 15.0), P(73.0, 19.0), K.along(top, 0.985)[0]], (2.6, 1.6), 5.0)          # a breast, a throat
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.25, 0.35, 0.45, 0.55), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.13,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.92)[0]] + [P(72.6 + 1.6 * math.cos(q * 2 * math.pi / 6), 24.0 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.2, normal=out))
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(92.0, 18.6), P(105.0, 13.0), P(118.0, 10.6), P(129.0, 13.0), P(137.0, 19.0)], (3.0, 0.8), 6.0, normal=out))          # a needle that curves up at the end
    limbs.append(rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.80)[0], P(67.0, 20.0), P(63.0, 12.0), P(58.0, 5.0)], (1.8, 1.2), 5.0, normal=out))          # the black of the cap, down the nape
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(48.0, 7.0 * up, -2.0), V(38.0, 8.0 * up, -8.0), V(22.0, 6.0 * up, -5.0), V(8.0, 4.0 * up, 2.0)], (3.4, 1.0), 6.0, sway=WALK))          # a folded wing
        shift = 5.0 * up
        limbs.append(rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.40)[0], V(41.0 + shift, 5.0 * up, -30.0), V(38.0 + shift, 6.0 * up, -45.0), V(41.0 + shift, 6.0 * up, -62.0), V(43.0 + shift, 6.0 * up, -80.0), V(53.0 + shift, 7.0 * up, -83.0)], (2.6, 1.4), 6.0, sway=WALK))          # a very long leg
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.4, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Case{k}"]
FORMS = {
    "Time": K.form(limbs, N, "drive off a cow.", grow=[("stream", "Crest{k}", 0.5, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "step.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "back in 1947.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "sweep left.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Recurvirostra",
    "premise": "Two pied avocets, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pied avocets (Recurvirostra avosetta)", "kept": ["two neat birds standing, tails to the heart, facing out, folded wings", "a slender S of a neck, a bill like a needle that curves up at the end", "very long straight legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Step. Sweep left. Step. Sweep right."},
}
