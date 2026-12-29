"""The Catfish: a head as broad as a shovel with a mouth right across the front of it, six whiskers of three lengths, two stiff spined fins held out like arms, and a body that thins away behind to a square tail.

THE REAL ANIMAL (Silurus and Ictalurus): it tastes with its whole skin, and the whiskers are only where it tastes best.
THE HYPERSEA'S: N = 2, seen from above. The Sturgeon is all plates and a point; this is all face.

PRISMS: 1 on the fin and 3 on the flank a side, + 1 sting = 9.
MOTION (science): the head stays nearly still and the wave grows all the way to the tail; the whiskers feel about on their own.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.8, "pow": 1.8}
FEEL = {"dir": [0, 1, 0], "amp": 3.2, "waves": 0.7, "pow": 1.3}
S = 5.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=WAVE)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.6, 3.6), P(9.0, 1.4), P(11.0, -3.0), P(11.2, -9.0), P(10.4, -14.0), P(9.6, -18.0)], (1.4, 1.1), 1.8)
    lip = rib(f"Lip{k}", f"Cap{k}", [K.along(cap, 0.20)[0], P(10.4, 3.6), P(9.0, 6.4), P(5.0, 8.6), P(0.2, 9.2)], (1.6, 1.4), 1.6)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.34)[0]] + [P(*q) for q in loop(8.0, -3.0, 1.0, 1.1, 7)], (1.4, 1.3), 0.9)
    limbs += [lip, cap, lamp]
    for j, (s, pts) in enumerate(((0.22, ((15.0, 9.6), (21.0, 13.0), (28.0, 12.4), (34.0, 8.0), (39.0, 7.0))), (0.55, ((10.6, 13.0), (15.0, 18.4), (20.0, 19.8))), (0.88, ((2.6, 14.0), (4.4, 18.4), (8.0, 20.0))))):
        limbs.append(rib(f"Whisker{k}_{j}", f"Lip{k}", [K.along(lip, s)[0]] + [P(*q) for q in pts], (1.1 if j == 0 else 0.9, 0.25), 2.2, sway=dict(FEEL, phase=1.3 * j)))
    side = rib(f"Side{k}", f"Cap{k}", [P(9.6, -18.0), P(8.2, -25.0), P(6.0, -34.0), P(3.6, -43.0), P(2.4, -50.0)], (1.4, 0.9), 2.2, sway=WAVE)
    gill = rib(f"Gill{k}", f"Cap{k}", [K.along(cap, 0.62)[0], P(9.0, -11.6), P(7.0, -14.4), P(4.4, -15.0)], (1.1, 0.7), 1.6)
    limbs += [side, gill]
    fin = rib(f"Fin{k}", f"Cap{k}", [K.along(cap, 0.86)[0], P(16.0, -15.0), P(20.4, -19.6), P(23.0, -26.0)], (2.0, 0.5), 1.8, sway=FORE)
    vane = rib(f"Vane{k}", f"Side{k}", [K.along(side, 0.12)[0], P(12.4, -24.0), P(15.6, -28.4), P(19.6, -29.0), P(23.0, -26.4)], (0.9, 0.6), 2.0, sway=FORE)
    hip = rib(f"Hip{k}", f"Side{k}", [K.along(side, 0.50)[0], P(9.6, -37.0), P(11.4, -42.0), P(8.0, -41.6), K.along(side, 0.66)[0]], (1.3, 1.0), 1.8, sway=HIND)
    lobe = rib(f"Lobe{k}", f"Side{k}", [P(2.4, -50.0), P(5.4, -56.0), P(9.4, -65.0), P(4.8, -61.0), P(0.3, -55.4)], (1.2, 0.8), 1.8, sway=WAVE)
    limbs += [fin, vane, hip, lobe]
    membranes += [K.web(fin, vane, 3)]
    prisms += K.plates(fin, (0.36,), (0.5, 1.6, 3.6)) + K.plates(cap, (0.52,), (0.5, 1.6, 3.6)) + K.plates(side, (0.36, 0.76), (0.5, 1.6, 3.6))
membranes += [K.web("Cap0", "Cap1", 3), K.web("Side0", "Side1", 4), K.web("Lobe0", "Lobe1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}", "Hip{k}", "Whisker{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "up off the mud in one push.", grow=[("stream", "Fin{k}", 0.9, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "three spines, all locked open.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 7.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a shovel with opinions.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "it is tasting you from over there.", grow=[("thread", "Whisker{k}_0", 0.95, (1.0, 0.0, 0.3), 34.0)]),
}


SPEC = {
    "species": "Catfish",
    "premise": "A head like a shovel, a mouth right across the front of it, and six long whiskers that never stop feeling about. It has already tasted you.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 15.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Catfish (Silurus glanis and Ictalurus)", "kept": ["the broad flat face", "whiskers of three lengths", "stiff spined side fins", "a body that thins away"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull has whiskers"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 27.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "Slow and close to things, feeling every one. Push hard and the tail does the rest."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
