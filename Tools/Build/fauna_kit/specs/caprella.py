"""The Caprella: a skeleton shrimp, which is a twig until you look away, and then it bows.

THE REAL ANIMAL (Caprella scaura): a thumbnail of a shrimp with almost no body, only a few long joints like a stick of bamboo. It holds on to weed with three pairs of hooked feet at the very back end, stands up straight, and waits with its two great claws folded like a mantis at prayer. When it moves it loops like an inchworm. The mothers carry their young about on their own sticks.
THE HYPERSEA'S: N = 2. In one plane, a long thin jointed stick that swells at each joint, two long feelers, a pair of huge folded claws hung on long wrists near the front, and three pairs of hooked feet crowded at the back. In the other, two pairs of round paddles in the middle where feet should be.

PRISMS: 2 on each great claw (4) + 1 on each paddle (4) + 2 between the joints (4) + 1 sting = 13.
MOTION (science): it stands. It stands. It bows, very low, and there is one less of something.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 168.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -110.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

BOW = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.3, "pow": 1.4}
GRIP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 52.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the paddles
    mask = rib(f"Mask{k}", None, [P(1.8, 50.4), P(8.0, 50.0), P(10.0, 56.0), P(6.0, 63.0), P(0.6, 66.0)], (2.4, 1.8), 2.8)
    limbs.append(mask)
    limbs.append(rib(f"Lamp{k}", f"Mask{k}", [K.along(mask, 0.62)[0]] + [P(*q) for q in loop(4.6, 58.0, 1.8, 1.8, 8)], (1.6, 1.6), 1.4))
    feeler = rib(f"Feeler{k}", f"Mask{k}", [K.along(mask, 0.80)[0], P(12.0, 70.0), P(17.0, 81.0), P(26.0, 93.0)], (1.9, 0.5), 4.0, sway=BOW)          # two joints and a whip
    limbs.append(feeler)
    limbs.append(rib(f"Palp{k}", f"Mask{k}", [K.along(mask, 0.92)[0], P(5.0, 71.0), P(9.0, 78.0)], (1.4, 0.5), 3.6, sway=BOW))
    stick = rib(f"Stick{k}", None, [P(1.8, 50.4), P(6.6, 44.0), P(3.6, 36.0), P(3.4, 14.0), P(6.6, 4.0), P(3.6, -4.0), P(3.4, -20.0), P(6.6, -28.0), P(3.6, -36.0), P(3.4, -54.0), P(6.4, -62.0), P(3.0, -72.0), P(4.6, -82.0), P(1.4, -90.0)], (2.4, 1.8), 3.2)          # bamboo: a swelling at each joint
    limbs.append(stick)
    prisms += K.plates(stick, (0.40, 0.58), (0.5, 1.8, 4.6))
    arm = rib(f"Wrist{k}", f"Stick{k}", [K.along(stick, 0.31)[0], P(20.0, 0.0), P(31.0, 10.0)], (2.0, 1.8), 3.4, sway=GRIP)          # the long wrist
    limbs.append(arm)
    palm = rib(f"Palm{k}", f"Wrist{k}", [K.along(arm, 0.985)[0], P(41.0, 12.0), P(46.0, 24.0), P(43.0, 40.0), P(34.0, 50.0)], (3.0, 1.8), 3.2, sway=GRIP)          # the great claw, folded
    limbs.append(palm)
    heel = rib(f"Heel{k}", f"Wrist{k}", [K.along(arm, 0.985)[0], P(29.0, 20.0), P(28.0, 34.0), P(34.0, 50.0)], (2.2, 1.6), 3.4, sway=GRIP)
    limbs.append(heel)
    membranes.append(K.web(palm, heel, 2))
    limbs.append(rib(f"Claw{k}", f"Palm{k}", [K.along(palm, 0.97)[0], P(24.0, 46.0), P(20.0, 34.0), P(24.0, 23.0)], (2.4, 0.6), 3.0, sway=GRIP))          # its thumb, shut down over the palm
    prisms += K.plates(palm, (0.40, 0.72), (0.6, 2.2, 5.0))
    for j, (t, r1, z1, r2, z2, r3, z3) in enumerate(((0.86, 18.0, -58.0, 30.0, -70.0, 24.0, -84.0), (0.92, 16.0, -72.0, 26.0, -88.0, 18.0, -100.0), (0.97, 10.0, -90.0, 17.0, -104.0, 9.0, -114.0))):          # three hooked feet, holding on
        limbs.append(rib(f"Hook{k}_{j}", f"Stick{k}", [K.along(stick, t)[0], P(r1, z1), P(r2, z2), P(r3, z3)], (2.0, 0.6), 3.4, sway=GRIP))
    flank = rib(f"Case{k}", None, [Q(1.8, 50.4), Q(5.4, 44.0), Q(3.0, 20.0), Q(5.6, 4.0), Q(3.0, -12.0), Q(5.6, -28.0), Q(3.0, -46.0), Q(5.0, -62.0), Q(1.4, -84.0)], (1.8, 1.3), 4.4)
    limbs.append(flank)
    for j, (t, z) in enumerate(((0.36, 0.0), (0.60, -32.0))):          # the paddles: where it breathes
        c = K.along(flank, t)[0]
        pad = rib(f"Gill{k}_{j}", f"Case{k}", [c] + [Q(*q) for q in loop(15.0, z, 7.0, 4.4, 10)], (1.6, 1.4), 2.6, sway=GRIP)
        limbs.append(pad)
        prisms += K.plates(pad, (0.50,), (0.5, 1.6, 4.0))
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Palp{k}", "Gill{k}_0", "Gill{k}_1", "Heel{k}"]

K.stout_all(["Stick#", "Wrist#", "Hook#_#", "Feeler#", "Claw#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "you looked away. The twig has bowed.", grow=[("stream", "Feeler{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "mantis hands, on a twig.", grow=[("blade", "Claw{k}", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Hook{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "three pairs of feet, and all of them are holding on.", grow=[("prop", "Palm{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "mostly gap, with an animal down the middle.", grow=[("thread", "Feeler{k}", 0.95, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Caprella",
    "premise": "A twig until you look away. Then it bows, and there is one less of something.",
    "role": "predator",
    "symmetry": N,
    "lead": 42.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Skeleton shrimp (Caprella scaura)", "kept": ["a long thin stick of joints", "two great folded claws on long wrists", "three pairs of hooked feet at the very back"],
              "changed": ["the paddles are in the other plane", "it lets go of the weed, and bows as it swims"], "vessel": "no hull is a twig"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Stand. Stand. Bow."},
}
