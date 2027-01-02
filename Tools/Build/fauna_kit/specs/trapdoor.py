"""The Trapdoor: a trapdoor spider. A stout polished shield, two fat fangs in front, eight short thick limbs, and a round soft pod behind.

THE REAL ANIMAL (Ctenizidae): it waits behind a hinged lid of silk and soil with its limbs on the threads, and is out and back in a blink.
THE HYPERSEA'S: N = 2, seen from above. Redrawn 2026-12-25 from the six-jawed Lurker sketch, on the same seven prisms
(renamed: a swarm fauna of the game is already called Lurker).

PRISMS: 1 on the shield and 2 on the pod a side, + 1 sting = 7.
MOTION (science): long stillness, then all eight limbs at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 33.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -22.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.6], [0, 0, -LONG - 7.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fang = rib(f"Fang{k}", None, [P(0.4, -2.6), P(0.4, 2.4), P(1.2, 5.6), P(2.8, 5.8), P(3.6, 3.2), P(3.6, 0.0), P(2.8, -2.8)], (1.4, 1.1), 1.5)
    hook = rib(f"Hook{k}", f"Fang{k}", [K.along(fang, 0.40)[0], P(2.4, 7.8), P(1.2, 9.0), P(0.3, 8.2)], (1.5, 0.6), 1.1)
    shield = rib(f"Shield{k}", "Core", [P(0.4, -1.7), P(3.0, 1.0), P(5.0, 0.8), P(6.8, -2.4), P(7.8, -7.6), P(7.0, -13.0), P(4.2, -16.4), P(1.0, -17.0)], (1.3, 1.0), 1.8)
    pod = rib(f"Pod{k}", "Core", [P(0.6, -17.4), P(5.4, -18.4), P(9.4, -23.4), P(9.8, -29.0), P(7.0, -34.4), P(2.6, -37.4), P(0.5, -37.8)], (1.3, 1.0), 2.0)
    limbs += [fang, hook, shield, pod]
    limbs.append(rib(f"Lamp{k}", f"Shield{k}", [K.along(shield, 0.10)[0]] + [P(*q) for q in loop(1.5, -1.0, 0.7, 0.7, 6)], (1.2, 1.2), 0.7))
    limbs.append(rib(f"Groove{k}", f"Shield{k}", [K.along(shield, 0.70)[0], P(3.4, -11.4), P(1.6, -10.0), P(0.4, -9.8)], (1.0, 0.8), 1.5))
    for j in range(3):          # soft folds over the pod
        s = 0.34 + 0.15 * j
        q = K.rz(K.along(pod, s)[0])
        limbs.append(rib(f"Fold{k}_{j}", f"Pod{k}", [K.along(pod, s)[0], P(q[0] * 0.5, q[1] - 1.6), P(0.3, q[1] - 2.0)], (1.1, 0.9), 1.8))
    limbs += K.leg(f"Palp{k}", shield, 0.18, [(8.0, 0.6), (9.2, 4.8), (7.4, 8.4)], a, wide=1.1, hook=1.2, sway=FORE)
    for j, (share, line) in enumerate(((0.32, [(14.0, -2.4), (19.4, 2.4), (20.8, 7.8)]), (0.46, [(15.4, -7.4), (23.0, -6.4), (28.0, -2.0)]),
                                       (0.62, [(15.0, -13.0), (22.0, -16.6), (26.6, -23.0)]), (0.76, [(12.6, -18.6), (18.4, -26.4), (21.6, -36.4)]))):
        limbs += K.leg(f"Step{k}_{j}", shield, share, line, a, wide=1.7, hook=1.8, sway=FORE if j % 2 else HIND)
    prisms += K.plates(shield, (0.54,), (0.5, 1.6, 3.4)) + K.plates(pod, (0.36, 0.60), (0.5, 1.7, 3.6))
membranes += [K.web("Fang0", "Fang1", 2), K.web("Shield0", "Shield1", 4), K.web("Pod0", "Pod1", 4)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Step{k}_0", f"Step{k}_1", f"Step{k}_2", f"Step{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 7.4, 4.6))
SKIN = ["Fang{k}", "Hook{k}", "Lamp{k}", "Groove{k}", "Palp{k}"] + [f"Fold{{k}}_{j}" for j in range(3)] + [f"Step{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the lid was shut a moment ago.", grow=[("stream", "Pod{k}", 0.7, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "out, and back, and one fewer of you.", grow=[("blade", "Pod{k}", 0.5, (1.0, 0.0, -0.3), 6.0)], thorns=["Hook{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "twenty years behind the same door.", grow=[("prop", "Pod{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "eight threads out over the ground, and a limb on each.", grow=[("thread", "Step{k}_1", 0.45, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Trapdoor",
    "premise": "A stout shield with two fat fangs in front, eight short thick limbs and a round soft pod behind.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trapdoor spider (Ctenizidae)", "kept": ["the fat fangs", "short thick limbs", "the round pod", "the wait"],
              "changed": ["no up: two faces the same", "a sting behind the pod"], "vessel": "no hull waits behind a door"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Nothing, for as long as you like. Then a rush of one body length, and it is over."},
}
