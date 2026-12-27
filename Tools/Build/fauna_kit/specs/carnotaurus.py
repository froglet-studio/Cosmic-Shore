"""The Carnotaurus: two bulls of the Cretaceous, brow to brow.

THE REAL ANIMAL (Carnotaurus sastrei): one skeleton, found on a farm in Patagonia, almost whole and with the skin printed in the rock beside it. It has two thick horns over the eyes, for which it is named the meat-eating bull, a face as short and deep as a bulldog's, and the smallest arms of any big hunter, four fingers on no forearm to speak of, that cannot have done anything at all. The muscle that pulled its leg back ran far down the tail, and was the largest any animal has had for its size: it was very fast, in a straight line.
THE HYPERSEA'S: N = 2. Two lean giants facing, short deep muzzles touching at the heart, two thick horns up and out over the eyes, a thick bent neck, a level back with a row of knobs, tiny useless arms, two great striding legs with three-toed feet, and a long deep stiff tail.

PRISMS: 4 along the back and tail of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): shove. Shove. Run.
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

RUN = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.2, "pow": 1.4}
STEER = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, 8.0), P(12.0, 13.0), P(20.0, 14.0), P(27.0, 11.0), P(33.0, 3.0), P(41.0, -6.0), P(54.0, -11.0), P(68.0, -12.0), P(84.0, -11.0), P(102.0, -10.0), P(122.0, -9.0)], (2.6, 1.8), 4.8)          # a short deep face, a thick neck, a level back, a long stiff tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -7.0), P(17.0, -8.0), P(24.0, -9.0), P(30.0, -17.0), P(39.0, -28.0), P(50.0, -33.0), P(62.0, -34.0), P(74.0, -31.0), P(90.0, -24.0), P(108.0, -16.0), K.along(top, 0.985)[0]], (2.6, 1.8), 4.8)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.50, 0.61, 0.72, 0.84), (0.5, 1.9, 4.6)) + K.plates(low, (0.38,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.14)[0]] + [P(18.0 - 1.6 * math.cos(q * 2 * math.pi / 6), 8.0 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Jaw{k}", f"Hind{k}", [K.along(low, 0.02)[0], P(10.0, 0.6), P(18.0, 1.0), P(24.0, 0.0)], (2.2, 2.2), 4.0))          # the line of the mouth
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.16)[0], V(21.0, 8.0 * up, 20.0), V(23.0, 11.0 * up, 29.0)], (5.6, 1.4), 3.0))          # a thick horn, up and out
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.33)[0], V(45.0, 10.0 * up, -20.0), V(64.0, 11.0 * up, -22.0), V(84.0, 5.0 * up, -17.0), K.along(top, 0.80)[0]], (2.0, 2.0), 7.0))
        arm = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.33)[0], V(37.0, 8.0 * up, -34.0), V(41.0, 8.0 * up, -40.0)], (2.2, 1.0), 3.0)          # an arm that cannot do anything
        limbs.append(arm)
        kn, an, ft, z3 = ((50.0, 60.0, 47.0, -92.0), (60.0, 78.0, 82.0, -90.0))[i]
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.57)[0], V(kn, 7.0 * up, -54.0), V(an, 7.0 * up, -72.0), V(ft, 7.0 * up, z3)], (10.0, 2.6), 5.0, sway=RUN)          # a great striding leg
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        for w, dr, du in (("Claw", -14.0, 5.0), ("ClawB", -14.0, -5.0), ("Knob", 7.0, 0.0)):
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(ft + dr, 7.0 * up + du, z3 - 3.0)], (2.6, 1.2), 4.4))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Jaw{k}"] + [f"{w}{{k}}_{i}" for w in ("Horn", "Flank", "Prop", "Claw", "ClawB", "Knob") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "very fast, in a straight line.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "shove.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the largest leg muscle there has been.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the meat-eating bull.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Carnotaurus",
    "premise": "Two Carnotaurus, brow to brow, two bull's horns on each.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Carnotaurus (Carnotaurus sastrei)", "kept": ["two lean giants facing, short deep muzzles touching", "two thick horns up and out over the eyes", "tiny useless arms, two great striding legs, a long stiff tail"],
              "changed": ["the heart is between their muzzles", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Shove. Shove. Run."},
}
