"""The Raphus: two dodos, bill to bill.

THE REAL ANIMAL (Raphus cucullatus, the dodo): a pigeon. Its forebears flew out to Mauritius and found nothing there that would hurt them, so they put the wings away and grew to the weight of a small child. It ate fallen fruit and laid one egg on the ground. Sailors met it in 1598, and by about 1662 it was gone, though they said it tasted poor; the pigs and rats they brought ate the eggs. What is left is a head, a foot, some bones from a marsh, and some paintings.
THE HYPERSEA'S: N = 2. Two stout round birds facing, great swollen hooked bills touching at the heart, a bare face with a hood of feathers behind it, a big deep body, a tiny useless wing, a curly tuft for a tail, and thick short legs with stout toes.

PRISMS: 4 under the body of each (8) + 1 on the back of each (2) + 1 sting = 11.
MOTION (science): waddle. Look up, not afraid.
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
LACE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.4, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.4, 7.0), P(9.0, 13.0), P(16.0, 13.0), P(22.0, 13.0), P(27.0, 20.0), P(35.0, 23.0), P(43.0, 19.0), P(46.0, 9.0), P(48.0, 0.0), P(56.0, 1.0), P(68.0, 1.0), P(79.0, -7.0), P(85.0, -18.0)], (2.4, 2.0), 4.4)          # a hooked swollen bill, a hooded head, a neck, a round back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, 2.0), P(14.0, 2.4), P(22.0, 5.0), P(30.0, 6.0), P(33.0, -2.0), P(31.0, -14.0), P(34.0, -30.0), P(45.0, -43.0), P(60.0, -45.0), P(74.0, -36.0), K.along(top, 0.985)[0]], (2.4, 2.0), 4.4)          # a deep breast
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.46, 0.58, 0.70, 0.82), (0.5, 1.9, 4.6))
    prisms += K.plates(top, (0.91,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.27)[0]] + [P(28.6 - 1.9 * math.cos(q * 2 * math.pi / 6), 14.0 + 1.9 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Band{k}", f"Fore{k}", [K.along(top, 0.36)[0], P(35.0, 17.0), P(33.0, 11.0), K.along(low, 0.27)[0]], (2.4, 2.4), 4.0, normal=out))          # the edge of the hood, where the bare face ends
    limbs.append(rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.13)[0], P(13.0, 8.0), P(20.0, 9.0), K.along(top, 0.25)[0]], (2.0, 2.0), 4.0, normal=out))          # the horn end of the bill
    for q, (r1, z1, r2, z2) in enumerate(((93.0, -8.0, 91.0, 2.0), (99.0, -14.0, 101.0, -4.0), (97.0, -21.0, 105.0, -17.0))):          # a tuft of curls for a tail
        limbs.append(rib(f"{('Plume', 'PlumeB', 'PlumeC')[q]}{k}", f"Fore{k}", [K.along(top, 0.95)[0], P(r1, z1), P(r2, z2), P(r2 - 6.0, z2 + 3.0)], (3.4, 0.8), 4.0, sway=LACE))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.60)[0], V(46.0, 15.0 * up, -16.0), V(62.0, 17.0 * up, -22.0), V(76.0, 8.0 * up, -20.0), K.along(top, 0.97)[0]], (2.0, 2.0), 6.0))
        wing = rib(f"Sail{k}_{i}", f"Flank{k}_{i}", [V(46.0, 15.0 * up, -16.0), V(55.0, 19.0 * up, -14.0), V(65.0, 18.0 * up, -20.0)], (2.6, 1.0), 4.0)          # a tiny useless wing
        hem = rib(f"Hem{k}_{i}", f"Flank{k}_{i}", [V(46.0, 15.0 * up, -16.0), V(52.0, 18.0 * up, -25.0), V(63.0, 18.0 * up, -27.0)], (1.8, 1.0), 4.0)
        limbs += [wing, hem]
        membranes.append(K.web(wing, hem, 2))
        s = 6.0 * up
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.74)[0], V(59.0, 7.0 * up, -53.0), V(60.0 - s * 0.6, 7.0 * up, -61.0), V(57.0 - s, 7.0 * up, -73.0)], (4.6, 3.4), 4.4, sway=WALK)          # a thick short leg
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        for w, dr, du in (("Claw", -12.0, 5.0), ("ClawB", -12.0, -5.0), ("Knob", 9.0, 0.0)):          # stout toes
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, V(57.0 - s + dr, 7.0 * up + du, -76.0)], (2.8, 1.4), 4.0))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (5.8, 3.9))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Band{k}", "Case{k}", "Plume{k}", "PlumeB{k}", "PlumeC{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "Sail", "Hem", "Claw", "ClawB", "Knob") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a pigeon, once.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a very large bill.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the weight of a small child.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one egg, on the ground.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Raphus",
    "premise": "Two dodos, bill to bill.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dodos (Raphus cucullatus)", "kept": ["two stout round birds facing, great swollen hooked bills touching", "a bare face with a hood of feathers behind it", "a tiny useless wing, a curly tuft for a tail, thick short legs"],
              "changed": ["the heart is where the bills touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Waddle. Look up, not afraid."},
}
