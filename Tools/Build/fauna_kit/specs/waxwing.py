"""The Waxwing: a plump little bird with a swept crest, a black mask, a drop of wax at every feather end and a square banded tail.

THE REAL ANIMAL (Bombycilla garrulus): a sleek pointed crest laid back off the brow, a dark mask through each lamp, short pointed wings whose inner feathers end in hard red drops, and a
short square tail with one bright band across its end.
THE HYPERSEA'S: N = 2, seen from above, with the crest spread as two points behind the brow. The wax drops ARE the prisms. (Until 2026-12-24 it was a plus of vanes.)

PRISMS: 2 on each side + 1 sting = 5, the count and sizes it always had.
MOTION: a few quick beats, a swoop, a few beats.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 15.0
BEAT = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.35, "pow": 1.4}

def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -10.0], [0, 0, -LONG]], girth=(1.4, 0.6), design="core", step=2.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 9.4]], girth=(0.35, 0.12), design="spar", step=2.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.14, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(0.3, -1.8), P(0.2, 5.9), P(1.2, 4.4), P(3.2, 2.9), P(3.9, 0.6), P(3.4, -2.0), P(5.4, -7.6), P(2.2, -4.0), P(0.5, -3.4)], girth=(1.0, 0.7), design="rib", section=2, step=1.3)
    mask = K.grown(f"Mask{k}", f"Face{k}", [K.along(face, 0.48)[0], P(1.3, 3.2), P(2.2, 2.2), P(2.4, 0.6), P(3.6, 0.0), K.along(face, 0.62)[0]], girth=(1.1, 1.1), design="rib", section=2, step=0.9)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(mask, 0.45)[0]] + [P(*q) for q in loop(2.9, 1.8, 0.6, 0.6, 7)], girth=(0.8, 0.8), design="rib", section=2, step=0.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -2.6), P(4.0, -5.0), P(4.8, -8.6), P(3.4, -12.4), P(2.2, -LONG)], girth=(0.9, 0.5), design="rib", section=2, step=1.6)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -4.0), U(6.0, -1.4), U(11.0, 0.2), U(16.0, -2.6), U(21.0, -8.0), U(25.0, -14.6)], girth=(1.1, 0.3), design="rib", section=2, step=1.8, sway=BEAT)
    rear = K.grown(f"Strake{k}", "Core", [P(0.6, -11.4), U(5.6, -12.4), U(6.6, -11.4), U(8.8, -12.6), U(9.8, -11.6), U(12.0, -12.8), U(13.0, -11.6), U(18.0, -13.0), U(25.0, -14.6)], girth=(0.7, 0.3), design="rib", section=2, step=1.6, sway=BEAT)
    limbs += [face, mask, lamp, side, lead, rear]
    membranes.append(K.web(lead, rear, 4))
    for j, (r, z) in enumerate(((5.6, -12.4), (8.8, -12.6), (12.0, -12.8))):                          # a drop of wax on each inner feather
        limbs.append(K.grown(f"Wax{k}_{j}", f"Strake{k}", [U(r, z), U(r + 0.9, z - 1.4), U(r + 0.6, z - 3.0), U(r - 0.6, z - 3.0), U(r - 0.9, z - 1.4), U(r, z)], girth=(1.2, 1.2), design="rib", section=2, step=0.9, sway=BEAT))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 1.0), P(2.4, -LONG - 1.0), P(3.8, -LONG - 5.0), P(4.6, -LONG - 9.6), P(0.4, -LONG - 9.8)], girth=(0.7, 0.6), design="rib", section=2, step=1.6)
    band = K.grown(f"Band{k}", f"Fan{k}", [K.along(fan, 0.52)[0], P(2.2, -LONG - 7.4), P(0.3, -LONG - 7.6)], girth=(1.5, 1.5), design="rib", section=2, step=1.4)
    limbs += [fan, band]
    prisms += K.plates(rear, (0.40,), (0.9, 1.1, 1.6)) + K.plates(lead, (0.55,), (0.5, 0.8, 1.8))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3)]
prisms.append(K.sting(tail, -LONG - 9.0, 4.0))
SKIN = ["Strake{k}", "Side{k}", "Fan{k}", "Lamp{k}", "Mask{k}", "Wax{k}_0", "Wax{k}_1", "Wax{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "the bounce: up, over, gone.", grow=[("stream", "Pinion{k}", 0.97, (0.4, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "last berry on the bough.", grow=[("blade", "Pinion{k}", 0.46, (0.4, 0.0, 1.0), 6.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fluffed up against the cold and full of fruit.", grow=[("prop", "Strake{k}", 0.62, (0.1, 0.0, -1.0), 5.0)]),
    "Space": K.form(limbs, N, "one voice of the flock, a long way from the rest.", grow=[("thread", "Strake{k}", 0.86, (0.3, 0.0, -1.0), 16.0)]),
}


SPEC = {
    "species": "Waxwing",
    "premise": "A plump little light with a swept crest, a mask, and a drop of wax on the end of each inner feather. It comes in chattering bands that strip a field bare and bounce away together.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.8,
    "lead": 6.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bombycilla garrulus (Bohemian waxwing)", "kept": ["the swept crest", "the dark mask", "red waxy drops on the inner feathers", "a short square banded tail"],
              "changed": ["the crest spreads as two points: no up", "the wax drops carry the prisms"],
              "vessel": "no hull is a waxwing"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 27.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.2, "kick": 1.3, "glide": 0.75, "glide_turn": 8.0},
                   "feel": "Bouncy and sociable: a few quick beats, a swoop, a few beats; it darts at what it wants."},
}
