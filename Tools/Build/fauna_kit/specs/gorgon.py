"""The Gorgon (the small basket star; "Basket Star" is the colony): five arms that fork, and fork, and fork, until the ends are lace.

THE REAL ANIMAL (Gorgonocephalus): a small five-sided disc; each arm splits in two again and again, and every tip curls. It opens at night into a
bowl facing the current and closes on whatever drifts in.
THE HYPERSEA'S: N = 5, a bowl that opens forward around the crystal, so what it catches is brought to its heart.

PRISMS: 1 at each arm's root (5) + 1 on each second fork (10) + 1 sting = 16.
MOTION (science): the bowl breathes open and shut, and the curl runs outward along the forks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
STEP = math.pi / N
pith = K.grown("Pith", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -36.0]], girth=(1.8, 0.3), design="core", step=3.6)
limbs, membranes, prisms = [], [], []


def sway(depth, side):
    return {"dir": "radial", "amp": 1.6 + 1.1 * depth, "waves": 0.35, "phase": -0.7 * depth + 0.3 * side}


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, da=0.0, a=a: K.polar(r, a + da * STEP, z)
    disc = K.grown(f"Disc{k}", None, [P(1.6, -2.4), P(5.0, -9.0), P(10.0, -15.0), P(9.2, -15.0, 1.0), P(10.0, -15.0, 2.0)], girth=(0.9, 0.7), design="rib", section=2, step=2.8)
    arm = K.grown(f"Arm{k}", None, [P(1.6, -2.4), P(7.0, -13.0), P(15.0, -22.0), P(24.0, -23.0)], girth=(2.2, 1.6), design="core", section=2, step=3.0, sway=sway(0, 0))
    limbs += [disc, arm]
    prisms += K.plates(arm, (0.62,), (0.7, 3.0, 5.0))
    for s in (-1, 1):
        one = K.grown(f"Fork{k}_{s}", f"Arm{k}", [K.along(arm, 0.97)[0], P(31.0, -20.4, 0.22 * s), P(38.0, -15.6, 0.40 * s)], girth=(1.5, 1.0), design="spar", section=2, step=3.2, sway=sway(1, s))
        limbs.append(one)
        prisms += K.plates(one, (0.55,), (0.6, 2.2, 4.6))
        for u in (-1, 1):
            mid = 0.40 * s + 0.14 * u
            two = K.grown(f"Twig{k}_{s}_{u}", f"Fork{k}_{s}", [K.along(one, 0.97)[0], P(44.0, -10.4, mid), P(48.5, -4.4, 0.40 * s + 0.21 * u)] + [P(rr, z, 0.40 * s + 0.21 * u + d * u) for rr, z, d in ((51.0, 0.6, 0.07), (50.0, 5.4, 0.12), (45.5, 7.0, 0.13), (44.5, 3.4, 0.10))], girth=(0.9, 0.6), design="spar", section=2, step=5.0, sway=sway(2, s))
            limbs.append(two)
            for v in (-u,):                                                                      # one end of the last fork is the twig itself, curling on
                end = 0.40 * s + 0.21 * u
                limbs.append(K.grown(f"Curl{k}_{s}_{u}_{v}", f"Twig{k}_{s}_{u}", [K.along(two, 0.42)[0], P(51.0, 0.6, end + 0.07 * v), P(50.0, 5.4, end + 0.12 * v), P(45.5, 7.0, end + 0.13 * v), P(44.5, 3.4, end + 0.10 * v)],
                                     girth=(0.5, 0.15), design="whip", section=2, step=6.0, sway=sway(3, s)))
membranes += [K.web(f"Disc{k}", f"Disc{(k + 1) % N}", 2) for k in range(N)]
prisms.append(K.sting(pith, -35.6, 6.0))
ENDS = [f"Curl{{k}}_{s}_{u}_{v}" for s in (-1, 1) for u in (-1, 1) for v in (-u,)]
TWIGS = [f"Twig{{k}}_{s}_{u}" for s in (-1, 1) for u in (-1, 1)]
FORMS = {                                                # what a form adds hangs from the disc: a third limb on an arm would make the game whip the body
    "Time": K.form(limbs, N, "the closing bowl, trailing ribbons.", grow=[("stream", "Disc{k}", 0.4, (0.7, 0.0, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "every fork a hook.", grow=[("blade", "Disc{k}", 0.4, (0.8, 0.0, -0.9), 22.0)], bare=["Disc{k}"] + ENDS + TWIGS),
    "Mass": K.form(limbs, N, "the knot: arms braced from below.", grow=[("prop", "Disc{k}", 0.4, (0.6, 0.0, -1.0), 12.0)], bare=ENDS),
    "Space": K.form(limbs, N, "a net for starlight.", grow=[("thread", "Disc{k}", 0.4, (0.8, 0.0, -1.0), 44.0)]),
}
SPEC = {
    "species": "Gorgon",
    "premise": "Five arms that fork and fork until the ends are lace. It opens like a bowl and closes on whatever drifts in.",
    "role": "predator", "symmetry": N, "lead": 8.0, "sway_hz": 0.35, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Gorgonocephalus (the basket stars)", "kept": ["arms that fork again and again", "curled tips", "a small five-sided disc", "the bowl"],
              "changed": ["it swims free, bowl first"], "vessel": "no hull branches"},
    "spindles": [pith] + limbs, "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 46.0, "attack": "lunge", "turn_rate": 4.0, "feel": "Open wide, drift, close."},
}
