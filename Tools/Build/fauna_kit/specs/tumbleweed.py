"""The Tumbleweed: an open ball of twigs with a light in it, that never stops rolling.

THE REAL THING (Salsola tragus, the prickly Russian thistle): a round bush that dries, snaps off at the root and rolls for miles, dropping
seed as it goes. All curve and no middle: every twig arches round the outside of the ball and forks into finer ones.
THE HYPERSEA'S: here the wind is its own. Five twigs, no two bent the same way, make a third of the ball, and the third is turned
round three times: a tangle that still keeps the law of symmetry. (Its first draft had six like petals round a long tail, and
both readers called it a jellyfish, then a flower.)

PRISMS: 6 on each third (18) + 1 sting = 19.
MOTION (bonkers on purpose): the whole ball winds and unwinds about its axis, twigs lagging toward the tips, so it seems to roll.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
R, CZ = 27.0, -21.0
ROLL = {"dir": "tangent", "amp": 6.0, "waves": 0.35, "pow": 1.3}
# each third of the ball: (where it leaves the light, first heading, the way it turns, how far round it goes)
TWIGS = ((-1.4, (0.30, 1.0, 0.45), (1.0, -0.2, 0.5), 2.9), (-9.0, (1.0, 0.1, 0.10), (-0.1, 0.35, 1.0), 3.0), (-17.0, (0.75, -0.6, -0.55), (0.5, 0.9, 0.2), 2.8),
         (-25.0, (0.2, 0.9, -0.55), (0.2, -0.55, 1.0), 2.9), (-5.0, (-0.45, 0.6, 0.8), (0.9, 0.55, -0.35), 2.6))


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return [c / n for c in v]


def arc(z0, go, about, far, a):
    """One twig: out of the light at z0 along `go`, then round the outside of the ball about the axis `about`."""
    u = unit(go)
    w = unit(about)
    w = unit([w[i] - u[i] * sum(w[j] * u[j] for j in range(3)) for i in range(3)])
    v = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]]
    pts = [[0.0, 0.0, z0]] + [[R * f * (math.cos(th) * u[i] + math.sin(th) * v[i]) + (CZ if i == 2 else 0.0) for i in range(3)]
                              for f, th in [(0.62, 0.06)] + [(0.92 + 0.08 * math.sin(1.9 * j), 0.30 + (far - 0.30) * j / 6) for j in range(7)]]
    c, s = math.cos(a), math.sin(a)
    return [[p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]] for p in pts]


core = K.grown("Core", None, [[0, 0, -1.4], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -40.0]], girth=(0.7, 0.3), design="core", section=2, step=4.0)
tail = K.grown("Tail", "Core", [[0, 0, -40.0], [0, 0, -47.0], [0, 0, -54.5]], girth=(0.3, 0.1), design="whip", sway={"dir": "tangent", "amp": 0.0})
limbs, prisms = [], []
for k, a in enumerate(K.angles(N)):
    for j, (z0, go, about, far) in enumerate(TWIGS):
        twig = K.grown(f"Twig{k}{j}", "Core", arc(z0, go, about, far, a), girth=(0.8, 0.2), design="spar", section=2, step=4.2, sway=dict(ROLL, phase=0.5 * j),
                       barbs={"count": 9, "length": [6.5, 3.5], "angle": 42.0, "sides": 2, "flutter": 0.25, "from": 0.25, "to": 1.0})
        limbs.append(twig)
        prisms += K.plates(twig, ((0.62, 0.86), (0.55,), (0.55,), (0.55,), (0.8,))[j], (0.6, 1.2, 4.0))
prisms.append(K.sting(tail, -54.0, 4.5))
FORMS = {
    "Time": K.form(limbs, N, "the open road: seed ribbons fly from every twig.",
                  grow=[("stream", "Twig{k}1", 0.97, (1.0, -0.3, 0.8), 44.0), ("stream", "Twig{k}4", 0.97, (0.9, 0.3, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "all thorn: long spikes stand off the ball.",
                    grow=[("blade", "Twig{k}0", 0.6, (1.0, 0.1, 0.3), 26.0), ("blade", "Twig{k}3", 0.5, (1.0, -0.3, -0.6), 22.0)]),
    "Mass": K.form(limbs, N, "the thicket: twig braced to twig.",
                  grow=[("prop", "Twig{k}2", 0.8, (1.0, -0.4, 0.4), 18.0)], struts=[("Twig{k}0", 0.5, "Twig{k}1", 0.5), ("Twig{k}3", 0.6, "Twig{k}2", 0.6)]),
    "Space": K.form(limbs, N, "what the wind left: a few threads and the light.",
                   grow=[("thread", "Twig{k}1", 0.92, (0.8, 0.4, -1.0), 58.0), ("thread", "Twig{k}3", 0.9, (1.0, -0.2, 1.0), 44.0)]),
}


SPEC = {
    "species": "Tumbleweed",
    "premise": "An open ball of twigs with a light caught in it, that never stops rolling. It is for company on an empty road.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Salsola tragus (the tumbleweed)", "kept": ["every twig arches round the outside", "every twig is thorned with finer ones", "it rolls and drifts"],
              "changed": ["it carries its own wind", "a sting trails from it"], "vessel": "no hull is a bush"},
    "spindles": [core] + limbs + [tail],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.9, "suction": {"shape": "all"}, "aim_cone": 180.0,
                   "feel": "You do not steer it so much as lean. It eats whatever it rolls past."},
}
