"""The Moth: a fat furred body, two three-cornered sails swept back, two small round ones under them, and a comb on each feeler.

THE REAL ANIMAL (a tiger moth, Arctia caja): short blurred beats and a sideways skip. It steers by a far light and circles a near one.
THE HYPERSEA'S: N = 2, seen from above. It was the Flicker Moth, a sketch of four loops; the same five prisms.

PRISMS: 1 on the front edge of the fore sail, 1 on its outer hem = 2 a side, + 1 sting = 5.
MOTION (science): quick shallow beats, the hind sails a little behind the fore.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 21.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


FLAP = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.25, "pow": 1.3}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -15.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.0], [0, 0, -LONG - 6.0]], girth=(0.6, 0.2), design="spar", step=1.8, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.10 * r)
    brow = rib(f"Brow{k}", None, [P(0.3, -1.8), P(0.3, 2.4), P(1.8, 2.2), P(2.9, 0.4), P(2.4, -2.2)], (1.2, 1.0), 1.2)
    lamp = rib(f"Lamp{k}", f"Brow{k}", [K.along(brow, 0.70)[0]] + [P(*q) for q in loop(2.7, 0.9, 0.8, 0.8, 7)], (1.0, 1.0), 0.8)
    comb = K.grown(f"Comb{k}", f"Brow{k}", [K.along(brow, 0.50)[0], P(3.4, 3.4), P(6.4, 4.8), P(10.6, 5.0)], girth=(0.6, 0.25), design="spar", step=1.4,
                   barbs={"count": 12, "length": [2.8, 1.0], "angle": 66.0, "sides": 2, "dir": [0, 0, 1], "flutter": 0.3})
    side = rib(f"Side{k}", "Core", [P(0.6, -2.8), P(4.2, -4.4), P(4.4, -8.0), P(3.6, -10.4), P(3.8, -14.0), P(3.0, -18.0), P(0.6, -LONG - 1.0)], (1.2, 0.9), 1.6)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -3.4), U(6.0, -2.4), U(15.0, -2.4), U(25.0, -5.6), U(33.0, -11.4)], (1.6, 0.8), 2.4, sway=FLAP)
    hem = rib(f"Hem{k}", "Core", [P(0.6, -9.6), U(6.0, -11.8), U(13.0, -15.0), U(21.0, -18.2), U(29.4, -19.4), U(33.0, -12.0)], (1.0, 0.7), 2.4, sway=FLAP)
    limbs += [brow, lamp, comb, side, lead, hem]
    membranes.append(K.web(lead, hem, 7))
    for j, (t0, t1) in enumerate(((0.40, 0.36), (0.66, 0.62), (0.84, 0.82))):          # wavy bands across the sail
        q0, q1 = K.along(lead, t0)[0], K.along(hem, t1)[0]
        m = lambda s, w: [q0[c] + (q1[c] - q0[c]) * s + (P(1.0, 0.0)[c] * w) for c in range(3)]
        limbs.append(rib(f"Band{k}_{j}", f"Lead{k}", [q0, m(0.25, 1.3), m(0.5, -1.0), m(0.75, 1.2), m(0.93, 0.0)], (1.3, 1.0), 1.6, sway=FLAP))
    LATE = dict(FLAP, phase=0.7)
    under = rib(f"Under{k}", "Core", [P(0.6, -11.6), P(7.0, -14.0), P(15.0, -17.6), P(21.4, -22.0), P(21.6, -27.6), P(16.0, -31.6)], (1.0, 0.8), 2.0, sway=LATE)
    lap = rib(f"Lap{k}", "Core", [P(0.6, -15.0), P(3.2, -19.6), P(4.4, -24.6), P(8.0, -30.0), P(15.6, -31.8)], (0.9, 0.7), 2.0, sway=LATE)
    limbs += [under, lap]
    membranes.append(K.web(under, lap, 4))
    limbs.append(rib(f"Spot{k}", f"Under{k}", [K.along(under, 0.62)[0]] + [P(*q) for q in loop(13.6, -24.0, 2.6, 2.6, 9)], (1.3, 1.3), 1.2, sway=LATE))
    for j in range(5):          # the fur, ring by ring
        z = -5.6 - 3.0 * j
        limbs.append(rib(f"Fur{k}_{j}", "Core", [P(0.6, z + 0.8), P(2.2, z), P(3.9 - 0.25 * j, z - 1.8)], (1.3, 1.0), 1.4))
    prisms += K.plates(lead, (0.62,), (0.5, 1.6, 3.4)) + K.plates(hem, (0.58,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 4), K.web("Brow0", "Brow1", 2)]
prisms.append(K.sting(tail, -LONG - 6.4, 4.0))
SKIN = ["Side{k}", "Brow{k}", "Lamp{k}", "Hem{k}", "Under{k}", "Lap{k}", "Spot{k}"] + [f"Band{{k}}_{j}" for j in range(3)] + [f"Fur{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "round the lamp, and round again, a little closer.", grow=[("stream", "Lead{k}", 0.96, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the light went out, and it is looking at you.", grow=[("blade", "Hem{k}", 0.62, (0.4, 0.0, -1.0), 8.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "folded flat on a warm wall till evening.", grow=[("prop", "Hem{k}", 0.40, (0.2, 0.0, -1.0), 6.0)]),
    "Space": K.form(limbs, N, "dust on the glass, and nobody there.", grow=[("thread", "Lead{k}", 0.96, (1.0, 0.0, -0.4), 22.0)]),
}


SPEC = {
    "species": "Moth",
    "premise": "A fat furred body, two three-cornered sails swept back, two small round ones under them, and a comb on each feeler.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 7.8,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Garden tiger moth (Arctia caja)", "kept": ["the fat furred body", "three-cornered fore wings", "round hind wings with a spot", "comb feelers"],
              "changed": ["no up: two faces the same", "a sting behind the body"], "vessel": "no hull is a moth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4, "feel": "It flutters in quick beats and skips sideways between them; it never holds a line."},
}
