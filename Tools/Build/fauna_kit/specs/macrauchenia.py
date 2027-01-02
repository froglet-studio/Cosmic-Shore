"""The Macrauchenia: two long-necked beasts of Patagonia, nose to nose.

THE REAL ANIMAL (Macrauchenia patachonica): Charles Darwin dug up the first one in 1834, on the beach at Port Saint Julian, and had no idea what it was; Richard Owen thought a kind of llama. It has a camel's neck, a rhinoceros's three-toed feet, and its nostrils on the top of its head, between the eyes, so it has usually been given a trunk. For a hundred and eighty years nobody could say what it was related to, until in 2015 somebody read the proteins in its bones: horses, a very long time ago.
THE HYPERSEA'S: N = 2. Two tall humpless beasts facing, a short soft trunk hanging from the brow of each to touch at the heart, small ears, a very long straight thick neck, a sloping back, long forelegs and shorter hind ones, broad three-toed feet, and a tufted tail.

PRISMS: 4 down the neck and back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): sniff. Turn sharply. Go.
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

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.6, 8.0), P(9.0, 18.0), P(18.0, 24.0), P(28.0, 26.0), P(36.0, 21.0), P(41.0, 9.0), P(46.0, -6.0), P(52.0, -21.0), P(61.0, -29.0), P(76.0, -32.0), P(90.0, -37.0), P(99.0, -47.0)], (2.2, 2.4), 4.8)          # the front of a trunk, a brow, a crown, a very long neck, a sloping back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, 0.0), P(11.0, 9.0), P(17.0, 13.0), P(16.0, 7.0), P(23.0, 6.0), P(29.0, 8.0), P(31.0, -2.0), P(34.0, -18.0), P(38.0, -34.0), P(46.0, -49.0), P(60.0, -57.0), P(76.0, -57.0), P(90.0, -57.0), K.along(top, 0.985)[0]], (2.2, 2.4), 4.8)          # the back of the trunk, a lip and a chin, a throat, a deep chest
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.56, 0.66, 0.78, 0.90), (0.5, 1.9, 4.6)) + K.plates(low, (0.68,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.20)[0]] + [P(23.0 - 1.6 * math.cos(q * 2 * math.pi / 6), 18.6 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.96)[0], P(104.0, -54.0), P(105.0, -70.0)], (2.4, 2.6), 5.0))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.27)[0], V(32.0, 5.0 * up, 28.0), V(39.0, 7.0 * up, 28.0), V(36.0, 5.0 * up, 21.0)], (2.4, 1.6), 3.4))
        limbs.append(rib(f"Band{k}_{i}", f"Fore{k}", [K.along(top, 0.34)[0], V(35.0, 7.0 * up, 6.0), V(42.0, 9.0 * up, -20.0), K.along(top, 0.66)[0]], (2.0, 2.0), 6.0))          # the neck has breadth
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.64)[0], V(56.0, 12.0 * up, -42.0), V(74.0, 13.0 * up, -45.0), V(90.0, 10.0 * up, -49.0), K.along(top, 0.97)[0]], (2.0, 2.0), 7.0))
        s = 5.0 * up
        for w, l, c, t, r0, b in (("Prop", "Claw", "Knob", 0.68, 53.0, 0.0), ("Stride", "ClawB", "KnobB", 0.93, 90.0, 6.0)):
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0 + b, 7.0 * up, -78.0), V(r0 - s, 7.0 * up, -104.0)], (5.6, 2.8), 5.4, sway=WALK)
            limbs.append(leg)
            e = K.along(leg, 0.985)[0]
            for nm, du in ((l, 4.0), (c, -4.0)):          # broad splayed toes
                limbs.append(rib(f"{nm}{k}_{i}", leg["name"], [e, V(r0 - 8.0 - s, 7.0 * up + du, -107.0)], (2.8, 1.8), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Band", "Flank", "Claw", "Knob", "ClawB", "KnobB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "turns sharply, and goes.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "three toes to a foot.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "Darwin had no idea.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a camel's neck, and no camel.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Macrauchenia",
    "premise": "Two Macrauchenia, trunk to trunk.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Macrauchenia (Macrauchenia patachonica)", "kept": ["two tall humpless beasts facing, short soft trunks touching", "a very long straight thick neck, small ears", "long legs with broad three-toed feet, a tufted tail"],
              "changed": ["the heart is between their trunks", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.5, "speed_ease": 1.4, "feel": "Sniff. Turn sharply. Go."},
}
