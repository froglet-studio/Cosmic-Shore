"""The Goose: a stout neck in a dark stocking with a pale strap under the chin, held straight out, broad wings swept back in mid beat, a short round tail and two webbed feet tucked up under it.

THE REAL ANIMAL (Branta canadensis): it flies in a long slanting line, and each one rests in the wash of the one ahead.
THE HYPERSEA'S: N = 2, seen from above. The Swan is all neck and open fingers; this is a heavier body, half the neck, and the stocking.

PRISMS: 3 on the wing and 1 on the flank a side, + 1 sting = 9.
MOTION (science): deep steady beats from the shoulder, the neck held dead still.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 43.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)
FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 17.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.12 * r)
    neck = rib(f"Stocking{k}", None, [P(1.7, 9.6), P(1.8, 5.0), P(2.5, 0.0), P(4.0, -3.4), P(0.4, -4.0)], (1.6, 1.4), 1.7)
    cap = rib(f"Cap{k}", None, [P(1.7, 9.6), P(2.7, 11.4), P(3.2, 13.6), P(2.9, 15.8), P(1.8, 17.6), P(1.6, 20.0), P(1.4, 22.2), P(0.8, 23.6), P(0.1, 24.0)], (1.6, 1.0), 1.2)
    strap = rib(f"Strap{k}", f"Cap{k}", [K.along(cap, 0.14)[0], P(1.8, 12.2), P(0.2, 12.6)], (1.8, 1.4), 1.2)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.44)[0]] + [P(*q) for q in loop(1.9, 14.8, 0.5, 0.6, 7)], (1.2, 1.2), 0.7)
    limbs += [neck, cap, strap, lamp]
    side = rib(f"Side{k}", "Core", [P(0.5, -4.2), P(4.4, -4.8), P(7.6, -9.6), P(8.4, -16.0), P(7.0, -24.0), P(4.4, -30.0), P(0.6, S - LONG)], (1.4, 1.1), 2.2)
    limbs.append(side)
    lead = rib(f"Spar{k}", "Core", [P(0.6, -7.6), U(8.0, -5.0), U(16.0, -1.4), U(23.0, -2.2), U(31.0, -9.0), U(39.0, -19.0)], (1.7, 0.7), 2.6, sway=FLAP)
    pts = [P(0.6, -22.0)]
    for r, z in ((9.4, -23.0), (15.0, -21.6), (20.6, -21.2), (26.0, -22.4)):
        pts += [U(r - 2.6, z + 2.2), U(r, z)]
    hem = rib(f"Hem{k}", "Core", pts + [U(30.4, -22.0)], (1.0, 0.6), 2.4, sway=FLAP)
    limbs += [lead, hem]
    cover = rib(f"Cover{k}", f"Spar{k}", [K.along(lead, 0.18)[0], U(10.0, -14.0), U(18.0, -12.4), U(25.0, -15.0), K.along(lead, 0.76)[0]], (0.9, 0.7), 2.6, sway=FLAP)
    limbs.append(cover)
    membranes += [K.web(lead, cover, 3), K.web(cover, hem, 4)]
    for j, (s, r, z) in enumerate(((0.76, 32.6, -24.6), (0.84, 36.4, -26.6), (0.92, 40.2, -27.6), (1.0, 43.6, -27.0))):          # blunt dark fingers at the end
        q = K.rz(K.along(lead, s)[0])
        q = (q[0], q[1] + S)
        d = math.hypot(r - q[0], z - q[1])
        w = 1.5
        m = lambda f, h: U(q[0] + (r - q[0]) * f - (z - q[1]) / d * h, q[1] + (z - q[1]) * f + (r - q[0]) / d * h)
        limbs.append(rib(f"Plume{k}_{j}", f"Spar{k}", [K.along(lead, s)[0], m(0.12, w), m(0.8, w), m(1.0, 0.0), m(0.8, -w), m(0.12, -w), K.along(lead, max(0.0, s - 0.05))[0]], (1.0, 0.7), 2.2, sway=FLAP))
    foot = rib(f"Web{k}", f"Side{k}", [K.along(side, 0.72)[0], P(6.4, -33.0), P(9.8, -39.4), P(7.4, -38.8), P(5.8, -41.6), P(4.4, -38.6), P(3.2, -39.8), P(4.4, -32.6), K.along(side, 0.80)[0]], (1.0, 0.8), 1.7)
    fan = rib(f"Fan{k}", "Core", [P(0.6, S - LONG + 2.0), P(3.6, S - LONG - 2.0), P(4.4, S - LONG - 7.0), P(2.4, S - LONG - 9.6), P(0.4, S - LONG - 10.4)], (1.1, 0.8), 1.8, sway=SWING)
    limbs += [foot, fan]
    prisms += K.plates(lead, (0.20, 0.64, 0.82), (0.5, 1.7, 3.8)) + K.plates(side, (0.46,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Fan0", "Fan1", 2)]
prisms.append(K.sting(tail, -LONG - 16.6, 5.0))
SKIN = ["Strap{k}", "Lamp{k}", "Web{k}", "Fan{k}", "Cover{k}", "Hem{k}"] + [f"Plume{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "south, and loudly.", grow=[("stream", "Spar{k}", 0.97, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "this is its path, actually.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Spar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "sat down on the grass, and not moving.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a long slanting line, and the gap at the end of it is yours.", grow=[("thread", "Spar{k}", 0.97, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Goose",
    "premise": "A stout neck in a dark stocking, held straight out, and two broad wings swept back in mid beat. It knows the way and it will tell everyone.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 1.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canada goose (Branta canadensis)", "kept": ["the dark stocking and the pale strap", "broad swept wings", "webbed feet tucked up"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull flies in a line"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Deep, even beats and a straight line. It does not like to turn, and it does not like you."},
}
