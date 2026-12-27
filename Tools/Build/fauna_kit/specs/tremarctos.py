"""The Tremarctos: it has left its glasses on.

THE REAL ANIMAL (Tremarctos ornatus): the spectacled bear of the Andes, the only bear in South America. It is black, with pale
rings round its eyes and a pale bib, and no two have the same pair. It builds a platform of broken branches high in a tree and
sits on it, eating, for days.

THE HYPERSEA'S: N = 2, one bear from in front, sitting: a dark face with a bright ring round each eye, joined over the nose, a
bright muzzle, a bright bib, and both paws on its knees.

PRISMS: 1 on each cheek (2) + 2 on each arm (4) + 2 on each side (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it looks at you over them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(9.0, 1.6), P(18.0, -3.0), P(23.6, -12.0), P(24.0, -22.0), P(19.0, -32.0), P(11.0, -38.0), P(0.5, -39.6)], (2.0, 1.7), 3.0, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -2.2), P(7.0, -3.4), P(14.0, -6.6), P(18.6, -13.4), P(18.8, -21.4), P(15.0, -28.6), P(9.6, -33.8), P(0.5, -35.6)], (1.7, 1.4), 3.0, sway=BOB)          # the fur at its edge; the face inside is dark
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=3.0))
    limbs.append(shape(f"Ear{k}", head, [P(15.0, -1.0), P(17.0, 4.4), P(22.0, 5.6), P(25.6, 1.6), P(24.6, -4.4), P(21.6, -7.6)], (1.7, 1.4), 2.2))
    disc = [P(9.4 - 6.8 * math.cos(th), -13.4 + 6.8 * math.sin(th)) for th in (0.24, 0.85, 1.5, 2.2, 2.9, 3.6, 4.3, 5.0, 5.6, 6.04)]
    limbs.append(shape(f"Rim{k}", core, [P(0.5, -11.0)] + disc + [P(0.5, -14.0)], (1.8, 1.5), 2.6))          # the glasses, and the bridge over the nose
    limbs.append(ring(f"Lamp{k}", limbs[-1], 9.4, -13.4, 2.4, a, (1.7, 1.7)))
    limbs.append(shape(f"Muzzle{k}", core, [P(0.5, -26.6), P(4.2, -25.4), P(5.2, -21.6), P(9.4, -23.0), P(10.6, -28.0), P(8.0, -32.4), P(0.5, -33.6)], (1.7, 1.4), 2.2))
    limbs.append(shape(f"Nose{k}", core, [P(0.5, -20.4), P(3.6, -20.6), P(3.4, -23.2), P(0.5, -25.2)], (2.0, 1.7), 1.6))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -42.0)), P(12.0, -42.0), P(20.0, -48.0), P(24.0, -60.0), P(26.0, -74.0), P(20.0, -85.0), P(0.5, -87.0)], (2.0, 1.6), 3.4)
    vest = rib(f"Vest{k}", "Core", [near(core, P(0.0, -58.0)), P(5.0, -57.0), P(9.4, -52.0), P(12.0, -46.6), P(15.6, -51.0), P(14.0, -60.0), P(7.6, -68.0), P(0.5, -71.0)], (1.7, 1.4), 2.6)          # the bib
    limbs += [side, vest, shape(f"Bib{k}", core, [P(0.5, -61.0), P(5.6, -59.6), P(9.8, -55.4), P(12.0, -50.6), P(12.6, -58.6), P(7.0, -65.0), P(0.5, -67.6)], (1.7, 1.4), 2.6)]
    arm = shape(f"Reach{k}", side, [P(17.0, -45.0), P(26.0, -48.0), P(33.0, -58.0), P(37.0, -70.0), P(36.0, -79.0), P(28.0, -79.6), P(28.0, -70.0), P(24.6, -61.0), P(20.0, -54.0)], (1.8, 1.4), 3.0)
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    leg = shape(f"Stride{k}", side, [P(9.0, -83.0), P(20.0, -80.0), P(31.0, -84.0), P(39.0, -91.0), P(39.0, -99.0), P(31.0, -102.0), P(22.0, -98.0), P(12.0, -94.0)], (1.8, 1.4), 3.0)
    limbs.append(leg)
    K.splay(leg, a, 6.0)
    prisms += K.plates(head, (0.60,), (0.6, 2.0, 4.0)) + K.plates(arm, (0.18, 0.36), (0.6, 2.0, 4.0)) + K.plates(side, (0.52, 0.68), (0.6, 2.0, 4.2)) + K.plates(leg, (0.34,), (0.6, 2.0, 4.2))
for k in range(N):
    membranes.append(K.web(f"Side{k}", f"Vest{k}", 4, every=3.2))
    for part in [f"Ear{k}", f"Muzzle{k}", f"Nose{k}", f"Rim{k}", f"Bib{k}", f"Reach{k}", f"Stride{k}"]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebSide{k}Vest{k}"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Rim{k}", "Ear{k}", "Vest{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it looks at you over them.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "claws, on its knees.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly bromeliad.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer reach.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Tremarctos",
    "premise": "A black bear sitting down with a bright ring round each eye, exactly like a pair of glasses, and a bib. It would like you to come to the point.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 7.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tremarctos ornatus (spectacled bear)", "kept": ["bright rings round the eyes like glasses", "a bright bib", "it sits up to eat"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 2.2, "feel": "Ambles, sits, considers."},
}
