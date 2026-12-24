"""The Tumbleweed: an open ball of twigs with a light in it, that never stops rolling.

THE REAL THING (Salsola tragus, the prickly Russian thistle): a round bush that dries, snaps off at the root and rolls for miles, dropping
seed as it goes. All curve and no middle: every twig arches round the outside of the ball and forks into finer ones.
THE HYPERSEA'S: here the wind is its own. N = 6 round the axis it travels on. Every main twig leaves the light, swings out and round
the same way, so the ball has a turn in it even standing still; the forks swing the other way and close the net.

PRISMS: 2 on each main twig (12) + 1 on each fork (6) + 1 sting = 19.
MOTION (bonkers on purpose): the whole ball winds and unwinds about its axis, twigs lagging toward the tips, so it seems to roll.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 6
R, CZ, SQUASH = 31.0, -15.0, 0.62          # a cushion more than a ball: wider than it is deep
ROLL = {"dir": "tangent", "amp": 7.0, "waves": 0.35, "pow": 1.3}


def ball(th, turn, a, r=R):
    """A point on the ball: th down from its front pole, `turn` radians further round than this copy's angle."""
    return K.polar(r * math.sin(th), a + turn, CZ + SQUASH * r * math.cos(th))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -34.0]], girth=(1.0, 0.3), design="core", section=2, step=4.0)
tail = K.grown("Tail", "Core", [[0, 0, -34.0], [0, 0, -44.0], [0, 0, -56.0]], girth=(0.3, 0.1), design="whip", sway={"dir": "tangent", "amp": 0.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    twig = K.grown(f"Twig{k}", None, [K.polar(1.4, a, -0.4), K.polar(8.0, a + 0.10, 2.4)] + [ball(th, 0.25 + 0.55 * (th - 0.5), a) for th in (0.72, 1.1, 1.5, 1.9, 2.3, 2.68)], girth=(0.75, 0.15), design="spar", section=2, step=3.6, sway=ROLL,
                   barbs={"count": 10, "length": [3.6, 2.2], "angle": 48.0, "sides": 2, "dir": "tangent", "flutter": 0.3, "from": 0.2, "to": 1.0})
    s0, s1 = K.along(twig, 0.34)[0], K.along(twig, 0.6)[0]
    b0, b1 = math.atan2(s0[1], s0[0]) - a, math.atan2(s1[1], s1[0]) - a
    fork = K.grown(f"Fork{k}", f"Twig{k}", [s0] + [ball(1.0 + 0.36 * j, b0 - 0.16 * j - 0.05 * j * j, a, R * (1.0 + 0.03 * j)) for j in range(1, 5)], girth=(0.45, 0.1), design="spar", section=2, step=3.6, sway=dict(ROLL, amp=5.0, phase=0.4),
                   barbs={"count": 7, "length": [3.2, 2.0], "angle": 48.0, "sides": 2, "dir": "tangent", "flutter": 0.3, "from": 0.1, "to": 1.0})
    spur = K.grown(f"Spur{k}", "Core", [K.polar(0.8, a + 0.5, -9.0), K.polar(6.0, a + 0.7, -9.5), K.polar(11.5, a + 1.05, -13.0), K.polar(14.0, a + 1.55, -19.0), K.polar(13.0, a + 2.1, -25.0)], girth=(0.4, 0.1), design="spar", section=2, step=3.6, sway=dict(ROLL, amp=3.0),
                   barbs={"count": 6, "length": [2.6, 1.8], "angle": 50.0, "sides": 2, "dir": "tangent", "flutter": 0.3, "from": 0.2, "to": 1.0})
    limbs += [twig, fork, spur]
    prisms += K.plates(twig, (0.5, 0.78), (0.6, 1.2, 4.0)) + K.plates(fork, (0.66,), (0.6, 1.1, 3.6))
prisms.append(K.sting(tail, -55.6, 4.5))


FORMS = {
    "Time": K.form(limbs, N, "the open road: seed ribbons fly from every twig.",
                  grow=[("stream", "Fork{k}", 0.95, (1.0, -0.3, 1.0), 46.0)]),
    "Charge": K.form(limbs, N, "all thorn: six long spikes stand off the ball.",
                    grow=[("blade", "Twig{k}", 0.5, (1.0, 0.25, 0.3), 24.0)]),
    "Mass": K.form(limbs, N, "the thicket: twig braced to twig.",
                  grow=[("prop", "Fork{k}", 0.9, (0.5, -1.0, 0.0), 20.0)],
                  struts=[("Twig{k}", 0.62, "Fork{k}", 0.62), ("Spur{k}", 0.6, "Fork{k}", 0.85)]),
    "Space": K.form(limbs, N, "what the wind left: a few threads and the light.",
                   grow=[("thread", "Twig{k}", 0.92, (0.7, 0.9, -1.0), 58.0)]),
}


SPEC = {
    "species": "Tumbleweed",
    "premise": "An open ball of twigs with a light caught in it, that never stops rolling. It is for company on an empty road.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 7.0,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Salsola tragus (the tumbleweed)", "kept": ["every twig arches round the outside", "twigs fork into finer ones", "it rolls and drifts"],
              "changed": ["it carries its own wind", "a sting trails from it"], "vessel": "no hull is a bush"},
    "spindles": [core] + limbs + [tail],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.9, "suction": {"shape": "all"}, "aim_cone": 180.0,
                   "feel": "You do not steer it so much as lean. It eats whatever it rolls past."},
}
