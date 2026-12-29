"""The Macaw: a hooked bill as deep as the face, broad fingered wings, and a tail of long blades that runs to one point.

THE REAL ANIMAL (Ara macao): a great curved bill, a bare pale cheek, strong wings, and a graduated tail longer than the body.
THE HYPERSEA'S: N = 2, seen from above, wings wide.

PRISMS: 2 on the front edge of the wing, 2 on its hem, 1 on the flank, 1 on the tail = 6 a side, + 1 sting = 13.
MOTION (science): deep steady beats; the long tail lags and floats.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 27.0
FORE = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -18.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

FLAP = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 18.0], [0, 0, -LONG - 36.0], [0, 0, -LONG - 54.0]], girth=(0.7, 0.2), design="spar", step=3.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.12 * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 3.4), P(3.0, 3.2), P(5.4, 0.6), P(5.6, -3.4), P(4.0, -7.4)], (1.0, 0.8), 1.5)
    bill = rib(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.40)[0], P(3.8, 5.4), P(2.8, 8.6), P(0.2, 11.4), P(0.9, 8.0), P(0.3, 5.4)], (1.4, 0.8), 1.4)
    cheek = rib(f"Cheek{k}", f"Crown{k}", [K.along(crown, 0.36)[0], P(2.0, 1.6), P(1.9, -1.6), P(3.4, -2.8), P(4.6, -1.0), P(4.2, 1.6), P(2.4, 2.4)], (0.8, 0.8), 1.2)
    lamp = rib(f"Lamp{k}", f"Cheek{k}", [K.along(cheek, 0.60)[0]] + [P(*q) for q in loop(3.4, 0.2, 0.7, 0.7, 7)], (0.9, 0.9), 0.7)
    side = rib(f"Side{k}", "Core", [P(0.6, -6.6), P(4.6, -8.6), P(5.8, -14.0), P(4.8, -21.0), P(2.8, -LONG)], (1.1, 0.8), 2.0)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -9.0), U(9.0, -6.6), U(18.0, -3.4), U(26.0, -4.6), U(36.0, -11.0), U(43.0, -20.0)], (1.5, 0.7), 2.6, sway=FLAP)
    hem = [P(0.6, -19.6)]
    for r, z in ((9.0, -21.0), (15.0, -23.0), (21.0, -25.4), (27.0, -28.4), (33.0, -31.0), (38.6, -30.0), (42.0, -26.0)):
        hem += [U(r - 2.0, z + 3.6), U(r, z)]
    hind = rib(f"Hind{k}", "Core", hem + [U(42.6, -20.6)], (0.9, 0.5), 2.4, sway=FLAP)
    limbs += [crown, bill, cheek, lamp, side, lead, hind]
    membranes.append(K.web(lead, hind, 5))
    for j, (r, z) in enumerate(((1.5, -54.0), (3.4, -42.0), (5.0, -30.0), (6.2, -19.0))):          # the graduated blades
        limbs.append(rib(f"Blade{k}_{j}", "Core", [P(0.5 + 0.2 * j, -LONG + 1.0), P(1.0 + 0.8 * j, -LONG + 0.4 * z), P(r, -LONG + z)], (1.2, 0.3), 3.4, sway=SWING))
    membranes += [K.web(f"Blade{k}_{j}", f"Blade{k}_{j + 1}", 2) for j in range(3)]
    prisms += K.plates(lead, (0.40, 0.70), (0.5, 1.6, 3.6)) + K.plates(hind, (0.34, 0.66), (0.5, 1.5, 3.4)) + K.plates(side, (0.50,), (0.5, 1.5, 3.2)) + K.plates(K.find(limbs, f"Blade{k}_1"), (0.60,), (0.5, 1.5, 3.6))
membranes += [K.web("Bill0", "Bill1", 3), K.web("Side0", "Side1", 4), K.web("Blade0_0", "Blade1_0", 3)]
prisms.append(K.sting(tail, -LONG - 54.6, 5.0))
SKIN = ["Side{k}", "Crown{k}", "Cheek{k}", "Lamp{k}", "Hind{k}", "Blade{k}_0", "Blade{k}_1", "Blade{k}_2", "Blade{k}_3"]
FORMS = {
    "Time": K.form(limbs, N, "over the river at first light: ribbons off both wings.", grow=[("stream", "Lead{k}", 0.97, (0.5, 0.0, -1.0), 30.0)]),
    "Charge": K.form(limbs, N, "the bill opens a nut, or you.", grow=[("blade", "Hind{k}", 0.46, (0.2, 0.0, -1.0), 9.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old pair on the clay bank, wings braced.", grow=[("prop", "Hind{k}", 0.30, (0.1, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "two voices across the valley.", grow=[("thread", "Lead{k}", 0.97, (1.0, 0.0, -0.5), 34.0)]),
}


SPEC = {
    "species": "Macaw",
    "premise": "A hooked bill as deep as its face, a bare cheek, broad fingered wings, and a tail of long blades that runs to one point.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.6,
    "sway_hz": 0.75,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Scarlet macaw (Ara macao)", "kept": ["the hooked bill", "the bare cheek", "broad fingered wings", "the long graduated tail"],
              "changed": ["no up: two faces the same", "a sting at the point of the tail"], "vessel": "no hull has a hooked bill and a train of blades"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "Strong and showy: deep beats, wide turns, the tail swinging after."},
}
