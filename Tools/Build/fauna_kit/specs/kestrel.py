"""The Kestrel: it hangs in one place on long pointed blades with its tail spread to a full fan, a dark band along the end.

THE REAL ANIMAL (Falco tinnunculus): it hovers head to wind over one spot, tail fanned, then drops.
THE HYPERSEA'S: N = 2, seen from above. It was the Orbit Kestrel, a sketch of two spars; the same seven prisms.

PRISMS: 2 on the front edge of the wing, 1 on the fan = 3 a side, + 1 sting = 7.
MOTION (science): fast shallow beats from the wrist, the body still, the fan opening and closing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 22.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


FLAP = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.3, "pow": 1.6}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 25.0]], girth=(0.6, 0.2), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.10 * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 4.8), P(1.8, 4.6), P(3.4, 2.4), P(3.8, -1.0), P(3.0, -5.6)], (1.2, 1.0), 1.4)
    bill = rib(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.48)[0], P(1.5, 6.4), P(0.9, 8.0), P(0.2, 8.8)], (1.2, 0.9), 0.9)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.62)[0]] + [P(*q) for q in loop(2.3, 1.2, 0.8, 0.9, 7)], (1.0, 1.0), 0.8)
    side = rib(f"Side{k}", "Core", [P(0.6, -5.0), P(4.0, -7.4), P(4.8, -12.0), P(3.4, -18.4), P(1.6, -LONG)], (1.1, 0.8), 1.8)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -7.0), U(7.0, -4.4), U(14.0, -1.4), U(21.0, -3.0), U(33.0, -11.4), U(46.0, -25.0)], (1.6, 0.6), 2.6, sway=FLAP)
    pts = [P(0.6, -17.0)]
    for r, z in ((8.0, -16.8), (13.0, -15.0), (18.0, -14.0), (24.0, -15.4), (31.0, -19.0), (39.0, -23.8)):
        pts += [U(r - 2.0, z + 2.8), U(r, z)]
    hem = rib(f"Hem{k}", "Core", pts + [U(45.6, -25.4)], (0.9, 0.5), 2.4, sway=FLAP)
    limbs += [crown, bill, lamp, side, lead, hem]
    membranes.append(K.web(lead, hem, 6))
    rods = []          # the fan: four rods a side, spread wide
    for j, b in enumerate((0.05, 0.16, 0.27, 0.38)):
        L = 26.0 - 1.8 * j
        rods.append(rib(f"Rod{k}_{j}", "Core", [P(0.3 + 0.32 * j, -LONG + 0.6 + 0.4 * j), P(0.4 + 0.5 * j + 0.5 * L * math.sin(b), -LONG - 0.5 * L * math.cos(b)), P(0.4 + 0.5 * j + L * math.sin(b), -LONG - L * math.cos(b))], (0.9, 1.0), 2.2, sway=SWING))
    limbs += rods
    membranes += [K.web(rods[j], rods[j + 1], 3) for j in range(3)]
    for n, f0 in enumerate((0.80, 0.90)):          # the dark band along the end
        limbs.append(rib(f"Edge{k}_{n}", f"Rod{k}_0", [K.along(rods[j], f0)[0] for j in range(4)], (1.6, 1.6), 2.0, sway=SWING))
    for j in range(3):          # spots down the back
        limbs.append(rib(f"Fleck{k}_{j}", f"Side{k}", [K.along(side, 0.34 + 0.14 * j)[0], P(2.6, -9.4 - 3.2 * j), P(1.4, -10.6 - 3.2 * j)], (1.3, 1.0), 1.2))
    prisms += K.plates(lead, (0.54, 0.76), (0.5, 1.6, 3.4)) + K.plates(rods[3], (0.56,), (0.5, 1.6, 3.4))
membranes += [K.web("Side0", "Side1", 3), K.web("Crown0", "Crown1", 2), K.web("Rod0_0", "Rod1_0", 2)]
prisms.append(K.sting(tail, -LONG - 25.4, 4.6))
SKIN = ["Side{k}", "Crown{k}", "Bill{k}", "Lamp{k}", "Hem{k}"] + [f"Rod{{k}}_{j}" for j in range(4)] + [f"Edge{{k}}_{j}" for j in range(2)] + [f"Fleck{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the drop, after all that waiting.", grow=[("stream", "Lead{k}", 0.97, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "it has stopped moving, and so has everything below.", grow=[("blade", "Hem{k}", 0.50, (0.2, 0.0, -1.0), 9.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "nailed to the air.", grow=[("prop", "Hem{k}", 0.30, (0.1, 0.0, -1.0), 6.0)]),
    "Space": K.form(limbs, N, "a small cross above a very wide field.", grow=[("thread", "Lead{k}", 0.97, (1.0, 0.0, -0.4), 26.0)]),
}


SPEC = {
    "species": "Kestrel",
    "premise": "It hangs in one place on long pointed blades, its tail spread to a full fan with a dark band along the end.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.9,
    "sway_hz": 1.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common kestrel (Falco tinnunculus)", "kept": ["long pointed wings", "the full fan of a tail", "the dark band", "the hover"],
              "changed": ["no up: two faces the same", "a sting behind the fan"], "vessel": "no hull hovers on a fan"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "It hangs nearly still and circles tight in the hover, then drops in a short hard stoop it cannot hold."},
}
