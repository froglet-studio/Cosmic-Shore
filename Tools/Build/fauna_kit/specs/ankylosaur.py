"""Ankylosaur: the walking fortress, a wide low oval studded in rows, a fringe of side spikes and a club on a stiff rod.

THE REAL ANIMAL (Ankylosaurus): seen from above, a wedge of a face with a point at each corner, a body nearly as wide as it is long under rows of bony studs, big
triangular spikes along each edge, short limbs, and a tail that is a stiff handle for a double-lobed club.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 4 spikes along each edge (8) + 2 studs down each inner row (4) + 1 on each lobe of the club (2) + 1 sting = 15.
MOTION (science): the body does nothing at all; the club swings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
SWING = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.3, "pow": 1.8}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(1.8, 1.0), design="core", step=3.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0], [0, 0, -LONG - 36.0]], girth=(1.0, 0.5), design="spar", step=3.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -3.0), P(5.0, -5.0), P(9.4, -7.4), P(6.4, -0.6), P(4.4, 5.0), P(2.6, 8.6), P(0.3, 9.4)], girth=(1.1, 0.6), design="rib", section=2, step=2.2)
    edge = [P(0.6, -6.0), P(9.0, -8.6)]
    for j in range(5):                                                                           # the edge: five broad triangles, the middle one longest
        w = 15.0 + 5.0 * math.sin(math.pi * (j + 0.7) / 5.4)
        z = -11.0 - 7.4 * j
        edge += [P(w, z), P(w + 7.6, z - 5.6), P(w + 0.4, z - 5.0)]
    side = K.grown(f"Side{k}", "Core", edge + [P(9.0, -LONG + 1.0), P(0.6, -LONG - 1.0)], girth=(1.0, 0.7), design="rib", section=2, step=2.4)
    row = K.grown(f"Row{k}", "Core", [P(0.6, -9.0), P(8.0, -13.0), P(11.6, -24.0), P(11.0, -36.0), P(6.0, -46.0), P(0.6, -LONG + 0.6)], girth=(0.9, 0.6), design="rib", section=2, step=3.2)
    dome = K.grown(f"Dome{k}", "Core", [Q(0.6, -8.0), Q(8.0, -16.0), Q(9.6, -30.0), Q(6.0, -44.0), Q(0.6, -LONG)], girth=(0.8, 0.5), design="rib", section=2, step=4.0)
    limbs += [face, side, row, dome]
    membranes.append(K.web(side, row, 3))
    prisms += K.plates(side, (0.24, 0.40, 0.56, 0.72), (0.7, 2.4, 3.8)) + K.plates(row, (0.34, 0.62), (0.7, 2.4, 4.0))
    for s, z in enumerate((-14.0, -43.0)):
        way = 5.0 if s == 0 else -4.0
        out = K.grown(f"Pillar{k}_{s}", "Core", [P(0.6, z), P(14.0, z + 0.6 * way), P(22.0, z + 1.6 * way), P(26.0, z + 2.8 * way)], girth=(1.0, 0.6), design="rib", section=2, step=3.4)
        rear = K.grown(f"Post{k}_{s}", "Core", [P(0.6, z - 4.0), P(14.0, z - 4.4 + 0.4 * way), P(25.0, z - 4.0 + 1.3 * way), P(29.4, z - 2.4 + 2.4 * way)], girth=(1.0, 0.6), design="rib", section=2, step=3.4)
        limbs += [out, rear]
        membranes.append(K.web(out, rear, 3))
    stem = K.grown(f"Haft{k}", "Core", [P(0.6, -LONG + 1.0), P(4.6, -LONG - 6.0), P(2.6, -LONG - 16.0), P(2.0, -LONG - 26.0)], girth=(0.8, 0.5), design="rib", section=2, step=3.2, sway=SWING)
    club = K.grown(f"Club{k}", f"Haft{k}", [K.along(stem, 1.0)[0], P(6.6, -LONG - 25.6), P(9.4, -LONG - 31.0), P(6.8, -LONG - 37.4), P(1.0, -LONG - 39.0)], girth=(1.5, 1.0), design="rib", section=2, step=2.4, sway=SWING)
    limbs += [stem, club]
    prisms += K.plates(club, (0.45,), (0.8, 2.6, 4.0))
membranes += [K.web("Face0", "Face1", 4), K.web("Row0", "Row1", 5), K.web("Haft0", "Haft1", 2), K.web("Club0", "Club1", 4)]
prisms.append(K.sting(tail, -LONG - 35.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the swing before you hear it.", grow=[("stream", "Club{k}", 0.5, (1.0, 0.0, -0.6), 18.0)]),
    "Charge": K.form(limbs, N, "nowhere to bite.", grow=[("blade", "Pillar{k}_0", 0.95, (1.0, 0.0, 0.4), 7.0)], thorns=["Side{k}"], bare=["Row{k}", "Dome{k}", "Post{k}_0", "Post{k}_1", "Haft{k}"]),
    "Mass": K.form(limbs, N, "a hill that has decided to stay.", grow=[("prop", "Pillar{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "alone, and content with it.", grow=[("thread", "Pillar{k}_0", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}
SPEC = {
    "species": "Ankylosaur",
    "premise": "A walking fortress grown round its crystal: a wide studded oval fringed with spikes, and a club on a stiff rod behind. It is for the comfort of armour: nothing hurries it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ankylosaurus magniventris", "kept": ["the wide low body", "rows of studs", "side spikes", "horns at the corners of the face", "the tail club"],
              "changed": ["studs on both faces: no up", "the club carries a sting"], "vessel": "no hull is an ankylosaur"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 2.6,
                   "feel": "Slow, wide and stubborn. Turn away from trouble and let the club answer it."},
}
