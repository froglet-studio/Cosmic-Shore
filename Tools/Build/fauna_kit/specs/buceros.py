"""The Buceros: the great hornbill, a bird carrying a second bill on top of the first.

THE REAL ANIMAL (Buceros bicornis): the casque on its bill is hollow and ends in two points. The wings are loud enough to hear from the ground, because the feathers leave gaps.
THE HYPERSEA'S: N = 2, seen from above. A great wedge of a bill with a horned casque laid over it, broad fingered wings with gaps between the feathers, a long tail with one dark band.

PRISMS: 4 along each wing (8) + 2 down the flank a side (4) + 1 sting = 13.
MOTION (science): a few deep beats, then a glide on stiff open fingers.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 70.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -23.0], [0, 0, -46.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0.3], "amp": 9.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 21.0], [0, 0, -LONG - 44.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    bill = rib(f"Bill{k}", None, [P(1.6, 24.4), P(7.0, 27.0), P(7.6, 33.0), P(5.6, 41.0), P(2.6, 48.0), P(0.3, 51.4)], (2.6, 1.5), 1.6)          # a great wedge
    horn = rib(f"Horn{k}", None, [P(1.2, 25.4), P(3.4, 29.0), P(4.2, 34.0), P(3.4, 40.4)], (2.0, 0.9), 1.7)          # the casque lies on it: a point each side
    brow = rib(f"Brow{k}", f"Horn{k}", [K.along(horn, 0.97)[0], P(1.8, 36.6), P(0.3, 35.6)], (1.1, 1.5), 1.5)          # and a hollow between the two
    face = rib(f"Face{k}", None, [P(1.6, 24.4), P(6.6, 22.6), P(8.0, 17.0), P(6.2, 11.0), P(5.0, 7.0)], (2.0, 1.8), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.44)[0]] + [P(*q) for q in loop(5.0, 18.6, 1.5, 1.7, 7)], (1.4, 1.4), 0.9)
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.98)[0], P(8.6, 0.0), P(9.6, -8.0), P(8.4, -19.0), P(5.4, -31.0), P(2.6, -40.0)], (2.1, 1.7), 1.8)
    limbs += [face, bill, horn, brow, lamp, side]
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (1.0, -8.0, -18.0, -30.0)[j] - S, 0.85, (1.2, 1.2), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -26.0, -LONG + 14.0, step=3.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.12 * r)
    wing = rib(f"Span{k}", f"Side{k}", [K.along(side, 0.22)[0], U(20.0, 9.0), U(35.0, 9.6), U(48.0, 5.0), U(56.0, -1.0)], (3.0, 1.5), 2.3, sway=BEAT)
    limbs.append(wing)
    for j in range(8):          # broad across the back, and open fingers at the tip
        t = 0.05 + 0.133 * j
        q = K.along(wing, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        out = max(0.0, (j - 3) / 4.0)
        limbs.append(rib(f"Vane{k}_{j}", f"Span{k}", [q, U(r0 + 1.0 + 4.0 * out, z0 - 12.0 + 3.0 * out), U(r0 + 0.8 + 12.0 * out, z0 - 24.0 + 10.0 * out)], (2.0, 1.2 if out else 0.8), 3.2, sway=BEAT))
    membranes += [K.web(f"Vane{k}_{j}", f"Vane{k}_{j + 1}", 2) for j in range(4)]
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.97 - 0.05 * j)[0], P(3.0 + 5.0 * j, -54.0), P(2.6 + 8.4 * j, -70.0), P(2.4 + 9.0 * j, -80.0 + 2.0 * j)], (1.8, 1.0), 2.2, sway=SWING) for j in range(2)]
    limbs += fan
    membranes.append(K.web(f"Fan{k}_0", f"Fan{k}_1", 2))
    for j, z in enumerate((0, 1)):          # one dark band
        q = K.along(fan[0], (0.62, 0.72)[j])[0]
        limbs.append(rib(f"Band{k}_{j}", f"Fan{k}_0", [q, P(6.6, q[2] + S), P(11.0, q[2] + S + 0.8)], (1.9, 1.9), 2.4, sway=SWING))
    prisms += K.plates(wing, (0.22, 0.42, 0.62, 0.80), (0.5, 1.9, 4.2)) + K.plates(side, (0.48, 0.68), (0.5, 1.8, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 43.6, 5.2))
SKIN = ["Ridge{k}", "Lamp{k}", "Brow{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Fan{{k}}_{j}" for j in range(2)] + [f"Band{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "you heard the wings first. Everyone does.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "two points, and it is choosing one.", grow=[("blade", "Horn{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Fan{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a third bill is under consideration.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the bill has landed. The bird is following it in.", grow=[("thread", "Fan{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Buceros",
    "premise": "It has a spare bill. It is not lending it to you.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Great hornbill (Buceros bicornis)", "kept": ["a casque with two points over a wedge of a bill", "open fingers at the wing tips", "one dark band across a long tail"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull wears a crest"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Three loud beats, then hold it."},
}
