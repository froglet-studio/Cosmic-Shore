"""The Chameleon: a helmet that points back, two turret eyes that stand out from the face, mitten feet, and a tail rolled up like a watch spring.

THE REAL ANIMAL (Chamaeleo calyptratus): a tall casque, eyes in cones that turn apart from each other, feet split two toes against three, a slow rocking step, and a tail it coils.
THE HYPERSEA'S: N = 2. The tail cannot roll to one side on a body with two like halves, so it splits and rolls both ways, like the scroll on a violin.

PRISMS: 3 on the flank, 1 on the fore limb, 1 on the hind limb, 1 on the coil = 6 a side, + 1 sting = 13.
MOTION (science): it rocks forward and back before every step; the coils tighten and let go.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 32.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -22.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 32.0]], girth=(0.7, 0.2), design="spar", step=3.0, sway=SWING)
CURL = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.4, "pow": 1.6}
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Casque{k}", None, [P(0.3, -1.8), P(0.3, 9.6), P(2.0, 8.8), P(4.2, 4.6), P(5.6, -0.4), P(6.4, -6.4), P(4.4, -11.0), P(0.5, -15.6)], (1.2, 0.9), 1.8)
    ridge = rib(f"Brow{k}", f"Casque{k}", [K.along(face, 0.36)[0], P(2.4, 1.0), P(3.0, -5.0), P(0.7, -14.0)], (0.8, 0.6), 1.8)
    turret = rib(f"Turret{k}", f"Casque{k}", [K.along(face, 0.50)[0]] + [P(*q) for q in loop(7.4, 2.0, 2.5, 2.4, 12)], (0.9, 0.9), 1.2)
    lamp = rib(f"Lamp{k}", f"Turret{k}", [K.along(turret, 0.52)[0]] + [P(8.6 + 0.9 * math.cos(q), 2.0 + 0.9 * math.sin(q)) for q in (0.0, 1.1, 2.2, 3.3, 4.4, 5.5, 6.3)], (1.0, 1.0), 0.7)
    side = rib(f"Side{k}", "Core", [P(0.6, -12.0), P(4.6, -14.0), P(7.4, -20.0), P(6.4, -27.0), P(2.6, -LONG)], (1.2, 0.8), 2.0)
    limbs += [face, ridge, turret, lamp, side]
    for j, t in enumerate((0.36, 0.52, 0.68)):          # the bars on its flank
        r0 = K.along(side, t)[0]
        limbs.append(rib(f"Bar{k}_{j}", f"Side{k}", [r0, P(0.55 * math.hypot(r0[0], r0[1]), r0[2] - 1.2), P(0.6, r0[2] + 0.6)], (0.9, 0.5), 1.8))
    for nm, sh, line, sw in (("Fore", (0.24, 0.32), [(12.0, -12.0), (15.0, -5.0), (18.6, -1.0)], FORE), ("Hind", (0.66, 0.76), [(12.0, -29.0), (16.0, -36.0), (20.0, -39.0)], HIND)):
        leg = K.pawed(f"{nm}{k}", side, sh, line, a, widths=(1.4, 0.9, 1.0), claws=0, step=2.2, sway=sw)[0]
        limbs.append(leg)
        (r1, z1), (r2, z2) = line[1], line[2]
        d = math.hypot(r2 - r1, z2 - z1); ur, uz = (r2 - r1) / d, (z2 - z1) / d
        tip = K.along(leg, 0.5)[0]
        for j, m in enumerate((1.0, -1.0)):          # the mitten: two fingers against each other
            X = lambda f, g: K.lifted(r2 + ur * f - m * uz * g, a, z2 + uz * f + m * ur * g, 0.1 * r2)
            limbs.append(rib(f"{nm}{k}Mitt_{j}", f"{nm}{k}", [tip, X(2.0, 1.8), X(4.4, 2.6), X(6.2, 1.4), X(4.2, 1.0), X(1.8, 0.2)], (0.9, 0.7), 1.2, sway=sw))
    turn = [(0.5, -LONG + 1.0), (1.6, -LONG - 6.0), (2.6, -LONG - 14.0), (3.4, -LONG - 20.0)]
    cr, cz = 10.4, -LONG - 21.0          # the centre of the coil
    coil = [P(*q) for q in turn] + [P(cr - R * math.cos(q), cz - R * math.sin(q)) for q, R in ((0.55 * s, 7.0 * (1 - 0.056 * s)) for s in range(1, 17))]
    limbs.append(K.grown(f"Coil{k}", "Core", coil, girth=(1.8, 0.4), design="rib", section=2, step=2.0, sway=CURL))
    prisms += K.plates(side, (0.30, 0.50, 0.72), (0.5, 1.6, 3.4)) + K.plates(K.find(limbs, f"Fore{k}"), (0.20,), (0.5, 1.3, 2.8)) + K.plates(K.find(limbs, f"Hind{k}"), (0.20,), (0.5, 1.3, 2.8)) + K.plates(limbs[-1], (0.40,), (0.5, 1.4, 3.0))
membranes += [K.web("Casque0", "Brow0", 2), K.web("Casque1", "Brow1", 2), K.web("Side0", "Side1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 32.6, 5.0))
SKIN = ["Side{k}", "Casque{k}", "Brow{k}", "Turret{k}", "Lamp{k}", "Hind{k}", "Bar{k}_0", "Bar{k}_1", "Bar{k}_2", "Fore{k}Mitt_0", "Fore{k}Mitt_1", "Hind{k}Mitt_0", "Hind{k}Mitt_1"]
FORMS = {
    "Time": K.form(limbs, N, "one step, and the whole flank changes.", grow=[("stream", "Side{k}", 0.70, (0.8, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "every colour at once: come no closer.", grow=[("blade", "Coil{k}", 0.50, (1.0, 0.0, -0.4), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a branch, as far as anyone can tell.", grow=[("prop", "Side{k}", 0.52, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "one eye here, the other on the far side of the cell.", grow=[("thread", "Turret{k}", 0.52, (1.0, 0.0, 0.2), 22.0)]),
}


SPEC = {
    "species": "Chameleon",
    "premise": "A helmet that points back, two turret eyes standing out from its face, mitten feet, and a tail rolled up in spirals.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.8,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Veiled chameleon (Chamaeleo calyptratus)", "kept": ["the casque", "turret eyes", "split mitten feet", "the coiled tail"],
              "changed": ["no up: two faces the same", "the coil splits in two, one to a side"], "vessel": "no hull has turret eyes or a tail that rolls"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Slow and exact: it rocks, waits, then takes what it was looking at."},
}
