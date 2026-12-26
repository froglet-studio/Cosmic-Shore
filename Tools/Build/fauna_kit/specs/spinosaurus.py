"""The Spinosaurus: a crocodile's face, a ship's sail and a newt's tail, all on the largest hunter that ever walked. It did not walk much.

THE REAL ANIMAL (Spinosaurus aegyptiacus): fifteen metres of fish-eater from the rivers of North Africa. The spines of its back stood taller than a person. Its hind legs were short. In 2020 its tail came out of the rock and turned out to be a paddle, tall and thin like a newt's. The first bones ever found were destroyed in Munich in 1944, and it has been argued about ever since.
THE HYPERSEA'S: N = 2. In one plane, a long low snout with a notch near the tip, a great sail on tall spines that dips in the middle, and a tail with a second, longer fin. In the other, a narrow body, two heavy clawed arms and two short legs.

PRISMS: 1 on each of three sail spines a side (6) + 2 along each edge of the tail (4) + 1 sting = 11.
MOTION (science): the tail does the work. The sail watches it done.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 168.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -104.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

SCULL = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.8, "pow": 1.6}
PULL = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 18.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the narrow body, the arms and the legs
    jaw = rib(f"Jaw{k}", None, [P(1.8, 24.4), P(6.4, 28.0), P(7.6, 36.0), P(5.6, 43.0), P(4.2, 53.0), P(2.9, 60.0), P(4.6, 65.0), P(3.6, 70.0), P(0.3, 71.0)], (2.2, 1.4), 3.4)
    limbs.append(jaw)
    limbs.append(rib(f"Lamp{k}", f"Jaw{k}", [K.along(jaw, 0.30)[0]] + [P(*q) for q in loop(4.0, 38.4, 1.4, 1.7, 8)], (1.5, 1.5), 1.2))
    side = rib(f"Side{k}", None, [P(1.8, 24.4), P(6.4, 16.0), P(9.0, 2.0), P(11.0, -18.0), P(11.4, -38.0), P(9.0, -58.0), P(5.6, -82.0)], (2.4, 1.6), 5.5, sway=SCULL)
    limbs.append(side)
    rear = rib(f"Rear{k}", f"Side{k}", [K.along(side, 0.985)[0], P(4.0, -108.0), P(1.0, -160.0)], (1.6, 0.8), 6.0, sway=SCULL)
    limbs.append(rear)
    spines = []
    for j in range(6):          # the sail
        t = 0.22 + 0.134 * j
        q = K.along(side, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = (16.0, 38.0, 45.0, 41.0, 36.0, 14.0)[j]
        spines.append(rib(f"Spine{k}_{j}", f"Side{k}", [q, P(r0 + 0.5 * L, z0 - 0.02 * L), P(r0 + L, z0 - 0.12 * L)], (1.5, 0.6), 14.0))
    limbs += spines
    for u, v in zip(spines, spines[1:]):
        membranes.append(K.web(u, v, 2))
    for j in (1, 3, 5):
        prisms += K.plates(spines[j], (0.60,), (0.5, 1.9, 4.4))
    fin = rib(f"Hem{k}", f"Rear{k}", [K.along(rear, 0.02)[0], P(16.0, -92.0), P(22.0, -106.0), P(21.0, -126.0), P(14.0, -146.0), K.along(rear, 0.985)[0]], (1.5, 0.8), 6.0, sway=SCULL)          # the paddle
    limbs.append(fin)
    membranes.append(K.web(rear, fin, 2))
    prisms += K.plates(fin, (0.34, 0.62), (0.5, 1.9, 4.6))
    flank = rib(f"Case{k}", None, [Q(1.8, 24.4), Q(4.0, 12.0), Q(8.0, -4.0), Q(10.0, -26.0), Q(8.0, -50.0), Q(3.4, -76.0), Q(1.2, -130.0)], (1.9, 1.3), 10.0)
    limbs.append(flank)
    arm = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.16)[0], Q(18.0, -4.0), Q(25.0, 6.0)], (2.6, 1.6), 3.2, sway=PULL)
    leg = rib(f"Hind{k}", f"Case{k}", [K.along(flank, 0.44)[0], Q(21.0, -42.0), Q(24.0, -56.0), Q(29.0, -50.0), Q(33.0, -48.0)], (2.8, 1.0), 3.6, sway=dict(PULL, phase=3.1))
    limbs += [arm, leg]
    w = K.along(arm, 0.98)[0]
    for j, (r, z) in enumerate(((31.0, 16.0), (35.0, 11.0), (35.0, 4.0))):          # heavy claws
        limbs.append(rib(f"Claw{k}_{j}", f"Fore{k}", [w, Q(r, z)], (2.0, 0.3), 3.2, sway=PULL))
membranes += [K.web("Side0", "Side1", 2), K.web("Jaw0", "Jaw1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Hind{k}"] + [f"Spine{{k}}_{j}" for j in (0, 2, 4, 5)] + ["Rear{k}", "Claw{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "the tail is still explaining how it got here.", grow=[("stream", "Hem{k}", 0.6, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "cones, for holding. It does not chew.", grow=[("blade", "Claw{k}_0", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Claw{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "fifteen metres, and it wanted fish.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the sail has gone up. There is no wind.", grow=[("thread", "Spine{k}_2", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Spinosaurus",
    "premise": "A crocodile's face, a ship's sail and a newt's tail. It wanted fish.",
    "role": "predator",
    "symmetry": N,
    "lead": 45.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spinosaurus (Spinosaurus aegyptiacus)", "kept": ["a sail of tall spines with a dip in it", "a long notched snout", "a tall paddle of a tail", "heavy claws and short legs"],
              "changed": ["a sail on both sides, because there is no up", "a sting behind the paddle"], "vessel": "no hull carries a sail with no wind"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Scull. Watch. Close the jaw."},
}
