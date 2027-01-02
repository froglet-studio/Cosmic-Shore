"""The Astrochelys: two radiated tortoises, tail to tail.

THE REAL ANIMAL (Astrochelys radiata): every plate of its shell has a yellow star on it, and a clever person can sit and count the rays. Captain Cook is said to have given one to the royal family of Tonga in 1777, and it wandered about the palace garden, was run over by a cart and kicked by a horse, was given the rank of chief, and died in 1965. In the south of Madagascar it is held to be wrong to touch one, and people walk round.

THE HYPERSEA'S: N = 2. Two radiated tortoises seen side on, tails to the heart, facing out: a tall round dome of a shell with a solid star of rays on each plate, a rim along the bottom of it, a blunt head on a stretched neck and thick legs like posts.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): walk round.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -8.0, 26.0, 13.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 7.0), P(24.0, 10.0), P(44.0, 10.0), P(60.0, 7.0), P(68.0, -2.0), P(78.0, -14.0), P(90.0, -18.0), P(99.0, -23.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -9.0), P(9.0, -25.0), P(20.0, -41.0), P(36.0, -48.0), P(52.0, -43.0), P(63.0, -28.0), P(68.0, -14.0), P(76.0, -26.0), P(86.0, -33.0), P(96.0, -31.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    rim = rib(f"Rim{k}", f"Fore{k}", [K.along(top, 0.07)[0], P(20.0, -3.0), P(38.0, -1.0), P(54.0, -4.0), P(67.0, -14.0)], (1.6, 1.6), 9.0, normal=out)          # the rim of the shell
    limbs.append(rim)
    for q, (r0, z0) in enumerate(((21.0, -34.0), (37.0, -41.0), (53.0, -35.0))):          # a star on every plate: rays spreading from its top
        near = min((K.along(low, v / 80)[0] for v in range(81)), key=lambda p: math.dist(p, P(r0, z0 - 7.0)))
        arm = rib(f"Star{k}_{q}", f"Hind{k}", [near, P(r0, z0)], (1.3, 1.3), 9.0, normal=out)
        limbs.append(arm)
        lean = (q - 1) * -3.0
        for v, (d1, d2) in enumerate(((-7.6, -2.6), (2.6, 7.6))):
            x = rib(f"Ray{k}_{q}_{v}", f"Star{k}_{q}", [K.along(arm, 0.97)[0], P(r0 + d1 + lean, z0 + 27.0 - abs(d1) * 0.7)], (1.0, 1.2), 14.0, normal=out)
            y = rib(f"RayIn{k}_{q}_{v}", f"Star{k}_{q}", [K.along(arm, 0.97)[0], P(r0 + d2 + lean, z0 + 27.0 - abs(d2) * 0.7)], (1.0, 1.2), 14.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 4))
    for q, (r0, f) in enumerate(((17.0, -2.0), (55.0, 3.0))):          # legs like posts
        a0, a1 = (min((K.along(top, v / 80)[0] for v in range(81)), key=lambda p: math.dist(p, P(r0 + d, 9.0))) for d in (-5.0, 6.0))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 5.0 + f, 20.0), P(r0 - 6.0 + f, 28.0), P(r0 + 7.0 + f, 28.0), P(r0 + 6.0 + f, 19.0), a1], (2.8, 2.2), 7.0, normal=out, sway=WALK))
    limbs.append(rib(f"Mask{k}", f"Hind{k}", [K.along(low, 0.93)[0], P(89.0, -28.0), P(93.0, -26.0)], (1.4, 1.4), 5.0, normal=out))          # an eye
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Rim{k}", "Mask{k}"] + [f"Star{{k}}_{q}" for q in range(3)] + [f"{w}{{k}}_{q}_{v}" for w in ("Ray", "RayIn") for q in range(3) for v in range(2)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "people walk round.", grow=[("stream", "Stride{k}_0", 0.4, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "the rank of chief.", grow=[("blade", "Stride{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "count the rays.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "no hurry since 1777.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Astrochelys",
    "premise": "Two radiated tortoises, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Radiated tortoises (Astrochelys radiata)", "kept": ["two tortoises side on, tails to the heart, facing out", "a tall dome of a shell with a solid star of rays on each plate", "a blunt head on a stretched neck, legs like posts"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Walk round."},
}
