"""The Sugar Glider: a small face, a square kite of skin from wrist to ankle, and a long plume of a tail.

THE REAL ANIMAL (Petaurus breviceps, and the flying squirrels that look just like it): it leaps, throws its arms and legs wide, and the skin
between them opens into a square sail; the bushy tail is as long as the rest of it and steers.
THE HYPERSEA'S: N = 2, seen from below as it passes over. The sail bows in at its edges, so its corners are hands; each half is lifted a little at the
wrist and drops at the ankle, so it is a sail and not a card.

PRISMS: 2 on each arm (4) + 3 on each edge (6) + 2 on each hind limb (4) + 1 sting = 15.
MOTION (science): it glides; the edge of the sail ripples and the tail swings slowly behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
GLIDE = {"dir": [1, 0, 0], "amp": 4.5, "waves": 0.5, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -41.0]], girth=(2.2, 1.0), design="core", step=3.0)
plume = K.grown("Plume", "Core", [[0, 0, -41.0], [0, 0, -56.0], [0, 0, -72.0], [0, 0, -90.0]], girth=(0.9, 0.3), design="rachis", step=2.8, sway={"dir": [0, 1, 0], "amp": 7.0, "waves": 0.6, "pow": 1.4},
                barbs={"count": 20, "length": [5.0, 8.0], "angle": 38.0, "sides": 2, "dir": [0, 1, 0], "flutter": 0.4})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    S = lambda r, z, a=a: K.lifted(r, a, z - 6.0, 11.0 * (r / 36.0) ** 1.4 * math.cos((z + 4.0) / 34.0 * math.pi))      # up at the wrist, down at the ankle
    arm = K.grown(f"Arm{k}", "Core", [S(0.8, -1.5), S(10.0, 0.0), S(22.0, 0.0), S(34.0, 1.6)], girth=(1.2, 0.5), design="spar", section=2, step=2.6, sway=GLIDE)
    hind = K.grown(f"Hind{k}", "Core", [S(0.8, -31.0), S(9.0, -33.0), S(19.0, -36.5), S(29.0, -42.0)], girth=(1.3, 0.5), design="spar", section=2, step=2.6, sway=dict(GLIDE, phase=0.7))
    # the sail: from the shoulder line out to a bowed edge, woven between lines that run from arm to hind limb
    ribs = []
    for j, (t, bow) in enumerate(((0.28, 0.0), (0.55, 0.8), (0.80, 2.4), (1.0, 6.5))):
        p, q = K.along(arm, t)[0], K.along(hind, t)[0]
        pts = [p]
        for u in (0.25, 0.5, 0.75):
            m = [p[c] + (q[c] - p[c]) * u for c in range(3)]
            pull = K.polar(-bow * math.sin(math.pi * u), a, 0.0)
            pts.append([m[c] + pull[c] for c in range(3)])
        rib = K.grown(f"{'Edge' if j == 3 else 'Line'}{k}{j}", f"Arm{k}", pts + [q], girth=(0.6, 0.5) if j == 3 else (0.16, 0.12), design="spar" if j == 3 else "vein", section=2, step=2.8, sway=dict(GLIDE, dir=[1, 0, 0], amp=2.5, phase=0.4 * j))
        rib["to_limb"] = f"Hind{k}"
        ribs.append(rib)
    limbs += [arm, hind] + ribs
    flank = K.grown(f"Flank{k}", "Core", [P(0.8, -5.5), P(4.4, -10.0), P(5.4, -20.0), P(5.6, -30.0), P(3.0, -38.0), P(0.6, -41.0)], girth=(0.6, 0.3), design="rib", section=2, step=2.8)
    cheek = K.grown(f"Cheek{k}", None, [P(1.2, -2.4), P(5.6, -3.0), P(6.2, 1.6), P(3.4, 6.4), P(0.3, 9.8)], girth=(0.6, 0.35), design="rib", section=2, step=2.2)
    ear = K.grown(f"Ear{k}", f"Cheek{k}", [K.along(cheek, 0.30)[0], P(8.2, -5.4), P(12.0, -5.0), P(12.6, -1.4), P(9.6, 1.2), K.along(cheek, 0.52)[0]], girth=(0.7, 0.4), design="frond", step=2.2)
    limbs += [flank, cheek, ear]
    for tag, host, wrist, heading in (("Finger", arm, (34.0, 1.6), 0.9), ("Toe", hind, (29.0, -42.0), 2.0)):
        for j in range(3):
            th = heading + 0.5 * (j - 1)
            limbs.append(K.grown(f"{tag}{k}{j}", host["name"], [S(*wrist), S(wrist[0] + math.sin(th) * 2.4, wrist[1] + math.cos(th) * 2.4), S(wrist[0] + math.sin(th) * 5.0, wrist[1] + math.cos(th) * 5.0)], girth=(0.5, 0.12), design="spar", section=2, sway=GLIDE))
    membranes += [K.web(ribs[0], ribs[1], 4), K.web(ribs[1], ribs[2], 4), K.web(ribs[2], ribs[3], 4)]
    prisms += K.plates(arm, (0.42, 0.72), (0.5, 1.6, 3.8)) + K.plates(ribs[3], (0.22, 0.5, 0.78), (0.5, 1.6, 4.0)) + K.plates(hind, (0.5, 0.82), (0.5, 1.6, 3.8))
membranes += [K.web("Flank0", "Flank1", 5), K.web("Cheek0", "Cheek1", 5), K.web("Flank0", "Line00", 4), K.web("Flank1", "Line10", 4)]
tail = K.grown("Tail", "Core", [[0, 0, -40.5], [0, 0, -66.0], [0, 0, -99.0]], girth=(0.3, 0.12), design="whip", step=4.0, sway={"dir": [0, 1, 0], "amp": 8.0, "waves": 0.66, "pow": 1.4})
prisms.append(K.sting(tail, -98.6, 5.0))

K.stout_all(["Hind#", "Arm#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the long glide: ribbons off its wrists.", grow=[("stream", "Arm{k}", 0.98, (0.8, -0.5, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the night raider: a hooked claw at each wrist.", grow=[("blade", "Arm{k}", 0.97, (0.8, 0.1, 1.0), 34.0, -6.0)], thorns=["Edge{k}3"]),
    "Mass": K.form(limbs, N, "a sail of bark: braced corner to corner.", grow=[("prop", "Hind{k}", 0.96, (1.0, -0.5, 0.0), 22.0)], struts=[("Arm{k}", 0.55, "Edge{k}3", 0.5), ("Hind{k}", 0.55, "Edge{k}3", 0.5)]),
    "Space": K.form(limbs, N, "a kite whose string was let go.", grow=[("thread", "Hind{k}", 0.97, (0.7, -0.1, 1.0), 44.0), ("thread", "Arm{k}", 0.97, (0.8, 0.0, -1.0), 40.0)]),
}


SPEC = {
    "species": "SugarGlider",
    "premise": "A small face, a square sail of skin stretched from wrist to ankle, and a plume of a tail as long as all the rest. It is for the long quiet "
               "fall from one tree to the next.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Petaurus breviceps (the sugar glider)", "kept": ["a sail from wrist to ankle", "a plumed tail as long as its body", "big round ears", "small clawed hands"],
              "changed": ["it never lands", "a sting beyond the plume"], "vessel": "the Squirrel hull has no sail"},
    "spindles": [core] + limbs + [plume, tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 0.8, "feel": "All glide. Tip the sail, wait, and the whole sky turns."},
}
