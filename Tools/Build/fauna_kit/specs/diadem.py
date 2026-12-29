"""The Diadem: a sea urchin that has let go of the rock. A small ribbed shell behind the light, and needles every way.

THE REAL ANIMAL: a child draws a ball with needles all round it. Diadema setosum, the long-spined urchin, has a small
round shell of five double rows and black needles four times its width; it walks on them, and when a shadow
passes it swings them toward it, all together. Between the needles its tube feet feel about, thin as thread.
THE HYPERSEA'S: with no floor there is no mouth side, so the shell is the same all round the travel axis (N = 5, as an
urchin's own rows are) and the needles point every way. The Etherion sits at the crown, in the shell's opening, and the
longest needle of all runs straight back from the mouth: the sting.
Step 1: child draws a ball and its needles. Moves: the needles lean in a slow wave that goes round and down.
Plan: a closed ribbed globe with STRAIGHT rays from its whole face; the Radiolarian's rays are few and its cage open.

PRISMS: 10 on the waist needles + 5 on the needles behind them + 1 sting = 16.
MOTION (science): the shadow reflex: every needle leans the same way a beat after its neighbour, so a wave runs round.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
R, MID, FLAT = 9.5, -9.6, 0.86            # the shell: its radius, where its middle is, how flat
TAU = 2 * math.pi


def shell(lat, push=0.0):
    """(radius, z) on the shell, lat from the crown (0) to the mouth (pi), pushed out along the ray."""
    return (R + push) * math.sin(lat), MID + (R * FLAT + push) * math.cos(lat)


core = K.grown("Lantern", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0], [0, 0, -17.8]], girth=(1.0, 0.7), design="core", step=3.0)
sting = K.grown("Needle", "Lantern", [[0, 0, -17.8], [0, 0, -30.0], [0, 0, -44.0], [0, 0, -70.0]], girth=(0.6, 0.12), design="spar", step=4.0,
                sway={"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5})
ribs, spines, membranes, prisms = [], [], [], []
WAVE = {"dir": "tangent", "waves": 0.25, "pow": 1.0}
ROW = 0.16 * 1.55 * TAU / N                # how far each row of a pair stands from the middle of its fifth, in radians
GAP = TAU / N / 4                         # half the way from one needle to the next, when ten stand in a ring
# ring: latitude on the shell, how long, girth, which rows of each pair carry one, how far round its tip leans
RINGS = [("Crown", 0.62, 17.0, 0.34, "a", ROW), ("Shoulder", 1.08, 27.0, 0.42, "ab", GAP), ("Waist", 1.55, 42.0, 0.46, "ab", 0.0),
         ("Hip", 2.04, 27.0, 0.42, "ab", GAP), ("Mouth", 2.52, 21.0, 0.34, "b", ROW)]
SIDE = {"a": -1.0, "b": 1.0}
for k, a in enumerate(K.angles(N, phase=90.0)):
    for s, side in SIDE.items():             # a double row to each fifth, as an urchin's shell has
        b = a + side * ROW
        P = lambda r, z, b=b: K.polar(r, b, z)
        ribs.append(K.grown(f"Row{k}{s}", None, [P(1.4, -1.8)] + [P(*shell(t)) for t in (0.52, 1.05, 1.57, 2.10, 2.62)] + [P(1.5, -17.4)],
                            girth=(0.36, 0.36), design="rib", section=2, step=2.6, barbs=False))
    membranes.append({"name": f"Foot{k}", "a": f"Row{k}a", "b": f"Row{k}b", "across": 2})
for k, a in enumerate(K.angles(N, phase=90.0)):
    membranes.append({"name": f"Plate{k}", "a": f"Row{k}b", "b": f"Row{(k + 1) % N}a", "across": 3})
for name, lat, long, girth, rows, lean in RINGS:
    for k, a in enumerate(K.angles(N, phase=90.0)):
        for s in rows:
            row, b = K.find(ribs, f"Row{k}{s}"), a + SIDE[s] * ROW
            foot = min((K.along(row, u / 40)[0] for u in range(41)), key=lambda q: math.dist(q, K.polar(shell(lat)[0], b, shell(lat)[1])))
            r0, z0 = K.rz(foot)
            ray = lat + 0.10 * (lat - 1.57)
            # ten needles stand evenly at the tips though their rows stand in pairs
            even = SIDE[s] * (GAP - ROW) if rows == "ab" else 0.0
            P = lambda t, b=b, r0=r0, z0=z0, ray=ray, long=long, turn=even + lean: K.polar(r0 + long * t * math.sin(ray), b + turn * t, z0 + long * t * math.cos(ray))
            spines.append(K.grown(f"{name}{k}{s}", row["name"], [foot, P(0.12), P(0.45), P(0.75), P(1.0)], girth=(girth, 0.07), design="spar",
                                  section=2, step=5.0, barbs=False, sway=dict(WAVE, amp=2.6, phase=round(TAU * (k + SIDE[s] * 0.25) / N + lat, 3))))
rays = {s["name"]: s for s in spines}
for ring, sides, t in (("Waist", "ab", 0.62), ("Hip", "a", 0.6)):
    for k in range(N):
        for s in sides:
            limb = rays[f"{ring}{k}{s}"]
            at, axis = K.along(limb, t)
            prisms.append({"name": f"{ring}Quill{k}{s}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.6, 1.0, 5.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Needle", "kind": "danger", "role": "stinger", "at": [0, 0, -73.5], "size": [0.5, 0.5, 7.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS: what only an urchin grows, on the one shell above ----
def tip(name, t=1.0):
    p = K.along(rays[name], t)[0]
    return p, math.atan2(p[1], p[0]), math.hypot(p[0], p[1])


def sprinter():
    """TIME, the runner: joy. A streamer flies back off every other waist needle, as if it had just let go of the reef."""
    add = []
    for k in range(N):
        p, a, r = tip(f"Waist{k}a", 0.96)
        Q = lambda dr, dz, da, a=a, r=r, z=p[2]: K.polar(r + dr, a + da, z + dz)
        add.append(K.grown(f"Streamer{k}", f"Waist{k}a", [p, Q(3.0, -7.0, 0.05), Q(2.0, -15.0, -0.04), Q(5.0, -24.0, 0.06), Q(3.0, -33.0, 0.0)],
                           girth=(0.24, 0.04), design="whip", section=2, sway={"dir": "tangent", "amp": 4.0, "waves": 1.7, "phase": 1.2 * k}))
    return {"feeling": "the runner: joy. It has let go of the reef and its streamers fly.", "add": add}


def crown_of_thorns():
    """CHARGE, the crown: beautiful and dangerous. Five great sabres rise from the waist and hook forward past the light."""
    add = []
    for k, a in enumerate(K.angles(N, phase=90.0)):
        host = ribs[2 * k + 1]
        p = K.along(host, 0.5)[0]
        a = math.atan2(p[1], p[0])
        r = math.hypot(p[0], p[1])
        Q = lambda rr, z, da, a=a: K.polar(rr, a + da, z)
        add.append(K.grown(f"Sabre{k}", host["name"], [p, Q(r + 12.0, p[2] - 7.0, 0.05), Q(r + 25.0, p[2] - 9.0, 0.12), Q(r + 40.0, p[2] - 5.0, 0.2), Q(r + 50.0, p[2] + 8.0, 0.26)],
                           girth=(1.3, 0.08), design="spar", section=3, step=2.6, barbs={"count": 9, "length": [3.4, 1.4], "angle": 58.0, "sides": 1, "dir": K.polar(1.0, a, 0.0), "flutter": 0.1, "from": 0.2, "to": 0.85}))
    return {"feeling": "the crown: lovely, sharp, and turned toward you.", "add": add}


def pencil():
    """MASS, the slate-pencil urchin: reverence. Heterocentrotus carries a few blunt clubs in place of needles: here ten
    stout pillars stand from the waist, hooped together by a ring that leans on them."""
    add, change = [], {}
    for k in range(N):
        for s in "ab":
            change[f"Waist{k}{s}"] = {"girth": [0.8, 1.5], "section": 3, "strands": 2, "step": 5.0}
    names = [f"Waist{k}{s}" for k in range(N) for s in "ab"]
    for i, n in enumerate(names):
        m = names[(i + 1) % len(names)]
        p, q = K.along(rays[n], 0.4)[0], K.along(rays[m], 0.4)[0]
        mid = [(p[0] + q[0]) / 2 * 1.10, (p[1] + q[1]) / 2 * 1.10, (p[2] + q[2]) / 2]
        hoop = K.grown(f"Hoop{i}", n, [p, mid, q], girth=(0.4, 0.4), design="rib", section=2, step=4.0)
        hoop["to_limb"] = m
        add.append(hoop)
    return {"feeling": "the slate pencil: reverence. Blunt pillars and a hoop, an old ruin that still turns.", "add": add, "change": change}


def feeler():
    """SPACE, the feeler: longing. The tube feet let out between the needles, far past them, thin as thread, each ending
    in nothing it has found yet."""
    add = []
    for k in range(N):
        p = K.along(ribs[2 * k + 1], 0.42)[0]
        a, r = math.atan2(p[1], p[0]), math.hypot(p[0], p[1])
        Q = lambda rr, z, da, a=a: K.polar(rr, a + da, z)
        for i, (far, back) in enumerate(((58.0, 2.0), (46.0, -26.0))):
            add.append(K.grown(f"Feeler{k}{i}", ribs[2 * k + 1]["name"], [p, Q(r + 0.3 * (far - r), p[2] + 0.25 * back, 0.16), Q(r + 0.65 * (far - r), p[2] + 0.7 * back, -0.05), Q(far, p[2] + back, 0.14)],
                               girth=(0.16, 0.03), design="vein", section=2, sway={"dir": "tangent", "amp": 5.0, "waves": 1.3, "phase": 0.9 * k + i}))
    return {"feeling": "the feeler: longing. It reaches between its own needles for a floor that is gone.", "add": add}


SPEC = {
    "species": "Diadem",
    "premise": "A sea urchin that has let go of the rock: a small ribbed shell behind the light and forty "
               "needles pointing every way, leaning together in a slow wave. It is for the care of coming close to it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Diadema setosum (the long-spined sea urchin)",
              "kept": ["a small round shell of five double rows", "needles four times its width", "the needles lean together"],
              "changed": ["no floor, so needles point every way", "the crystal sits in the crown's opening", "the needle behind the mouth is the sting"],
              "vessel": "the Urchin hull is a flat disc of blades; this is a globe of needles"},
    "spindles": [core] + ribs + spines + [sting],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": sprinter(), "Charge": crown_of_thorns(), "Mass": pencil(), "Space": feeler()},
    "possession": {"top_speed": 18.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2,
                   "body_radius": 21.0, "aim_cone": 180.0, "suction": {"shape": "all"},
                   "feel": "A slow ball of needles, in no hurry. RT swings them all toward what came too near."},
}
