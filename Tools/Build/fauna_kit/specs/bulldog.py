"""The Bulldog: two English bulldogs, face to face.

THE REAL ANIMAL (Canis familiaris, the English bulldog): it was bred for a cruelty that was outlawed in 1835, and then bred again to be kind, and the second time took. The nose is set back so it could breathe while holding on; now it uses it to snore. It cannot swim. It can ride a skateboard, and one in Peru rolled through the legs of thirty people in a row.
THE HYPERSEA'S: N = 2. Two low wide dogs facing, enormous square heads with the faces pushed flat, an under-jaw that juts, heavy lips hanging at both sides, folded ears, shoulders far wider than the hips on front legs bowed out like brackets, a light rump and hardly any tail.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): plod. Plod. Lean.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.6, 1.0), P(7.0, 7.0), P(12.0, 12.0), P(22.0, 13.0), P(30.0, 9.0), P(35.0, 0.0), P(41.0, -7.0), P(52.0, -8.0), P(64.0, -5.0), P(75.0, -8.0), P(83.0, -15.0), P(86.0, -26.0)], (2.4, 2.4), 4.8)          # a pushed-in nose, a square skull, a dip behind the shoulders, a rounded loin
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(2.8, -8.0), P(3.4, -15.0), P(9.0, -20.0), P(19.0, -21.0), P(27.0, -20.0), P(30.0, -31.0), P(35.0, -44.0), P(46.0, -49.0), P(57.0, -44.0), P(70.0, -35.0), P(80.0, -34.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.8)          # a jutting jaw, a dewlap, a chest slung low, a tucked waist
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.62, 0.72, 0.82), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.55,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(12.6 - 1.5 * math.cos(q * 2 * math.pi / 6), 3.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.90)[0], P(88.0, -15.0), P(91.0, -20.0)], (2.4, 0.8), 3.4, sway=WAG))          # hardly any tail
    for i, up in enumerate((1.0, -1.0)):
        ear = rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.26)[0], V(22.0, 9.0 * up, 14.0), V(26.0, 14.0 * up, 11.0), V(27.0, 15.0 * up, 6.0)], (2.4, 1.0), 4.0)          # a small folded ear
        edge = rib(f"Case{k}_{i}", f"Hind{k}", [K.along(low, 0.035)[0], V(5.6, 7.0 * up, -6.0), V(8.0, 11.0 * up, -15.0), V(13.0, 11.0 * up, -23.0), V(19.0, 8.0 * up, -20.0)], (2.6, 1.8), 4.0)          # a heavy lip
        limbs += [ear, edge]
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.50)[0], V(37.0, 17.0 * up, -16.0), V(43.0, 22.0 * up, -29.0), V(54.0, 18.0 * up, -31.0), V(68.0, 11.0 * up, -24.0), V(78.0, 7.0 * up, -20.0), K.along(top, 0.94)[0]], (2.0, 2.0), 6.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.50, 38.0), ("Stride", "ClawB", 0.88, 80.0)):          # an absurdly short leg with a broad paw
            w0 = 21.0 if w == "Prop" else 9.0
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0, w0 * up, -44.0), V(r0 + (0.0 if w == "Prop" else 5.0), (w0 + 2.0) * up, -56.0), V(r0 - s, (w0 - 3.0) * up, -69.0)], (6.0, 3.4), 4.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 7.0 - s, (w0 - 1.0) * up, -73.0)], (3.6, 2.4), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "plod.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "legs like brackets.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "it leans on you.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a jutting jaw.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Bulldog",
    "premise": "Two English bulldogs, face to face.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "English bulldogs (Canis familiaris)", "kept": ["two low wide dogs facing, square heads with the faces pushed flat", "a jutting under-jaw, heavy lips, small folded ears", "shoulders far wider than the hips on bowed front legs, hardly any tail"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Plod. Plod. Lean."},
}
