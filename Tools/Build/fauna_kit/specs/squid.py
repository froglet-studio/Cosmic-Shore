"""Squid: a jet-swimming hunter of the HyperSea, mantle first, arms streaming behind it.

THE REAL ANIMAL (Loligo, Doryteuthis: the loliginid squids): a child draws a torpedo with two fins at one end and a
bunch of arms with two much longer ones at the other. It swims backwards by jet: the mantle fills, then squeezes its
water out through the funnel, and the animal shoots mantle-first with its eight arms held together in a streamlined
bundle behind it; between pulses the arms open and the rhombic fins at the mantle's tip ripple to steer and hover
(Bartol, Patterson & Mann 2001, J. Exp. Biol. 204: fin and jet together, the arms trailing). The two feeding tentacles
are longer than the arms and end in clubs; it shoots them out to seize prey.
THE HYPERSEA'S: the travel axis IS the jet: the mantle leads (a woven torpedo of four ribs and four membranes, the
lead), the Etherion sits at the head inside the collar, and the arms trail. With no up, the one pair of fins is the
body's two-fold pair, so it has two identical faces. Eight arms, four to a side at different angles round the axis,
and the two tentacles in the fins' plane, so from the side it is the child's drawing. The tentacle clubs carry the
two stings: it hunts with its longest reach. A short beak on the axis, in the crown of arms, carries one plate.
Motion: the mantle pulses (radial sway), the fins ripple (a hind edge half a beat behind its leading edge), the arms
close and open (radial sway, pow 1.4), the tentacles trail and snake; the ride is a pulse (possession.motion).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -10.5], [0, 0, -14.0]], girth=(1.4, 0.6), design="core")
beak = K.grown("Beak", "Core", [[0, 0, -14.0], [0, 0, -17.0], [0, 0, -20.5]], girth=(0.8, 0.25), design="core",
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.5})
pulse = {"dir": "radial", "amp": 0.9, "waves": 0.4, "pow": 1.0}
limbs, membranes, prisms = [], [], []
deg = 3.14159265 / 180.0
TD = 90.0          # the tentacles' plane, degrees round the axis from the fins' plane
for k, a in enumerate(K.angles(N, phase=0.0)):
    for j, d in enumerate((0.0, 90.0)):
        P = lambda r, z, a=a + d * deg: K.polar(r, a, z)
        collar = K.grown(f"Collar{k}{j}", "Core", [P(0.0001, -6.0), P(1.8, -6.6), P(3.4, -8.0), P(4.2, -9.0)], girth=(0.5, 0.3),
                         design="rib", section=2, sway=pulse)
        mantle = K.grown(f"Mantle{k}{j}", f"Collar{k}{j}", [P(4.2, -9.0), P(4.8, -3.0), P(4.7, 3.5), P(3.8, 9.0), P(2.0, 13.4), P(0.4, 15.4)],
                         girth=(0.5, 0.2), design="rib", section=2, sway=pulse)
        limbs += [collar, mantle]
    nxt = (k + 1) % N
    membranes.append({"name": f"Hull{k}0", "a": f"Mantle{k}0", "b": f"Mantle{k}1", "across": 6})
    membranes.append({"name": f"Hull{k}1", "a": f"Mantle{k}1", "b": f"Mantle{nxt}0", "across": 6})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fin = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.8, "pow": 1.4}
    flead = K.grown(f"FinLead{k}", f"Mantle{k}0", [P(0.9, 15.0), P(6.0, 12.2), P(11.6, 8.0), P(16.0, 3.6)], girth=(0.4, 0.12), design="spar",
                    section=2, sway=fin)
    ftrail = K.grown(f"FinTrail{k}", f"Mantle{k}0", [P(4.7, -3.0), P(8.4, -1.6), P(12.4, 0.8), P(16.0, 3.6)], girth=(0.3, 0.1), design="vein",
                     sway=dict(fin, phase=0.9))
    limbs += [flead, ftrail]
    membranes.append({"name": f"Fin{k}", "a": f"FinLead{k}", "b": f"FinTrail{k}", "across": 6})
    # eight arms: four a side, at different angles round the axis
    for j, d in enumerate((-67.5, -22.5, 22.5, 67.5)):
        P = lambda r, z, a=a + d * deg: K.polar(r, a, z)
        L = 34.0 - 3.0 * (abs(d) > 45)
        w = 0.75 if abs(d) > 45 else 0.9
        arm = K.grown(f"Arm{k}{j}", "Core", [P(0.9, -12.0), P(3.8, -14.0), P(6.4 * w, -18.5), P(8.6 * w, -24.0), P(9.4 * w, -L + 3.5), P(11.0 * w, -L)],
                      girth=(1.0, 0.2), design="spar", section=2, step=1.6,
                      sway={"dir": "radial", "amp": 2.4, "waves": 0.6, "pow": 1.4, "phase": 0.25 * j})
        limbs.append(arm)
        at, axis = K.along(arm, 0.55)
        prisms.append({"name": f"Plate{k}{j}", "spindle": arm["name"], "kind": "health", "at": at, "size": [0.5, 1.1, 3.0], "axis": axis})
    P = lambda r, z, a=a + TD * deg: K.polar(r, a, z)
    ten = K.grown(f"Tentacle{k}", "Core", [P(0.9, -12.5), P(9.0, -14.0), P(23.0, -18.0), P(33.0, -27.0), P(32.0, -41.0), P(19.4, -51.0)],
                  girth=(0.45, 0.15), design="whip", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.3})
    club = K.grown(f"Club{k}", f"Tentacle{k}", [P(19.4, -51.0), P(23.0, -53.6), P(24.4, -57.6), P(22.6, -62.0)], girth=(0.9, 0.3), design="spar",
                   barbs={"count": 10, "length": [1.4, 0.6], "angle": 80.0, "sides": 2, "dir": "tangent", "flutter": 0.3},
                   sway={"dir": "tangent", "amp": 1.5, "waves": 0.5, "phase": 1.2})
    keel = K.grown(f"Keel{k}", f"Tentacle{k}", [P(19.4, -51.0), P(16.6, -54.4), P(16.6, -57.6), P(19.6, -60.6)], girth=(0.3, 0.1), design="vein",
                   sway={"dir": "tangent", "amp": 1.5, "waves": 0.5, "phase": 1.4})
    limbs += [ten, club, keel]
    membranes.append({"name": f"ClubWeb{k}", "a": f"Club{k}", "b": f"Keel{k}", "across": 4})
    for tag, t in (("a", 0.82), ("b", 0.55)):
        at, axis = K.along(ten, t)
        prisms.append({"name": f"Grip{k}{tag}", "spindle": ten["name"], "kind": "health", "at": at, "size": [0.5, 1.1, 3.0], "axis": axis})
at, axis = K.along(beak, 0.6)
prisms.append({"name": "BeakPlate", "spindle": "Beak", "kind": "health", "at": at, "size": [0.5, 1.0, 3.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    prisms.append({"name": f"Sting{k}", "spindle": f"Club{k}", "kind": "danger", "role": "stinger", "at": K.polar(22.4, a + TD * deg, -59.6),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


# ---- THE FOUR ELEMENT FORMS (elements.py): the Squid's own anatomy for each element, on the one body above ----
# Each is one feeling; the element's style and the game's law are applied on top by elements.form.
ARMS = [(k, j, a + d * deg) for k, a in enumerate(K.angles(N, phase=0.0)) for j, d in enumerate((-67.5, -22.5, 22.5, 67.5))]


def jet():
    """TIME, the jet: joy. Two long streamers fly off the fin tips, the widest part of the body, and write its wake
    behind it. Nothing on the body changes: Time is the base body, faster."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        add.append(K.grown(f"Wake{k}", f"FinLead{k}", [P(16.0, 3.6), P(23.0, -5.0), P(30.0, -15.0), P(35.0, -27.0), P(40.0, -39.0)],
                           girth=(0.22, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 5.0, "waves": 2.2, "pow": 1.3, "phase": 1.2}))
    return {"feeling": "the jet: joy. Two streamers off the fins write its wake.", "add": add}


def hooks():
    """CHARGE, the hook squid: beautiful and dangerous. True science pushed: the clubs of Onychoteuthis carry hooks in
    place of suckers. Here each club's keel runs on into one great sickle hooked in toward the axis, and every arm is
    thorned along its outer side. Every prism is danger (the game's law)."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a + TD * deg: K.polar(r, a, z)
        add.append(K.grown(f"Sickle{k}", f"Keel{k}", [P(19.6, -60.6), P(28.0, -60.6), P(36.0, -55.0), P(41.0, -45.0), P(41.0, -33.0)],
                           girth=(0.55, 0.06), design="spar", barbs=False, step=1.6,
                           sway={"dir": "tangent", "amp": 1.2, "waves": 0.5, "phase": 1.4}))
    for k, j, ang in ARMS:
        change[f"Arm{k}{j}"] = {"barbs": {"count": 6, "length": [1.6, 0.6], "angle": 62.0, "sides": 1, "dir": [round(v, 6) for v in K.polar(1.0, ang, 0.0)],
                                          "flutter": 0.3, "from": 0.25, "to": 0.95}}
    for n in ["Core", "Beak"] + [f"{p}{k}{j}" for p in ("Collar", "Mantle") for k in range(N) for j in range(2)] + \
             [f"{p}{k}" for p in ("FinLead", "FinTrail") for k in range(N)]:
        change[n] = {"barbs": False}
    return {"feeling": "the hook squid: beautiful and dangerous. Sickles on its clubs.", "add": add, "change": change}


def kraken():
    """MASS, the cloak: heavy, calm, old. The arms are webbed to one another into one broad umbrella (as the vampire
    squid's are, Vampyroteuthis), and each tentacle is braced to its neighbouring arm by a strut."""
    add, webs = [], []
    order = [f"Arm{k}{j}" for k in range(N) for j in range(4)]
    for i, n in enumerate(order):
        webs.append({"name": f"Cloak{i}", "a": n, "b": order[(i + 1) % len(order)], "across": 3})
    for k, a in enumerate(K.angles(N, phase=0.0)):
        p = K.along(K.find(limbs, f"Tentacle{k}"), 0.22)[0]
        q = K.along(K.find(limbs, f"Arm{k}3"), 0.6)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(3)]
        mid[2] -= 1.5
        strut = K.grown(f"Brace{k}", f"Tentacle{k}", [p, mid, q], girth=(0.4, 0.3), design="rib", step=2.0)
        strut["to_limb"] = f"Arm{k}3"
        add.append(strut)
    change = {n: {"step": 2.6} for n in order}
    return {"feeling": "the cloak: heavy, calm, old. Its arms webbed into an umbrella.", "add": add, "membranes": webs,
            "change": change}


def glass():
    """SPACE, the glass squid: vast, thin, lonely. Fine drifting lines hang from the outer arc of each tentacle, far
    apart, and trail behind it like threads let go."""
    add = []
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a + TD * deg: K.polar(r, a, z)
        ten = K.find(limbs, f"Tentacle{k}")
        for i, (t, drop) in enumerate(((0.36, 16.0), (0.5, 22.0), (0.64, 24.0), (0.78, 18.0))):
            r, z = K.rz(K.along(ten, t)[0])
            Q = lambda r, z, d, a=a + TD * deg: K.polar(r, a + d, z)      # a thread drifts round the axis as it falls
            add.append(K.grown(f"Thread{k}{i}", f"Tentacle{k}", [P(r, z), Q(r, z - drop * 0.35, 0.2), Q(r - 1.0, z - drop * 0.7, 0.45), Q(r, z - drop, 0.7)],
                               girth=(0.12, 0.02), design="vein",
                               sway={"dir": "tangent", "amp": 4.0, "waves": 1.5, "pow": 1.2, "phase": 0.9 + 0.6 * i}))
    return {"feeling": "the glass squid: vast and thin, threads let go behind it.", "add": add}


K.stout_all(["Arm#", "Tentacle#"], limbs, membranes, N, (1.4, 0.9), every=14.0)          # wide enough to see in the game
SPEC = {
    "species": "Squid",
    "premise": "A jet hunter grown round its Etherion: a woven torpedo of a mantle with two rhombic fins leads, eight "
               "arms stream behind in a bundle and two long tentacles reach furthest, their clubs stinging. It moves in "
               "pulses, quick and sure, and it is for the thrill of something that hunts with intent.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Loligo, Doryteuthis (loliginid squids)",
              "kept": ["the torpedo mantle with terminal rhombic fins", "eight arms in a streamlined bundle",
                       "two long tentacles ending in clubs", "jet propulsion, mantle first", "the beak in the crown of arms"],
              "changed": ["two identical faces: no up", "the Etherion is the head", "the tentacle clubs carry the stings"],
              "vessel": "no hull is a squid"},
    "spindles": [core] + limbs + [beak],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": jet(), "Charge": hooks(), "Mass": kraken(), "Space": glass()},
    "possession": {"top_speed": 30.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0,
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 2.0, "glide": 0.6, "glide_turn": 9.0},
                   "feel": "It jets: a hard kick, then a glide you can turn in. RT lashes the two tentacles."},
}
