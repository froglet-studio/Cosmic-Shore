"""The Osprey: long crooked wings, a dark line through each lamp, and a fish carried off behind it.

THE REAL ANIMAL (Pandion haliaetus): wings held in a flat M, bent hard at the wrist, five loose fingers at each tip, a pale crown with a dark stripe, and
the way it carries what it has caught: head first, in line with itself.
THE HYPERSEA'S: N = 2, seen from above. The catch trails behind the tail and is part of the body: its tail holds the sting.
(Until 2026-12-24 this was three bare hooks round a line, and nobody could name it.)

PRISMS: 3 down the front edge, 2 down the hem, 1 on the catch = 6 a side, + 1 sting = 13, the count it always had.
MOTION (science): slow elastic strokes with the wrist leading, then a hang; the catch swings behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 38.0
STROKE = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.35, "pow": 1.6}
SWING = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.6, "pow": 1.8}

def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -26.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=3.0)
line = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 32.0]], girth=(0.6, 0.3), design="spar", step=3.4, sway=SWING)
tip = K.grown("Tip", "Tail", [[0, 0, -LONG - 32.0], [0, 0, -LONG - 36.0], [0, 0, -LONG - 39.0]], girth=(0.4, 0.1), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    crown = K.grown(f"Crown{k}", None, [P(0.4, -1.8), P(0.3, 10.4), P(1.6, 8.0), P(3.4, 6.0), P(4.8, 1.6), P(4.4, -4.0), P(3.0, -8.0)], girth=(1.2, 0.9), design="rib", section=2, step=1.8)
    bill = K.grown(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.44)[0], P(1.5, 8.4), P(1.2, 11.6), P(0.2, 12.6)], girth=(1.0, 0.6), design="rib", section=2, step=1.2)
    lamp = K.grown(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.03)[0]] + [P(*q) for q in loop(2.9, 2.4, 1.0, 1.1, 8)], girth=(0.9, 0.9), design="rib", section=2, step=0.8)
    mask = K.grown(f"Mask{k}", f"Crown{k}", [K.along(crown, 0.52)[0], P(3.0, 4.0), P(2.6, -2.0), P(3.6, -7.0)], girth=(0.7, 0.7), design="rib", section=2, step=1.6)
    side = K.grown(f"Side{k}", "Core", [P(0.6, -8.6), P(5.0, -11.0), P(6.0, -17.0), P(4.6, -27.0), P(2.4, -34.0)], girth=(1.0, 0.6), design="rib", section=2, step=2.2)
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -11.0), U(8.0, -9.4), U(18.0, -5.2), U(24.0, -5.4), U(31.0, -10.4), U(37.0, -16.0)], girth=(1.4, 0.6), design="rib", section=2, step=2.6, sway=STROKE)
    hem = [P(0.6, -26.0)]
    for r, z in ((6.0, -23.6), (11.0, -21.6), (16.0, -18.0), (21.0, -16.4), (26.0, -18.0), (31.0, -21.0)):
        hem += [U(r, z - 4.4), U(r + 2.4, z - 2.8)]
    rear = K.grown(f"Strake{k}", "Core", hem, girth=(0.8, 0.5), design="rib", section=2, step=2.6, sway=STROKE)
    limbs += [crown, bill, lamp, mask, side, lead, rear]
    membranes += [K.web(lead, rear, 4)]
    for j, (r, z) in enumerate(((49.0, -21.6), (50.0, -26.6), (48.0, -31.4), (44.4, -34.6), (39.6, -35.6))):
        at = U(37.0 - 0.8 * j, -16.0 - 2.1 * j)
        n = math.hypot(at[0], at[1])
        limbs.append(K.grown(f"Plume{k}_{j}", f"Pinion{k}", [K.along(lead, 1.0)[0], at, U(0.5 * (n + r) + 1.1, 0.5 * (at[2] + z) + 1.2), U(r, z)], girth=(0.8, 0.5), design="rib", section=2, step=2.8, sway=STROKE))
        limbs.append(K.grown(f"Barb{k}_{j}", f"Plume{k}_{j}", [at, U(0.5 * (n + r) - 1.2, 0.5 * (at[2] + z) - 1.4), U(r - 0.8, z - 0.8)], girth=(0.4, 0.3), design="rib", section=2, step=3.0, sway=STROKE))
        membranes.append(K.web(f"Plume{k}_{j}", f"Barb{k}_{j}", 2))
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -30.0), P(3.0, -33.0), P(6.6, -41.0), P(5.6, -43.4), P(0.4, -44.0)], girth=(0.8, 0.5), design="rib", section=2, step=2.4)
    grip = K.grown(f"Grip{k}", f"Side{k}", [K.along(side, 0.86)[0], P(6.2, -36.0), P(7.6, -44.0), P(7.0, -49.6), P(4.0, -51.0), P(2.6, -49.4)], girth=(1.2, 0.5), design="rib", section=2, step=1.8, sway=SWING)
    # the catch: a whole fish, nose to the tail of the bird
    fish = K.grown(f"Catch{k}", "Tail", [[0, 0, -45.6], P(2.8, -48.0), P(4.6, -53.6), P(3.6, -60.4), P(1.1, -66.0), P(1.6, -68.4), P(5.4, -73.4), P(2.6, -72.4), P(0.3, -70.8)], girth=(0.9, 0.6), design="rib", section=2, step=1.8, sway=SWING)
    gill = K.grown(f"Gill{k}", f"Catch{k}", [K.along(fish, 0.18)[0], P(2.2, -51.6), P(0.4, -52.4)], girth=(0.6, 0.5), design="rib", section=2, step=1.4, sway=SWING)
    limbs += [fan, grip, fish, gill]
    prisms += K.plates(lead, (0.34, 0.60, 0.84), (0.5, 1.7, 3.8)) + K.plates(rear, (0.42, 0.76), (0.5, 1.7, 3.8)) + K.plates(fish, (0.38,), (0.5, 1.5, 3.2))
membranes += [K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3), K.web("Catch0", "Catch1", 3)]
prisms.append(K.sting(tip, -LONG - 39.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the hang before the plunge: ribbons off the wide fingers.", grow=[("stream", "Plume{k}_1", 0.95, (0.4, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the strike: hooked wings and barbed edges.", grow=[("blade", "Strake{k}", 0.55, (0.1, 0.0, -1.0), 10.0)], thorns=["Pinion{k}"], bare=["Strake{k}", "Side{k}", "Fan{k}", "Catch{k}", "Crown{k}"] + [f"Barb{{k}}_{j}" for j in range(5)]),
    "Mass": K.form(limbs, N, "home with a heavy one: braced and slow.", grow=[("prop", "Strake{k}", 0.40, (0.1, 0.0, -1.0), 8.0)]),
    "Space": K.form(limbs, N, "one speck over the water: threads trail from its hems.", grow=[("thread", "Plume{k}_2", 0.95, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Osprey",
    "premise": "Long crooked wings, a dark line through each lamp, and a fish carried off behind it. It is for the hang in the air just before the drop.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.4,
    "sway_hz": 0.55,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pandion haliaetus (osprey)", "kept": ["wings in a flat M", "the dark line through the lamp", "the catch carried head first, in line"],
              "changed": ["the catch is part of its body", "the sting is on the catch"], "vessel": "no hull is an osprey"},
    "spindles": [core] + limbs + [line, tip],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 38.0, 'mouth_reach': 40.0, 'attack': 'whip', 'turn_rate': 5.0, 'speed_ease': 1.8, 'aim_cone': 40.0, 'feel': 'Long, heavy and crooked: hang above a flock, then plunge and rake it with the grapnels.'},
}
