"""The Greyhound: two greyhounds at full stretch, nose to nose.

THE REAL ANIMAL (Canis familiaris, the greyhound): seventy kilometres an hour in six strides. The spine is a spring: it bends like a bow under the dog until the hind feet land ahead of the front ones, and then lets go, and for two moments in each stride no foot is touching anything. It is built round the heart, which is larger for its size than any other dog's, in a chest as deep as a keel. Off the track it sleeps eighteen hours a day.
THE HYPERSEA'S: N = 2. Two lean dogs facing, stretched out flat in the air, long narrow heads touching at the heart with the ears laid back, an arched loin over a waist drawn up to almost nothing, a very deep chest, forelegs flung forward, hind legs flung straight out behind, and a whip of a tail.

PRISMS: 4 along the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): bend. Let go.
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

RUN = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 2.0), P(18.0, 4.6), P(25.0, 4.0), P(31.0, -1.0), P(39.0, -8.0), P(48.0, -10.0), P(60.0, -10.0), P(72.0, -8.0), P(82.0, -11.0), P(90.0, -19.0)], (2.2, 2.2), 4.4)          # a long narrow head, a long neck, an arched loin
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(9.0, -3.8), P(18.0, -4.4), P(24.0, -8.0), P(31.0, -20.0), P(40.0, -34.0), P(51.0, -39.0), P(61.0, -32.0), P(70.0, -22.0), P(80.0, -21.0), K.along(top, 0.985)[0]], (2.2, 2.2), 4.4)          # a keel of a chest, a waist of almost nothing
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.50, 0.62, 0.74, 0.88), (0.5, 1.9, 4.6)) + K.plates(low, (0.52,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.19)[0]] + [P(18.4 - 1.3 * math.cos(q * 2 * math.pi / 6), 1.4 + 1.3 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.2, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.96)[0], P(101.0, -26.0), P(114.0, -28.0), P(127.0, -21.0)], (2.8, 0.8), 6.0, sway=RUN))          # a whip of a tail
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.255)[0], V(31.0, 4.0 * up, 6.0), V(38.0, 5.0 * up, 5.0), V(32.0, 4.0 * up, 1.0)], (2.4, 1.2), 3.0))          # an ear laid back
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(47.0, 9.6 * up, -23.0), V(62.0, 6.0 * up, -20.0), V(80.0, 7.0 * up, -17.0), K.along(top, 0.97)[0]], (2.0, 2.0), 6.0))
        d = 5.0 * up
        arm = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.40)[0], V(33.0, 6.0 * up, -41.0 - d * 0.4), V(17.0, 7.0 * up, -44.0 - d), V(4.0 + 5.0, 7.0 * up, -37.0 - d)], (3.6, 1.6), 5.0, sway=RUN)          # a foreleg flung forward
        leg = rib(f"Stride{k}_{i}", f"Fore{k}", [K.along(top, 0.93)[0], V(91.0, 7.0 * up, -31.0), V(103.0, 7.0 * up, -39.0 - d * 0.5), V(121.0, 7.0 * up, -44.0 - d)], (5.0, 1.6), 5.0, sway=RUN)          # a hind leg flung straight out behind
        limbs += [arm, leg]
        limbs.append(rib(f"Claw{k}_{i}", arm["name"], [K.along(arm, 0.985)[0], V(6.0, 7.0 * up, -40.0 - d)], (2.0, 1.2), 3.0))
        limbs.append(rib(f"ClawB{k}_{i}", leg["name"], [K.along(leg, 0.985)[0], V(128.0, 7.0 * up, -40.0 - d)], (2.2, 1.2), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "seventy kilometres an hour, in six strides.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "let go!", grow=[("blade", "Prop{k}_0", 0.75, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "built round the heart.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "no foot is touching anything.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Greyhound",
    "premise": "Two greyhounds at full stretch, nose to nose.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Greyhounds (Canis familiaris)", "kept": ["two lean dogs facing, stretched out flat in the air, long narrow heads touching", "an arched loin over a waist drawn up to almost nothing, a very deep chest", "forelegs flung forward, hind legs flung out behind, a whip of a tail"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Bend. Let go."},
}
