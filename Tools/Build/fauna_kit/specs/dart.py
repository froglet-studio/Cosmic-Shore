"""The Dart: a tall thin fish of two swept sails, striped, with a long streamer off each.

THE REAL ANIMAL (Pterophyllum, angelfish; it was drawn first from small reef damselfish): a body like a coin on its edge, sails above and below as tall as it is long that sweep
back to a point, upright stripes, a small pouting face and a fan of a tail.
THE HYPERSEA'S: N = 2. A real one is two-fold already when seen from the side, so nothing had to be mirrored: one sail each side.
(Until 2026-12-24 this was four loose leaves on a stick.)

PRISMS: 2 on the front edge of each sail, 1 on the body's rim = 3 a side, + a sting on each streamer = 8, the count it always had.
MOTION (science): it hangs, sculls, and is suddenly somewhere else; the streamers follow.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FLEX = {"dir": [1, 0, 0], "amp": 4.6, "waves": 0.7, "pow": 1.7}

def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.4, 0.8), design="core", step=2.6)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", None, [P(0.4, -1.8), P(0.8, 8.6), P(2.2, 7.6), P(5.2, 1.4), P(10.0, -5.6), P(12.4, -12.6), P(10.8, -20.0), P(5.4, -26.4), P(2.4, -LONG)], girth=(1.2, 0.7), design="rib", section=2, step=1.9)
    pout = K.grown(f"Pout{k}", f"Rim{k}", [K.along(rim, 0.225)[0], P(1.9, 9.0), P(1.1, 7.2), P(0.3, 7.0)], girth=(0.8, 0.6), design="rib", section=2, step=0.9)
    lamp = K.grown(f"Lamp{k}", "Core", [P(0.4, -2.2)] + [P(*q) for q in loop(2.3, 0.6, 1.3, 1.4, 9)], girth=(0.9, 0.9), design="rib", section=2, step=0.9)
    sail = K.grown(f"Sail{k}", f"Rim{k}", [K.along(rim, 0.50)[0], P(15.6, -9.0), P(22.6, -15.4), P(27.6, -25.0), P(29.4, -36.0), P(28.6, -48.0)], girth=(1.2, 0.3), design="rib", section=2, step=2.2, sway=FLEX)
    hem = K.grown(f"Hem{k}", f"Rim{k}", [K.along(rim, 0.86)[0], P(12.6, -23.0), P(18.4, -24.6), P(23.0, -30.0), P(26.6, -38.0), P(28.4, -47.0)], girth=(0.7, 0.3), design="rib", section=2, step=2.2, sway=FLEX)
    lash = K.grown(f"Lash{k}", f"Sail{k}", [K.along(sail, 0.995)[0], P(27.4, -54.0), P(25.0, -61.0)], girth=(0.4, 0.1), design="spar", section=2, step=2.6, sway=FLEX)
    fan = K.grown(f"Fan{k}", f"Rim{k}", [K.along(rim, 0.985)[0], P(4.4, -33.4), P(8.6, -41.0), P(6.4, -42.4), P(3.2, -41.4), P(0.3, -42.0)], girth=(0.8, 0.5), design="rib", section=2, step=1.9, sway=FLEX)
    limbs += [rim, pout, lamp, sail, hem, lash, fan]
    membranes.append(K.web(sail, hem, 4))
    for j, (z, w, bow) in enumerate(((-4.4, 8.6, 1.2), (-11.6, 12.0, 1.0), (-14.0, 12.0, 1.0), (-22.0, 9.2, 0.4))):          # the upright stripes
        limbs.append(K.grown(f"Stripe{k}_{j}", "Core", [[0, 0, z + bow], P(w * 0.5, z + bow * 0.8), P(w * 0.96, z)], girth=(0.9, 0.8), design="rib", section=2, step=1.8))
    membranes.append(K.web(f"Stripe{k}_1", f"Stripe{k}_2", 2))
    limbs += [K.hoop(f"Vault{k}_{j}", rim, a, z, 0.45, (0.9, 0.8), 2.4) for j, z in enumerate((-6.0, -13.0, -20.0, -26.0))]          # so it is a fish from the front too
    frill = K.grown(f"Wisp{k}", "Core", [P(0.6, -9.0), P(3.6, -15.0), P(4.8, -21.6), P(3.4, -24.0), P(1.6, -19.0)], girth=(0.6, 0.3), design="rib", section=2, step=1.6)
    limbs.append(frill)
    prisms += K.plates(sail, (0.34, 0.64), (0.5, 1.6, 3.4)) + K.plates(rim, (0.70,), (0.5, 1.6, 3.2))
    end = K.along(lash, 1.0)[0]
    prisms.append({"name": f"Sting{k}", "spindle": f"Lash{k}", "kind": "danger", "role": "stinger", "at": [end[0], end[1], end[2] - 1.6], "size": [0.6, 0.6, 5.0], "axis": [0, 0, 1]})
membranes += [K.web("Fan0", "Fan1", 4)]
FORMS = {
    "Time": K.form(limbs, N, "the long drift between weeds: ribbons off both sails.", grow=[("stream", "Hem{k}", 0.70, (0.3, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the squabble: hooks along the sails.", grow=[("blade", "Sail{k}", 0.50, (0.9, 0.0, -0.8), 10.0)], thorns=["Sail{k}"], bare=["Rim{k}", "Fan{k}", "Hem{k}"]),
    "Mass": K.form(limbs, N, "the broad one: braced from sail to body.", grow=[("prop", "Rim{k}", 0.76, (0.4, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "between two currents: threads trail from its sails.", grow=[("thread", "Hem{k}", 0.86, (0.0, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Dart",
    "premise": "A tall thin fish of two swept sails, striped, with a long streamer off each. It is for holding perfectly still and then not being there.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.6,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pterophyllum (freshwater angelfish)", "kept": ["a body like a coin on its edge", "sails swept back to a point", "upright stripes", "long streamers"],
              "changed": ["both sails carry a sting"], "vessel": "no hull is an angelfish"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 28.0, 'mouth_reach': 32.0, 'attack': 'whip', 'turn_rate': 7.0, 'speed_ease': 3.5, 'motion': {'kind': 'pulse', 'period': 1.0, 'kick': 2.0, 'glide': 0.4, 'glide_turn': 10.0}, 'feel': 'Short straight bursts: it kicks, stops almost dead, and turns on the spot between darts.'},
}
