"""Swallow: the quick forked-tail flyer of the murmuration, two sickle wings and two streamers.

THE REAL ANIMAL: a small round head with a short wide bill, a slim body, two long pointed sickle wings, and a deeply forked tail whose outer feathers
run out into streamers. It flies in fast swoops, wings flicking back and gliding.
THE HYPERSEA'S: N = 2, seen from above. Each wing is one feathered sheet notched along its rear edge.

PRISMS: 2 on each wing (4) + a sting at the end of each streamer (2) = 6.
MOTION (science): a flick and a glide: the tips sweep back at the bottom of each stroke.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 25.0
BEAT = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.25}
TRAIL = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.6}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -LONG]], girth=(1.4, 0.8), design="core", step=2.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    U = lambda r, z, h=0.08, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(1.0, -2.4), P(3.6, -3.2), P(4.0, 0.0), P(2.8, 2.8), P(1.4, 4.4), P(0.3, 6.4)], girth=(0.7, 0.4), design="rib", section=2, step=1.8)
    side = K.grown(f"Side{k}", None, [P(1.0, -2.4), P(3.4, -5.0), P(4.6, -9.0), P(4.4, -15.0), P(2.8, -21.0), P(0.8, -LONG - 1.0)], girth=(0.7, 0.4), design="rib", section=2, step=2.2)
    keel = K.grown(f"Keel{k}", None, [Q(1.0, -2.4), Q(3.4, -8.0), Q(3.0, -16.0), Q(0.6, -LONG + 0.4)], girth=(0.6, 0.3), design="rib", section=2, step=2.8)
    tip = U(37.0, -25.0)
    lead = K.grown(f"Vane{k}", "Core", [P(0.6, -6.0), U(8.0, -3.4), U(16.0, -3.8), U(26.0, -10.0), U(33.0, -17.6), tip], girth=(1.3, 0.3), design="rib", section=2, step=2.4, sway=BEAT)
    hem = [P(0.6, -13.0), U(5.6, -13.4)]                                                         # the feathers: one line, notched
    for r, z in ((9.0, -14.6), (13.0, -14.6), (17.0, -15.4), (21.0, -17.2), (25.0, -19.6), (29.0, -22.4)):
        hem += [U(r, z - 1.6), U(r + 0.8, z + 1.2)]
    edge = K.grown(f"Edge{k}", "Core", hem + [tip], girth=(0.6, 0.3), design="rib", section=2, step=2.8, sway=BEAT)
    outer = K.grown(f"Streamer{k}", "Core", [P(0.6, -LONG + 1.0), P(4.0, -29.0), P(7.6, -36.0), P(10.4, -46.0), P(11.6, -57.0)], girth=(1.0, 0.15), design="spar", section=2, step=2.6, sway=TRAIL)
    inner = K.grown(f"Fork{k}", "Core", [P(0.4, -LONG + 0.4), P(1.0, -29.0), P(5.0, -35.0), P(9.4, -44.0), P(11.4, -55.0)], girth=(0.5, 0.15), design="rib", section=2, step=3.0, sway=TRAIL)
    limbs += [face, side, keel, lead, edge, outer, inner]
    membranes += [K.web(lead, edge, 3), K.web(outer, inner, 2)]
    prisms += K.plates(lead, (0.44, 0.70), (0.5, 1.9, 4.2))
    at = K.along(outer, 1.0)[0]
    way = [at[c] - K.along(outer, 0.93)[0][c] for c in range(3)]
    n = math.sqrt(sum(v * v for v in way))
    way = [v / n for v in way]
    prisms.append({"name": f"Sting{k}", "spindle": f"Streamer{k}", "kind": "danger", "role": "stinger", "at": [round(at[c] + way[c] * 1.8, 6) for c in range(3)], "size": [0.5, 0.5, 5.0], "axis": [round(v, 6) for v in way]})
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3)]
FORMS = {
    "Time": K.form(limbs, N, "back in the spring, exactly on time.", grow=[("stream", "Vane{k}", 0.97, (0.6, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "ahead of the storm.", grow=[("blade", "Face{k}", 0.5, (1.0, 0.0, 0.3), 7.0)], thorns=["Vane{k}"], bare=["Side{k}", "Keel{k}", "Edge{k}", "Fork{k}"]),
    "Mass": K.form(limbs, N, "the one the others follow.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.4), 5.0)]),
    "Space": K.form(limbs, N, "south, all the way.", grow=[("thread", "Vane{k}", 0.97, (1.0, 0.0, -0.6), 28.0)]),
}
SPEC = {
    "species": "Swallow",
    "premise": "The quick forked-tail flyer of the murmuration: two feathered sickles swept back from a slim dart and a "
               "deep forked tail of two streamers. It swoops, flicks and glides, never still.",
    "role": "predator",
    "symmetry": N,
    "lead": 6.8,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "swallows (Hirundinidae)", "kept": ["swept sickle wings", "deep forked tail streamers", "flick-and-glide"],
              "changed": ["each streamer ends in a sting", "two-fold, no up: it rolls"],
              "vessel": "the Sparrow hull is a delta; this is its notched opposite"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.6,
                   "feel": "Swooping: quick to turn, it carries its speed through a glide. Snap it round and the streamers follow."},
}
