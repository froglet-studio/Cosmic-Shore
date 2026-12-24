"""The Ladybird: two spotted half shells, thrown open, and wings too big for them.

THE REAL ANIMAL (Coccinella, taking off): a round spotted dome that splits down the middle and swings up and out, two long clear wings folded out from
under it, a small dark neck plate with a pale patch each side, short feelers and six short limbs.
THE HYPERSEA'S: N = 2, seen from above, always just leaving.

PRISMS: 4 down the core + 4 spots on each half shell (8) + 1 on each wing (2) + 1 sting = 15.
MOTION (science): the wings beat fast behind; the half shells hold still, open.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 48.0
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(2.0, 1.0), design="core", step=3.2)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.15), design="spar", step=4.0)
limbs, membranes, prisms = [], [], []
BEAT = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.25}
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.24, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.2, -2.6), P(7.0, -4.0), P(7.4, 1.0), P(4.6, 5.4), P(0.4, 6.6)], girth=(1.0, 0.7), design="rib", section=2, step=2.8)
    feeler = K.grown(f"Feeler{k}", f"Face{k}", [K.along(face, 0.68)[0], P(9.0, 8.0), P(12.6, 9.8)], girth=(1.0, 1.0), design="spar", section=2, step=2.8)
    neck = K.grown(f"Neck{k}", "Core", [P(0.8, -5.6), P(11.0, -5.6), P(15.6, -9.0), P(15.0, -14.0), P(0.8, -15.4)], girth=(1.2, 0.8), design="rib", section=2, step=3.0)
    belly = K.grown(f"Side{k}", "Core", [P(0.8, -16.4), P(12.0, -17.4), P(17.0, -26.0), P(16.0, -36.0), P(9.0, -44.6), P(0.8, -LONG + 0.6)], girth=(1.0, 0.7), design="rib", section=2, step=3.4)
    limbs += [face, feeler, neck, belly]
    outer = K.grown(f"Case{k}", "Core", [P(0.8, -15.8), U(13.0, -10.0), U(27.0, -8.0), U(39.0, -14.0), U(45.0, -25.0), U(45.0, -36.0)], girth=(1.5, 0.8), design="rib", section=2, step=3.2)
    under = K.grown(f"Seam{k}", "Core", [P(0.8, -17.2), U(12.0, -18.0), U(22.0, -24.0), U(31.0, -32.0), U(39.0, -37.0), U(45.0, -36.0)], girth=(1.0, 0.7), design="rib", section=2, step=3.6)
    limbs += [outer, under]
    membranes.append(K.web(outer, under, 5))
    spots = [((20.0, -14.6), 2.9), ((30.0, -17.0), 3.3), ((38.4, -24.0), 3.0), ((30.0, -26.4), 2.6)]
    for j, ((r, z), w) in enumerate(spots):                                                      # the spots are health, set in the shell itself
        at = U(r, z)
        ring = [U(r + w * math.cos(q * math.tau / 6 + 0.3), z + w * math.sin(q * math.tau / 6 + 0.3)) for q in range(7)]
        near, best = None, 9e9
        for limb in (outer, under):
            for i in range(41):
                p = K.along(limb, i / 40)[0]
                m = sum((p[c] - at[c]) ** 2 for c in range(3))
                if m < best:
                    best, near, host = m, p, limb["name"]
        limbs.append(K.grown(f"Spot{k}_{j}", host, [near] + ring, girth=(0.9, 0.9), design="rib", section=2, step=2.8))
        prisms += K.plates(limbs[-1], (0.62,), (0.6, 2.4, 3.4))
    lead = K.grown(f"Vane{k}", "Core", [P(0.8, -21.0), U(16.0, -27.0, 0.06), U(38.0, -41.0, 0.06), U(56.0, -58.0, 0.06), U(62.0, -70.0, 0.06)], girth=(1.6, 0.3), design="rib", section=2, step=4.0, sway=BEAT)
    trail = K.grown(f"Edge{k}", "Core", [P(0.8, -33.0), U(11.0, -41.0, 0.06), U(27.0, -60.0, 0.06), U(46.0, -74.0, 0.06), U(62.0, -70.0, 0.06)], girth=(0.8, 0.3), design="rib", section=2, step=5.0, sway=BEAT)
    vein = K.grown(f"Vein{k}", "Core", [P(0.8, -27.0), U(14.0, -34.0, 0.06), U(34.0, -53.0, 0.06), U(52.0, -68.0, 0.06)], girth=(0.7, 0.3), design="rib", section=2, step=5.0, sway=BEAT)
    limbs += [lead, trail, vein]
    membranes.append(K.web(lead, trail, 4))
    prisms += K.plates(lead, (0.52,), (0.6, 2.4, 6.0))
    for j, pts in enumerate((((14.0, -3.4), (20.0, 4.0)), ((13.0, -32.0), (19.0, -40.0)))):
        z0 = (-6.4, -30.0)[j]
        limbs.append(K.grown(f"Stride{k}_{j}", "Core", [P(0.8, z0)] + [U(*q, -0.2) for q in pts], girth=(1.6, 0.4), design="spar", section=2, step=3.4))
membranes += [K.web("Face0", "Face1", 3), K.web("Neck0", "Neck1", 3), K.web("Side0", "Side1", 3)]
prisms += K.plates(core, (0.22, 0.44, 0.66, 0.86), (0.7, 4.4, 4.8))
prisms.append(K.sting(pith, -LONG - 25.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "away home: ribbons off the wing tips.", grow=[("stream", "Vane{k}", 0.97, (0.5, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the colour that means do not.", grow=[("blade", "Neck{k}", 0.4, (1.0, 0.0, 0.3), 12.0)], thorns=["Case{k}"], bare=["Seam{k}", "Edge{k}", "Vein{k}", "Side{k}"] + [f"Spot{{k}}_{j}" for j in range(4)]),
    "Mass": K.form(limbs, N, "a boulder with spots.", grow=[("prop", "Neck{k}", 0.4, (1.0, 0.0, 0.3), 8.0)]),
    "Space": K.form(limbs, N, "somewhere over the hill.", grow=[("thread", "Feeler{k}", 0.96, (0.8, 0.0, 0.8), 42.0)]),
}
SPEC = {
    "species": "Ladybird",
    "premise": "Two spotted half shells, thrown open, and wings too big for them. It is always just leaving.",
    "role": "predator", "symmetry": N, "lead": 12.0, "sway_hz": 1.4, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Coccinella (the ladybirds)", "kept": ["a spotted dome that splits down the middle", "long wings folded out from under it", "a small neck plate", "short feelers"],
              "changed": ["four limbs, not six"], "vessel": "no hull opens its shell"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "feel": "Bumble. Bounce. Leave."},
}
