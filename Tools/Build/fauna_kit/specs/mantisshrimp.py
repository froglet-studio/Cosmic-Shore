"""The MantisShrimp: two folded clubs under the chin, eyes on stalks, big flat paddles beside them, and a fan of a tail with spikes on it.

THE REAL ANIMAL (Odontodactylus scyllarus): the club strikes faster than anything else that swims; the body is a long ladder of plates; the tail fan is broad and armed.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 2 on the arm behind the club, 3 on the flank, 1 on the tail fan = 6 a side, + 1 sting = 13.
MOTION (science): the little swimming plates ripple down each side; the clubs stay cocked.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 17.0]], girth=(0.8, 0.2), design="spar", step=2.6, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 4.0), P(2.6, 3.4), P(4.4, 0.4), P(5.8, -6.0), P(6.2, -14.0), P(7.2, -17.0), P(7.8, -28.0), P(7.4, -38.0), P(5.4, -LONG)], (1.3, 1.0), 2.2)
    limbs.append(side)
    stalk = rib(f"Stalk{k}", f"Side{k}", [K.along(side, 0.12)[0], P(1.8, 5.4), P(2.8, 7.4)], (0.8, 0.6), 1.2)
    orb = rib(f"Orb{k}", f"Stalk{k}", [P(2.8, 7.4)] + [P(3.5 + 1.9 * math.cos(b), 9.2 + 1.7 * math.sin(b)) for b in (-2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0)] + [P(3.5, 9.2), P(5.0, 9.4)], (1.1, 1.1), 0.9)
    limbs += [stalk, orb]
    for j, (r, z) in enumerate(((13.0, 15.0), (18.0, 10.0))):          # feelers
        limbs.append(K.grown(f"Whisk{k}_{j}", f"Side{k}", [K.along(side, 0.17 + 0.03 * j)[0], P(0.45 * r, 0.62 * z), P(r, z)], girth=(0.7, 0.15), design="spar", section=2, step=2.6, sway=FORE))
    scale = rib(f"Scale{k}", f"Side{k}", [K.along(side, 0.24)[0], P(8.6, 2.0), P(13.4, 3.4), P(16.0, 0.6), P(14.0, -2.6), P(9.0, -2.4), P(5.4, -3.0)], (1.1, 0.8), 1.7, sway=FORE)
    limbs.append(scale)
    arm = rib(f"Arm{k}", f"Side{k}", [K.along(side, 0.36)[0], P(10.0, -9.0), P(15.6, -12.0), P(17.0, -9.0)], (1.6, 1.3), 1.8, sway=FORE)
    club = rib(f"Club{k}", f"Arm{k}", [K.along(arm, 0.98)[0], P(19.6, -7.6), P(21.0, -3.4), P(19.8, 1.4), P(16.8, 3.0), P(15.4, 0.0), P(15.6, -5.0), P(16.4, -8.4)], (1.8, 1.8), 1.5, sway=FORE)
    dart = rib(f"Dart{k}", f"Club{k}", [K.along(club, 0.54)[0], P(16.4, 5.6), P(14.4, 7.8)], (1.1, 0.3), 1.2, sway=FORE)
    limbs += [arm, club, dart]
    for j in range(7):          # the plates of its back
        z = -16.0 - 4.0 * j
        t = min((s / 200 for s in range(201)), key=lambda s: abs(K.along(side, s)[0][2] - z) if s > 0.3 else 99)
        q = K.along(side, t)[0]; r = math.hypot(q[0], q[1])
        limbs.append(rib(f"Plate{k}_{j}", f"Side{k}", [q, P(r * 0.5, z + 1.1), P(0.5, z + 0.3)], (0.8, 0.7), 1.9))
        if j % 2 == 0:          # and a swimming plate at its edge
            sw = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2, "phase": 0.8 * j}
            limbs.append(rib(f"Oar{k}_{j}", f"Side{k}", [q, P(r + 4.0, z - 0.4), P(r + 5.6, z - 3.2), P(r + 3.0, z - 4.0), P(r + 0.6, z - 2.2)], (0.8, 0.6), 1.5, sway=sw))
    fan = []
    for j, (r, z) in enumerate(((4.0, -14.0), (10.6, -12.0), (15.6, -6.4))):          # the fan, three blades and a spike on each
        n0 = P(1.0 + 1.6 * j, -LONG + 0.4)
        d = math.hypot(r - 1.0 - 1.6 * j, z); nr, nz = -z / d, (r - 1.0 - 1.6 * j) / d
        m = (0.5 * (r + 1.0 + 1.6 * j), -LONG + 0.55 * z)
        f = rib(f"Fan{k}_{j}", "Core" if j == 0 else f"Side{k}", [n0 if j == 0 else K.along(side, 1.0 if j == 1 else 0.98)[0], P(m[0] + nr * 2.4, m[1] + nz * 2.4), P(r, -LONG + z), P(m[0] - nr * 2.4, m[1] - nz * 2.4)], (1.0, 0.9), 1.8, sway=SWING)
        fan.append(f); limbs.append(f)
    prisms += K.plates(arm, (0.26, 0.60), (0.5, 1.6, 3.2)) + K.plates(side, (0.48, 0.66, 0.84), (0.6, 1.7, 3.6)) + K.plates(fan[1], (0.34,), (0.5, 1.5, 3.0))
membranes += [K.web("Side0", "Side1", 5), K.web("Fan0_0", "Fan1_0", 3)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Side{k}", "Orb{k}", "Stalk{k}", "Scale{k}", "Club{k}", "Dart{k}"] + [f"Plate{{k}}_{j}" for j in range(7)] + [f"Oar{{k}}_{j}" for j in (0, 2, 4, 6)] + [f"Fan{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it struck already. You are still hearing it.", grow=[("stream", "Fan{k}_2", 0.50, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "both clubs cocked, and light bending off them.", grow=[("blade", "Fan{k}_1", 0.50, (0.6, 0.0, -1.0), 10.0)], thorns=["Arm{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "at the door of its burrow, armoured to the chin.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "it sees colours you have no word for.", grow=[("thread", "Orb{k}", 0.90, (1.0, 0.0, 0.2), 20.0)]),
}


SPEC = {
    "species": "MantisShrimp",
    "premise": "Two folded clubs, eyes on stalks, flat paddles beside them, a ladder of plates and a spiked fan of a tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.2,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Peacock mantis shrimp (Odontodactylus scyllarus)", "kept": ["the folded clubs", "eyes on stalks", "the ladder of plates", "the armed tail fan"],
              "changed": ["no up: two faces the same", "a sting between the fan's halves"], "vessel": "no hull boxes"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "Tight and explosive: hold still, then hit once."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
