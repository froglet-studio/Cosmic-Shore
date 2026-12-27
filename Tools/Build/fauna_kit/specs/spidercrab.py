"""The Spider Crab: a small thorny pear of a shell with two horns at the thin end, hung in the middle of ten limbs far too long for it.

THE REAL ANIMAL (Macrocheira kaempferi): claw to claw it is the widest thing with joints alive, and it walks as if it were carrying itself carefully.
THE HYPERSEA'S: N = 2, seen from above. The Crab is wide with short limbs; here the shell is the smallest part.

PRISMS: 3 round the shell and 1 on a stilt a side, + 1 sting = 9.
MOTION (science): a slow wave along the stilts, tip before knee.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 36.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -23.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

STEP = {"dir": [0.4, 0, 1], "amp": 5.0, "waves": 0.4, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 17.0], [0, 0, -LONG - 36.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    shell = rib(f"Shell{k}", None, [P(2.0, 4.0), P(4.4, 1.0), P(7.6, -4.0), P(11.4, -11.0), P(12.6, -18.0), P(10.6, -24.6), P(5.6, -28.6), P(0.4, -29.4)], (1.9, 1.5), 1.8)
    horn = rib(f"Horn{k}", None, [P(2.0, 4.0), P(2.0, 8.0), P(3.4, 12.4), P(6.6, 16.6)], (1.5, 0.5), 1.8)          # the two horns, spread
    lamp = rib(f"Lamp{k}", f"Shell{k}", [K.along(shell, 0.05)[0], P(5.8, 4.4), P(7.0, 5.6), P(6.6, 3.6), P(5.0, 2.6)], (1.2, 1.0), 1.1)          # an eye on a short stalk
    limbs += [shell, horn, lamp]
    for j, s in enumerate((0.24, 0.40, 0.55, 0.69)):          # thorns round the edge
        q = K.rz(K.along(shell, s)[0])
        limbs.append(rib(f"Thorn{k}_{j}", f"Shell{k}", [K.along(shell, s)[0], P(q[0] + 2.8, q[1] + S + (1.6, 0.8, -0.6, -2.0)[j])], (1.1, 0.4), 1.4, sway=STILL))
    for j, (r, z, w) in enumerate(((3.6, -7.0, 1.5), (6.4, -14.6, 2.0), (4.0, -22.4, 1.8))):          # lumps on the shell
        limbs.append(rib(f"Lump{k}_{j}", "Core", [[0, 0, z - S], P(r - w, z)] + [P(r - w * math.cos(u * 2 * math.pi / 7), z + w * math.sin(u * 2 * math.pi / 7)) for u in range(1, 8)], (0.8, 1.2), 1.6))
    for j, (s, pts) in enumerate(((0.36, ((24.0, -3.0), (33.0, -4.0), (46.0, -10.0), (50.0, -14.0), (56.0, -27.0))), (0.46, ((26.0, -11.0), (37.0, -14.6), (48.0, -26.0), (51.0, -31.0), (54.0, -45.0))),
                                  (0.56, ((25.0, -21.0), (35.0, -28.0), (42.0, -42.0), (43.6, -47.0), (43.0, -60.0))), (0.66, ((20.0, -31.0), (27.6, -40.0), (31.0, -54.0), (31.0, -59.0), (27.0, -70.0))))):
        limbs += K.leg(f"Stilt{k}_{j}", shell, s, [(r, z - S) for r, z in pts], a, wide=1.3, hook=2.0, lift=0.10, sway=dict(STEP, phase=0.7 * j))
    arm = rib(f"Reach{k}", f"Shell{k}", [K.along(shell, 0.20)[0], P(15.0, 5.6), P(26.0, 8.6), P(36.0, 3.0), P(44.0, -1.0)], (2.0, 1.6), 2.2, sway=FORE)          # the long claw arm
    palm = rib(f"Palm{k}", f"Reach{k}", [P(44.0, -1.0), P(48.0, 1.6), P(53.0, 0.6), P(58.6, -4.0)], (2.0, 0.6), 1.8, sway=FORE)
    thumb = rib(f"Thumb{k}", f"Reach{k}", [P(44.0, -1.0), P(47.0, -4.6), P(52.0, -5.6), P(58.0, -5.6)], (1.6, 0.6), 1.8, sway=FORE)
    limbs += [arm, palm, thumb]
    prisms += K.plates(shell, (0.42, 0.60, 0.78), (0.5, 1.8, 3.6)) + K.plates(limbs[-6], (0.24,), (0.5, 1.5, 3.4))
membranes += [K.web("Shell0", "Shell1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stilt{k}_0", f"Stilt{k}_1", f"Stilt{k}_2", f"Stilt{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 35.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Thorn{{k}}_{j}" for j in range(4)] + [f"Lump{{k}}_{j}" for j in range(3)] + [f"Stilt{{k}}_{j}Hook" for j in range(4)]

K.stout_all(["Reach#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "ten long steps, one after another, and it has moved a little.", grow=[("stream", "Reach{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "thorns on a thing with this much reach.", grow=[("blade", "Shell{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Reach{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a fist, carried by ten ladders.", grow=[("prop", "Shell{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the room is wide. It is wider.", grow=[("thread", "Stilt{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "SpiderCrab",
    "premise": "It could shake hands with somebody across the street. It is thinking about whether to.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Japanese spider crab (Macrocheira kaempferi)", "kept": ["limbs far longer than the shell", "two spread horns", "a thorny pear of a shell"],
              "changed": ["no up: two faces the same", "a sting behind the shell"], "vessel": "no hull is mostly reach"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "You arrive a limb at a time. Reach first, body after."},
}
