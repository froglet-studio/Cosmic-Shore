"""Octopus: a medusoid swimmer of the HyperSea, a woven domed head and eight thick arms that curl outward.

THE REAL ANIMAL (Octopus vulgaris; the pelagic finned octopods): a child draws a big round head (the mantle) and
eight curling arms with suckers. Swimming octopods move by medusoid swimming: the arms and the web between them open
like an umbrella and snap shut together, scooping water, then the animal glides with its arms trailing (Villanueva,
Arkhipkin, Jereb et al. 2017, Rev. Fish Biol. Fish.; Hoving et al. 2017, the "medusoid" mode of cirrate octopods). The
mantle jets through a siphon. An arm's tip curls when relaxed; its suckers line the inner (oral) side.
THE HYPERSEA'S: with no up the eight arms ring the travel axis, as the animal's do. The mantle is a woven dome that
leads (eight ribs and a hood of membranes over and ahead of the Etherion: the lead); the arms leave the crown behind
the heart, webbed to their neighbours for their first third (the umbrella), then trail back and each curls OUTWARD
into a loose spiral that also turns round the body, so from ahead the eight curls are a pinwheel; suckers (short
barbs) line each arm's inner side. The siphon is the jet on the axis, and the sting rides its end.
WHY N = 4 WITH TWO ARMS A COPY: an octopus's arms never hang as one identical ring; alternate arms are held at two
reaches (true of the gliding animal, arms staggered). Eight identical arms (N = 8) read as a jelly or a burr to the
outline gate (nearest the Nettle, the Owl and the Lacewing at 0.45 to 0.50); two reaches, alternating, is the outline.
MOTION (science): medusoid swimming. All eight arms open and snap shut together (radial sway, one phase, pow 1.6 so
the curled tips lag), the web follows, the mantle breathes; then it glides arms trailing (possession.motion pulse).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4                       # four copies round the axis, each with TWO arms 45 degrees apart: eight arms in all
LEAD = 15.00
SIPHON_END = -72.93
WAVE = 0.0                  # how far an arm's waves stand off its line (any wave filled the outline toward the Owl)
# the mantle's rib, (radius, z); its proportions and the arms below were tuned against the outline gate (a larger dome
# read nearer the Nettle and the Owl)
DOME = lambda P: [P(2.2, -2.2), P(7.2, -7.0), P(10.0, 0.0), P(9.6, LEAD * 0.42), P(6.8, LEAD * 0.79), P(0.4, LEAD)]
# the two arms of a copy: (web tip radius, z), the arm's middle points (radius, z), the curl (centre radius, z, start
# radius, turns, spin round the body, drift back, tilt out of the cross-section in degrees)
ARMS = [
    {'web': (24.19, -15.49), 'mid': [(26.09, -20.73), (32.22, -25.97)], 'curl': (45.614, -33.204, 7.269, 1.166, 1.416, 23.001, 39.529)},
    {'web': (28.51, -16.52), 'mid': [(34.86, -24.38), (39.27, -32.25)], 'curl': (49.594, -42.113, 5.914, 1.048, 1.415, 15.315, 40.366)},
]
core = K.grown("Crown", None, [[0, 0, -1.6], [0, 0, -5.5], [0, 0, -9.5]], girth=(1.4, 0.8), design="core")
jet = K.grown("Siphon", "Crown", [[0, 0, -9.5], [0, 0, -20.0], [0, 0, -32.0], [0, 0, SIPHON_END]], girth=(0.7, 0.25), design="whip",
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


def wavy(rz, n=7):
    """The arm between its web and its curl as a child draws it: wavy. Points along the (radius, z) polyline `rz`,
    pushed alternately to either side of it by WAVE (0 = the smooth line)."""
    import bisect
    seg = [math.dist(rz[i], rz[i + 1]) for i in range(len(rz) - 1)]
    cum = [0.0]
    for d in seg:
        cum.append(cum[-1] + d)
    out = [rz[0]]
    for i in range(1, n - 1):
        u = cum[-1] * i / (n - 1)
        j = min(len(seg) - 1, bisect.bisect_right(cum, u) - 1)
        t = (u - cum[j]) / seg[j]
        r = rz[j][0] + (rz[j + 1][0] - rz[j][0]) * t
        z = rz[j][1] + (rz[j + 1][1] - rz[j][1]) * t
        dr, dz = (rz[j + 1][0] - rz[j][0]) / seg[j], (rz[j + 1][1] - rz[j][1]) / seg[j]
        w = WAVE * (1 if i % 2 else -1) * math.sin(math.pi * i / (n - 1))
        out.append((r - dz * w, z + dr * w))
    return out + [rz[-1]]


breathe = {"dir": "radial", "amp": 1.0, "waves": 0.4, "pow": 1.0}
stroke = {"dir": "radial", "amp": 3.0, "waves": 0.4, "pow": 1.2}
NAMES = [f"{k}{j}" for k in range(N) for j in range(2)]          # the eight arms in order round the body
for k, a0 in enumerate(K.angles(N, phase=0.0)):
    for j, spec in enumerate(ARMS):
        a, tag = a0 + j * 45.0 * DEG, f"{k}{j}"
        nxt = NAMES[(NAMES.index(tag) + 1) % len(NAMES)]
        P = lambda r, z, a=a: K.polar(r, a, z)
        wr, wz = spec["web"]
        rib = K.grown(f"Dome{tag}", None, DOME(P), girth=(0.4, 0.2), design="rib", section=2, step=2.6, sway=breathe)
        root = K.grown(f"Web{tag}", "Crown", [P(1.0, -8.5), P(wr * 0.35, -10.5), P(wr * 0.7, wz + 1.2), P(wr, wz)], girth=(1.3, 0.9),
                       design="spar", section=2, strands=2, step=1.6, sway=stroke)
        c = spec["curl"]
        path = [P(r, z) for r, z in wavy([(wr, wz)] + spec["mid"] + [(c[0] - c[2], c[1] + 2.0)])] + pinwheel(a, c)[1:]
        arm = K.grown(f"Arm{tag}", f"Web{tag}", path,
                      girth=(1.0, 0.3), design="spar", section=2, strands=2, step=1.9,
                      barbs={"count": 6, "length": [1.8, 0.6], "angle": 80.0, "sides": 1,
                             "dir": [round(v, 6) for v in K.polar(-1.0, a, 0.0)], "flutter": 0.2},
                      sway=dict(stroke, amp=5.0, pow=1.6))
        limbs += [rib, root, arm]
        membranes.append({"name": f"Hood{tag}", "a": f"Dome{tag}", "b": f"Dome{nxt}", "across": 2})
        membranes.append({"name": f"Umbrella{tag}", "a": f"Web{tag}", "b": f"Web{nxt}", "across": 3})
        for t_, t in (("a", 0.72), ("b", 0.32)):
            at, axis = K.along(arm, t)
            prisms.append({"name": f"Arm{tag}{t_}", "spindle": arm["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": axis})
at, axis = K.along(jet, 0.35)
prisms.append({"name": "Funnel", "spindle": "Siphon", "kind": "health", "at": at, "size": [0.5, 1.2, 3.0], "axis": [0, 0, 1]})
prisms.append({"name": "Sting", "spindle": "Siphon", "kind": "danger", "role": "stinger", "at": [0, 0, SIPHON_END + 3.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Octopus's own anatomy for each element, on the one body above ----
# Each is one feeling; the element's style and the game's law are applied on top by elements.form.
TAGS = [(f"{k}{j}", a0 + j * 45.0 * DEG) for k, a0 in enumerate(K.angles(N, phase=0.0)) for j in range(2)]
SK = (0.05, 26.0, 16.0, 6.0)          # Charge's sickle: where on the arm, its size, how far forward, degrees into the gap
SPX = (1.0, 12.0, 10.0, (0, 1))       # Space's cirrus: where on the arm, how far it drops, how far out, which arms
MX = (0.55, 1.3, -4.0)                # Mass's hoop: where on the arms, how far its sag bows out, how far back
STING_Z = SIPHON_END                                  # nothing a form adds may reach behind the sting
outward = lambda a: [round(v, 6) for v in K.polar(1.0, a, 0.0)]


def ink():
    """TIME, the ink jet: joy. A long streamer flies off the shoulder of each arm, flung far out past the curls and a
    little back, the wake of one snap of the umbrella. Nothing on the body changes: Time is the base body, faster."""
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
        P = lambda r, z, a=a: K.polar(r, a, z)
        arm = K.find(limbs, f"Arm{tag}")
        p0 = K.along(arm, SK[0])[0]
        r, z = K.rz(p0)
        a1 = math.atan2(p0[1], p0[0])
        Q = lambda r, z, d, a=a1: K.polar(r, a + d * DEG, z)        # the blade sweeps round into the gap between arms
        s_, f_, g_ = SK[1], SK[2], SK[3]
        add.append(K.grown(f"Sickle{tag}", f"Arm{tag}", [p0, Q(r + 0.4 * s_, z - 0.1 * s_, 0.3 * g_), Q(r + 0.8 * s_, z + 0.1 * s_ + 0.3 * f_, 0.6 * g_),
                                                         Q(r + 1.0 * s_, z + 0.4 * s_ + 0.7 * f_, 0.85 * g_), Q(r + 0.95 * s_, z + 0.7 * s_ + f_, g_)],
                           girth=(0.6, 0.06), design="spar", section=2, step=1.6, barbs=False,
                           sway={"dir": "radial", "amp": 1.2, "waves": 0.5, "phase": 0.4}))
        change[f"Arm{tag}"] = {"barbs": {"count": 6, "length": [1.8, 0.6], "angle": 62.0, "sides": 1, "dir": outward(a), "flutter": 0.2}}
        for n in ("Dome", "Web"):
            change[f"{n}{tag}"] = {"barbs": False}
    for n in ("Crown", "Siphon"):
        change[n] = {"barbs": False}
    return {"feeling": "the hooked one: beautiful, dangerous. A sickle on every arm.", "add": add, "change": change}


def cirrate():
    """MASS, the old one: heavy, calm, old. The arms are hooped together halfway down by a ring of struts, as the
    deep web of a cirrate octopod (Stauroteuthis, Opisthoteuthis) binds its arms nearly to the tips, and the dome is
    plated: a slow umbrella that does not hurry."""
    add, change = [], {}
    names = [t for t, _a in TAGS]
    for i, (tag, a) in enumerate(TAGS):
        nxt = names[(i + 1) % len(names)]
        p, q = K.along(K.find(limbs, f"Arm{tag}"), MX[0])[0], K.along(K.find(limbs, f"Arm{nxt}"), MX[0])[0]
        mid = [(p[c] + q[c]) / 2 * MX[1] for c in range(2)] + [(p[2] + q[2]) / 2 + MX[2]]
        strut = K.grown(f"Hoop{tag}", f"Arm{tag}", [p, mid, q], girth=(0.35, 0.3), design="rib", step=4.0)
        strut["to_limb"] = f"Arm{nxt}"
        add.append(strut)
        change[f"Arm{tag}"] = {"step": 3.4, "strands": 2}
        change[f"Dome{tag}"] = {"step": 4.6}
        change[f"Web{tag}"] = {"step": 3.4}
    return {"feeling": "the old one: heavy and calm. Its arms hooped into one umbrella.", "add": add, "change": change}


def drifter():
    """SPACE, the drifter: vast, thin, lonely. From the tip of each curled arm one short fine cirrus hangs and drifts
    back and out, far apart from the next, like threads let go in a current."""
    add = []
    for tag, a in TAGS:
        arm = K.find(limbs, f"Arm{tag}")
        if int(tag) % 10 not in SPX[3]:
            continue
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
    "premise": "A medusoid swimmer grown round its Etherion: a woven domed head leads, eight thick arms webbed at the "
               "crown open like an umbrella and snap shut, then trail and curl outward. It is for the wonder of a body "
               "that is all arms.",
    "role": "predator",
    "symmetry": N,
    "lead": round(-SIPHON_END / 4.0 - 0.05, 2),     # the dome leads LEAD; the Charge form's horns may reach to a quarter of the length
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Octopus vulgaris; finned and pelagic octopods (medusoid swimming)",
              "kept": ["the domed mantle", "eight arms webbed at the crown", "arm tips that curl", "suckers on the inner side",
                       "medusoid swimming: open, snap shut, glide"],
              "changed": ["no up: the mantle is a dome on the travel axis", "the siphon is the axis jet and carries the sting"],
              "vessel": "no hull is an octopus"},
    "spindles": [core] + limbs + [jet],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": ink(), "Charge": hooks(), "Mass": cirrate(), "Space": drifter()},
    "possession": {"top_speed": 22.0, "mouth_reach": 40.0, "attack": "whip", "suction": {"shape": "all"},
                   "body_radius": 21.0, "aim_cone": 180.0,
                   "motion": {"kind": "pulse", "period": 1.9, "kick": 1.9, "glide": 0.55, "glide_turn": 9.0},
                   "feel": "It pulses: the arms snap shut and it shoots, then glides arms trailing. RT whips all eight."},
}
