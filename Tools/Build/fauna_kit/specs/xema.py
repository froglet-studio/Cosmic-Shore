"""The Xema: three triangles and a bad temper.

THE REAL ANIMAL (Xema sabini, Sabine's gull): a small neat gull that nests in the high Arctic and spends the winter off Peru or the Cape. Captain Sabine's brother shot the first one for science in 1818, on the way to look for the North
West Passage. It spins on the water like a top to stir up its dinner.

THE HYPERSEA'S: N = 2, one seen from above: a dark hood with a bright ring under it, a grey back, and wings cut into three clean triangles: a dark wedge at the front of the tip, a big blazing white one behind, a grey
one by the body; and a white tail with a notch.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): light quick beats, like a tern, and a spin on the water.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -4.0), P(5.4, -7.4), P(7.2, -12.6), P(6.4, -18.0), P(9.0, -24.0), P(10.4, -34.0), P(8.6, -45.0), P(5.6, -52.0)], (2.1, 1.8), 1.7, sway=BOB)
    limbs.append(head)
    limbs.append(shape(f"Rim{k}", core, [P(0.5, -17.4), P(3.6, -16.8), P(6.2, -15.4), P(8.0, -20.6), P(9.0, -24.4), P(4.6, -26.0), P(0.5, -26.4)], (1.4, 1.1), 1.5, sway=BOB))
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.0, -24.4)), P(17.0, -17.0), P(27.0, -15.0), P(40.0, -22.0), P(52.0, -34.0), P(62.0, -50.0)], (2.1, 1.8), 2.0)
    limbs.append(front)
    white = shape(f"Dome{k}", front, [near(front, P(27.0, -15.4)), P(34.0, -24.0), P(42.0, -32.0), P(51.0, -40.0), P(59.0, -48.6), P(48.0, -45.6), P(37.0, -43.0), P(26.0, -42.6), P(11.6, -46.0), P(16.6, -34.0), P(22.6, -24.0)], (1.7, 1.4), 1.9)
    limbs.append(white)
    limbs.append(rib(f"Fan{k}", f"Pad{k}", [near(head, P(10.0, -38.6)), P(13.0, -34.0), P(17.6, -26.0), P(23.0, -17.0)], (1.3, 1.0), 1.8))
    back = rib(f"Mask{k}", core["name"], [P(0.5, -30.0), P(0.8, -34.0), P(0.8, -38.0), P(0.8, -42.0), P(0.5, -47.0)], (1.2, 1.0), 1.8)
    limbs.append(back)
    arm = rib(f"Claw{k}", f"Side{k}", [near(front, P(16.0, -18.0)), P(15.0, -23.0), P(13.0, -29.0), P(11.0, -36.0), P(8.6, -45.0)], (1.2, 1.0), 1.8)
    limbs.append(arm)
    membranes.append(K.web(arm, back, 2, every=6.0))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -50.0), P(5.0, -49.0), P(8.0, -57.0), P(11.0, -68.0), P(5.4, -65.4), P(0.6, -62.0)], (1.7, 1.4), 1.8)
    limbs.append(tail_)
    K.stout([f"Side{k}"], limbs, membranes, a, (0.9, 0.6), every=2.6)
    prisms += K.plates(front, (0.30, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Rim{k}", f"Dome{k}", f"Hind{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "light quick beats, and a spin on the water.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a peck at a skua.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, after Peru.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "triangles wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Xema",
    "premise": "A small gull with a dark hood and three triangles on each wing, very neatly done. It is on its way to Peru. It does not need anything.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Xema sabini (Sabine's gull)", "kept": ["a dark hood", "a blazing white triangle on each wing between a dark tip and a grey shoulder", "a notched white tail"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 90.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.35, "feel": "Beat, beat, spin."},
}
