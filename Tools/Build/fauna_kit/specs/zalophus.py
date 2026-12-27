"""The Zalophus: two sea lions, nose to nose, showing off.

THE REAL ANIMAL (Zalophus californianus, the California sea lion): it can turn its hind flippers forward and walk, which a true seal cannot, and it has ears you can see. It flies under water on its front flippers. One called Ronan learned to nod in time to music and to keep the beat when the speed was changed, better than most people. The pups learn their mother's voice in the first week, and she learns theirs, and they find each other in a crowd of a thousand all shouting.
THE HYPERSEA'S: N = 2. Two sleek seals sitting up face to face, whiskered noses touching, small flaps for ears, long front flippers propped like arms, and the body tapering away to a pair of hind flippers.

PRISMS: 4 down each back (8) + 1 on each belly (2) + 1 sting = 11.
MOTION (science): a sway, a bark, a sway, in time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -106.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

HEAVE = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.5, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, 3.0), P(14.0, 8.4), P(22.0, 9.0), P(29.0, 2.0), P(32.0, -9.0), P(38.0, -20.0), P(50.0, -28.0), P(66.0, -36.0), P(84.0, -46.0), P(98.0, -56.0)], (2.8, 2.0), 4.4, sway=HEAVE)          # a muzzle, a brow, a neck, a long back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -5.0), P(14.0, -5.6), P(19.0, -11.0), P(18.0, -22.0), P(16.0, -32.0), P(17.0, -42.0), P(24.0, -56.0), P(42.0, -63.0), P(64.0, -64.0), P(84.0, -62.0), K.along(top, 0.985)[0]], (2.8, 2.0), 4.4, sway=HEAVE)          # a throat, a chest, a belly on the sand
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.42, 0.54, 0.66, 0.80), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.66,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.18)[0]] + [P(17.0 - 2.0 * math.cos(q * 2 * math.pi / 6), 2.6 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.27)[0], V(28.0, 11.0 * up, -8.0), V(30.0, 16.0 * up, -34.0), V(48.0, 16.0 * up, -50.0), V(74.0, 10.0 * up, -53.0), K.along(top, 0.97)[0]], (1.8, 1.8), 7.0, sway=HEAVE))
        limbs.append(rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.19)[0], V(26.0, 6.0 * up, 6.0), V(31.0, 8.0 * up, 1.0)], (2.4, 0.8), 3.6))          # a flap of an ear
        limbs.append(rib(f"Hair{k}_{i}", f"Hind{k}", [K.along(low, 0.05)[0], V(9.0, 8.0 * up, -8.0)], (1.2, 0.5), 5.0))          # whiskers
        lead = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.42)[0], V(22.0, 16.0 * up, -52.0), V(15.0, 29.0 * up, -74.0)], (3.0, 1.4), 4.6)          # a flipper braced on the sand
        hem = rib(f"Case{k}_{i}", f"Hind{k}", [K.along(low, 0.52)[0], V(33.0, 17.0 * up, -60.0), V(27.0, 31.0 * up, -76.0)], (2.0, 1.2), 4.6)
        limbs += [lead, hem]
        membranes.append(K.web(lead, hem, 2))
        one = rib(f"Fluke{k}_{i}", f"Fore{k}", [K.along(top, 0.95)[0], V(108.0, 6.0 * up, -56.0), V(121.0, 13.0 * up, -52.0)], (2.4, 1.2), 4.6, sway=HEAVE)          # a pair of hind flippers
        two = rib(f"Wake{k}_{i}", f"Fore{k}", [K.along(top, 0.985)[0], V(108.0, 5.0 * up, -63.0), V(121.0, 11.0 * up, -66.0)], (1.8, 1.0), 4.6, sway=HEAVE)
        limbs += [one, two]
        membranes.append(K.web(one, two, 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Case", "Wake", "Horn", "Hair") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "flying, under water, on two arms.", grow=[("stream", "Fluke{k}_0", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a bark, and the whole beach answers.", grow=[("blade", "Fluke{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Fluke{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "sit up. Look pleased.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nod. In time.", grow=[("thread", "Fluke{k}_1", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Zalophus",
    "premise": "Two sea lions, nose to nose, showing off.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "California sea lions (Zalophus californianus)", "kept": ["two sleek seals sitting up nose to nose", "flaps for ears and whiskers", "long front flippers propped like arms", "a pair of hind flippers"],
              "changed": ["the heart is where the noses touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "A sway, a bark, a sway, in time."},
}
