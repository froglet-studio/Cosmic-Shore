"""The Ouranosaurus: two sail-backed duckbills, tail to tail.

THE REAL ANIMAL (Ouranosaurus nigeriensis): a plant eater as long as a bus with a sail down its back as tall as a man, a bill like a duck's, and a spike for a thumb. Its name means brave lizard. Nobody knows what the sail was for: warmth, or shade, or a hump of fat, or being seen.

THE HYPERSEA'S: N = 2. Two long beasts standing on all fours with the tips of their tails at the heart, facing out, a sail from the root of the tail to the shoulder, strong bent hind legs, thinner front ones, and a long low head ending in a wide flat bill.

PRISMS: 4 along the belly of each (8) + 1 under each tail (2) + 1 sting = 11.
MOTION (science): graze. Turn the sail to the sun.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(18.0, 0.0), P(34.0, 4.0), P(50.0, 9.0), P(66.0, 12.0), P(82.0, 11.0), P(96.0, 8.0), P(108.0, 10.0), P(118.0, 13.0), P(129.0, 7.0), P(143.0, 0.0), P(152.0, -4.0)], (3.0, 1.8), 6.0)          # a tail, a back, a neck, a long low head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(18.0, -6.0), P(34.0, -10.0), P(50.0, -16.0), P(66.0, -23.0), P(82.0, -23.0), P(96.0, -15.0), P(108.0, -7.0), P(120.0, -5.0), P(134.0, -7.0), K.along(top, 0.985)[0]], (3.0, 1.8), 6.0)          # a deep belly, a throat
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.30, 0.38, 0.46, 0.54), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.80)[0]] + [P(121.0 + 1.9 * math.cos(q * 2 * math.pi / 6), 5.0 + 1.9 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    a = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.20)[0], P(38.0, 17.0), P(50.0, 29.0), P(64.0, 33.6), P(78.0, 32.6), P(90.0, 25.0), P(99.0, 13.0)], (3.0, 1.8), 6.0, normal=out)          # the sail
    b = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.21)[0], P(42.0, 8.4), P(54.0, 12.0), P(66.0, 14.0), P(78.0, 13.4), P(89.0, 11.4), P(98.0, 11.0)], (2.0, 1.4), 7.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 2))
    limbs.append(rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.90)[0], V(144.0, 8.0, -4.0), V(154.0, 11.0, -7.0), V(159.0, 0.0, -9.0), V(154.0, -11.0, -7.0), V(144.0, -8.0, -4.0), K.along(top, 0.905)[0]], (2.8, 1.8), 5.0))          # a wide flat bill
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.40)[0], V(70.0 + 5.0 * up, 11.0 * up, -18.0), V(76.0 + 5.0 * up, 13.0 * up, -34.0), V(63.0 + 5.0 * up, 12.0 * up, -48.0), V(66.0 + 5.0 * up, 12.0 * up, -62.0), V(77.0 + 5.0 * up, 12.0 * up, -64.0)], (9.0, 4.0), 6.0, sway=WALK))          # a heavy bent hind leg
        limbs.append(rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.63)[0], V(97.0 + 5.0 * up, 9.0 * up, -26.0), V(95.0 + 5.0 * up, 10.0 * up, -44.0), V(97.0 + 5.0 * up, 10.0 * up, -61.0), V(104.0 + 5.0 * up, 10.0 * up, -64.0)], (5.0, 2.8), 6.0, sway=WALK))          # a thinner front one
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Stride",) for i in range(2)]

K.stout_all(["Stride#_#", "Prop#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "turn to the sun.", grow=[("stream", "Crest{k}", 0.5, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a spike for a thumb.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "graze.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "brave lizard.", grow=[("thread", "Prop{k}_0", 0.6, (1.0, 0.0, 0.3), 5.0)]),
}


SPEC = {
    "species": "Ouranosaurus",
    "premise": "Two sail-backed duckbills, tail to tail.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 34.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ouranosaurus (Ouranosaurus nigeriensis)", "kept": ["two long beasts standing on all fours, tail tips at the heart, facing out", "a sail from the root of the tail to the shoulder", "a long low head ending in a wide flat bill"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Graze. Turn the sail to the sun."},
}
