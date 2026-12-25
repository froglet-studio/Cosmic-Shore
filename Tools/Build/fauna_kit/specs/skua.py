"""The Skua: a thickset pirate with a great hooked bill, broad wings that carry one bright flash each, and two long points in its tail.

THE REAL ANIMAL (Stercorarius): a heavy barrel of a body, a deep hooked bill, broad wings bent at the wrist with a white patch at the root of the outer feathers, and two middle tail
feathers that run on past the rest.
THE HYPERSEA'S: N = 2, seen from above. The Gull is long and slim and barred; this one is broad, and the flash is a closed pane. (Until 2026-12-24 it was three crooked sickles.)

PRISMS: 3 on each side + 1 sting = 7, the count and sizes it always had.
MOTION: hard driving beats, no hanging about.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 24.0
BEAT = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.35, "pow": 1.4}

def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -LONG]], girth=(1.8, 0.8), design="core", step=2.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 17.0]], girth=(0.4, 0.12), design="spar", step=2.4)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.14, a=a: K.lifted(r, a, z, h * r)
    face = K.grown(f"Face{k}", None, [P(0.4, -1.8), P(0.3, 8.0), P(1.1, 6.8), P(1.7, 4.8), P(3.8, 2.6), P(4.4, 0.0), P(3.6, -4.0)], girth=(1.2, 0.8), design="rib", section=2, step=1.6)
    hook = K.grown(f"Bill{k}", f"Face{k}", [K.along(face, 0.53)[0], P(1.2, 7.8), P(0.8, 9.8), P(0.02, 10.6), P(0.3, 8.4)], girth=(1.0, 0.6), design="rib", section=2, step=1.0)
    lamp = K.grown(f"Lamp{k}", f"Face{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(2.5, 1.8, 0.9, 0.9, 8)], girth=(0.9, 0.9), design="rib", section=2, step=0.8)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -3.4), P(5.4, -5.6), P(7.0, -11.0), P(5.6, -18.0), P(2.6, -LONG)], girth=(1.1, 0.6), design="rib", section=2, step=2.2)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -5.2), U(8.0, -3.6), U(15.0, -1.6), U(19.5, -2.0), U(26.0, -6.6), U(32.0, -12.0), U(36.0, -20.0)], girth=(1.6, 0.4), design="rib", section=2, step=2.4, sway=BEAT)
    rear = K.grown(f"Strake{k}", "Core", [P(0.6, -17.6), U(8.0, -17.4), U(15.0, -14.6), U(20.0, -15.6), U(23.0, -13.8), U(27.0, -17.6), U(30.0, -16.4), U(33.0, -20.4), U(36.0, -20.0)], girth=(0.9, 0.3), design="rib", section=2, step=2.2, sway=BEAT)
    limbs += [face, hook, lamp, side, lead, rear]
    membranes.append(K.web(lead, rear, 5))
    flash = [K.along(lead, t)[0] for t in (0.60, 0.72, 0.84)]                                        # the bright pane of the outer wing
    back = [U(26.6, -13.0), U(22.4, -9.6), U(20.6, -5.0)]
    limbs.append(K.grown(f"Flash{k}", f"Pinion{k}", flash + back + [flash[0]], girth=(1.7, 1.7), design="rib", section=2, step=1.6, sway=BEAT))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -LONG + 2.0), P(4.0, -LONG - 2.0), P(7.0, -LONG - 8.0), P(3.0, -LONG - 9.0), P(1.6, -LONG - 9.4), P(1.1, -LONG - 20.0), P(0.3, -LONG - 14.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.0)
    limbs.append(fan)
    prisms += K.plates(lead, (0.56,), (0.8, 2.0, 4.0)) + K.plates(rear, (0.34,), (0.8, 2.0, 4.0)) + K.plates(side, (0.50,), (0.7, 1.6, 3.0))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 4), K.web("Fan0", "Fan1", 4)]
prisms.append(K.sting(tail, -LONG - 18.0, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Fan{k}", "Lamp{k}", "Flash{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the chase: it is already where you were going.", grow=[("stream", "Pinion{k}", 0.97, (0.4, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the theft: hooked at both wrists.", grow=[("blade", "Pinion{k}", 0.46, (0.4, 0.0, 1.0), 9.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the old pirate: heavy, and sure of its dinner.", grow=[("prop", "Strake{k}", 0.30, (0.1, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "the outcast: threads trail a long way over empty water.", grow=[("thread", "Strake{k}", 0.86, (0.3, 0.0, -1.0), 26.0)]),
}


SPEC = {
    "species": "Skua",
    "premise": "A thickset pirate grown round its Etherion, with a deep hooked bill and one bright pane in each broad wing. It hunts in pairs, one driving, one cutting across, and rams what it corners.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.55,
    "lead": 10.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "great skua (Stercorarius skua), jaegers", "kept": ["the deep hooked bill", "broad bent wings with a bright flash", "two long middle tail points", "piracy in pairs"],
              "changed": ["the flash is a closed pane of light", "two identical faces, no up"],
              "vessel": "no hull is a hooked crown"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 3.0,
                   "feel": "Heavy and driving: hard acceleration, sharp cuts. Work with a partner to pin the tern, then lunge."},
}
