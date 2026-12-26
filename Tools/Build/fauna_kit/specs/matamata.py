"""The Matamata: a flat turtle that looks like fallen leaves, with a broad three-cornered head ending in a snorkel, ragged flaps all down its neck, and a rough shell of three rows of cones.

THE REAL ANIMAL (Chelus fimbriata): it opens its mouth all at once and the water goes in, and so does the fish.
THE HYPERSEA'S: N = 2, seen from above. The Turtle rows with long flippers; this one is all shell, neck and arrowhead.

PRISMS: 4 round the shell a side, + 1 sting = 9.
MOTION (science): it walks very slowly; the flaps drift after the neck.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -33.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

STEP = {"dir": [0.5, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.3}
DRIFT = {"dir": [0.6, 0, 0.8], "amp": 2.0, "waves": 0.3, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
MIDZ = -31.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 4.0), P(6.0, 1.4), P(10.4, 0.6), P(7.8, 5.6), P(4.6, 10.2), P(1.6, 13.4), P(1.0, 17.6), P(0.2, 18.2)], (1.7, 1.1), 1.7)          # the arrowhead and its snorkel
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.64)[0]] + [P(*q) for q in loop(3.2, 9.2, 0.8, 0.9, 7)], (1.3, 1.2), 0.8)
    crease = rib(f"Crease{k}", f"Cap{k}", [K.along(cap, 0.32)[0], P(6.0, 3.6), P(2.4, 8.0)], (1.0, 0.8), 1.8)
    neck = rib(f"Neck{k}", None, [P(2.0, 4.0), P(5.0, -1.0), P(5.4, -7.0), P(5.8, -13.0)], (1.7, 1.5), 1.8)
    limbs += [cap, lamp, crease, neck]
    for j in range(4):          # the ragged flaps
        q = K.rz(K.along(neck, 0.30 + 0.20 * j)[0])
        o = 3.6 + (0.9 if j % 2 else 0.0)
        limbs.append(rib(f"Rag{k}_{j}", f"Neck{k}", [K.along(neck, 0.30 + 0.20 * j)[0], P(q[0] + o, q[1] + S + 0.6), P(q[0] + o - 1.0, q[1] + S - 0.8), P(q[0] + o + 0.4, q[1] + S - 1.6), P(q[0] + 0.4, q[1] + S - 1.6)], (0.9, 0.6), 1.5, sway=DRIFT))
    limbs.append(rib(f"Barbel{k}", f"Cap{k}", [K.along(cap, 0.50)[0], P(8.6, 8.8), P(9.6, 10.6)], (0.7, 0.4), 1.4, sway=DRIFT))
    shell = rib(f"Shell{k}", "Core", [P(0.4, -12.6), P(8.0, -12.0), P(13.0, -14.6), P(13.6, -18.6), P(16.0, -21.6), P(15.4, -26.0), P(17.2, -30.0), P(16.2, -34.0), P(16.6, -39.0), P(14.0, -42.0), P(12.0, -46.6), P(8.0, -47.6), P(4.6, -50.6), P(0.4, -49.6)], (2.0, 1.5), 2.2)          # a jagged rim
    limbs.append(shell)
    for j in range(4):          # a row of ringed cones down each side, and half a row down the middle
        z = -18.4 - 7.8 * j
        w = (3.3, 3.8, 3.6, 2.9)[j]
        for n, r, y in (("Cone", 9.6 - 0.5 * abs(j - 1.4), z), ):
            limbs.append(rib(f"{n}{k}_{j}", "Core", [[0, 0, y - S], P(r - w, y)] + [P(r - w * math.cos(u * 2 * math.pi / 7), y + w * math.sin(u * 2 * math.pi / 7)) for u in range(1, 8)], (0.8, 1.4), 2.0))
            limbs.append(rib(f"Peak{k}_{j}", f"{n}{k}_{j}", [P(r - w, y), P(r, y - 1.0), P(r + w * 0.62, y + w * 0.78)], (1.0, 0.9), 1.8, sway=STILL))
        limbs.append(rib(f"Scute{k}_{j}", "Core", [P(0.3, z + 3.6), P(3.6, z + 1.6), P(3.4, z - 2.6), P(0.3, z - 4.0)], (1.0, 1.0), 1.9))
    for n, s, pts, sw in (("Fore", 0.20, ((18.6, -10.6), (23.0, -7.4)), STEP), ("Hind", 0.76, ((18.6, -49.0), (22.0, -53.0)), dict(STEP, phase=0.5))):
        root = K.along(shell, s)[0]
        leg = rib(f"{n}Stub{k}", f"Shell{k}", [root] + [P(*q) for q in pts], (2.8, 2.0), 1.8, sway=sw)
        limbs.append(leg)
        r, z = pts[-1]
        m = 1 if n == "Fore" else -1
        for j in range(4):          # claws in a web
            u = 0.1 + 0.42 * j
            limbs.append(rib(f"{n}Claw{k}_{j}", f"{n}Stub{k}", [P(r, z), P(r + 4.2 * math.cos(u), z + m * 4.2 * math.sin(u))], (0.9, 0.4), 1.5, sway=STILL))
    prisms += K.plates(shell, (0.30, 0.46, 0.60, 0.76), (0.5, 1.8, 3.8))
membranes += [K.web("Shell0", "Shell1", 2), K.web("Cap0", "Cap1", 2), K.web("Neck0", "Neck1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crease{k}", "Barbel{k}"] + [f"Peak{{k}}_{j}" for j in range(4)] + [f"Rag{{k}}_{j}" for j in range(4)] + [f"ForeClaw{{k}}_{j}" for j in range(4)] + [f"HindClaw{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "nothing is happening. Nothing. Nothing. Fish.", grow=[("stream", "Neck{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "bark on the outside, and bark further in.", grow=[("blade", "Shell{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Cap{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pile of leaves with a plan.", grow=[("prop", "Shell{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a snorkel, and some distance below it a turtle.", grow=[("thread", "ForeStub{k}", 0.8, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Matamata",
    "premise": "It looks like something that fell off a tree and it smiles like something that didn't.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mata mata turtle (Chelus fimbriata)", "kept": ["an arrowhead with a snorkel", "ragged flaps down the neck", "a shell of cones"],
              "changed": ["no up: two faces the same", "a sting past the shell"], "vessel": "no hull hides as litter"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.4, "feel": "Slow, slow, slow. Then open everything at once."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
