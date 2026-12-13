"""Octopus: eight true arms round a great mantle, a swimmer of the HyperSea that curls, snaps shut and shoots.

GARRETT, 2026-12-13: "if we call its form an octopus fauna then it should have the 8 legs. the octopus like motion
sounds great too." Decision-sheet item 23: an octopus form has 8 TRUE arms (N = 8) plus octopus curl motion. The first
Octopus (four copies of two arms at two reaches) is kept as its own creature, the Umbrel (specs/umbrel.py).

THE REAL ANIMAL (Octopus vulgaris; the pelagic octopods): a child draws a big round head (the mantle) and eight curling
arms with suckers, all eight alike. The mantle is the largest single part; the web between the arms is short (about a
fifth of an arm), and the arms are long (three to four mantle lengths), thick at the root and fine at the tip, which
curls when relaxed. Swimming octopods move by medusoid swimming and jetting: the arms open and snap shut together,
scooping water, then the animal glides arms trailing; the mantle jets through the siphon (Villanueva, Arkhipkin, Jereb
et al. 2017, Rev. Fish Biol. Fish.; Hoving et al. 2017). Suckers line each arm's inner (oral) side.
THE HYPERSEA'S: with no up, the eight arms ring the travel axis at 45 degrees apart, ALL ALIKE (N = 8: the octopus is
its eight equal arms). What keeps it an octopus and not a jelly or a burr is the MANTLE: a long woven sac that leads
well ahead of the heart (a jelly's bell is wide and shallow; this is long and round), a SHORT web (a jelly's skirt is
the whole body), and LONG arms that each make a sinuous S before they curl outward. The siphon is the jet on the axis,
and the sting rides its end.
MOTION (science): medusoid swimming and the arm curl. All eight arms open and snap shut together (radial sway, one
phase, pow 1.7 so the curled tips lag the roots: the curl travels out along the arm), the web follows, the mantle
breathes; then it glides arms trailing (possession.motion pulse; the game surges on the snap, GrownFauna + FaunaGait).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 8                       # eight true arms, all alike
LEAD = 19.40                # the mantle leads well ahead of the heart (the law's most: a quarter of the length)
SIPHON_END = -78.0
# the mantle's rib, (radius, z): a long round sac, widest ahead of the heart (a jelly's bell is wide and shallow)
MANTLE = lambda P: [P(2.2, -2.2), P(9.4, -3.6), P(13.6, 1.6), P(14.6, LEAD * 0.40), P(12.8, LEAD * 0.66), P(8.4, LEAD * 0.87), P(0.4, LEAD)]
# one arm: where its short web ends (radius, z), the S it makes on the way back (radius, z, sideways swing in degrees),
# and its curl (centre radius, z, start radius, turns, spin round the body, drift back, tilt out of the section)
WEB = (15.0, -11.0)
ARM_S = [(22.0, -19.0, 5.0), (30.0, -29.0, -6.0), (37.0, -39.0, 5.0), (42.0, -49.0, -3.0)]
CURL = (50.0, -58.0, 6.4, 1.15, 1.35, 14.0, 38.0)
core = K.grown("Crown", None, [[0, 0, -1.6], [0, 0, -5.5], [0, 0, -9.5]], girth=(1.4, 0.8), design="core")
jet = K.grown("Siphon", "Crown", [[0, 0, -9.5], [0, 0, -22.0], [0, 0, -36.0], [0, 0, SIPHON_END]], girth=(0.7, 0.25), design="whip",
              sway={"dir": [0, 1, 0], "amp": 1.6, "waves": 0.8})
limbs, membranes, prisms = [], [], []
DEG = math.pi / 180.0


def pinwheel(a, c, steps=9):
    """An arm's tip curled OUTWARD into a loose spiral that also turns round the body (from ahead the eight curls are
    a pinwheel) and drifts back as it winds: the curled resting tip of a real octopus arm."""
    cr, cz, r0, turns, spin, drift, tilt = c
    ur, ut = [math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]
    cb, sb = math.cos(tilt * DEG), math.sin(tilt * DEG)
    n = int(turns * steps) + 1
    out = []
    for i in range(n):
        th = 2 * math.pi * turns * i / (n - 1)
        rho, psi = r0 * math.exp(-0.16 * th), math.pi + spin * th
        x = cr * ur[0] + rho * (math.cos(psi) * ur[0] + math.sin(psi) * cb * ut[0])
        y = cr * ur[1] + rho * (math.cos(psi) * ur[1] + math.sin(psi) * cb * ut[1])
        z = cz - drift * i / (n - 1) - rho * math.sin(psi) * sb
        out.append([round(x, 6), round(y, 6), round(z, 6)])
    return out


breathe = {"dir": "radial", "amp": 1.2, "waves": 0.4, "pow": 1.0}
stroke = {"dir": "radial", "amp": 3.0, "waves": 0.4, "pow": 1.2}
TAGS = [(f"{k}", a) for k, a in enumerate(K.angles(N, phase=0.0))]
for i, (tag, a) in enumerate(TAGS):
    nxt = TAGS[(i + 1) % N][0]
    P = lambda r, z, a=a: K.polar(r, a, z)
    S = lambda r, z, d, a=a: K.polar(r, a + d * DEG, z)
    rib = K.grown(f"Mantle{tag}", None, MANTLE(P), girth=(0.4, 0.2), design="rib", section=2, step=2.6, sway=breathe)
    wr, wz = WEB
    root = K.grown(f"Web{tag}", "Crown", [P(1.0, -8.5), P(wr * 0.4, -9.5), P(wr * 0.75, wz + 0.8), P(wr, wz)], girth=(1.5, 1.0),
                   design="spar", section=2, strands=2, step=1.6, sway=stroke)
    path = [P(wr, wz)] + [S(r, z, d) for r, z, d in ARM_S] + pinwheel(a, CURL)[1:]
    arm = K.grown(f"Arm{tag}", f"Web{tag}", path,
                  girth=(1.1, 0.25), design="spar", section=2, strands=2, step=1.9,
                  barbs={"count": 7, "length": [1.8, 0.5], "angle": 80.0, "sides": 1,
                         "dir": [round(v, 6) for v in K.polar(-1.0, a, 0.0)], "flutter": 0.2},
                  sway=dict(stroke, amp=5.0, pow=1.7))
    limbs += [rib, root, arm]
    membranes.append({"name": f"Hood{tag}", "a": f"Mantle{tag}", "b": f"Mantle{nxt}", "across": 2})
    membranes.append({"name": f"Umbrella{tag}", "a": f"Web{tag}", "b": f"Web{nxt}", "across": 3})
    for t_, t in (("a", 0.62), ("b", 0.30)):
        at, axis = K.along(arm, t)
        prisms.append({"name": f"Arm{tag}{t_}", "spindle": arm["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
at, axis = K.along(jet, 0.35)
prisms.append({"name": "Funnel", "spindle": "Siphon", "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Siphon", "kind": "danger", "role": "stinger", "at": [0, 0, SIPHON_END + 3.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Octopus's own anatomy for each element, on the one body above ----
SK = (0.05, 24.0, 15.0, 6.0)          # Charge's sickle: where on the arm, its size, how far forward, degrees into the gap
SPX = (1.0, 12.0, 10.0)               # Space's cirrus: where on the arm, how far it drops, how far out
MX = (0.55, 1.3, -4.0)                # Mass's hoop: where on the arms, how far its sag bows out, how far back
STING_Z = SIPHON_END
outward = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def ink():
    """TIME, the ink jet: joy. A long streamer flies off the middle of each arm, flung far out past the curls and a
    little back, the wake of one snap of the arms. Nothing on the body changes: Time is the base body, faster."""
    add = []
    for tag, a in TAGS:
        arm = K.find(limbs, f"Arm{tag}")
        p0 = K.along(arm, 0.5)[0]
        r, z = K.rz(p0)
        Q = lambda r, z, d, a=a: K.polar(r, a + d * DEG, z)
        add.append(K.grown(f"Streamer{tag}", f"Arm{tag}", [p0, Q(r + 8.0, z - 2.5, 3.0), Q(r + 16.0, z - 5.5, 6.0),
                                                           Q(r + 24.0, z - 9.0, 8.0), Q(r + 32.0, z - 12.5, 9.0)],
                           girth=(0.22, 0.03), design="whip", section=2, step=2.0,
                           sway={"dir": "tangent", "amp": 5.0, "waves": 2.2, "pow": 1.3, "phase": 0.8 * int(tag)}))
    return {"feeling": "the ink jet: joy. Streamers fly off its arms and write its wake.", "add": add}


def hooks():
    """CHARGE, the hooked octopus: beautiful and dangerous. True science pushed: the deep-sea Taningia and the
    cirrate arms of Vampyroteuthis carry hooks and spines in place of suckers. Here each arm grows ONE great sickle
    from its shoulder, swept out and hooked forward, and the suckers turn to thorns facing out."""
    add, change = [], {}
    for tag, a in TAGS:
        arm = K.find(limbs, f"Arm{tag}")
        p0 = K.along(arm, SK[0])[0]
        r, z = K.rz(p0)
        a1 = math.atan2(p0[1], p0[0])
        Q = lambda r, z, d, a=a1: K.polar(r, a + d * DEG, z)
        s_, f_, g_ = SK[1], SK[2], SK[3]
        add.append(K.grown(f"Sickle{tag}", f"Arm{tag}", [p0, Q(r + 0.4 * s_, z - 0.1 * s_, 0.3 * g_), Q(r + 0.8 * s_, z + 0.1 * s_ + 0.3 * f_, 0.6 * g_),
                                                         Q(r + 1.0 * s_, z + 0.4 * s_ + 0.7 * f_, 0.85 * g_), Q(r + 0.95 * s_, z + 0.7 * s_ + f_, g_)],
                           girth=(0.6, 0.06), design="spar", section=2, step=1.6, barbs=False,
                           sway={"dir": "radial", "amp": 1.2, "waves": 0.5, "phase": 0.4}))
        change[f"Arm{tag}"] = {"barbs": {"count": 7, "length": [1.8, 0.5], "angle": 62.0, "sides": 1, "dir": outward(a), "flutter": 0.2}}
        for n in ("Mantle", "Web"):
            change[f"{n}{tag}"] = {"barbs": False}
    for n in ("Crown", "Siphon"):
        change[n] = {"barbs": False}
    return {"feeling": "the hooked one: beautiful, dangerous. A sickle on every arm.", "add": add, "change": change}


def cirrate():
    """MASS, the old one: heavy, calm, old. The arms are hooped together halfway down by a ring of struts, as the
    deep web of a cirrate octopod (Stauroteuthis, Opisthoteuthis) binds its arms nearly to the tips, and the mantle
    is plated: a slow umbrella that does not hurry."""
    add, change = [], {}
    for i, (tag, a) in enumerate(TAGS):
        nxt = TAGS[(i + 1) % N][0]
        p, q = K.along(K.find(limbs, f"Arm{tag}"), MX[0])[0], K.along(K.find(limbs, f"Arm{nxt}"), MX[0])[0]
        mid = [(p[c] + q[c]) / 2 * MX[1] for c in range(2)] + [(p[2] + q[2]) / 2 + MX[2]]
        strut = K.grown(f"Hoop{tag}", f"Arm{tag}", [p, mid, q], girth=(0.35, 0.3), design="rib", step=4.0)
        strut["to_limb"] = f"Arm{nxt}"
        add.append(strut)
        change[f"Arm{tag}"] = {"step": 3.4, "strands": 2}
        change[f"Mantle{tag}"] = {"step": 4.6}
        change[f"Web{tag}"] = {"step": 3.4}
    return {"feeling": "the old one: heavy and calm. Its arms hooped into one umbrella.", "add": add, "change": change}


def drifter():
    """SPACE, the drifter: vast, thin, lonely. From the tip of each curled arm one short fine cirrus hangs and drifts
    back and out, like threads let go in a current (all eight: the body has no up, so none may be left out)."""
    add = []
    for tag, a in TAGS:
        arm = K.find(limbs, f"Arm{tag}")
        p0 = K.along(arm, SPX[0])[0]
        r, z = K.rz(p0)
        a = math.atan2(p0[1], p0[0])
        Q = lambda r, z, d, a=a: K.polar(r, a + d, z)
        drop = min(SPX[1], z - STING_Z - 6.0)
        o = SPX[2]
        add.append(K.grown(f"Cirrus{tag}", f"Arm{tag}", [p0, Q(r + 0.5 * o, z - drop * 0.35, 0.12), Q(r + 0.7 * o, z - drop * 0.7, 0.25),
                                                         Q(r + o, z - drop, 0.36)],
                           girth=(0.12, 0.02), design="vein",
                           sway={"dir": "tangent", "amp": 4.0, "waves": 1.5, "pow": 1.2, "phase": 0.7 * int(tag)}))
    return {"feeling": "the drifter: vast and thin, threads let go behind it.", "add": add}


SPEC = {
    "species": "Octopus",
    "premise": "An octopus grown round its Etherion: a long woven mantle leads, and eight true arms, all alike and webbed "
               "only at the crown, make a sinuous S back and curl outward at the tips. They open and snap shut together "
               "and it shoots, then glides arms trailing. It is for the wonder of a body that is all arms.",
    "role": "predator",
    "symmetry": N,
    "lead": round(-SIPHON_END / 4.0 - 0.05, 2),     # the mantle leads LEAD; a quarter of the length at most (law L1)
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Octopus vulgaris; finned and pelagic octopods (medusoid swimming)",
              "kept": ["eight equal arms", "a long round mantle, the largest part", "a short web at the crown", "arm tips that curl",
                       "suckers on the inner side", "medusoid swimming: open, snap shut, glide"],
              "changed": ["no up: the mantle is a sac on the travel axis", "the siphon is the axis jet and carries the sting"],
              "vessel": "no hull is an octopus"},
    "spindles": [core] + limbs + [jet],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": ink(), "Charge": hooks(), "Mass": cirrate(), "Space": drifter()},
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "whip", "suction": {"shape": "all"},
                   "body_radius": 21.0, "aim_cone": 180.0,
                   "motion": {"kind": "pulse", "period": 1.9, "kick": 1.9, "glide": 0.55, "glide_turn": 9.0},
                   "feel": "It pulses: the eight arms snap shut and it shoots, then glides arms trailing. RT whips all eight."},
}
