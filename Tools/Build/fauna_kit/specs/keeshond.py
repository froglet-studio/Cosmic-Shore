"""The Keeshond: it is only looking over its spectacles.

THE REAL ANIMAL (Canis familiaris, the keeshond): the barge dog of the Dutch canals, silver and black, with a ruff like a lion's
and pale rings round its eyes joined by a dark line to the ears, exactly like a pair of glasses. It kept watch on deck and was no
trouble to anybody. In 1787 the wrong party in a revolution took it for its mascot, the other side won, and for a hundred years
nobody in a town would be seen with one. The bargemen kept theirs.

THE HYPERSEA'S: N = 2, one dog from in front, on watch: two small pointed ears over an enormous ruff, a pale
face in a dark ring, a dark muzzle with a button nose and an open smile, and small paws under all of it.

PRISMS: 1 on each ear side (2) + 3 round each side of the ruff (6) + 1 on each side below (2) + 1 on each paw (2) + 1 sting = 13.
MOTION (science): the whole ruff follows the head, a little late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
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


FUR = {"dir": [0, 1, 0], "amp": 1.8, "waves": 0.5, "pow": 1.4}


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
    pts = []
    import math as m
    for j in range(22):          # a globe of tufts
        w = m.radians(12 + 7.8 * j)
        R = 30.4 if j % 2 else 27.4
        pts.append(P(max(0.5, R * m.sin(w)), -29.0 + R * m.cos(w) * 1.04 + (0.0 if j % 2 else -0.6)))
    ruff = rib(f"Side{k}", None, [P(0.3, 1.8)] + pts[1:], (1.9, 1.5), 2.0, sway=FUR)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.4), P(6.0, -5.6), P(13.0, -9.6), P(17.4, -17.0), P(16.4, -26.0), P(11.0, -34.0), P(8.4, -41.0), P(5.0, -45.0), P(0.5, -46.0)], (1.7, 1.4), 2.4, sway=BOB)
    limbs += [ruff, mask]
    membranes.append(K.web(ruff, mask, 3, every=2.6))
    ear = shape(f"Horn{k}", ruff, [near(ruff, P(4.6, 1.0)), P(6.6, 5.0), P(9.8, 9.6), P(11.6, 4.6), near(ruff, P(12.0, -1.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    face = shape(f"Dome{k}", core, [P(0.4, -8.6), P(7.0, -9.0), P(13.0, -13.4), P(15.0, -19.0), P(13.4, -26.0), P(8.0, -31.0), P(5.8, -29.0), P(4.6, -23.0), P(0.4, -20.4)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(face)
    limbs.append(ring(f"Lamp{k}", face, 7.8, -17.0, 1.3, a, (1.7, 1.7), step=1.0))
    nose = shape(f"Nose{k}", core, [P(0.4, -22.4), P(3.2, -23.2), P(3.0, -26.0), P(0.4, -27.8)], (3.0, 2.4), 1.6, sway=BOB)
    limbs.append(nose)
    lip = rib(f"Lip{k}", f"Dome{k}", [near(face, P(7.4, -30.6)), P(6.0, -34.0), P(3.0, -34.6), P(0.6, -31.4)], (3.0, 2.4), 1.8, sway=BOB)          # the smile
    limbs.append(lip)
    tongue = shape(f"Drop{k}", core, [P(0.4, -33.6), P(2.8, -36.0), P(3.2, -40.6), P(0.4, -43.4)], (2.6, 2.0), 1.8, sway=BOB)
    limbs.append(tongue)
    paw = shape(f"Fore{k}", ruff, [near(ruff, P(4.0, -58.6)), P(4.0, -64.0), P(3.4, -67.0), P(7.6, -69.0), P(11.6, -67.0), P(10.4, -63.0), near(ruff, P(11.4, -56.0))], (2.0, 1.6), 2.4)
    limbs.append(paw)
    prisms += K.plates(ruff, (0.34, 0.46, 0.58, 0.70, 0.82), (0.6, 2.0, 3.6)) + K.plates(paw, (0.40,), (0.6, 1.8, 3.2))
for k in range(N):
    for part in (f"Horn{k}", f"Dome{k}", f"Nose{k}", f"Drop{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Drop{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one bark.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two barks.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "even more hair.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "it is off.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Keeshond",
    "premise": "A dog with a ruff as big as itself and pale rings round its eyes, like somebody looking up from a newspaper. It is watching the boat for you.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (keeshond)", "kept": ["an enormous ruff", "pale spectacles", "a dark muzzle"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.8, "feel": "Trots round the deck. Trots round again."},
}
