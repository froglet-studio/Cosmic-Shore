"""The Amblyrhynchus: two marine iguanas, foreheads together, pushing.

THE REAL ANIMAL (Amblyrhynchus cristatus, the marine iguana of the Galapagos): the only lizard that makes its living in the sea. It swims down in cold water, holds on with long claws and grazes the weed off the rocks, then climbs out and lies on black lava until it is warm enough to move. It sneezes the salt out through its nose. In a bad year it grows shorter, bones and all, and in a good year it grows back. Two males settle things by putting their foreheads together and shoving, sometimes for hours, with rests.
THE HYPERSEA'S: N = 2. Two blunt-faced lizards forehead to forehead, a tall ragged crest from the crown to the tail, four bent legs with long claws, and a tail longer than the rest of it.

PRISMS: 4 along the underside of each (8) + 1 on each tail (2) + 1 sting = 11.
MOTION (science): push. Rest. Push.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 128.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -98.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

SWIM = {"dir": [0, 1, 0], "amp": 14.0, "waves": 0.8, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.6, 5.0), P(12.0, 7.0), P(22.0, 4.0), P(32.0, 0.0), P(46.0, 0.0), P(60.0, -4.0), P(76.0, -11.0), P(96.0, -18.0), P(118.0, -22.0)], (2.8, 1.4), 4.4, sway=SWIM)          # a blunt face, a back, a very long tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -9.0), P(12.0, -11.0), P(22.0, -12.0), P(34.0, -19.0), P(50.0, -21.0), P(64.0, -20.0), P(80.0, -21.0), P(98.0, -24.0), K.along(top, 0.985)[0]], (2.8, 1.4), 4.4, sway=SWIM)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.36, 0.48, 0.60, 0.76), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.12)[0]] + [P(12.0 - 2.0 * math.cos(q * 2 * math.pi / 6), 0.4 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    limbs.append(rib(f"Gill{k}", f"Hind{k}", [K.along(low, 0.06)[0], P(10.0, -5.0), P(17.0, -5.0)], (2.4, 1.4), 3.6, normal=out))          # a wide mouth
    comb = [K.along(top, 0.13)[0]]          # a tall ragged crest, one jagged line
    for q in range(11):
        t = 0.15 + 0.065 * q
        b, c = K.along(top, t)[0], K.along(top, t + 0.03)[0]
        h = 10.0 - 0.55 * q
        comb += [[c[0] + 3.0 * math.cos(a), c[1] + 3.0 * math.sin(a), c[2] + h], K.along(top, t + 0.045)[0]]
    limbs.append(rib(f"Crest{k}", f"Fore{k}", comb, (1.8, 1.2), 5.0, normal=out, sway=SWIM))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.10)[0], V(22.0, 8.0 * up, -4.0), V(46.0, 11.0 * up, -10.0), V(66.0, 7.0 * up, -13.0), K.along(top, 0.76)[0]], (1.8, 1.8), 7.0, sway=SWIM))
        for w, t, r0, r1 in (("Stride", 0.30, 34.0, 26.0), ("Prop", 0.56, 66.0, 74.0)):          # four bent legs with long claws
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + 4.0, 17.0 * up, -16.0), V(r0, 23.0 * up, -31.0), V(r1, 25.0 * up, -34.0)], (3.4, 1.8), 4.6)
            limbs.append(leg)
            e = K.along(leg, 0.80)[0]
            limbs.append(rib(f"{w}Claw{k}_{i}", f"{w}{k}_{i}", [e, V(0.5 * (r0 + r1), 32.0 * up, -36.0)], (1.8, 1.0), 4.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (4.2, 2.9))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Gill{k}", "Crest{k}"] + [f"Flank{{k}}_{i}" for i in range(2)] + [f"{w}Claw{{k}}_{i}" for w in ("Stride", "Prop") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "into the cold, for the weed.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "push. Hold. Push.", grow=[("blade", "Fore{k}", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "lie on the lava until it is worth moving.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a bad year. It grows shorter.", grow=[("thread", "Fore{k}", 0.8, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Amblyrhynchus",
    "premise": "Two marine iguanas, foreheads together, pushing, with rests.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Marine iguanas, head to head (Amblyrhynchus cristatus)", "kept": ["two blunt-faced lizards forehead to forehead", "a tall ragged crest from crown to tail", "four bent legs with long claws", "a tail longer than the rest"],
              "changed": ["the heart is where the foreheads touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Push. Rest. Push."},
}
