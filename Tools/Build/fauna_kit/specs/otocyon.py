"""The Otocyon: it can hear a termite walking.

THE REAL ANIMAL (Otocyon megalotis, the bat-eared fox): lives on termites in the dry grass of Africa, about a million of them a
year. It walks with its ears turned down to the ground, listening for beetle grubs, and stops, and digs. It has more teeth than any
other land mammal its size, up to fifty, and chews five times a second. The father stays at home and minds the cubs.

THE HYPERSEA'S: N = 2, one fox from in front: two huge upright ears with dark hollows, a pale band over the brow, a dark mask over
the eyes like a raccoon's, a small pointed pale muzzle, a fluffy pale chest, and thin black legs drawn by their edges.

PRISMS: 2 on each ear (4) + 3 down each side (6) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): both ears turn down to the ground.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def rimmed(name, parent, pts, scale, step=2.4, sway=BOB, keep=1):
        out = rib(name, parent, pts, (2.0, 1.6), step, sway=sway)
        c = [sum(q[i] for q in pts) / len(pts) for i in range(3)]
        inn = rib(name + "Rim", parent, pts[:keep] + [[c[i] + (q[i] - c[i]) * scale for i in range(3)] for q in pts[keep:-keep]] + pts[-keep:], (1.5, 1.2), step, sway=sway)
        limbs.extend([out, inn]); membranes.append(K.web(out, inn, 2, every=2.4))
        return out
    brow = shape(f"Pad{k}", core, [P(0.4, 2.0), P(7.0, 1.6), P(13.6, -1.0), P(18.0, -6.0), P(17.0, -9.0), P(11.0, -6.0), P(5.0, -5.6), P(0.4, -9.0)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(brow)
    ear = rimmed(f"Horn{k}", f"Pad{k}", [near(brow, P(5.0, 1.8)), P(7.0, 12.0), P(14.0, 21.0), P(24.0, 25.6), P(32.0, 20.0), P(32.6, 9.0), P(26.0, -2.0), near(brow, P(17.0, -4.6))], 0.66)
    cheek = shape(f"Cheek{k}", brow, [near(brow, P(18.0, -6.4)), P(24.0, -11.0), P(21.0, -19.0), P(14.0, -25.0), P(7.0, -29.0), P(11.0, -21.6), P(16.6, -15.0), near(brow, P(16.6, -9.0))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(cheek)
    eye_ = shape(f"Bead{k}", brow, [near(brow, P(10.4, -6.0)), P(13.4, -9.8), P(13.6, -14.0), P(10.4, -17.0), P(6.8, -14.6), P(7.2, -10.0), near(brow, P(8.6, -5.8))], (2.2, 1.8), 1.5, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 10.3, -12.6, 1.6, a, (1.9, 1.9), step=0.9))
    muzzle = shape(f"Dome{k}", core, [P(0.4, -14.6), P(2.4, -15.0), P(4.0, -20.0), P(5.0, -25.0), P(3.0, -28.4), P(0.4, -28.6)], (2.2, 1.8), 1.8, sway=BOB)
    limbs.append(muzzle)
    nose = shape(f"Nose{k}", core, [P(0.4, -30.4), P(2.4, -30.4), P(1.8, -32.6), P(0.4, -33.4)], (2.4, 2.0), 1.4, sway=BOB)
    limbs.append(nose)
    chest = shape(f"Side{k}", core, [P(0.5, -37.4), P(6.0, -36.0), P(13.0, -31.6), P(20.0, -38.0), P(19.0, -44.0), P(23.0, -51.0), P(20.0, -56.0), P(21.0, -63.0), P(13.0, -66.0), P(6.0, -71.0), P(0.5, -70.0)], (2.0, 1.6), 2.8)
    limbs.append(chest)
    leg = rimmed(f"Fore{k}", f"Side{k}", [near(chest, P(17.0, -64.4)), P(16.4, -76.0), P(16.0, -88.0), P(18.0, -98.0), P(7.0, -98.0), P(8.0, -88.0), P(7.0, -78.0), near(chest, P(7.0, -70.2))], 0.6, 2.8, None)
    prisms += K.plates(cheek, (0.14, 0.26), (0.6, 1.6, 3.2)) + K.plates(chest, (0.28, 0.40, 0.52), (0.6, 1.8, 3.6)) + K.plates(leg, (0.34,), (0.6, 1.6, 3.2))
for k in range(N):
    for part in (f"Pad{k}", f"Cheek{k}", f"Bead{k}", f"Dome{k}", f"Nose{k}", f"Side{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "Nose{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "both ears turn down to the ground.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "fifty small teeth.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a million termites.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "more ear.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Otocyon",
    "premise": "A small masked fox underneath two very large ears. It is listening to a beetle, which is under the ground and thinks it is safe.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 26.8,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Otocyon megalotis (bat-eared fox)", "kept": ["huge dark ears", "a dark mask", "black legs"],
              "changed": ["the heart on its brow", "one fox made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 7.4, "speed_ease": 0.6, "feel": "Trots, stops dead, listens, digs."},
}
