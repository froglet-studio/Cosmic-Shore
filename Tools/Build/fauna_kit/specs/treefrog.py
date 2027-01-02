"""The Tree Frog: round toe pads, bulging eyes, long hind limbs folded in a Z and about to go.

THE REAL ANIMAL (Agalychnis callidryas, the red-eyed tree frog): a wide blunt head with an eye bulging at each side, a waist, thin
arms, folded hind limbs longer than the body, and a round sticky pad on every toe. It sits still for hours and then is elsewhere.
THE HYPERSEA'S: N = 2, seen from above, everything in one plane; the limbs arch off it to knee and elbow. Four long toes a hand, each
one line that ends in a loop: the pads are what says tree frog and not toad.

PRISMS: 3 down each flank (6) + 2 on each hind limb (4) + 1 on each shin (2) + 1 on each arm (2) + 1 sting = 15.
MOTION (science): the hind limbs gather and kick together; the throat flutters.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
KICK = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.25, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -25.0], [0, 0, -36.0]], girth=(1.6, 0.6), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -36.0], [0, 0, -44.0], [0, 0, -52.0]], girth=(0.4, 0.12), design="whip", sway={"dir": [1, 0, 0], "amp": 1.0, "waves": 0.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 6.0), 24.0, 8.0, 9.0))

    def toes(tag, parent, wrist, heading, spread, long, sway):
        """Four toes from a wrist: each a line that ends in a round pad."""
        for j in range(4):
            th = heading + spread * (j - 1.5)
            u, v = (math.sin(th), math.cos(th)), (math.cos(th), -math.sin(th))          # out along the toe, and across it
            at = lambda s, c, u=u, v=v: L(wrist[0] + u[0] * s + v[0] * c, wrist[1] + u[1] * s + v[1] * c)
            l = long * (1.0 if j in (1, 2) else 0.8)
            R = 1.7
            pad = [at(l + R - R * math.cos(q), R * math.sin(q)) for q in (0.0, 1.05, 2.1, 3.14, 4.2, 5.2, 6.1)]
            limbs.append(K.grown(f"{tag}{k}{j}", parent, [L(*wrist), at(l * 0.5, 0.35 * (j - 1.5))] + pad, girth=(0.55, 0.45), design="vein", step=1.8, sway=sway))

    head = K.grown(f"Brow{k}", None, [P(1.2, -2.4), P(6.0, -4.0), P(8.6, 0.0), P(7.0, 5.0), P(3.4, 8.4), P(0.3, 9.4)], girth=(0.7, 0.4), design="rib", section=2, step=2.2)
    bulge = K.grown(f"Bulge{k}", f"Brow{k}", [K.along(head, 0.44)[0]] + [K.lifted(9.6 + 3.1 * math.cos(q), a, 0.4 + 3.1 * math.sin(q), 0.0) for q in (3.0, 2.0, 1.0, 0.0, -1.0, -2.0, -2.9)], girth=(1.1, 0.9), design="rib", step=1.8)
    slit = K.grown(f"Slit{k}", f"Bulge{k}", [K.polar(12.6, a, 0.4), K.polar(9.9, a, 0.9), K.polar(7.4, a, 0.4)], girth=(0.7, 0.5), design="spar", section=2)
    flank = K.grown(f"Flank{k}", "Core", [P(0.8, -5.0), P(7.0, -7.0), P(9.4, -13.0), P(8.2, -21.0), P(5.4, -29.0), P(3.6, -34.0), P(0.6, -36.0)], girth=(0.7, 0.35), design="rib", section=2, step=2.4)
    keel = K.keel(k, a, "Core", [(0.8, -5.0), (7.0, -7.0), (9.4, -13.0), (8.2, -21.0), (5.4, -29.0), (3.6, -34.0), (0.6, -36.0)], 0.6)
    limbs += [head, bulge, slit, flank, keel]
    hip = K.along(flank, 0.80)[0]
    thigh = K.grown(f"Thigh{k}", f"Flank{k}", [hip, L(11.0, -26.5), L(18.0, -20.0), L(24.0, -14.5)], girth=(1.9, 0.9), design="spar", section=2, step=2.4, sway=dict(KICK, amp=3.0))
    shin = K.grown(f"Shin{k}", f"Thigh{k}", [L(24.0, -14.5), L(20.5, -22.0), L(15.0, -30.0), L(11.0, -35.0)], girth=(1.2, 0.6), design="spar", section=2, step=2.4, sway=KICK)
    sole = K.grown(f"Sole{k}", f"Shin{k}", [L(11.0, -35.0), L(15.0, -37.5), L(19.5, -38.5), L(23.0, -38.0)], girth=(0.8, 0.5), design="spar", section=2, sway=KICK)
    limbs += [thigh, shin, sole]
    toes("Toe", f"Sole{k}", (23.0, -38.0), 1.75, 0.36, 8.0, KICK)
    arm = K.grown(f"Arm{k}", f"Flank{k}", [K.along(flank, 0.20)[0], L(13.0, -11.5), L(18.0, -11.0), L(20.5, -5.5), L(22.0, 0.0)], girth=(1.0, 0.5), design="spar", section=2, step=2.4, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.3})
    limbs.append(arm)
    toes("Finger", f"Arm{k}", (22.0, 0.0), 0.75, 0.42, 6.6, {"dir": [0, 0, 1], "amp": 1.0, "waves": 0.3})
    prisms += K.plates(flank, (0.34, 0.56, 0.76), (0.6, 2.2, 4.2)) + K.plates(thigh, (0.4, 0.75), (0.6, 2.0, 4.0)) + K.plates(shin, (0.5,), (0.6, 1.6, 4.0)) + K.plates(arm, (0.38,), (0.5, 1.4, 3.6))
membranes += [K.web("Brow0", "Brow1", 6), K.web("Keel0", "Flank0", 4), K.web("Flank0", "Keel1", 4), K.web("Keel1", "Flank1", 4), K.web("Flank1", "Keel0", 4)]
prisms.append(K.sting(tail, -51.6, 5.0))

K.stout_all(["Thigh#", "Shin#", "Arm#", "Toe#", "Finger#"], limbs, membranes, N, (2.0, 1.2))          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the leap: ribbons off the hind feet.", grow=[("stream", "Sole{k}", 0.95, (0.8, 0.1, -1.0), 36.0)]),
    "Charge": K.form(limbs, N, "do not touch: a poison spur on each knee.", grow=[("blade", "Thigh{k}", 0.92, (0.9, 0.4, 0.9), 30.0, -4.0)], thorns=["Flank{k}"]),
    "Mass": K.form(limbs, N, "the old bullfrog: elbows out, braced.", grow=[("prop", "Thigh{k}", 0.9, (1.0, 0.15, 0.0), 22.0)], struts=[("Arm{k}", 0.4, "Thigh{k}", 0.7)]),
    "Space": K.form(limbs, N, "rain on a leaf: threads fall from hand and knee.", grow=[("thread", "Arm{k}", 0.9, (0.7, 0.0, 1.0), 38.0), ("thread", "Thigh{k}", 0.9, (0.8, 0.0, -1.0), 38.0)]),
}


SPEC = {
    "species": "TreeFrog",
    "premise": "A tree frog seen from above: a round pad on every toe, an eye bulging at each side, long hind limbs folded and about to go. "
               "It is for the moment before the jump.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.8,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Agalychnis callidryas (the red-eyed tree frog)", "kept": ["round pads on long toes", "bulging eyes", "hind limbs folded in a Z", "a narrow waist"],
              "changed": ["two identical faces", "a sting on a thread of a tail"], "vessel": "no hull is a frog"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 44.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.8, "feel": "Still, then gone. It gathers, kicks and hangs in the air."},
}
