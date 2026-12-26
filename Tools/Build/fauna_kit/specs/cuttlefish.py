"""The Cuttlefish: a soft oval with a frill that never stops, and a face made of arms.

THE REAL ANIMAL (Sepia): a broad oval mantle with a rippling fin round its whole edge, two large eyes at the sides of a short head, eight short
arms held together in a point, and two long tentacles that shoot out between them.
THE HYPERSEA'S: N = 2, seen from above. The arms lead the crystal and the frill does the swimming.

PRISMS: 5 down the core + 3 on each edge of the mantle (6) + 1 in each eye (2) + 1 on each club (2) + 1 sting = 16.
MOTION (science): a wave runs down the frill on both sides; the body hardly stirs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 74.0
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(2.0, 0.8), design="core", step=3.6)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 17.0]], girth=(0.6, 0.15), design="spar", step=4.0)
limbs, membranes, prisms = [], [], []


def wide(t):
    """Half the mantle's width, a share t of the way from its collar to its point."""
    return 1.4 + 18.6 * math.sin(math.pi * (0.17 + 0.83 * t)) ** 0.72


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(8.6, -14.0), P(12.0, -9.0), P(8.4, -3.0), P(4.6, 1.6), P(0.5, 3.4)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    lens = K.grown(f"Lens{k}", f"Face{k}", [K.along(face, 0.42)[0], P(13.6, -12.0), P(16.0, -8.6), P(14.0, -5.0), P(10.0, -5.4)], girth=(1.4, 0.9), design="rib", section=2, step=2.6)
    limbs += [face, lens]
    membranes.append(K.web(face, lens, 2))
    prisms += K.plates(lens, (0.45,), (0.7, 2.6, 3.8))
    for j in range(3):                                                                           # the arms: short, held together in a point, tips turned out
        r = 0.4 + 1.9 * j
        limbs.append(K.grown(f"Reach{k}_{j}", f"Face{k}", [K.along(face, 0.97 - 0.08 * j)[0], P(r + 1.6, 7.0 - 0.6 * j), P(r + 0.6, 15.0 - 1.4 * j), P(r + 2.6 + 0.9 * j, 21.5 - 2.4 * j)], girth=(1.5, 0.2), design="spar", section=2, step=3.2,
                             sway={"dir": "radial", "amp": 1.2, "waves": 0.4, "phase": 0.6 * j}))
    club = K.grown(f"Cast{k}", f"Face{k}", [K.along(face, 0.56)[0], P(17.0, 1.0), P(20.6, 11.0), P(17.6, 21.0)], girth=(0.7, 1.6), design="spar", section=2, step=3.4, sway={"dir": "radial", "amp": 1.8, "waves": 0.4})
    limbs.append(club)
    collar = -15.0
    edge = K.grown(f"Edge{k}", "Core", [P(0.8, collar)] + [P(wide(t), collar - (LONG - 15.6) * t) for t in (0.02, 0.18, 0.36, 0.54, 0.72, 0.88, 1.0)], girth=(1.0, 0.5), design="rib", section=2, step=3.4)
    frill = []
    for i in range(23):                                                                          # the frill: out and in as it runs down the edge, and up and down with it
        t = 0.03 + 0.95 * i / 22
        ripple = math.sin(i * math.pi / 2)
        frill.append(K.lifted(wide(t) + 5.6 * math.sin(math.pi * min(1.0, t * 1.02)) ** 0.35 + 1.0 * abs(ripple), a, collar - (LONG - 15.6) * t, 2.6 * ripple))
    hem = K.grown(f"Hem{k}", "Core", [P(0.8, collar + 0.4), P(12.0, collar + 0.2)] + frill, girth=(0.7, 0.4), design="rib", section=2, step=3.6, sway={"dir": [0, 1, 0], "amp": 2.2, "waves": 2.6})
    keel = K.grown(f"Keel{k}", "Core", [Q(0.8, collar), Q(7.0, -24.0), Q(8.4, -42.0), Q(5.4, -60.0), Q(0.8, -LONG + 0.5)], girth=(0.7, 0.4), design="rib", section=2, step=4.0)
    bone = K.grown(f"Stripe{k}", "Core", [P(0.8, -18.0), P(8.0, -26.0), P(10.0, -42.0), P(7.0, -58.0), P(1.0, -LONG + 4.0)], girth=(0.5, 0.3), design="rib", section=2, step=4.4)
    limbs += [edge, hem, keel, bone]
    membranes += [K.web(edge, hem, 3), K.web(edge, bone, 3)]
    prisms += K.plates(edge, (0.36, 0.56, 0.76), (0.6, 2.6, 5.2))
    prisms += K.plates(club, (0.07,), (0.6, 2.0, 3.6))
membranes += [K.web("Face0", "Face1", 3), K.web("Stripe0", "Stripe1", 3)]
prisms += K.plates(core, (0.28, 0.42, 0.56, 0.70, 0.84), (0.7, 5.0, 5.4))
prisms.append(K.sting(pith, -LONG - 16.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "already gone: ribbons off the frill.", grow=[("stream", "Edge{k}", 0.9, (0.7, 0.0, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "a storm crossing its skin.", grow=[("blade", "Edge{k}", 0.3, (1.0, 0.2, 0.3), 20.0)], thorns=["Edge{k}"], bare=["Keel{k}", "Stripe{k}", "Reach{k}_0", "Reach{k}_1", "Reach{k}_2"]),
    "Mass": K.form(limbs, N, "the old one: arms like roots.", grow=[("prop", "Edge{k}", 0.5, (1.0, 0.0, 0.0), 12.0)]),
    "Space": K.form(limbs, N, "tentacles for the far side.", grow=[("thread", "Cast{k}", 0.96, (0.6, 0.0, 1.0), 44.0)]),
}
SPEC = {
    "species": "Cuttlefish",
    "premise": "A soft oval with a frill that never stops, and a face made of arms. It is deciding what to look like.",
    "role": "predator", "symmetry": N, "lead": 22.0, "sway_hz": 0.8, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Sepia (the cuttlefishes)", "kept": ["the broad oval mantle", "a rippling frill round its whole edge", "arms held in a point", "two long casting tentacles"],
              "changed": ["finned on both faces alike"], "vessel": "no hull is frilled"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "feel": "Hover, change your mind, take it."},
}
