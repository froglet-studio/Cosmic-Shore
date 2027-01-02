"""The Bactrianus: two camels, nose to nose, with all the time there is between here and the next water.

THE REAL ANIMAL (Camelus bactrianus, the two-humped camel): the humps are fat, not water. When it has gone a long way on them they lean over like empty bags. It can drink a bathful in ten minutes. It has two rows of eyelashes, a third eyelid that wipes like a windscreen, and nostrils that shut. It lives where it is forty above in summer and forty below in winter, and it grows a great coat and throws it off in pieces, all in a few weeks.
THE HYPERSEA'S: N = 2. Two camels facing, soft noses touching, necks dipping down and up again, two tall humps on each back, shaggy at the throat, four long legs with knobbed knees and wide soft feet.

PRISMS: 4 along the underside of each (8) + 1 on one foreleg of each (2) + 1 sting = 11.
MOTION (science): both legs on one side, and then both on the other. It rolls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 4.0), P(14.0, 7.0), P(20.0, 6.0), P(22.0, -4.0), P(26.0, -16.0), P(36.0, -20.0), P(44.0, -14.0), P(48.0, -1.0), P(53.0, 6.0), P(58.0, 0.0), P(63.0, -10.0), P(69.0, 1.0), P(75.0, 6.0), P(80.0, 0.0), P(86.0, -14.0), P(93.0, -28.0)], (2.4, 2.0), 4.4)          # a face, a dipping neck, two tall humps, a rump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -5.0), P(13.0, -4.0), P(15.0, -12.0), P(18.0, -24.0), P(27.0, -33.0), P(38.0, -37.0), P(54.0, -42.0), P(70.0, -40.0), P(83.0, -35.0), K.along(top, 0.985)[0]], (2.4, 2.0), 4.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.42, 0.54, 0.66, 0.78), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.08)[0]] + [P(14.6 - 1.8 * math.cos(q * 2 * math.pi / 6), 2.0 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Fringe{k}", f"Hind{k}", [K.along(low, 0.20)[0], P(14.0, -28.0), P(24.0, -40.0), K.along(low, 0.34)[0]], (1.8, 1.8), 5.0, normal=out))          # shaggy at the throat
    limbs.append(rib(f"Barb{k}", f"Fore{k}", [K.along(top, 0.975)[0], P(98.0, -36.0), P(97.0, -50.0)], (1.4, 2.4), 5.0, sway=WALK))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.115)[0], V(23.0, 4.0 * up, 8.0), V(26.0, 5.0 * up, 9.0)], (2.4, 0.8), 3.6))          # a small round ear
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.33)[0], V(48.0, 11.0 * up, -20.0), V(64.0, 13.0 * up, -24.0), V(80.0, 10.0 * up, -22.0), K.along(top, 0.97)[0]], (1.8, 1.8), 7.0))
        fore = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.53)[0], V(41.0, 7.0 * up, -58.0), V(40.0 - 4.0 * up, 7.0 * up, -84.0)], (3.6, 2.8), 5.0, sway=WALK)
        hind = rib(f"Prop{k}_{i}", f"Fore{k}", [K.along(top, 0.97)[0], V(84.0, 7.0 * up, -48.0), V(91.0 + 4.0 * up, 7.0 * up, -60.0), V(87.0 + 4.0 * up, 7.0 * up, -84.0)], (3.6, 2.8), 5.0, sway=WALK)
        limbs += [fore, hind]
        for w, leg in (("Claw", fore), ("ClawB", hind)):          # a wide soft foot
            e = K.along(leg, 0.985)[0]
            limbs.append(rib(f"{w}{k}_{i}", leg["name"], [e, [e[0] - 7.0 * math.cos(a), e[1] - 7.0 * math.sin(a), e[2] - 2.0]], (3.6, 2.0), 4.0, normal=out))
        if i == 0:
            prisms += K.plates(fore, (0.50,), (0.5, 1.7, 4.2))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (4.5, 3.1))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Fringe{k}", "Barb{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "both legs on one side, then both on the other.", grow=[("stream", "Stride{k}_0", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "it spits, and it does not miss.", grow=[("blade", "Stride{k}_0", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bathful, in ten minutes.", grow=[("prop", "Fore{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a long way yet. The humps lean over.", grow=[("thread", "Prop{k}_0", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Bactrianus",
    "premise": "Two camels, nose to nose, with all the time there is.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bactrian camels (Camelus bactrianus)", "kept": ["two camels facing, noses touching", "necks that dip down and up again", "two tall humps on each back", "four long legs with wide soft feet"],
              "changed": ["the heart is where the noses touch", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Both legs on one side, then both on the other."},
}
