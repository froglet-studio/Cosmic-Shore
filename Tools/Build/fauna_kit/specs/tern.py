"""The Tern: narrow swept wings, a dark cap, a dagger of a bill and a tail drawn out into two long streamers.

THE REAL ANIMAL (Sterna paradisaea): slim, light, black-capped, with long wings bent back at the wrist and a deep streaming fork. It beats slowly and lightly, hangs, looks down and drops.
THE HYPERSEA'S: N = 2, seen from above, a sting at the end of each streamer. Redrawn 2026-12-24: two fresh judges had called the first body, four bare vanes and two whips, a moth and a mayfly.
It keeps its six prisms.

PRISMS: 1 on the front edge and 1 on the rear hem of each wing (4) + a sting on each streamer (2) = 6.
MOTION (science): a slow buoyant beat from the shoulder, the wrist late, the streamers later still.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 24.0
STROKE = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.35, "pow": 1.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.6, "pow": 1.8}


def loop(r, z, rr, rz, n=8):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -16.0], [0, 0, -LONG]], girth=(1.3, 0.7), design="core", step=2.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.14, a=a: K.lifted(r, a, z, h * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 4.8), P(2.0, 4.2), P(3.3, 1.4), P(3.2, -2.4), P(2.6, -5.8)], (1.0, 0.8), 1.4)
    bill = rib(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.42)[0], P(1.1, 6.6), P(0.8, 9.6), P(0.2, 13.0)], (1.0, 0.5), 1.4)
    cap = rib(f"Cap{k}", f"Crown{k}", [P(0.3, 4.0), P(1.8, 2.8), P(2.4, 0.2), P(2.0, -3.6), P(0.3, -6.6)], (1.7, 1.5), 1.2)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.62)[0]] + [P(*q) for q in loop(2.0, 1.8, 0.5, 0.6)], (0.8, 0.8), 0.6)
    side = rib(f"Side{k}", "Core", [P(0.6, -5.2), P(3.0, -7.4), P(3.4, -12.0), P(2.4, -18.0), P(1.0, -LONG + 0.4)], (1.0, 0.7), 2.0)
    lead = rib(f"Lead{k}", "Core", [P(0.6, -7.6), U(6.0, -5.0), U(13.0, -3.4), U(20.0, -4.4), U(29.0, -8.6), U(38.0, -15.6), U(45.0, -23.0)], (1.2, 0.4), 2.6, sway=STROKE)
    hem = [P(0.6, -14.0)]
    for r, z in ((6.0, -14.0), (11.0, -12.8), (16.0, -12.4), (21.0, -13.0), (26.0, -14.6), (31.0, -17.0), (36.0, -19.8)):
        hem += [U(r, z - 0.9), U(r + 2.8, z - 0.5)]
    hind = rib(f"Hind{k}", "Core", hem + [U(44.6, -23.4)], (0.8, 0.4), 2.6, sway=STROKE)
    limbs += [crown, bill, cap, lamp, side, lead, hind]
    membranes.append(K.web(lead, hind, 4))
    end = (9.6, -LONG - 25.0)
    fork = rib(f"Fork{k}", "Core", [P(0.6, -LONG + 4.0), P(3.8, -LONG - 2.0), P(5.8, -LONG - 8.0), P(7.4, -LONG - 14.0), P(*end)], (1.0, 0.3), 2.6, sway=SWING)
    inner = rib(f"Prong{k}", "Core", [P(0.4, -LONG + 0.2), P(0.7, -LONG - 4.0), P(3.0, -LONG - 8.0), P(6.4, -LONG - 15.0), P(*end)], (0.8, 0.3), 2.6, sway=SWING)
    tip = K.grown(f"Point{k}", f"Fork{k}", [P(*end), P(10.0, -LONG - 28.0), P(10.3, -LONG - 30.6)], girth=(0.3, 0.1), design="spar", section=2, step=1.4, sway=SWING)
    limbs += [fork, inner, tip]
    membranes.append(K.web(fork, inner, 2))
    prisms += K.plates(lead, (0.66,), (0.5, 1.4, 3.0)) + K.plates(hind, (0.46,), (0.5, 1.3, 2.8))
    prisms.append({"name": f"Sting{k}", "spindle": f"Point{k}", "kind": "danger", "role": "stinger", "at": K.along(tip, 1.0)[0], "size": [0.5, 0.5, 4.0], "axis": [0.0, 0.0, -1.0]})
membranes += [K.web("Cap0", "Cap1", 3), K.web("Side0", "Side1", 3)]
SKIN = ["Hind{k}", "Side{k}", "Crown{k}", "Bill{k}", "Cap{k}", "Lamp{k}", "Prong{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the glide: joy. Streamers fly from its wingtips as it wheels.", grow=[("stream", "Lead{k}", 0.97, (0.4, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the gale: lovely and sharp, thorned along its leading edges.", grow=[("blade", "Hind{k}", 0.40, (0.1, 0.0, -1.0), 8.0)], thorns=["Lead{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the anchor: calm and old, braced against the wind.", grow=[("prop", "Hind{k}", 0.28, (0.1, 0.0, -1.0), 6.0)]),
    "Space": K.form(limbs, N, "from one end of the world to the other, and back.", grow=[("thread", "Fork{k}", 0.80, (0.6, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Tern",
    "premise": "Narrow swept wings, a dark cap, and a tail drawn out into two long streamers. "
               "It hangs and watches across a huge reach and wheels away long before a hunter is close.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 0.45,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Arctic tern (Sterna paradisaea)", "kept": ["long swept wings", "the dark cap", "the dagger of a bill", "the streaming fork", "buoyant hover"],
              "changed": ["no up: two faces the same", "a sting at the end of each streamer"],
              "vessel": "no hull is a tern"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4,
                   "body_radius": 22.0,
                   "feel": "Buoyant and watchful: long glides, wide slow wheels. See the skua early and be gone."},
}
