"""The Stentor: two trumpets, foot to foot.

THE REAL ANIMAL (Stentor coeruleus): one single cell, sky blue, shaped like a trumpet and big enough to see without a glass. It is named after the herald at Troy who could shout as loud as fifty men. It stands on its foot on a pond weed with a wreath of beating hairs round its bell, and the whirlpool they make brings dinner. Bother it once and it bends away; keep on and it shuts up into a ball; keep on longer and it lets go and leaves. It has no brain to decide that with. Cut it in pieces, and each piece makes a new small trumpet.

THE HYPERSEA'S: N = 2. Two trumpets side by side at the foot, bells outward: a thin stalk opening to a wide bell, a wreath of close hairs all round the bell's lip, a solid string of beads down the body, and lengthwise stripes.

PRISMS: 4 along one edge of each (8) + 1 near each foot (2) + 1 sting = 11.
MOTION (science): shout, and stir the pond.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 2), P(20, c + 3.5), P(36, c + 6), P(52, c + 10), P(68, c + 16), P(80, c + 23), P(90, c + 30), P(96.0, c)], (2.8, 1.8), 5.0)          # one edge: a trumpet, opening from a thin foot
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 2), P(20, c - 3.5), P(36, c - 6), P(52, c - 10), P(68, c - 16), P(80, c - 23), P(90, c - 30), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    ov = [P(90.0 + 6.0 * math.sin(x) + 1.0, c + 30.0 * math.cos(x)) for x in (0.0, 0.6, 1.2, 1.57, 1.94, 2.54, 3.1416)]
    un = [P(90.0 - 7.0 * math.sin(x) + 1.0, c + 30.0 * math.cos(x)) for x in (0.0, 0.6, 1.2, 1.57, 1.94, 2.54, 3.1416)]
    lipa = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.90)[0]] + ov, (1.8, 1.8), 5.0, normal=out)          # the lip of the bell, an oval seen a little from the side
    lipb = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.90)[0]] + un, (1.8, 1.8), 5.0, normal=out)
    limbs += [lipa, lipb]
    for q in range(13):          # the wreath of hairs
        tt = 0.12 + 0.86 * q / 12
        a0 = K.along(lipa, tt)[0]
        x = 3.1416 * q / 12
        limbs.append(rib(f"Quill{k}_{q}", f"Crest{k}", [a0, K.lerp(a0, P(math.hypot(a0[0], a0[1]) + 9.0 * math.sin(x) + 2.5, a0[2] + 6.0 * math.cos(x)), 0.5), P(math.hypot(a0[0], a0[1]) + 9.0 * math.sin(x) + 3.5, a0[2] + 6.0 * math.cos(x))], (0.8, 0.4), 5.0, normal=out))
    prev = K.along(top, 0.34)[0]
    for q, (r0, z0) in enumerate(((44.0, 0.0), (55.0, 2.0), (66.0, 5.0), (76.0, 9.0))):          # a string of solid beads
        g0 = rib(f"Ring{k}_{q}", f"Ring{k}_{q - 1}" if q else f"Fore{k}", [prev, P(r0 - 1.0, c + z0 + 3.2), P(r0 + 5.0, c + z0 + 3.4), P(r0 + 8.0, c + z0 + 1.0)], (1.2, 1.0), 5.0, normal=out)
        g1 = rib(f"RingIn{k}_{q}", f"Ring{k}_{q - 1}" if q else f"Fore{k}", [prev, P(r0 - 1.0, c + z0 - 3.2), P(r0 + 5.0, c + z0 - 3.0), P(r0 + 8.0, c + z0 + 1.0)], (1.2, 1.0), 5.0, normal=out)
        limbs += [g0, g1]
        membranes.append(K.web(g0, g1, 2))
        prev = P(r0 + 8.0, c + z0 + 1.0)
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"Quill{{k}}_{q}" for q in range(13)] + [f"{w}{{k}}_{q}" for w in ("Ring", "RingIn") for q in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "stirs the pond.", grow=[("stream", "Crest{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "shouts for fifty.", grow=[("blade", "CrestIn{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Crest{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "bends away.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "lets go and leaves.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Stentor",
    "premise": "Two trumpets, foot to foot.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Stentor (Stentor coeruleus)", "kept": ["two trumpets, feet to the heart, bells outward", "a thin stalk opening to a wide bell with a wreath of close hairs round its lip", "a solid string of beads down the body"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Shout, and stir the pond."},
}
