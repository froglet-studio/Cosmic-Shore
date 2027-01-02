"""The Amargasaurus: a long-necked giant, not a very big one, that has put railings up.

THE REAL ANIMAL (Amargasaurus cazaui): a small sauropod from Argentina, ten metres or so. From the back of the skull to the shoulder its neck bones carry two rows of spines, thin as broom handles and half a metre long, swept back. They may have rattled. They may have held a sail. There is one skeleton, and it is keeping quiet.
THE HYPERSEA'S: N = 2. In one plane, a small head on a long neck, eight great spines a side swept back off it, longest in the middle, a long back and a whip of a tail. In the other, a barrel of a body on four pillar legs.

PRISMS: 1 on each of three spines a side (6) + 1 on each fore leg (2) + 1 on each hind leg (2) + 1 sting = 11.
MOTION (science): the neck leads, slowly. The spines rattle after it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 134.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

RATTLE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.3, "pow": 1.3}
WALK = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 32.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the barrel and the legs
    neck = rib(f"Neck{k}", None, [P(1.8, 24.4), P(2.8, 34.0), P(2.2, 48.0), P(4.0, 53.0), P(3.6, 59.0), P(0.3, 64.0)], (2.2, 1.5), 2.8)
    side = rib(f"Side{k}", None, [P(1.8, 24.4), P(3.2, 14.0), P(4.2, 2.0), P(10.0, -18.0), P(13.0, -34.0), P(11.4, -52.0), P(7.0, -70.0), P(4.0, -88.0), P(2.2, -110.0), P(0.8, -134.0)], (2.4, 1.4), 3.6)
    limbs += [neck, side]
    limbs.append(rib(f"Lamp{k}", f"Neck{k}", [K.along(neck, 0.76)[0]] + [P(*q) for q in loop(2.6, 57.0, 1.1, 1.4, 7)], (1.3, 1.3), 1.2))
    spines = []
    for j in range(8):          # the railings
        on, t = (neck, 0.50 - 0.16 * j) if j < 4 else (side, 0.03 + 0.045 * (j - 4))
        q = K.along(on, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = (12.0, 20.0, 28.0, 34.0, 36.0, 32.0, 24.0, 15.0)[j]
        spines.append(rib(f"Spine{k}_{j}", f"{'Neck' if j < 4 else 'Side'}{k}", [q, P(r0 + 0.62 * L, z0 - 0.26 * L), P(r0 + 0.94 * L, z0 - 0.92 * L)], (2.1, 0.4), 3.2, sway=dict(RATTLE, phase=0.5 * j)))
    limbs += spines
    for j in (4, 5, 6):
        prisms += K.plates(spines[j], (0.46,), (0.5, 1.8, 4.2))
    flank = rib(f"Case{k}", None, [Q(1.8, 24.4), Q(3.0, 10.0), Q(4.6, -2.0), Q(13.0, -20.0), Q(16.0, -38.0), Q(12.0, -58.0), Q(4.0, -80.0), Q(1.4, -112.0)], (2.1, 1.6), 4.6)
    limbs.append(flank)
    for name, t, pts, ph in (("Fore", 0.24, ((22.0, -22.0), (32.0, -23.0), (43.0, -23.0)), 0.0), ("Hind", 0.52, ((24.0, -54.0), (34.0, -55.0), (47.0, -55.0)), 3.1)):
        front = rib(f"{name}{k}", f"Case{k}", [K.along(flank, t)[0]] + [Q(*q) for q in pts], (3.2, 2.4), 3.0, sway=dict(WALK, phase=ph + 3.1 * k))
        back = rib(f"{name}Pillar{k}", f"Case{k}", [K.along(flank, t + 0.10)[0]] + [Q(r, z - 7.0 + 0.8 * i) for i, (r, z) in enumerate(pts)], (2.0, 1.6), 4.0, sway=dict(WALK, phase=ph + 3.1 * k))
        limbs += [front, back]
        membranes.append(K.web(front, back, 2))
        prisms += K.plates(front, (0.46,), (0.5, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Neck0", "Neck1", 2)]
prisms.append(K.sting(tail, -LONG - 31.6, 5.0))
K.stout_all(["Spine#_#"], limbs, membranes, N, (1.8, 1.0), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Case{k}", "ForePillar{k}", "HindPillar{k}"] + [f"Spine{{k}}_{j}" for j in (0, 1, 2, 7)]
FORMS = {
    "Time": K.form(limbs, N, "the tail is still in last week.", grow=[("stream", "Side{k}", 0.95, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the railings are not for you to hold.", grow=[("blade", "Spine{k}_4", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Spine{k}_5"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is small, for one of these.", grow=[("prop", "Side{k}", 0.42, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the rattle goes on after the neck has stopped.", grow=[("thread", "Spine{k}_4", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Amargasaurus",
    "premise": "It has put railings up. You may not hold them.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 38.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Amargasaurus (Amargasaurus cazaui)", "kept": ["two rows of long spines down the neck", "a small head, a long neck, a barrel on four pillars", "a whip of a tail"],
              "changed": ["spines on both sides, because there is no up", "a sting at the end of the whip"], "vessel": "no hull fences its own neck"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Walk. Turn the neck. Rattle."},
}
