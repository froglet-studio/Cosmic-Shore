"""Puffin: the stubby whirring colony bird of the murmuration, a keg with a great striped triangle of a bill.

THE REAL ANIMAL: a round keg of a body, a huge striped wedge of a bill as deep as its face, pale round cheeks, narrow stub wings beaten to a blur, and broad webbed paddles splayed out behind.
THE HYPERSEA'S: N = 2, seen from above, with the bill and the cheeks turned flat to the same view. (Until 2026-12-24 it had three feathered sticks for wings.)

PRISMS: 1 on each stub wing + 1 on the spine + 1 sting = 4, the count and sizes it always had.
MOTION: a straight whirr: the stubs beat very fast and very short.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG, SET = 2, 24.0, 2.2                 # SET: how far behind the crystal the face is drawn, so the bill leads by a quarter at most
WHIRR = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.3, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -17.0], [0, 0, -LONG]], girth=(1.2, 0.6), design="core", step=2.2)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.0], [0, 0, -LONG - 9.0]], girth=(0.4, 0.15), design="spar", step=2.0)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - SET)
    U = lambda r, z, h=0.12, a=a: K.lifted(r, a, z - SET, h * r)
    bill = K.grown(f"Wedge{k}", None, [P(0.4, 0.8), P(5.4, 0.4), P(5.6, 2.2), P(4.6, 5.4), P(2.8, 8.4), P(0.2, 10.4)], girth=(1.2, 0.7), design="rib", section=2, step=1.5)
    limbs.append(bill)
    for j, t in enumerate((0.60, 0.74)):                                                              # the stripes of the bill
        p = K.along(bill, t)[0]
        limbs.append(K.grown(f"Stripe{k}_{j}", f"Wedge{k}", [p, P(0.5 * math.hypot(p[0], p[1]), p[2] - 0.9 + SET), P(0.1, p[2] - 1.1 + SET)], girth=(1.3, 1.2), design="rib", section=2, step=1.5))
    cheek = K.grown(f"Cheek{k}", None, [P(0.6, -0.6), P(1.0, 0.2), P(5.6, 0.2), P(8.0, -3.0), P(7.4, -6.8), P(4.4, -8.6), P(0.6, -8.4)], girth=(1.0, 0.7), design="rib", section=2, step=1.6)
    spot = K.grown(f"Lamp{k}", f"Cheek{k}", [K.along(cheek, 0.46)[0]] + [P(4.6 + 1.5 * math.cos(th), -3.4 + 1.5 * math.sin(th)) for th in (2 * math.pi * i / 8 for i in range(9))], girth=(1.2, 1.2), design="rib", section=2, step=1.2)
    keg = K.grown(f"Keg{k}", "Core", [P(0.6, -8.2), P(6.6, -9.0), P(9.4, -13.0), P(9.2, -18.0), P(6.0, -23.0), P(1.6, -LONG)], girth=(1.1, 0.6), design="rib", section=2, step=1.9)
    limbs += [cheek, spot, keg]
    lead = K.grown(f"Pinion{k}", "Core", [P(0.6, -9.6), U(9.0, -8.6), U(16.0, -8.0), U(22.0, -11.0), U(27.0, -17.0)], girth=(1.1, 0.4), design="rib", section=2, step=2.0, sway=WHIRR)
    rear = K.grown(f"Strake{k}", "Core", [P(0.6, -15.4), U(9.0, -15.4), U(15.0, -14.8), U(21.0, -15.6), U(27.0, -17.0)], girth=(0.7, 0.4), design="rib", section=2, step=2.0, sway=WHIRR)
    limbs += [lead, rear]
    toes = [K.grown(f"Oar{k}", f"Keg{k}", [K.along(keg, 0.76)[0], P(9.0, -25.0), P(13.4, -30.6)], girth=(1.0, 0.6), design="rib", section=2, step=1.8)]
    for j, (r, z) in enumerate(((10.4, -32.6), (7.0, -33.0))):                                        # three toes and the web between them
        toes.append(K.grown(f"Tine{k}_{j}", f"Oar{k}", [K.along(toes[0], 0.30)[0], P(8.4 - 0.8 * j, -27.0), P(r, z)], girth=(0.8, 0.5), design="rib", section=2, step=1.8))
    limbs += toes
    fan = K.grown(f"Fan{k}", "Core", [P(0.5, -LONG + 1.6), P(2.6, -LONG - 1.0), P(3.6, -LONG - 5.0), P(0.3, -LONG - 6.4)], girth=(0.7, 0.4), design="rib", section=2, step=1.8)
    limbs.append(fan)
    membranes += [K.web(lead, rear, 4), K.web(f"Oar{k}", f"Tine{k}_0", 2), K.web(f"Tine{k}_0", f"Tine{k}_1", 2)]
    prisms += K.plates(lead, (0.70,), (0.5, 1.2, 2.2))
membranes += [K.web("Keg0", "Keg1", 4), K.web("Fan0", "Fan1", 2)]
prisms.append({"name": "Plate", "spindle": "Core", "kind": "health", "at": [0, 0, -13.0], "size": [0.5, 1.2, 2.2], "axis": [0, 0, 1]})
prisms.append(K.sting(tail, -LONG - 10.0, 4.0))
SKIN = ["Strake{k}", "Keg{k}", "Fan{k}", "Tine{k}_0", "Tine{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "too round to fly, and halfway home.", grow=[("stream", "Pinion{k}", 0.96, (0.3, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the bill has a cutting side.", grow=[("blade", "Pinion{k}", 0.55, (0.3, 0.0, 1.0), 6.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a keg in the wind.", grow=[("prop", "Pinion{k}", 0.80, (0.6, 0.0, 1.0), 6.0)]),
    "Space": K.form(limbs, N, "the last one on the cliff.", grow=[("thread", "Strake{k}", 0.85, (0.3, 0.0, -1.0), 16.0)]),
}


SPEC = {
    "species": "Puffin",
    "premise": "A keg of light behind a great striped bill, whirring on stubs. Alone it looks absurd; in its "
               "colony rafts it is a dense, buzzing island that will not be pushed.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 3.2,
    "lead": 8.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fratercula arctica (Atlantic puffin)", "kept": ["huge triangular bill", "round keg body",
                                                                      "short whirring wings"],
              "changed": ["the bill lies flat to its span, so both faces are the same: no up"],
              "vessel": "no hull is a puffin"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 3.5,
                   "feel": "Stout and straight: it whirrs up to speed fast, turns wide, and its stubs flail."},
}
