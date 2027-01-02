"""The Suricata: somebody has to stand up.

THE REAL ANIMAL (Suricata suricatta, the meerkat): a small mongoose of the Kalahari. One stands guard on the highest thing there is and peeps softly all the while to say that all is well, and barks
when it is not. The old teach the young to eat scorpions, first dead, then without the sting, and then whole.

THE HYPERSEA'S: N = 2, one meerkat standing guard from in front: a wide pale forehead narrowing to a small dark nose, a dark patch round each eye, small
dark ears low on the sides, a long upright pale body widening at the hips, thin pale arms hanging down in front, and two pale clawed
feet.

PRISMS: 4 down each side of the body (8) + 1 on each arm (2) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it stands, and turns its whole self to look.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.4, 2.6), P(7.0, 2.2), P(12.0, -1.0), P(14.0, -6.0), P(12.6, -12.0), P(8.6, -17.6), P(5.4, -23.0), P(0.5, -24.4)], (1.9, 1.5), 1.9, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 1.4), P(0.8, -1.6), P(0.9, -7.0), P(3.6, -7.2), P(5.0, -4.6), P(9.0, -4.0), P(11.4, -7.0), P(9.4, -11.4), P(5.6, -11.6), P(3.8, -8.8), P(0.9, -8.2), P(0.8, -17.0), P(3.0, -17.4), P(2.4, -20.0), P(0.9, -21.0), P(0.5, -23.4)], (1.3, 1.1), 1.9, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.4))
    limbs.append(ring(f"Lamp{k}", face, 6.6, -8.4, 1.2, a, (1.8, 1.8), step=0.6))
    ear = rib(f"Horn{k}", f"Pad{k}", [near(head, P(13.6, -4.6)), P(17.0, -4.6), P(18.6, -8.0), P(16.6, -11.4), near(head, P(13.4, -10.0))], (2.4, 2.0), 1.4, sway=BOB)
    limbs.append(ear)
    body = rib(f"Side{k}", core["name"], [P(0.5, -26.6), P(6.0, -26.0), P(10.6, -28.0), P(11.6, -38.0), P(12.0, -50.0), P(13.0, -62.0), P(15.0, -73.0), P(14.0, -82.0), P(8.0, -87.0), P(0.5, -88.0)], (1.9, 1.6), 2.2)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -26.6), P(0.8, -34.0), P(0.8, -42.0), P(0.8, -50.0), P(0.8, -58.0), P(0.8, -66.0), P(0.8, -76.0), P(0.5, -87.6)], (1.4, 1.2), 2.2)
    limbs += [body, inn]
    membranes.append(K.web(body, inn, 2, every=2.0))
    arm = shape(f"Fore{k}", body, [near(body, P(11.4, -33.0)), P(17.0, -35.0), P(20.0, -43.0), P(20.0, -53.0), P(22.0, -61.0), P(19.0, -59.0), P(18.0, -63.0), P(16.0, -59.0), P(16.4, -50.0), P(15.4, -43.0), near(body, P(11.8, -40.0))], (1.6, 1.3), 1.9)
    limbs.append(arm)
    leg = shape(f"Neck{k}", body, [near(body, P(12.0, -84.0)), P(15.0, -89.0), P(14.0, -95.0), P(20.0, -99.0), P(14.6, -98.6), P(12.0, -102.6), P(9.6, -98.6), P(4.6, -99.6), P(8.4, -94.6), near(body, P(6.6, -87.4))], (1.6, 1.3), 1.9)
    limbs.append(leg)
    prisms += K.plates(body, (0.28, 0.40, 0.52, 0.64), (0.5, 1.6, 3.0)) + K.plates(arm, (0.30,), (0.5, 1.4, 2.6)) + K.plates(leg, (0.26,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Fore{k}", f"Neck{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it stands, and turns its whole self to look.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one bark, and everybody is gone.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is on duty. It cannot come down.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "fur on end.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Suricata",
    "premise": "It is standing up very straight because somebody has to. It is watching the sky, the grass and you. Mostly the sky. No, you.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Suricata suricatta (meerkat)", "kept": ["dark patches round its eyes", "a long upright body", "thin arms hanging in front"],
              "changed": ["the heart on its crown", "one meerkat made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.25, "feel": "Up, look, down, somewhere else, up."},
}
