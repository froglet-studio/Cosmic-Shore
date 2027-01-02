"""The Phrynosoma: a horned lizard, flat as a plate and prickly all round the rim.

THE REAL ANIMAL (Phrynosoma): it lies in the open beside an ants' nest and eats what comes past, one ant at a time, two hundred a day. It is the colour of the ground and as flat as it can make itself, so mostly nothing finds it. If something does, it swells up like a cushion of thorns. If that does not settle it, it squirts blood from its eyes, and that settles it.
THE HYPERSEA'S: N = 2. A wide flat round body with a fringe of spikes along both sides, a short blunt face under a crown of long horns that point back, four short legs held out flat, and a short thick tail.

PRISMS: 1 on each of the two great horns (2) + 3 along each side of the body (6) + 1 on each leg (4) + 1 sting = 13.
MOTION (science): it waits. Then it runs a very short way and waits there.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 128.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

STEP = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.3, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 36.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 34.4), P(9.0, 32.0), P(17.0, 20.0), P(21.0, 6.0), P(16.0, -1.0), P(22.0, -10.0), P(30.0, -24.0), P(29.0, -38.0), P(20.0, -51.0), P(10.0, -58.0), P(6.0, -72.0), P(0.8, -92.0)], (3.0, 2.0), 4.6)          # a blunt face, then a plate
    limbs.append(body)
    for i, (x, y, r1, z1) in enumerate(((0.232, 0.190, 39.0, -10.0), (0.186, 0.146, 38.0, 8.0), (0.142, 0.110, 30.0, 20.0))):          # a crown of horns, each broad at the root
        one, two = K.along(body, x)[0], K.along(body, y)[0]
        near = rib(f"Horn{k}_{i}", f"Side{k}", [one, P(r1, z1)], (2.0, 1.0), 6.0)
        limbs += [near, rib(f"HornHem{k}_{i}", f"Side{k}", [two, P(r1, z1)], (2.0, 1.0), 6.0)]
        membranes.append(K.web(near, f"HornHem{k}_{i}", 2))
    limbs.append(rib(f"Crest{k}", f"Side{k}", [K.along(body, 0.235)[0], P(9.0, -1.0), P(7.0, -20.0)], (7.0, 0.5), 3.4, normal=out))          # and one from the back of the brow
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(body, 0.10)[0]] + [P(9.6 + 3.6 * math.cos(q * 2 * math.pi / 7), 18.0 + 3.6 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.2, 2.2), 3.0, normal=out))
    rim = [K.along(body, 0.335)[0]]          # a saw all round the rim
    for i in range(9):
        e = K.along(body, 0.350 + 0.040 * i)[0]
        f = K.along(body, 0.370 + 0.040 * i)[0]
        r0, z0 = K.rz(e)
        rim += [K.polar(r0 + 6.6 - 0.2 * i, a, z0 - 3.6), f]
    limbs.append(rib(f"Thorn{k}", f"Side{k}", rim, (1.8, 1.8), 4.0))
    for i, (r1, up) in enumerate(((10.0, -12.0), (20.0, -20.0), (10.0, -28.0), (20.0, -36.0), (9.0, -44.0))):          # thorns down its back
        e = K.along(body, 0.36 + 0.07 * i)[0]
        limbs.append(rib(f"Spot{k}_{i}", f"Side{k}", [e, P(r1, up)], (0.6, 3.6), 5.0, normal=out))
    for w, x, pts in (("Fore", 0.40, ((38.0, -24.0), (46.0, -17.0), (47.0, -6.0))), ("Hind", 0.70, ((34.0, -56.0), (43.0, -58.0), (44.0, -70.0)))):          # short legs, held flat
        leg = rib(f"{w}{k}", f"Side{k}", [K.along(body, x)[0]] + [P(*q) for q in pts], (7.0, 5.0), 4.0, normal=out, sway=dict(STEP, phase=(k + (w == "Hind")) * math.pi))
        limbs.append(leg)
        prisms += K.plates(leg, (0.55,), (0.5, 1.8, 4.6))
        r0, z0 = pts[-1]
        dz = 1.0 if w == "Fore" else -1.0
        for j, (dr, d2) in enumerate(((-5.0, 6.0), (1.0, 8.0), (6.0, 4.0))):
            limbs.append(rib(f"{w}Claw{k}_{j}", f"{w}{k}", [P(r0, z0), P(r0 + dr, z0 + dz * d2)], (1.8, 0.6), 5.0))
    horn = next(l for l in limbs if l["name"] == f"Horn{k}_0")
    prisms += K.plates(horn, (0.5,), (0.5, 1.8, 4.6)) + K.plates(body, (0.38, 0.52, 0.64), (0.5, 2.0, 4.8))
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Crest{k}", "Lamp{k}"] + ["Thorn{k}"] + [f"Spot{{k}}_{i}" for i in range(5)] + [f"{w}Claw{{k}}_{j}" for w in ("Fore", "Hind") for j in range(3)] + ["Horn{k}_1", "Horn{k}_2", "HornHem{k}_0", "HornHem{k}_1", "HornHem{k}_2"]

K.stout_all(["Fore#", "Hind#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "two hundred ants a day, one at a time.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "swell up. Be a cushion of thorns.", grow=[("blade", "Horn{k}_0", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Hind{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "flat as a plate, and nobody has seen it.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a very short run, and then it waits there.", grow=[("thread", "Hind{k}", 0.95, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Phrynosoma",
    "premise": "Flat as a plate and prickly all round the rim.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Horned lizard (Phrynosoma)", "kept": ["a wide flat round body with a fringe of spikes", "a short blunt face under a crown of long horns"],
              "changed": ["the crown shows on both faces, because there is no back", "a sting beyond the tail"], "vessel": "no hull is a plate with horns"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Wait. Then a very short run."},
}
K.solid(SPEC, hoops=4)          # drawn flat, then given its thickness
