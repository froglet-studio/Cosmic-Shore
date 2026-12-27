"""The Antilope: two blackbucks, brow to brow.

THE REAL ANIMAL (Antilope cervicapra, the blackbuck): the buck is black above and white below with a white ring round the eye, and carries two horns wound like corkscrews, up to four turns and nearly as long as its body. Over open ground in India it was fast enough that princes kept cheetahs, a thousand at a time, to hunt it; the cheetahs are gone from there and the blackbuck is not. When it is startled the whole herd goes up in the air, one after another, as if the ground had thrown them.
THE HYPERSEA'S: N = 2. Two slight antelopes facing, muzzles touching at the heart, long horns wound like corkscrews sweeping up and back in a V, wide leaf-shaped ears, a slender neck held up, a neat level body, very thin legs with one forefoot lifted, and a short tail.

PRISMS: 4 along the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): stare. Stamp. Leap.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 3.0), P(17.0, 6.4), P(24.0, 5.0), P(30.0, -5.0), P(38.0, -20.0), P(48.0, -26.0), P(62.0, -27.0), P(76.0, -26.0), P(86.0, -32.0)], (2.4, 2.4), 4.4)          # a small fine head, a slender neck, a level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -3.6), P(16.0, -5.0), P(21.0, -11.0), P(26.0, -26.0), P(33.0, -40.0), P(44.0, -47.0), P(58.0, -45.0), P(72.0, -42.0), P(81.0, -41.0), K.along(top, 0.985)[0]], (2.4, 2.4), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.58, 0.68, 0.78, 0.90), (0.5, 1.9, 4.6)) + K.plates(low, (0.58,), (0.5, 1.9, 4.6))
    for j, g in enumerate((1.3, 3.0)):          # an eye with a white ring round it
        limbs.append(rib(f"{('Lamp', 'Case')[j]}{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(14.6 - g * math.cos(q * 2 * math.pi / 6), 1.2 + g * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.96)[0], P(91.0, -34.0), P(92.0, -45.0)], (2.4, 1.4), 4.0))
    for i, up in enumerate((1.0, -1.0)):
        turns = []
        for q in range(23):          # a horn wound like a corkscrew
            f = q / 22.0
            g = 2.3 * (1.0 - 0.6 * f) * min(1.0, q / 2.0)
            w = f * 2 * math.pi * 5.0
            along = 2.0 + 52.0 * f
            turns.append(V(17.0 + along * 0.72 - g * 0.55 * math.sin(w), (2.0 + 17.0 * f) * up + g * math.cos(w) * 0.8, 8.0 + along * 0.42 + g * 0.83 * math.sin(w)))
        limbs.append(rib(f"Horn{k}_{i}", f"Fore{k}", [K.along(top, 0.20)[0]] + turns, (2.6, 1.0), 2.6))
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.24)[0], V(25.0, 6.0 * up, 1.0), V(31.0, 9.0 * up, -1.0)], (3.0, 1.0), 3.4))          # a small narrow ear, held low
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.50)[0], V(43.0, 9.0 * up, -35.0), V(60.0, 9.6 * up, -36.0), V(76.0, 8.0 * up, -34.0), K.along(top, 0.97)[0]], (2.0, 2.0), 6.0))
        s = 4.0 * up
        if i == 0:          # a forefoot lifted
            fp = [K.along(low, 0.54)[0], V(37.0, 5.0 * up, -58.0), V(27.0, 5.0 * up, -66.0), V(31.0, 5.0 * up, -80.0)]
        else:
            fp = [K.along(low, 0.54)[0], V(41.0, 5.0 * up, -62.0), V(39.0, 5.0 * up, -78.0), V(38.0, 5.0 * up, -96.0)]
        arm = rib(f"Prop{k}_{i}", f"Hind{k}", fp, (3.0, 1.6), 5.0, sway=WALK)
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.92)[0], V(79.0, 6.0 * up, -58.0), V(87.0 + s, 6.0 * up, -73.0), V(81.0 + s, 6.0 * up, -96.0)], (4.4, 1.6), 5.0, sway=WALK)
        limbs += [arm, leg]
        for w, l in (("Claw", arm), ("ClawB", leg)):
            e = K.along(l, 0.985)[0]
            limbs.append(rib(f"{w}{k}_{i}", l["name"], [e, [e[0] - 5.0 * math.cos(a), e[1] - 5.0 * math.sin(a), e[2] - 3.0]], (2.6, 1.4), 3.0))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (5.5, 3.7))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Horn", "Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the ground has thrown it.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "stamp.", grow=[("blade", "Prop{k}_1", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "black above and white below.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a thousand cheetahs, and it is still here.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Antilope",
    "premise": "Two blackbucks, brow to brow, corkscrew horns swept back.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Blackbucks (Antilope cervicapra)", "kept": ["two slight antelopes facing, muzzles touching", "long horns wound like corkscrews, swept up and back in a V", "very thin legs with one forefoot lifted"],
              "changed": ["the heart is between their muzzles", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 17.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Stare. Stamp. Leap."},
}
