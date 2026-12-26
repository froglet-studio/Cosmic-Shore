"""The Duskbat: a long-eared bat. Two ears as long as the whole body, ribbed across, over a small round face, and short broad scalloped wings joined behind by a skirt of skin.

THE REAL ANIMAL (Plecotus auritus): it hovers among the leaves in the dark and listens for a moth to walk.
THE HYPERSEA'S: N = 2, seen from above. Redrawn 2026-12-25 from a five-ribbed sketch, on the same seven prisms. The Flittermouse
has long narrow wings and small ears; this one is all ears.

PRISMS: 2 on the first finger and 1 on the second a side, + 1 sting = 7.
MOTION (science): slow deep beats, almost a hover, the ears turning on their own.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 27.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -19.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

FLAP = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.3, "pow": 1.5}
HARK = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.3, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 17.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.10 * r)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 4.6), P(1.6, 4.4), P(2.6, 2.4), P(4.2, 0.4), P(4.4, -2.6), P(2.4, -4.2), P(0.4, -4.4)], (1.2, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.46)[0]] + [P(*q) for q in loop(2.4, 0.2, 0.7, 0.7, 6)], (1.0, 1.0), 0.8)
    ear = rib(f"Ear{k}", f"Face{k}", [K.along(face, 0.44)[0], P(4.0, 4.4), P(7.0, 8.2), P(12.0, 10.6), P(16.2, 10.2), P(17.8, 7.0), P(15.4, 2.0), P(9.6, -1.4), K.along(face, 0.66)[0]], (1.4, 1.0), 1.9, sway=HARK)
    inner = rib(f"Inner{k}", f"Ear{k}", [K.along(ear, 0.03)[0], P(5.6, 2.2), P(8.6, 4.8), P(10.2, 7.0), P(7.8, 5.6), P(4.8, 3.0)], (1.1, 0.8), 1.5, sway=HARK)
    limbs += [face, lamp, ear, inner]
    for j, (s, e) in enumerate(((0.62, 0.40), (0.70, 0.33), (0.78, 0.26))):          # ribs across the ear
        limbs.append(rib(f"Fold{k}_{j}", f"Ear{k}", [K.along(ear, s)[0], [0.35 * K.along(ear, s)[0][i] + 0.65 * K.along(ear, e)[0][i] for i in range(3)]], (0.8, 0.5), 1.8, sway=HARK))
    side = rib(f"Side{k}", "Core", [P(0.5, -4.6), P(4.4, -5.6), P(5.6, -10.0), P(5.0, -17.0), P(2.6, -24.0), P(0.6, -LONG)], (1.2, 0.9), 1.8)
    arm = rib(f"Arm{k}", f"Side{k}", [K.along(side, 0.22)[0], U(9.0, -10.6), U(14.0, -9.8), U(19.0, -4.6)], (2.6, 1.9), 2.2, sway=dict(FLAP, amp=4.0))
    w = U(19.0, -4.6)
    thumb = rib(f"Thumb{k}", f"Arm{k}", [w, U(20.4, -1.8), U(19.6, 0.2), U(18.2, 0.6)], (1.0, 0.5), 1.2, sway=dict(FLAP, amp=4.0))
    f0 = rib(f"First{k}", f"Arm{k}", [w, U(27.0, -3.8), U(33.4, -8.0), U(37.0, -15.4)], (1.4, 0.7), 2.4, sway=FLAP)
    f1 = rib(f"Second{k}", f"Arm{k}", [w, U(25.6, -9.8), U(29.4, -17.0), U(30.6, -25.6)], (1.2, 0.6), 2.4, sway=dict(FLAP, phase=-0.25))
    f2 = rib(f"Third{k}", f"Arm{k}", [w, U(20.4, -13.0), U(20.0, -21.0), U(18.6, -29.6)], (1.2, 0.6), 2.4, sway=dict(FLAP, phase=-0.5))
    heel = rib(f"Heel{k}", f"Side{k}", [K.along(side, 0.72)[0], P(6.6, -23.6), P(9.4, -28.0), P(10.6, -32.4)], (1.2, 0.7), 2.0, sway=HIND)
    limbs += [side, arm, thumb, f0, f1, f2, heel]
    def hem(tag, p, q, dip, own):          # the scallop between two tips
        s, e = K.along(p, 1.0)[0], K.along(q, 1.0)[0]
        m = [(s[i] + e[i]) / 2 for i in range(3)]
        m[2] += dip
        return rib(f"{tag}{k}", p["name"], [s, m, e], (0.8, 0.6), 2.0, sway=own)
    limbs += [hem("HemA", f0, f1, 4.6, FLAP), hem("HemB", f1, f2, 5.0, dict(FLAP, phase=-0.4)), hem("HemC", f2, heel, 4.4, dict(FLAP, amp=4.0, phase=-0.5))]
    membranes += [K.web(f0, f1, 4), K.web(f1, f2, 4), K.web(f2, heel, 4), K.web(arm, side, 3), K.web(ear, inner, 3)]
    prisms += K.plates(f0, (0.46, 0.80), (0.5, 1.6, 3.4)) + K.plates(f1, (0.62,), (0.5, 1.6, 3.4))
membranes += [K.web("Face0", "Face1", 3), K.web("Side0", "Side1", 3), K.web("Heel0", "Heel1", 4)]
prisms.append(K.sting(tail, -LONG - 16.6, 5.0))
SKIN = ["Face{k}", "Lamp{k}", "Ear{k}", "Inner{k}", "Thumb{k}", "Heel{k}", "HemA{k}", "HemB{k}", "HemC{k}"] + [f"Fold{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it hangs in the air and does not come down.", grow=[("stream", "First{k}", 0.97, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the moth took one step.", grow=[("blade", "Ear{k}", 0.45, (1.0, 0.0, -0.3), 6.0)], thorns=["Thumb{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a whole roost of them, folded, in one crack.", grow=[("prop", "Third{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it can hear you think of moving.", grow=[("thread", "Ear{k}", 0.42, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Duskbat",
    "premise": "Two ribbed ears as long as the whole body over a small round face, and short broad scalloped wings joined behind by a skirt of skin.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.9,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Brown long-eared bat (Plecotus auritus)", "kept": ["ears as long as the body", "ribbed ears", "short broad wings", "a skirt of skin behind"],
              "changed": ["no up: two faces the same", "a sting out of the skirt"], "vessel": "no hull listens"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 1.4, "feel": "Slow and close. It nearly hovers, turns on a wingtip, and hears you first."},
}
