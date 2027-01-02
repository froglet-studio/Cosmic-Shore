"""The Dungbeetle: a round beetle with a face like a rake, toothed digging arms, and behind it, held by two long bent legs, a ball bigger than it is.

THE REAL ANIMAL (Scarabaeus and Kheper): it rolls backwards, head down, in a dead straight line, and steers by the Milky Way.
THE HYPERSEA'S: N = 2, seen from above. The Scarab is a jewel with its cases shut; this one is a labourer with its load.

PRISMS: 1 on the case, 1 on the middle limb and 3 round the ball a side, + 1 sting = 11.
MOTION (science): the ball turns as the hind legs walk on it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -27.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

S = 3.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 20.0], [0, 0, -LONG - 40.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 40.0], [0, 0, -LONG - 44.0], [0, 0, -LONG - 48.0]], girth=(0.7, 0.2), design="spar", step=2.0, sway=SWING)
limbs.append(rope)
C, R = -60.0, 20.6
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.12 * r)
    rake = [P(1.8, 1.4), P(9.0, 1.0), P(11.4, 3.6)]
    for j, (r, z) in enumerate(((10.4, 7.0), (7.0, 9.8), (2.6, 11.0))):                  # the rake: teeth cut in the front of the face
        rake += [P(r + 1.0, z - 1.4), P(r + 0.6, z + 2.2), P(r - 1.2, z - 0.2)]
    face = rib(f"Rake{k}", None, rake + [P(0.2, 9.4)], (1.3, 1.1), 1.2)
    lamp = rib(f"Lamp{k}", f"Rake{k}", [K.along(face, 0.16)[0]] + [P(*q) for q in loop(7.4, 3.6, 0.9, 0.9, 7)], (1.2, 1.2), 0.8)
    neck = rib(f"Plate{k}", None, [P(1.8, 1.4), P(8.0, 0.0), P(13.4, -2.0), P(15.6, -7.0), P(13.0, -12.0), P(0.5, -13.0)], (1.5, 1.2), 2.0)
    case = rib(f"Case{k}", "Core", [P(0.5, -14.0), P(13.0, -13.6), P(15.4, -20.0), P(13.6, -28.0), P(8.0, -33.4), P(0.5, -35.0)], (1.4, 1.1), 2.0)
    seam = rib(f"Seam{k}", "Core", [P(0.5, -14.0), P(0.9, -24.0), P(0.5, -35.0)], (0.8, 0.7), 2.8)
    limbs += [face, lamp, neck, case, seam]
    for j, r in enumerate((5.0, 9.4)):                      # furrows on the case
        limbs.append(rib(f"Furrow{k}_{j}", f"Case{k}", [K.along(case, 0.10 + 0.09 * j)[0], P(r, -20.0), P(r * 0.92, -27.0), P(r * 0.72, -32.0)], (0.7, 0.6), 2.4))
    dig = rib(f"Dig{k}", f"Plate{k}", [K.along(neck, 0.44)[0], P(20.0, -1.6), P(24.0, 4.6), P(22.0, 11.6)], (2.6, 1.2), 1.7, sway=FORE,
              barbs={"count": 4, "length": [3.0, 2.4], "angle": 70.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, a, 0.0)], "from": 0.45, "to": 0.98, "flutter": 0.0})
    mid = rib(f"Mid{k}", "Core", [P(0.6, -16.0), U(18.0, -17.0), U(26.0, -20.0), U(31.0, -27.0), U(36.0, -28.6)], (2.0, 0.7), 2.4, sway=HIND)
    push = rib(f"Push{k}", "Core", [P(0.6, -25.0), U(16.0, -29.0), U(27.0, -36.0), U(28.0, -46.0), U(22.4, -54.0), U(17.6, -59.0)], (2.2, 0.7), 2.4, sway=HIND)
    limbs += [dig, mid, push]
    arc = [(R * math.sin(math.pi * i / 12), C + R * math.cos(math.pi * i / 12)) for i in range(13)]
    ball = rib(f"Ball{k}", "Tail", [P(max(0.2, r), z) for r, z in arc], (1.6, 1.6), 2.6)
    limbs.append(ball)
    for j, m in enumerate((0.36, 0.72)):                    # lines of longitude, so it is round and not a plate
        limbs.append(rib(f"Meridian{k}_{j}", "Tail", [P(max(0.2, r * m), z) for r, z in arc], (0.8, 0.8), 3.0))
    for j, i in enumerate((3, 6, 9)):                       # and of latitude, bowed
        r, z = arc[i]
        limbs.append(rib(f"Hoop{k}_{j}", f"Ball{k}", [P(r, z), P(r * 0.7, z - 1.6), P(r * 0.35, z - 2.4), P(0.2, z - 2.7)], (0.8, 0.8), 2.4))
    prisms += K.plates(case, (0.42,), (0.5, 1.8, 3.8)) + K.plates(mid, (0.62,), (0.5, 1.5, 3.4)) + K.plates(ball, (0.28, 0.50, 0.72), (0.6, 1.9, 4.2))
membranes += [K.web("Plate0", "Plate1", 2), K.web("Case0", "Seam0", 2), K.web("Case1", "Seam1", 2)]
membranes.append(K.web(f"Ball0", f"Ball1", 4, every=2.6))
prisms.append(K.sting(tail, -LONG - 47.6, 5.0))
SKIN = ["Lamp{k}", "Furrow{k}_0", "Furrow{k}_1", "Hoop{k}_0", "Hoop{k}_1", "Hoop{k}_2", "Seam{k}"]
FORMS = {
    "Time": K.form(limbs, N, "downhill, and it has let go of the brakes.", grow=[("stream", "Mid{k}", 0.9, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "nobody touches the ball.", grow=[("blade", "Case{k}", 0.45, (1.0, 0.0, -0.3), 6.0)], thorns=["Mid{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the ball, mostly.", grow=[("prop", "Case{k}", 0.45, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "steering by the brightest thing in the sky.", grow=[("thread", "Mid{k}", 0.95, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Dungbeetle",
    "premise": "A face like a rake, two digging arms, and a ball twice its own size held behind it. It walks backwards in a perfectly straight line. Do not ask what is in the ball.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dung beetle (Scarabaeus and Kheper)", "kept": ["a ball bigger than itself", "the raked face", "toothed digging arms", "long bent hind legs on the ball"],
              "changed": ["no up: two faces the same", "a sting out of the far side of the ball"], "vessel": "no hull pushes a ball"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Heavy at the back. Once it is rolling it would rather keep rolling."},
}
