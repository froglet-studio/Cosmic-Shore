"""The Barn Owl: two huge round eyes between two broad silent wings.

THE REAL ANIMAL (Tyto alba): a face that is a dish, broad rounded wings with slotted tips and a comb-soft hem, a short tail.
It quarters the ground on slow deep strokes and makes no sound.
THE HYPERSEA'S: N = 2. The face is what names an owl, so it is TWO great eye-dishes, side by side, square to the way it flies: from
ahead you meet the eyes with a wing out at each side. (The Owl of 2026-12 had four wings and one square dish: a flower.)

PRISMS: 7 on each wing + 2 round each dish + 1 sting = 19.
MOTION (science): slow deep strokes with long glides between them; the slotted tips bend up on the downstroke.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
STROKE = {"dir": [1, 0, 0], "amp": 11.0, "waves": 0.25, "pow": 1.7}


def off(r, y, a, z):
    """A point r out along this copy's angle and y to its side, turned with the copy (law L6)."""
    return K.polar(math.hypot(r, y), a + math.atan2(y, r), z)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -18.0], [0, 0, -24.0]], girth=(3.0, 1.0), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -24.0], [0, 0, -31.0], [0, 0, -37.0]], girth=(0.4, 0.12), design="whip", sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.lifted(r, a, z - 4.0, 17.0 * (max(0.0, r - 6.0) / 40.0) ** 1.5)      # the wings are held in a V
    # the dish: a rim, and a second line that leaves the rim, closes to a small ring and goes round with it
    rim, iris, C, R = [], [], 7.2, 6.5
    for i in range(17):
        t = i / 16
        th = math.pi + 2 * math.pi * t
        q = 2.3 + (R - 2.3) * max(0.0, 1 - 6 * t) ** 2
        rim.append(off(C + R * math.cos(th), R * math.sin(th), a, 2.6 + 0.9 * (1 - math.cos(2 * math.pi * t)) / 2))
        iris.append(off(C + q * math.cos(th), q * math.sin(th), a, 2.6 - 2.0 * (R - q) / R * 0.6))
    dish = K.grown(f"Dish{k}", None, rim, girth=(0.6, 0.6), design="spar", section=2, step=2.6, barbs={"count": 14, "length": [1.6, 1.6], "angle": 90.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1})
    pupil = K.grown(f"Iris{k}", f"Dish{k}", iris, girth=(0.35, 0.5), design="vein", step=2.4)
    lead = K.grown(f"Lead{k}", "Core", [P(1.5, -3.5), P(12.0, -0.5), P(24.0, -0.2), P(34.0, -3.5), P(40.0, -9.5)], girth=(1.1, 0.25), design="spar", section=2, step=2.6, sway=STROKE)
    mid = K.grown(f"Mid{k}", "Core", [P(1.4, -9.0), P(12.0, -9.5), P(24.0, -10.0), P(34.0, -12.5), P(41.0, -16.0)], girth=(0.5, 0.15), design="vein", section=2, step=2.8, sway=dict(STROKE, phase=0.3))
    hem = K.grown(f"Hem{k}", "Core", [P(1.2, -15.5), P(10.0, -20.0), P(21.0, -22.5), P(31.0, -22.5), P(38.0, -22.0)], girth=(0.5, 0.15), design="rachis", section=2, step=2.8, sway=dict(STROKE, phase=0.6),
                   barbs={"count": 11, "length": [2.6, 3.4], "angle": 78.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.25})
    slot = K.grown(f"Slot{k}", f"Lead{k}", [K.along(lead, 0.8)[0], P(41.0, -7.0), P(47.0, -11.0), P(51.0, -17.0)], girth=(0.4, 0.1), design="rachis", sway=dict(STROKE, amp=8.0),
                    barbs={"count": 7, "length": [2.0, 1.4], "angle": 45.0, "sides": 2, "flutter": 0.2})
    fan = K.grown(f"Fan{k}", "Core", [P(0.6, -18.5), P(5.0, -24.0), P(11.0, -29.0), P(16.0, -32.0)], girth=(0.5, 0.15), design="spar", sway={"dir": [1, 0, 0], "amp": 1.5, "waves": 0.4})
    fan_in = K.grown(f"FanIn{k}", "Core", [P(0.3, -19.5), P(1.8, -25.0), P(4.4, -30.5), P(6.0, -34.0)], girth=(0.3, 0.1), design="vein", sway={"dir": [1, 0, 0], "amp": 1.5, "waves": 0.4})
    limbs += [dish, pupil, lead, mid, hem, slot, fan, fan_in]
    membranes += [K.web(lead, mid, 7), K.web(mid, hem, 7), K.web(dish, pupil, 4), K.web(fan, fan_in, 4)]
    prisms += K.plates(lead, (0.42, 0.64, 0.86), (0.5, 1.8, 3.8)) + K.plates(hem, (0.45, 0.68, 0.9), (0.5, 1.8, 3.8)) + K.plates(slot, (0.7,), (0.5, 1.4, 3.4)) + K.plates(fan, (0.8,)) + K.plates(mid, (0.94,), (0.5, 1.4, 3.4))
prisms.append(K.sting(tail, -36.8, 5.0))


FORMS = {
    "Time": K.form(limbs, N, "the quartering flight: soft ribbons off the slotted tips.",
                  grow=[("stream", "Slot{k}", 0.95, (0.5, -0.3, -1.0), 48.0)]),
    "Charge": K.form(limbs, N, "the talon in the dark: a great curved claw under each wing.",
                    grow=[("blade", "Mid{k}", 0.55, (0.15, 0.5, -1.0), 44.0, -9.0)], thorns=["Lead{k}"], bare=["Mid{k}"]),
    "Mass": K.form(limbs, N, "the old owl of the barn: braced, broad and still.",
                  grow=[("prop", "Lead{k}", 0.92, (1.0, -0.4, 0.6), 30.0, -5.0)], struts=[("Lead{k}", 0.45, "Hem{k}", 0.45), ("Lead{k}", 0.72, "Hem{k}", 0.72)]),
    "Space": K.form(limbs, N, "a white shape and no sound: threads trail from its wings.",
                   grow=[("thread", "Hem{k}", 0.95, (0.35, -0.2, -1.0), 38.0), ("thread", "Lead{k}", 0.9, (0.5, 0.1, 1.0), 30.0)]),
}


SPEC = {
    "species": "BarnOwl",
    "premise": "The silent one: two huge round eyes between two broad soft wings. It is for the moment you find that it has been "
               "looking at you the whole time.",
    "role": "predator",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 0.42,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tyto alba (barn owl)", "kept": ["the face as a pair of dishes", "broad rounded wings with slotted tips", "a comb-soft hem", "slow silent strokes"],
              "changed": ["either face is the owl", "a sting beyond its tail"], "vessel": "no hull is an owl"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 25.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 4.5, "speed_ease": 0.9,
                   "feel": "Slow, soft and soundless. It glides on and on, and it sees far ahead."},
}
