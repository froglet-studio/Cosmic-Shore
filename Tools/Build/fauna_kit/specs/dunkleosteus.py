"""The Dunkleosteus: a helmet of thick plates with a guillotine for a mouth, and an ordinary fish trailing out of the back of it.

THE REAL ANIMAL (Dunkleosteus terrelli): it had no teeth. It had the edges of its own skull, and they sharpened themselves.
THE HYPERSEA'S: N = 2, seen from above, so the two blades of the jaw stand to left and right. The Bothriolepis is a box on stilts; this is a jaw.

PRISMS: 3 on the helmet, 1 on the fin and 1 on the tail a side (10) + 1 sting = 11.
MOTION (science): the helmet does not bend at all. Everything behind the hinge does the swimming.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -50.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

SWIM = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.5, "pow": 1.8}
OAR = {"dir": [0.2, 1, 0], "amp": 5.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 9.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    helm = rib(f"Helm{k}", None, [P(1.8, 7.4), P(9.0, 8.4), P(14.6, 4.0), P(17.4, -4.0), P(18.2, -13.0), P(16.8, -21.0), P(14.0, -25.0)], (2.8, 2.6), 1.9)          # the helmet
    jaw = rib(f"Jaw{k}", f"Helm{k}", [K.along(helm, 0.36)[0], P(16.0, 9.6), P(13.6, 15.6), P(9.0, 20.4), P(6.2, 22.6), P(6.6, 17.6), P(8.8, 12.0), K.along(helm, 0.20)[0]], (2.4, 2.4), 1.7)          # a blade, thick at the hinge
    fang = rib(f"Fang{k}", f"Jaw{k}", [K.along(jaw, 0.56)[0], P(2.4, 19.0), K.along(jaw, 0.70)[0]], (2.2, 1.6), 1.6)          # the edge that meets the other
    notch = rib(f"Notch{k}", f"Jaw{k}", [K.along(jaw, 0.76)[0], P(4.4, 13.6), K.along(jaw, 0.88)[0]], (1.8, 1.4), 1.6)
    lamp = rib(f"Lamp{k}", f"Helm{k}", [K.along(helm, 0.34)[0]] + [P(*q) for q in loop(10.4, 1.0, 2.9, 2.9, 11)], (2.0, 2.0), 1.4)          # an eye in a ring of bone
    iris = rib(f"Iris{k}", f"Lamp{k}", [K.along(lamp, 0.02)[0]] + [P(*q) for q in loop(10.4, 1.0, 1.4, 1.4, 7)], (1.3, 1.3), 1.0)
    limbs += [helm, jaw, fang, notch, lamp, iris]
    limbs.append(rib(f"SeamA{k}", f"Helm{k}", [K.along(helm, 0.52)[0], P(10.0, -7.4), P(5.4, -3.0), P(0.3, -4.6)], (1.7, 1.5), 1.9))          # where the plates meet
    limbs.append(rib(f"SeamB{k}", f"Helm{k}", [K.along(helm, 0.76)[0], P(10.6, -15.4), P(5.0, -17.6), P(0.3, -14.6)], (1.7, 1.5), 1.9))
    limbs.append(rib(f"SeamC{k}", f"Helm{k}", [K.along(helm, 0.995)[0], P(8.0, -23.0), P(3.0, -28.6), P(0.3, -30.0)], (2.2, 2.0), 1.9))          # the back edge of the helmet
    limbs.append(rib(f"SeamD{k}", f"SeamA{k}", [K.along([l for l in limbs if l["name"] == f"SeamA{k}"][0], 0.55)[0], P(5.4, -9.0), K.along([l for l in limbs if l["name"] == f"SeamB{k}"][0], 0.55)[0]], (1.5, 1.4), 1.9))
    flank = rib(f"Flank{k}", f"Helm{k}", [P(14.0, -25.0), P(12.4, -33.0), P(9.4, -45.0), P(5.8, -57.0), P(3.0, -66.0), P(1.6, -70.0)], (1.4, 1.1), 2.1, sway=SWIM)
    limbs.append(flank)
    oar = rib(f"Oar{k}", f"Flank{k}", [K.along(flank, 0.10)[0], P(23.0, -30.0), P(31.0, -38.0), P(33.0, -45.0), P(28.0, -45.6), P(19.0, -40.6), K.along(flank, 0.30)[0]], (1.8, 1.2), 1.9, sway=OAR)
    stay = rib(f"Stay{k}", f"Flank{k}", [K.along(flank, 0.18)[0], P(22.0, -36.0), P(31.0, -43.4)], (1.0, 0.8), 2.1, sway=OAR)
    fan = rib(f"Fluke{k}", "Core", [[0, 0, -70.0 - S + 2.0], P(5.0, -72.0), P(14.0, -80.0), P(22.0, -91.0), P(12.6, -86.0), P(5.0, -81.0), P(0.3, -80.0)], (1.8, 1.0), 2.0, sway=SWIM)          # the tail, a crescent
    limbs += [oar, stay, fan]
    membranes += [K.web(oar, stay, 2), K.web(jaw, fang, 2)]
    prisms += K.plates(helm, (0.42, 0.62, 0.84), (0.5, 1.8, 4.0)) + K.plates(oar, (0.24,), (0.5, 1.7, 3.8)) + K.plates(fan, (0.42,), (0.5, 1.7, 3.8))
membranes += [K.web("Flank0", "Flank1", 3), K.web("Helm0", "Helm1", 3), K.web("Fluke0", "Fluke1", 3)]
prisms.append(K.sting(tail, -LONG - 12.6, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Notch{k}", "SeamA{k}", "SeamB{k}", "SeamC{k}", "SeamD{k}", "Stay{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the front has arrived. The back is on its way.", grow=[("stream", "Fluke{k}", 0.45, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "the edges sharpen each other every time they meet.", grow=[("blade", "Helm{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Oar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "another plate over the plates.", grow=[("prop", "Helm{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it closes, somewhere over there, and you hear it here.", grow=[("thread", "Oar{k}", 0.45, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Dunkleosteus",
    "premise": "Four hundred million years ago, and still nobody goes in there first.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dunkleosteus (Dunkleosteus terrelli)", "kept": ["a helmet of bone plates with seams", "two shearing blades for a mouth", "an eye in a ring of bone", "a naked body and a crescent tail"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull is a jaw"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 27.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Heavy at the front. Aim the blades, then let the tail catch up."},
}

K.solid(SPEC, hoops=4)          # drawn flat, then given its thickness
