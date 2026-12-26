"""The Actias: a moon moth, all wing and two long ribbons, and it has no mouth.

THE REAL ANIMAL (Actias luna): it comes out of the cocoon with nothing to eat with. It has a week. The wings are pale green and as wide as a hand, each with one round window in it. The two long tails at the back twist as it flies and throw back a flutter of echoes, so a bat that aims by ear goes for the tails, gets a mouthful of ribbon, and the moth flies on.
THE HYPERSEA'S: N = 2. Two broad fore wings with a hooked corner, two rounded hind wings that each run out into a very long twisting ribbon with a spoon at the end, a round window in all four, a short thick furry body and a pair of feathers for feelers.

PRISMS: 2 on each fore wing (4) + 1 on each hind wing (2) + 2 down each ribbon (4) + 1 sting = 11.
MOTION (science): slow deep beats. The ribbons twist behind, a beat late, and that is what you will bite.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 140.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 20.0, "waves": 0.15, "pow": 1.1}
TRAIL = {"dir": [0, 1, 0], "amp": 17.0, "waves": 1.2, "pow": 1.5, "phase": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    body = rib(f"Side{k}", None, [P(1.8, 14.4), P(6.4, 9.0), P(8.4, -2.0), P(7.2, -16.0), P(5.4, -34.0), P(0.8, -48.0)], (3.0, 2.4), 3.6)          # short, thick, furry
    limbs.append(body)
    comb = rib(f"Horn{k}", None, [P(1.8, 14.4), P(7.0, 20.0), P(14.0, 25.0), P(24.0, 27.0)], (2.0, 0.8), 3.6)          # a feather for a feeler
    limbs.append(comb)
    for i, x in enumerate((0.30, 0.48, 0.66, 0.84)):
        e = K.along(comb, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Barb{k}_{i}", f"Horn{k}", [e, K.polar(r0 + 4.0, a, z0 - 9.0 + 1.4 * i)], (1.8, 0.6), 5.0))
    e = K.along(body, 0.22)[0]
    fore = rib(f"ForeSail{k}", f"Side{k}", [e] + [U(*q) for q in ((24.0, 15.0), (50.0, 24.0), (74.0, 22.0), (89.0, 10.0), (93.0, 2.0))], (3.6, 1.8), 5.0, sway=BEAT)          # one straight dark front edge, and a hooked corner
    fhem = rib(f"ForeHem{k}", f"Side{k}", [K.along(body, 0.36)[0]] + [U(*q) for q in ((22.0, -8.0), (44.0, -17.0), (64.0, -16.0), (76.0, -8.0), (85.0, 0.0))], (2.0, 1.4), 5.0, sway=BEAT)
    e = K.along(body, 0.46)[0]
    hind = rib(f"HindSail{k}", f"Side{k}", [e] + [U(*q) for q in ((24.0, -14.0), (44.0, -24.0), (55.0, -40.0), (52.0, -58.0), (43.0, -72.0), (38.0, -92.0), (42.0, -112.0), (51.0, -128.0), (60.0, -141.0), (58.0, -149.0))], (2.4, 1.6), 5.4, sway=TRAIL)          # and out into a ribbon
    hhem = rib(f"HindHem{k}", f"Side{k}", [K.along(body, 0.66)[0]] + [U(*q) for q in ((12.0, -38.0), (19.0, -54.0), (27.0, -70.0), (31.0, -92.0), (34.0, -112.0), (40.0, -128.0), (45.0, -142.0), (55.0, -150.0))], (2.0, 1.4), 5.4, sway=TRAIL)
    limbs += [fore, fhem, hind, hhem]
    membranes += [K.web(fore, fhem, 2), K.web(hind, hhem, 2)]
    prisms += K.plates(fhem, (0.40, 0.70), (0.5, 2.0, 5.0)) + K.plates(hind, (0.30, 0.62, 0.80), (0.5, 1.9, 4.6))
    for w, host, (r0, z0), rr, x, sw in (("Fore", fore, (50.0, 5.0), 6.0, 0.52, BEAT), ("Hind", hind, (37.0, -40.0), 5.4, 0.20, TRAIL)):          # a round window in each
        limbs.append(rib(f"{w}Ring{k}", host["name"], [K.along(host, x)[0]] + [U(r0 + rr * math.cos(math.pi / 2 - q * 2 * math.pi / 9), z0 + rr * math.sin(math.pi / 2 - q * 2 * math.pi / 9)) for q in range(10)], (2.6, 2.6), 3.4, sway=sw, normal=K.polar(1.0, a + math.pi / 2, 0.0)))
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Barb{k}_0", "Barb{k}_1", "Barb{k}_2", "Barb{k}_3", "ForeRing{k}", "HindRing{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a week, and it is not going to waste it.", grow=[("stream", "ForeSail{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "bite the ribbon. Go on. It is only ribbon.", grow=[("blade", "HindSail{k}", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["ForeSail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has no mouth. It is not here to eat.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "two long ribbons, a beat behind.", grow=[("thread", "HindSail{k}", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Actias",
    "premise": "All wing and two long ribbons, and it has no mouth.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Luna moth (Actias luna)", "kept": ["hind wings that run out into long twisting ribbons", "one round window in every wing", "feathered feelers and a short thick furry body"],
              "changed": ["no top and no underside, because there is no up", "a sting between the ribbons"], "vessel": "no hull trails its own decoy"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Slow deep beats. Let them bite the ribbon."},
}
