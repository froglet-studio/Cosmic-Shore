"""The Dobsonfly: two long curved tusks that cross in front of a small square face, and behind it four enormous veined wings laid back over one another, far longer than the body they hide.

THE REAL ANIMAL (Corydalus cornutus): the tusks are for show, too long to bite with, and it lives a few nights beside the river it grew up in.
THE HYPERSEA'S: N = 2, seen from above. The StagBeetle's jaws are short and branched on a hard case; these are bare hooks before a cloak of net.

PRISMS: 1 on the collar, 3 on the front wing and 1 on the back wing a side, + 1 sting = 11.
MOTION (science): slow, clumsy, fluttering beats of four wings that never quite agree.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 48.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -33.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.5          # the whole animal sits this far back, so that the tusks may be long
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.09 * r)
    face = rib(f"Block{k}", None, [[0, 0, -1.8], P(0.3, 5.6), P(4.0, 5.6), P(6.6, 3.0), P(7.0, -1.6), P(4.4, -4.0), P(0.4, -4.2)], (1.5, 1.2), 1.5)
    tusk = rib(f"Tusk{k}", f"Block{k}", [K.along(face, 0.40)[0], P(5.8, 9.4), P(6.2, 14.0), P(3.8, 19.0), P(-1.2, 22.4), P(2.6, 18.2), P(4.8, 14.0), P(4.2, 9.8), K.along(face, 0.33)[0]], (1.5, 1.0), 1.8, sway=FORE)
    lamp = rib(f"Lamp{k}", f"Block{k}", [K.along(face, 0.62)[0]] + [P(*q) for q in loop(6.6, 1.2, 1.1, 1.2, 7)], (1.4, 1.3), 0.8)
    feel = rib(f"Feeler{k}", f"Block{k}", [K.along(face, 0.52)[0], P(9.4, 7.0), P(15.0, 9.6), P(21.0, 9.4)], (1.0, 0.4), 2.2, sway=FORE)
    neck = rib(f"Collar{k}", "Core", [P(0.4, -4.4), P(4.0, -4.6), P(4.4, -8.0), P(3.6, -11.4), P(0.4, -11.8)], (1.4, 1.1), 1.6)
    limbs += [face, tusk, lamp, feel, neck]
    limbs += K.leg(f"Fore{k}", neck, 0.42, [(9.0, -4.8), (13.4, -1.4), (15.6, 1.6)], a, wide=1.0, sway=FORE)
    limbs += K.leg(f"Mid{k}", neck, 0.62, [(10.4, -11.0), (15.4, -13.6), (18.6, -18.0)], a, wide=1.0, sway=HIND)
    vane = rib(f"Vane{k}", "Core", [P(0.6, -12.0), U(5.0, -12.0), U(10.6, -16.0), U(15.0, -24.0), U(17.4, -35.0), U(17.6, -46.0), U(14.6, -54.6), U(9.6, -57.4), U(5.0, -52.0), U(2.0, -40.0), U(1.0, -26.0), P(0.6, -15.0)], (1.4, 0.9), 2.6, sway=FLAP)
    limbs.append(vane)
    veins = []
    for j, pts in enumerate((((8.6, -21.0), (13.4, -33.0), (14.4, -52.4)), ((5.6, -22.0), (9.4, -35.0), (10.8, -55.0)), ((3.2, -23.0), (5.4, -36.0), (7.2, -52.4)))):
        veins.append(rib(f"Vein{k}_{j}", "Core", [P(0.6, -12.8 - 0.6 * j)] + [U(*q) for q in pts], (0.9, 0.6), 3.0, sway=FLAP))
    limbs += veins
    for j in range(5):          # cross veins: the net
        s = 0.34 + 0.13 * j
        limbs.append(rib(f"Net{k}_{j}", f"Vein{k}_0", [K.along(v, s)[0] for v in veins], (0.7, 0.6), 2.6, sway=FLAP))
    under = rib(f"Under{k}", "Core", [P(0.6, -17.0), U(14.0, -26.0), U(22.4, -36.0), U(25.0, -46.0), U(21.0, -52.0), U(13.0, -46.0), P(0.6, -21.0)], (1.1, 0.8), 2.8, sway=dict(FLAP, phase=1.6))
    limbs.append(under)
    body = rib(f"Case{k}", "Core", [P(0.4, -12.6), P(3.0, -14.6), P(3.0, -24.0), P(2.2, -31.0), P(0.6, -LONG + S)], (1.1, 0.9), 2.0)
    limbs.append(body)
    prisms += K.plates(neck, (0.46,), (0.5, 1.4, 3.0)) + K.plates(vane, (0.18, 0.29, 0.40), (0.5, 1.6, 3.6)) + K.plates(under, (0.40,), (0.5, 1.4, 3.0))
membranes += [K.web("Block0", "Block1", 2), K.web("Collar0", "Collar1", 2), K.web("Case0", "Case1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Tusk{k}", f"Vane{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 11.6, 5.0))
SKIN = ["Lamp{k}", "Under{k}", "Case{k}", "Fore{k}Hook", "Mid{k}Hook"] + [f"Vein{{k}}_{j}" for j in range(3)] + [f"Net{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "three years in the river, four nights out of it.", grow=[("stream", "Vane{k}", 0.45, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "all show. nobody has checked.", grow=[("blade", "Vane{k}", 0.3, (1.0, 0.0, -0.3), 5.0)], thorns=["Tusk{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "folded, on the underside of a bridge.", grow=[("prop", "Vane{k}", 0.35, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a net with an animal in it.", grow=[("thread", "Under{k}", 0.45, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Dobsonfly",
    "premise": "Two long tusks crossed in front of a small square face, and a cloak of netted wing far longer than the animal under it. The tusks are too long to bite with. It would rather you did not know.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dobsonfly (Corydalus cornutus)", "kept": ["the long crossed tusks", "the small square face", "four long netted wings laid back"],
              "changed": ["no up: two faces the same", "a sting under the wings"], "vessel": "no hull is all threat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "Big, slow and fluttering. Four wings that never quite agree, and a front end that does the talking."},
}
