"""The Rupicola: a cock-of-the-rock, a bird that has shut its own beak in a disc and is delighted with the effect.

THE REAL ANIMAL (Rupicola rupicola): a bird of the rainforests round the Guiana Shield, orange as a lamp. The male's crest is a half-circle of feathers standing fore and aft, edged with one dark line, so full that it hides the bill. Curled silk plumes hang from its wings. Each male sweeps a court on the forest floor and crouches there, perfectly still, to be looked at. The hen, who is brown, chooses, and builds a cup of mud on a rock face on her own.
THE HYPERSEA'S: N = 2. In one plane, the disc: two half-circles of close feathers that meet round a hidden bill, with a second line inside the edge; then a plump body and a short square tail. In the other, two broad wings with square-cut inner plumes.

PRISMS: 2 on each wing (4) + 2 down each side (4) + 1 on each tail edge (2) + 1 sting = 11.
MOTION (science): it crouches, and holds it. It flies when nobody is watching.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -64.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

BEAT = {"dir": [1, 0, 0], "amp": 17.0, "waves": 0.2, "pow": 1.3}
BOW = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wings
    bill = rib(f"Bill{k}", None, [P(1.8, 12.4), P(4.6, 18.0), P(4.2, 25.0), P(2.6, 32.0), P(0.3, 38.0)], (2.0, 1.4), 2.4)
    limbs.append(bill)
    limbs.append(rib(f"Lamp{k}", f"Bill{k}", [K.along(bill, 0.34)[0]] + [P(*q) for q in loop(5.0, 20.4, 1.6, 1.6, 8)], (1.6, 1.6), 1.2))
    c = 19.0          # the disc: a half-circle each side of the bill, centred on the brow
    disc = rib(f"Disc{k}", f"Bill{k}", [K.along(bill, 0.10)[0]] + [P(23.0 * math.sin(b), c - 21.0 * math.cos(b)) for b in [math.pi * (0.10 + 0.115 * m) for m in range(8)]] + [K.along(bill, 0.985)[0]], (2.4, 1.2), 3.0, sway=BOW)
    band = rib(f"Band{k}", f"Bill{k}", [K.along(bill, 0.20)[0]] + [P(17.4 * math.sin(b), c - 15.6 * math.cos(b)) for b in [math.pi * (0.14 + 0.12 * m) for m in range(7)]] + [K.along(bill, 0.80)[0]], (1.0, 0.7), 3.4, sway=BOW)          # the dark line inside the edge
    limbs += [disc, band]
    membranes.append(K.web(bill, disc, 2))
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(9.0, 2.0), P(13.4, -12.0), P(13.0, -28.0), P(8.0, -44.0), P(4.6, -52.0)], (2.4, 1.6), 3.2)
    limbs.append(side)
    prisms += K.plates(side, (0.40, 0.66), (0.5, 2.0, 4.6))
    fan = [rib(f"Fan{k}_{i}", f"Side{k}", [K.along(side, 0.97)[0], P(r0, -70.0), P(r1, -92.0)], (1.9, 1.3), 4.0) for i, (r0, r1) in enumerate(((3.0, 3.6), (9.0, 13.0)))]          # a short square tail
    limbs += fan
    membranes.append(K.web(fan[0], fan[1], 2))
    prisms += K.plates(fan[1], (0.56,), (0.5, 1.8, 4.4))
    flank = rib(f"Case{k}", None, [Q(1.8, 12.4), Q(7.0, 2.0), Q(10.6, -12.0), Q(9.0, -30.0), Q(2.0, -50.0)], (2.0, 1.5), 4.0)
    limbs.append(flank)
    arm = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.18)[0], Q(20.0, 4.0), Q(34.0, 6.0), Q(52.0, -2.0), Q(68.0, -18.0), Q(76.0, -36.0)], (2.8, 0.9), 3.2, sway=BEAT)
    limbs.append(arm)
    trail = rib(f"Trail{k}", f"Case{k}", [K.along(flank, 0.62)[0], Q(20.0, -28.0), Q(38.0, -32.0), Q(56.0, -38.0), Q(72.0, -46.0)], (1.4, 0.8), 4.0, sway=BEAT)
    limbs.append(trail)
    membranes.append(K.web(arm, trail, 2))
    prisms += K.plates(arm, (0.38, 0.66), (0.5, 1.9, 4.6))
    for j in range(5):          # quill tips along the wing
        q = K.along(trail, 0.30 + 0.165 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Quill{k}_{j}", f"Trail{k}", [q, Q(r0 + 1.2 * j, z0 - 10.0)], (2.2, 0.8), 4.0, sway=BEAT))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Band{k}", "Fan{k}_0"] + [f"Quill{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the pose is still going on. The bird has left.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "there is a beak in there somewhere.", grow=[("blade", "Quill{k}_4", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Quill{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "all of this is for one hen, who is brown.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a lamp on the forest floor. Do not step on the court.", grow=[("thread", "Fan{k}_1", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Rupicola",
    "premise": "It has shut its own beak in a disc and is delighted with the effect.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 26.2,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Guianan cock-of-the-rock (Rupicola rupicola)", "kept": ["a disc of a crest that hides the bill", "broad wings and a short square tail", "a plump body"],
              "changed": ["the crest is the whole disc, because there is no up", "a sting out of the tail"], "vessel": "no hull hides its own nose"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Crouch. Hold it. Be looked at."},
}
