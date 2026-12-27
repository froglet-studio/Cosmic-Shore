"""The Pulex: two fleas, face to face.

THE REAL ANIMAL (Pulex irritans): it is as thin as a coin stood on edge, to run between hairs, and it is armoured in overlapping hoops with every bristle pointing back. It jumps a hundred times its own height, and not with muscle: it winds up a pad of rubber at the hip, latches it, and lets go. A flea circus was never trained. They were only harnessed.
THE HYPERSEA'S: N = 2. Two fleas facing, small bent heads touching at the heart, a beak under each, a high humped body of overlapping hoops, two pairs of small legs, and one pair of enormous folded ones.

PRISMS: 4 round the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): wind. Wind. Let go.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.0, 4.0), P(8.0, 8.6), P(15.0, 9.6), P(20.0, 8.0), P(28.0, 14.0), P(40.0, 18.0), P(53.0, 17.0), P(66.0, 10.0), P(77.0, -2.0), P(84.0, -17.0), P(86.0, -30.0)], (2.8, 2.2), 5.0)          # a small bent head, a neck, a high hump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -7.0), P(12.0, -9.0), P(18.0, -12.0), P(26.0, -23.0), P(37.0, -35.0), P(50.0, -43.0), P(64.0, -45.0), P(77.0, -41.0), K.along(top, 0.985)[0]], (2.8, 2.2), 5.0)          # a chin, a deep belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.44, 0.55, 0.66, 0.77), (0.5, 1.9, 4.6))
    prisms += K.plates(top, (0.90,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.16)[0]] + [P(12.0 - 1.7 * math.cos(q * 2 * math.pi / 6), 2.0 + 1.7 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for q, (t, u) in enumerate(((0.27, 0.27), (0.40, 0.41), (0.52, 0.54), (0.64, 0.67), (0.76, 0.80))):          # the edges of the hoops
        p, e = K.along(top, t)[0], K.along(low, u)[0]
        mid = [(x + y) / 2 for x, y in zip(p, e)]
        hoop = rib(f"Crest{k}_{q}", f"Fore{k}", [p, [m + d for m, d in zip(mid, P(7.0, -1.0))], e], (2.6, 2.0), 5.0, normal=out)
        limbs.append(hoop)
        if q > 1:
            limbs.append(rib(f"Fringe{k}_{q}", f"Fore{k}", [p, [a0 + d for a0, d in zip(p, P(9.0, 3.0))]], (1.8, 0.6), 3.4))          # a bristle, pointing back
    limbs.append(rib(f"Barb{k}", f"Hind{k}", [K.along(low, 0.07)[0], P(5.0, -13.0), P(7.0, -21.0)], (3.0, 0.8), 4.0, normal=out))          # the beak
    for i, up in enumerate((1.0, -1.0)):
        s = 3.0 * up
        for w, t, pts in (("Prop", 0.22, ((15.0, -26.0), (19.0, -40.0), (9.0, -53.0))), ("Mask", 0.36, ((27.0, -40.0), (34.0, -55.0), (22.0, -70.0)))):          # the small legs
            limbs.append(rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (3.6, 1.2), 5.0, sway=WALK))
        thigh = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.54)[0], V(60.0, 11.0 * up, -52.0), V(76.0, 15.0 * up, -50.0), V(94.0, 16.0 * up, -44.0)], (7.6, 4.0), 5.0, sway=WALK)          # the thigh that is wound up
        limbs.append(thigh)
        shin = rib(f"Claw{k}_{i}", thigh["name"], [K.along(thigh, 0.98)[0], V(87.0, 15.0 * up, -62.0), V(76.0, 14.0 * up, -82.0)], (4.4, 2.4), 5.0, sway=WALK)
        limbs.append(shin)
        limbs.append(rib(f"ClawB{k}_{i}", shin["name"], [K.along(shin, 0.98)[0], V(88.0, 13.0 * up, -94.0), V(99.0, 12.0 * up, -109.0), V(94.0, 12.0 * up, -116.0)], (2.6, 1.0), 5.0, sway=WALK))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Fringe{{k}}_{q}" for q in range(2, 5)] + [f"{w}{{k}}_{i}" for w in ("Prop", "Mask") for i in range(2)]

K.stout_all(["Stride#_#", "Prop#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a hundred times its height.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "every bristle points back.", grow=[("blade", "Stride{k}_1", 0.4, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "armour, in hoops.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "thin as a coin.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Pulex",
    "premise": "Two fleas, face to face, wound up.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fleas (Pulex irritans)", "kept": ["two fleas facing, small bent heads touching, a beak under each", "a high humped body of overlapping hoops", "two pairs of small legs and one pair of enormous folded ones"],
              "changed": ["the heart is between their heads", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Wind. Wind. Let go."},
}
