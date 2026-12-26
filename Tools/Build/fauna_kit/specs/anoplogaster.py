"""The Anoplogaster: two fangtooths, back to back.

THE REAL ANIMAL (Anoplogaster cornuta): it has the largest teeth in the sea for its size, and its size is that of a grapefruit. The two longest ones below are so long that there are sockets for them on either side of its brain, or it could never shut its mouth. It can't see much. It bumps into things in the dark, five kilometres down, and the teeth are for not having to do so twice.
THE HYPERSEA'S: N = 2. Two short deep fish with their tails to the heart, facing out, each nearly all head: a huge slanting mouth hung with long separate fangs, a small eye high up, and a body that gives up early.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): drift. Bump. Shut.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 0.4), P(24.0, 6.0), P(38.0, 15.0), P(53.0, 22.0), P(69.0, 24.0), P(83.0, 19.0), P(93.0, 9.0), P(97.0, 0.0)], (2.8, 1.8), 5.0)          # a stalk, a rise, a deep blunt head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -6.0), P(24.0, -13.0), P(38.0, -23.0), P(52.0, -30.0), P(59.0, -28.0), P(62.0, -20.0), P(66.0, -9.0), P(76.0, -3.0), P(88.0, -1.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a belly, the corner of a jaw, the roof of a mouth
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.78)[0]] + [P(77.0 + 2.2 * math.cos(q * 2 * math.pi / 6), 11.0 + 2.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    gum = rib(f"Prop{k}", f"Hind{k}", [K.along(low, 0.655)[0], P(74.0, -23.0), P(86.0, -25.0), P(98.0, -22.0)], (2.4, 1.8), 4.0, normal=out)          # a lower jaw, dropped open
    chin = rib(f"Claw{k}", f"Hind{k}", [K.along(low, 0.53)[0], P(68.0, -34.0), P(82.0, -36.0), P(95.0, -31.0), P(99.0, -23.0)], (2.4, 1.6), 4.0, normal=out)
    limbs += [gum, chin]
    membranes.append(K.web(gum, chin, 2))
    for q, (par, t, w, dz) in enumerate((("low", 0.965, -3.0, -17.0), ("low", 0.90, -2.6, -11.0), ("low", 0.83, -2.4, -9.0), ("gum", 0.96, -3.0, 17.0), ("gum", 0.70, -2.6, 11.0), ("gum", 0.44, -2.4, 8.0))):          # fangs, each a wedge with both feet in the gum
        side = low if par == "low" else gum
        p = K.along(side, t)[0]
        limbs.append(rib(f"Barb{k}_{q}", side["name"], [p, [x + y for x, y in zip(p, P(w * 0.5, dz))], K.along(side, t - (0.03 if par == "low" else 0.10))[0]], (1.8, 1.2), 4.0, normal=out))
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.50)[0], P(47.0, 28.0), P(33.0, 24.0), P(27.0, 14.0), K.along(top, 0.30)[0]], (2.6, 1.6), 5.0, normal=out))          # a sail of a fin
    limbs.append(rib(f"Quill{k}", f"Fore{k}", [K.along(top, 0.40)[0], P(37.0, 25.4)], (1.8, 0.8), 6.0, normal=out))
    limbs.append(rib(f"Tendril{k}_0", f"Fore{k}", [K.along(top, 0.08)[0], P(10.0, 9.0), P(3.0, 17.0), P(6.0, 4.0), K.along(top, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))          # the tail, folded in at the heart
    limbs.append(rib(f"Tendril{k}_1", f"Hind{k}", [K.along(low, 0.08)[0], P(10.0, -15.0), P(3.6, -23.0), P(6.0, -10.0), K.along(low, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.44)[0], V(44.0, 9.0 * up, -17.0), V(32.0, 17.0 * up, -14.0)], (3.0, 1.0), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Quill{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "shut.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "sockets by the brain.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the size of a grapefruit.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "bump.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Anoplogaster",
    "premise": "Two fangtooths, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 29.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fangtooths (Anoplogaster cornuta)", "kept": ["two short deep fish, tails to the heart, facing out, each nearly all head", "a huge slanting mouth hung with long separate fangs", "a small eye high up, a body that gives up early"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Drift. Bump. Shut."},
}
