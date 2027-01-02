"""The Wasp: a thread-waisted hunter. A small round body, then a waist as thin as a wire and as long again, then a pear of a pod with the sting in it.

THE REAL ANIMAL (Sceliphron, the mud dauber): it carries paralysed spiders home on the wing and bobs its long waist as it walks.
THE HYPERSEA'S: N = 2, seen from above. Redrawn 2026-12-25 from a four-bladed sketch, on the same nine prisms. The Hornet is the thick one.

PRISMS: 2 on each fore vane, 1 on the flank and 1 on the pod a side, + 1 sting = 9.
MOTION (science): the vanes hum, and the pod dips on its waist.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -31.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

HUM = {"dir": [1, 0, 0], "amp": 3.4, "waves": 0.25, "pow": 1.4}
DIP = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.3, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.10 * r)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 3.4), P(2.4, 3.6), P(4.4, 2.0), P(4.4, -1.0), P(2.6, -2.8), P(0.4, -2.8)], (1.2, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.60)[0]] + [P(*q) for q in loop(3.2, 0.6, 0.9, 1.6, 7)], (1.2, 1.2), 0.9)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.36)[0], P(2.4, 5.4), P(1.2, 7.0), P(0.3, 6.4)], (1.2, 0.8), 1.1)
    feel = rib(f"Feel{k}", f"Face{k}", [K.along(face, 0.46)[0], P(4.6, 7.0), P(6.4, 10.0), P(9.4, 11.6), P(12.2, 11.2)], (1.1, 0.7), 1.8, sway=FORE)
    side = rib(f"Side{k}", "Core", [P(0.4, -3.6), P(3.4, -4.2), P(5.0, -7.4), P(4.6, -12.0), P(2.6, -15.6), P(0.8, -17.0)], (1.2, 0.9), 1.6)
    waist = rib(f"Waist{k}", "Core", [P(0.5, -16.6), P(0.6, -23.0), P(0.7, -29.0), P(1.0, -32.0)], (0.9, 0.9), 2.2, sway=DIP)
    pod = rib(f"Pod{k}", "Core", [P(0.5, -31.4), P(2.4, -33.6), P(4.6, -38.0), P(4.4, -42.6), P(2.4, -47.4), P(0.5, -49.6)], (1.2, 0.9), 1.7, sway=DIP)
    limbs += [face, lamp, jaw, feel, side, waist, pod]
    for j in range(4):          # rings round the pod
        s = 0.30 + 0.14 * j
        q = K.rz(K.along(pod, s)[0])
        limbs.append(rib(f"Ring{k}_{j}", f"Pod{k}", [K.along(pod, s)[0], P(q[0] * 0.5, q[1] - 0.9), P(0.3, q[1] - 1.1)], (1.6, 1.4), 1.2, sway=DIP))
    fore = rib(f"Vane{k}", f"Side{k}", [K.along(side, 0.28)[0], U(12.0, -7.4), U(22.0, -11.0), U(31.0, -18.0), U(33.0, -22.4)], (1.4, 0.8), 2.4, sway=HUM)
    rear = rib(f"Rear{k}", f"Side{k}", [K.along(side, 0.40)[0], U(11.0, -13.0), U(21.0, -19.4), U(29.0, -23.8), U(33.0, -22.8)], (0.9, 0.6), 2.4, sway=HUM)
    hind = rib(f"Hind{k}", f"Side{k}", [K.along(side, 0.52)[0], U(10.0, -15.6), U(18.4, -21.6), U(24.4, -26.4), U(25.0, -28.4)], (1.0, 0.6), 2.4, sway=dict(HUM, phase=-0.3))
    edge = rib(f"Edge{k}", f"Side{k}", [K.along(side, 0.62)[0], U(7.6, -19.6), U(14.0, -26.6), U(21.0, -29.8), U(24.8, -28.8)], (0.8, 0.5), 2.4, sway=dict(HUM, phase=-0.3))
    limbs += [fore, rear, hind, edge]
    membranes += [K.web(fore, rear, 4), K.web(hind, edge, 3)]
    limbs += K.leg(f"Step{k}_0", side, 0.20, [(11.0, -3.6), (17.0, 0.4), (22.4, 1.0)], a, wide=0.6, hook=1.4, lift=-0.14, sway=FORE)
    limbs += K.leg(f"Step{k}_1", side, 0.70, [(8.0, -22.0), (7.4, -34.0), (10.4, -44.0), (11.6, -54.0)], a, wide=0.7, hook=1.6, lift=-0.14, sway=HIND)
    prisms += K.plates(fore, (0.44, 0.70), (0.5, 1.5, 3.2)) + K.plates(side, (0.46,), (0.5, 1.4, 3.0)) + K.plates(pod, (0.52,), (0.5, 1.5, 3.2))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3), K.web("Pod0", "Pod1", 3)]
prisms.append(K.sting(tail, -LONG - 7.6, 5.6))
SKIN = ["Face{k}", "Lamp{k}", "Jaw{k}", "Feel{k}", "Waist{k}", "Rear{k}", "Hind{k}", "Edge{k}"] + [f"Ring{{k}}_{j}" for j in range(4)]

K.stout_all(["Step#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "one more ball of mud, and one more.", grow=[("stream", "Vane{k}", 0.97, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "it does not kill them. it keeps them.", grow=[("blade", "Pod{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Vane{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a row of clay jars, each with something in it.", grow=[("prop", "Pod{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a very thin line between two halves of a plan.", grow=[("thread", "Vane{k}", 0.97, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Wasp",
    "premise": "A thread-waisted hunter: a small round body, a waist as thin as a wire, and a pear of a pod with the sting in it.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 2.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mud dauber (Sceliphron)", "kept": ["the wire of a waist", "the ringed pod", "the long trailing hind limbs"],
              "changed": ["no up: two faces the same"], "vessel": "no hull is cut in two like this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.4, "feel": "Quick and exact. It hangs, it dips its pod, it is somewhere else."},
}
