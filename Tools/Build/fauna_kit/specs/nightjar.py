"""The Nightjar: a wide-mouthed soft bird of the dusk, and from the middle of each wing one bare shaft trails back twice as long as the bird, with a flag at its end.

THE REAL ANIMAL (Caprimulgus longipennis): two flags follow it through the dark and look like two small birds chasing it.
THE HYPERSEA'S: N = 2, seen from above. The Tern has streamers on its tail; these are on the wings.

PRISMS: 2 on the wing, 1 on the flag and 1 on the flank a side, + 1 sting = 9.
MOTION (science): slow stiff beats; each flag rises a moment after its wing falls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 32.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
TRAIL = {"dir": [0.5, 1, 0], "amp": 6.0, "waves": 0.6, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 18.0], [0, 0, -LONG - 36.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 2.2), P(4.6, 4.0), P(5.0, 7.0), P(3.4, 9.6), P(1.0, 10.4), P(0.2, 11.8)], (1.6, 1.2), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.30)[0]] + [P(*q) for q in loop(3.4, 5.8, 1.2, 1.3, 8)], (1.5, 1.4), 0.9)
    side = rib(f"Side{k}", None, [P(2.2, 2.2), P(5.8, -1.4), P(6.4, -8.0), P(5.0, -16.0), P(3.0, -22.0), P(4.6, -30.0), P(5.4, -37.0), P(0.4, -38.0)], (1.6, 1.1), 1.9)
    limbs += [cap, lamp, side]
    for j in range(3):          # bristles round the wide mouth
        q = K.along(cap, 0.52 + 0.14 * j)[0]
        z = K.rz(q)
        limbs.append(rib(f"Whisker{k}_{j}", f"Cap{k}", [q, P(z[0] + 1.6 - 0.5 * j, z[1] + S + 2.2 + 0.2 * j)], (0.5, 0.3), 1.4, sway=FORE))
    lead = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.08)[0], P(12.0, 1.4), P(19.0, 1.0), P(27.0, -4.6), P(34.0, -14.4)], (2.0, 1.0), 2.2, sway=WING)
    limbs.append(lead)
    tips = ((8.8, -14.0), (12.8, -16.0), (17.0, -16.6), (21.6, -16.6), (26.0, -17.0), (30.4, -17.6), (34.6, -17.6))
    quills = []
    for j, (r, z) in enumerate(tips):          # broad rounded feathers
        sh = 0.18 + 0.80 * j / (len(tips) - 1)
        q = K.rz(K.along(lead, sh)[0])
        q = (q[0], q[1] + S)
        d = math.hypot(r - q[0], z - q[1])
        w = 1.8 if j < 6 else 1.2
        m = lambda f, h, q=q, r=r, z=z, d=d: P(q[0] + (r - q[0]) * f - (z - q[1]) / d * h, q[1] + (z - q[1]) * f + (r - q[0]) / d * h)
        quills.append(rib(f"Quill{k}_{j}", f"Fore{k}", [K.along(lead, sh)[0], m(0.45, w), m(0.88, w), m(1.0, 0.0), m(0.88, -w), m(0.45, -w), K.along(lead, max(0.0, sh - 0.05))[0]], (1.0, 0.7), 2.8, sway=dict(WING, amp=1.8)))
    limbs += quills
    shaft = rib(f"Shaft{k}", f"Fore{k}", [K.along(lead, 0.52)[0], P(20.6, -14.0), P(21.4, -30.0), P(19.4, -46.0)], (0.9, 0.7), 2.4, sway=TRAIL)          # the bare shaft
    flag = rib(f"Flag{k}", f"Shaft{k}", [P(19.4, -46.0), P(16.2, -50.0), P(14.4, -58.0), P(15.6, -66.0), P(18.2, -69.0), P(21.4, -62.0), P(21.8, -52.0), P(19.4, -46.0)], (1.5, 1.0), 2.2, sway=STILL)
    limbs += [shaft, flag, rib(f"Keel{k}", f"Flag{k}", [P(19.4, -46.0), P(18.2, -56.0), P(17.8, -66.0)], (1.0, 0.8), 2.4, sway=STILL)]
    for j in range(4):          # bars on the flag
        z = -50.6 - 4.0 * j
        limbs.append(rib(f"Bar{k}_{j}", f"Keel{k}", [P(18.8 - 0.25 * j, z + 0.6), P(15.9 - 0.3 * min(j, 2), z - 1.0)], (0.9, 0.8), 1.7, sway=STILL))
    for j in range(2):          # barred tail
        z = -28.0 - 4.4 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core" if j == 0 else "Tail", [P(0.2, z), P(4.2 + 0.6 * j, z - 0.6)], (1.0, 0.9), 1.7))
    prisms += K.plates(lead, (0.42, 0.68), (0.5, 1.6, 3.6)) + K.plates(flag, (0.76,), (0.5, 1.5, 3.4)) + K.plates(side, (0.36,), (0.5, 1.5, 3.2))
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 36.0], [0, 0, -LONG - 40.0], [0, 0, -LONG - 44.0]], girth=(0.5, 0.2), design="spar", step=2.0, sway=SWING)
limbs.append(rope)
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Flag{k}", f"Quill{k}_0", f"Quill{k}_1", f"Quill{k}_2", f"Quill{k}_3", f"Quill{k}_4",):
        K.fill(outline, limbs, membranes, prisms, across=2, every=9.0)
prisms.append(K.sting(tail, -LONG - 43.6, 4.8))
SKIN = ["Lamp{k}"] + [f"Whisker{{k}}_{j}" for j in range(3)] + [f"Bar{{k}}_{j}" for j in range(4)]

K.stout_all(["Fore#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it is early. It is always early.", grow=[("stream", "Shaft{k}", 0.9, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "three birds, and two of them are lies.", grow=[("blade", "Side{k}", 0.35, (1.0, 0.0, -0.3), 5.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "soft, wide and mostly mouth.", grow=[("prop", "Side{k}", 0.35, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "two flags, following nobody.", grow=[("thread", "Shaft{k}", 0.6, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Nightjar",
    "premise": "Two small birds are chasing a larger one through the dusk. Look again. There is only the one.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Standard-winged nightjar (Caprimulgus longipennis)", "kept": ["a flag on a bare shaft from each wing", "a very wide mouth", "barred feathers"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull flies its own escort"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.4, "feel": "Soft and slow, then a snap. Your escort arrives half a beat late."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
