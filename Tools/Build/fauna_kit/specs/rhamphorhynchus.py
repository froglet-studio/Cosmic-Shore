"""Rhamphorhynchus (a long-tailed pterosaur; the kit already has a Pterosaur, a 5-prism Pteranodon), GROWN: two skin
wings on two long fingers, a long toothed head and a stiff tail flying a diamond. The 13 rung of the fauna ladder.

STEP 1 (/fauna-maker):
1. A child draws: a long toothed beak with a crest, two long pointed SKIN wings with a bend at the wrist, a long stiff
   tail ending in a diamond, two little legs trailing.
2. Moves: a slow deep flap, the wingtip lagging the root; the tail vane held still as a rudder.
3. Vessel: no hull is a pterosaur (Assets/_Models/Vessel Models has none).
4. No up (N = 2): the wings lie level in one plane (one copy each). The head's upper and lower jaws are the two copies
   turned through half a turn, so the jaws come out as a true pair; the crest on the upper jaw is mirrored by a keel
   under the lower one (true of Rhamphorhynchus, whose lower jaw ends in a forward prow). The diamond vane stands
   upright, at right angles to the wings, as the real vane did.

TRUE SCIENCE (Rhamphorhynchus muensteri, Solnhofen; Witton 2013, "Pterosaurs", Princeton): each wing is a skin (the
brachiopatagium) stretched from ONE hugely lengthened fourth finger back to the body and the hind limb, stiffened by
actinofibrils, its trailing edge scalloped; a small propatagium runs ahead of the arm on the pteroid bone; at the wrist
the wing bends sharply and three small clawed fingers stick out forward. The head is long and low, the jaws lined with
long forward-raking needle teeth; the neck is shorter than the skull. The tail is long, stiffened by bony rods, and
ends in a diamond vane. The hind limbs are small and trail. Motion: a deep flap from the shoulder with the finger
lagging the arm (the wingtip trails the root by a third of a beat); the stiffened tail and vane barely move.

ROUND 4 (recognition first): the round-2 body tilted its wings into a Z to win the outline number and read as a
flying fish or a seabird. Now the wings are level and broad skins with a wrist, claws, fibres and a scalloped edge,
the head is a quarter of the body (jaws agape, needle teeth raking forward), a woven torso carries them, and the
legs trail. The wrist sits forward and the tip far back: the swept skin wing a pterosaur has in every top view.
OUTLINE (elements.py --silhouette, reported, not chased): 0.35 from the Ray (bar 0.522). Level wings and a long tail
ARE a ray from above at 40 x 40; the sweep (0.22 -> 0.33) and the upright vane (+0.03) are what parts them honestly.
ROUND 7 (Garrett, 2026-12-13, ladder item 20: exaggerate the parts that make the silhouette): the wings are longer
and narrower scythes (tip at 80 u out, the trailing edge joined at the hip, not the ankle), the stiff tail is longer
(sting at z -104) and the diamond vane is bigger (42 u across) and lies in the WING plane, so the top view shows the
kite every child draws; the beak is longer (lead 25, the most law L1 allows) with wider jaws and teeth raking forward
and outward, so from above it is a toothy spear; the crest is a tall swept sail (with its mirrored keel). Blind test 6
named it "pterosaur" (one judge) and "swift" (the other); after the toothy beak, test 7 named it "pterosaur
(Rhamphorhynchus)" first from both. Outline 0.364 from the Ray (was 0.350) and 0.335 from the lab's Crane.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402
import math  # noqa: E402

N = 2
LEAD = 25.0          # the beak's tip reaches this far ahead of the heart
TIPR = 80.0          # the wingtip's radius
TIPZ = -40.0         # the wingtip's z (swept back)
WRISTR, WRISTZ = 18.0, 9.0     # the wrist: the arm reaches out and forward, the finger turns out and back
TAILZ = -80.0        # where the stiff tail's rod ends
VANE = 21.0           # the diamond vane's half-width
SPIKEZ = -101.0
NARROW = 13.0        # how much the outer wing narrows toward the finger       # the sting's own line ends here


def R(x, y, z, a):
    """(x, y, z) of the copy at angle 0 turned to the copy at angle a: x out along the wing, y up out of its plane."""
    return [round(x * math.cos(a) - y * math.sin(a), 6), round(x * math.sin(a) + y * math.cos(a), 6), round(z, 6)]


def scallop(p0, p1, n, depth, a):
    """A trailing edge from p0 to p1 (each (r, z) in the wing plane): n bays, each bowed `depth` toward the finger."""
    pts = []
    m = n * 3
    for j in range(m + 1):
        u = j / m
        r = p0[0] + (p1[0] - p0[0]) * u
        z = p0[1] + (p1[1] - p0[1]) * u - 4.5 * math.sin(math.pi * u) * (1.0 - u) + NARROW * math.sin(math.pi * u) * u   # broad at the root, narrow outboard
        z += depth * abs(math.sin(math.pi * n * u)) * (1.0 - 0.6 * u)                    # the bays between fibres
        pts.append(R(r, 0.0, z, a))
    return pts


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -16.0]], girth=(1.3, 0.5), design="core", section=2, step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -16.0], [0, 0, -16.0 + (TAILZ + 16.0) * 0.35], [0, 0, -16.0 + (TAILZ + 16.0) * 0.7], [0, 0, TAILZ]],
               girth=(0.7, 0.3), design="spar", section=2, step=3.5, sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})   # stiffened: barely moves
spike = K.grown("Spike", None, [[0, 0, -2.4], [0, 0, TAILZ * 0.4], [0, 0, TAILZ * 0.8], [0, 0, SPIKEZ]], girth=(0.25, 0.08),
                design="whip", step=3.0, strands=1, sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})   # the sting's own line (nothing grows from it)
limbs, membranes, prisms, vanes = [], [], [], []
beat = {"dir": "tangent", "amp": 4.0, "waves": 0.5, "pow": 1.6}                # out of the wing's plane: the stroke
for k, a in enumerate(K.angles(N, phase=0.0)):
    W = lambda r, z, a=a: R(r, 0.0, z, a)              # in the wing plane
    U = lambda x, y, z, a=a: R(x, y, z, a)             # the head and torso, y up this copy's jaw
    o = (k + 1) % N
    # ---- the torso: a woven spindle, flank (in the wing plane) and back (at right angles), four skins round it ----
    flank = K.grown(f"Flank{k}", None, [U(2.0, 0, 0.5), U(3.6, 0, -3.0), U(4.4, 0, -8.0), U(3.6, 0, -13.0), U(1.4, 0, -18.0)],
                    girth=(0.6, 0.35), design="rib", section=2, step=2.0, sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    back = K.grown(f"Spine{k}", None, [U(0, 1.8, 0.5), U(0, 3.0, -3.0), U(0, 3.4, -8.0), U(0, 2.6, -13.0), U(0, 1.0, -18.0)],
                   girth=(0.6, 0.35), design="rib", section=2, step=2.0, sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
    membranes.append({"name": f"Side{k}", "a": f"Flank{k}", "b": f"Spine{k}", "across": 3})
    membranes.append({"name": f"Ventral{k}", "a": f"Spine{k}", "b": f"Flank{o}", "across": 3})
    # ---- the head: a long low skull, two toothed jaws (this copy's is one of them), slightly open ----
    ridge = K.grown(f"Ridge{k}", None, [U(0, 2.6, 1.8), U(0, 4.4, 4.5), U(0, 5.6, 8.5), U(0, 6.8, 14.5), U(0, 7.8, 20.5), U(0, 8.2, LEAD - 0.3)],
                    girth=(0.6, 0.15), design="rib", section=2, step=1.4, sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
    lips = []
    for s, side in ((1, "L"), (-1, "R")):
        lip = K.grown(f"Lip{k}{side}", None, [U(2.2 * s, 0.3, 1.8), U(2.8 * s, 0.9, 4.5), U(2.6 * s, 2.3, 9.0), U(1.9 * s, 4.0, 15.0), U(1.0 * s, 5.8, 21.0),
                                               U(0.1 * s, 7.6, LEAD - 0.4)],
                      girth=(0.45, 0.12), design="rib", section=2, step=1.8, sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
        lip["barbs"] = {"count": 9, "length": [6.4, 3.6], "angle": 46.0, "sides": 1, "dir": U(1.0 * s, -0.7, 0.0), "flutter": 0.05,
                        "from": 0.12, "to": 0.92}    # needle teeth raking forward across the gape
        membranes.append({"name": f"Jaw{k}{side}", "a": f"Ridge{k}", "b": lip["name"], "across": 3})
        lips.append(lip)
    # the crest: a low sail along the upper skull (on the lower jaw, the copy turned over, a prow keel)
    crest = K.grown(f"Crest{k}", f"Ridge{k}", [U(0, 4.4, 3.2), U(0, 8.5, 2.0), U(0, 12.5, 2.5), U(0, 11.0, 8.0), U(0, 6.6, 13.5)],
                    girth=(0.35, 0.12), design="vein", sway={"dir": [0, 0, 1], "amp": 0.2, "waves": 0.2})
    cfoot = K.grown(f"CrestBase{k}", f"Ridge{k}", [U(0, 4.4, 3.2), U(0, 5.0, 6.2), U(0, 5.6, 8.5), U(0, 6.2, 11.0), U(0, 6.6, 13.5)],
                    girth=(0.3, 0.12), design="vein", sway={"dir": [0, 0, 1], "amp": 0.2, "waves": 0.2})
    membranes.append({"name": f"Sail{k}", "a": f"Crest{k}", "b": f"CrestBase{k}", "across": 3})
    # ---- the wing: arm out and forward to the wrist, then ONE long finger out and back to the tip ----
    arm = K.grown(f"Arm{k}", f"Flank{k}", [K.along(flank, 0.18)[0], W(8.0, 0.2), W(13.0, 5.0), W(WRISTR, WRISTZ)],
                  girth=(1.0, 0.6), design="spar", section=2, step=2.2, sway=beat)
    arm["barbs"] = {"count": 3, "length": [4.2, 3.4], "angle": 70.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.05, "from": 0.86, "to": 1.0}   # the three wrist claws
    finger = K.grown(f"Finger{k}", f"Arm{k}", [W(WRISTR, WRISTZ), W(WRISTR + 3.0, 8.0), W(35.0, 2.5), W(50.0, -5.0), W(66.0, -18.0), W(TIPR, TIPZ)],
                     girth=(0.7, 0.12), design="spar", section=2, step=2.8, sway=dict(beat, amp=7.0, phase=0.33))   # the tip lags a third of a beat
    finger["barbs"] = {"count": 5, "length": [9.0, 3.5], "angle": 100.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.2, "from": 0.12, "to": 0.85}   # actinofibrils
    pteroid = K.grown(f"Pteroid{k}", None, [W(2.4, 0.4), W(7.0, 5.0), W(12.5, 8.8), W(WRISTR - 0.5, WRISTZ + 1.2)],
                      girth=(0.35, 0.2), design="vein", sway=dict(beat, amp=3.0))
    membranes.append({"name": f"Propatagium{k}", "a": f"Pteroid{k}", "b": f"Arm{k}", "across": 3})
    # ---- the small hind limb, trailing, and the scalloped trailing edge of the skin, from the ankle to the wingtip ----
    leg = K.grown(f"Strut{k}", f"Flank{k}", [K.along(flank, 0.6)[0], W(5.4, -11.0), W(6.2, -12.5), W(6.6, -13.5)],
                  girth=(0.6, 0.3), design="spar", section=2, sway={"dir": "tangent", "amp": 1.2, "waves": 0.4, "phase": 0.5})
    foot = K.grown(f"Claw{k}", f"Strut{k}", [W(6.6, -13.5), W(7.4, -17.0), W(7.8, -20.5)],
                   girth=(0.3, 0.1), design="vein", sway={"dir": "tangent", "amp": 1.0, "waves": 0.5, "phase": 0.7})
    foot["barbs"] = {"count": 3, "length": [3.2, 2.6], "angle": 28.0, "sides": 1, "dir": "tangent", "flutter": 0.2, "from": 0.4, "to": 1.0}   # toes
    trail = K.grown(f"Trail{k}", f"Strut{k}", scallop((6.6, -13.5), (TIPR, TIPZ), 5, 3.6, a),
                    girth=(0.3, 0.08), design="vein", step=2.0, sway=dict(beat, amp=6.5, phase=0.45))
    membranes.append({"name": f"Patagium{k}", "a": f"Finger{k}", "b": f"Trail{k}", "across": 5})
    membranes.append({"name": f"Inwing{k}", "a": f"Arm{k}", "b": f"Strut{k}", "across": 4})
    # ---- the diamond vane on the tail, upright ----
    Q = lambda r, z, a=a: K.polar(r, a, z)          # round 7: in the wing plane, so the top view shows the kite
    vane = K.grown(f"Vane{k}", "Tail", [Q(0.5, TAILZ + 13.0), Q(VANE * 0.55, TAILZ + 6.5), Q(VANE, TAILZ), Q(VANE * 0.55, TAILZ - 6.5), Q(0.4, TAILZ - 13.0)],
                   girth=(0.35, 0.15), design="vein", step=1.6, sway={"dir": [0, 0, 1], "amp": 0.2, "waves": 0.2})   # the rudder: held still
    vane["to_limb"] = "Spike"
    vanes.append(vane)
    limbs += [flank, back, ridge] + lips + [crest, cfoot, arm, finger, pteroid, leg, foot, trail]
    for i, t in enumerate((0.95, 0.85, 0.75, 0.65, 0.55, 0.45)):                  # outermost first: it starves from the tip in
        at, axis = K.along(finger, t)
        prisms.append({"name": f"Plate{k}{i}", "spindle": finger["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.2, 2.6], "axis": axis})
membranes.append({"name": "Kite", "a": "Vane0", "b": "Vane1", "across": 4})
prisms.append({"name": "Sting", "spindle": "Spike", "kind": "danger", "role": "stinger", "at": [0, 0, SPIKEZ - 3.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py, /fauna-maker step 6.5): the pterosaur's own anatomy for each element ----
# Nothing hangs from the Spike (it carries the sting); nothing reaches behind the sting's back end.
# The attack is a lunge, so no limb may carry three children.
wings = [(k, a, K.find(limbs, f"Finger{k}"), K.find(limbs, f"Trail{k}")) for k, a in enumerate(K.angles(N, phase=0.0))]


def frame(a):
    """A wing's own frame: (radius out along the wing, z, h out of the wing's plane)."""
    return lambda r, z, h, a=a: R(r, h, z, a)


def inwing(p, a):
    """(radius, z, h) of a point in wing a's frame."""
    return (p[0] * math.cos(a) + p[1] * math.sin(a), p[2], -p[0] * math.sin(a) + p[1] * math.cos(a))


def comet():
    """TIME, the comet: joy. From each wingtip a long streamer flung on along the stroke and back."""
    add = []
    for k, a, finger, _trail in wings:
        W = frame(a)
        tip = K.along(finger, 1.0)[0]
        r, z, h = inwing(tip, a)
        add.append(K.grown(f"Streamer{k}", finger["name"], [tip, W(r + 4.0, z - 3.0, h - 6.0), W(r + 6.0, z - 8.0, h - 13.0), W(r + 5.0, z - 14.0, h - 20.0), W(r + 2.0, z - 20.0, h - 26.0)],
                           girth=(0.25, 0.03), design="whip", sway={"dir": "tangent", "amp": 6.0, "waves": 1.8, "pow": 1.3, "phase": 0.6}))
    return {"feeling": "the comet: joy. Each wingtip streams a ribbon of light.", "add": add}


def warcrest():
    """CHARGE, the war-claw: beautiful and dangerous. The three small clawed fingers at a real pterosaur's wrist grow
    into ONE great hooked talon per wing, raised against the stroke and curled forward like a scythe; the wing's
    fibres stand forward as thorns along the finger."""
    add, change = [], {}
    for k, a, finger, _trail in wings:
        W = frame(a)
        root = K.along(finger, 0.03)[0]
        r, z, h = inwing(root, a)
        add.append(K.grown(f"Talon{k}", finger["name"], [root, W(r + 3.0, z + 3.0, h + 8.0), W(r + 4.0, z + 8.0, h + 17.0), W(r + 1.0, z + 12.0, h + 25.0),
                                                        W(r - 4.0, z + 11.0, h + 29.0), W(r - 7.0, z + 7.0, h + 28.0)],
                           girth=(0.9, 0.08), design="spar", step=1.6, barbs=False, sway={"dir": "tangent", "amp": 1.0, "waves": 0.3}))
        change[finger["name"]] = {"barbs": {"count": 7, "length": [3.4, 1.6], "angle": 48.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1, "from": 0.15, "to": 0.9}}
    return {"feeling": "the war-claw: beautiful, dangerous. Scythe talons, thorned wings.", "add": add, "change": change}


def keelstone():
    """MASS, the keel-stone: heavy, calm, old. The vane's points run on into heavy yards, a great cross-tree on the
    tail, and two braces stiffen each wing from the finger to the trailing edge, like the rods of an old kite."""
    add = []
    for k, a, finger, trail in wings:
        vane = K.find(vanes, f"Vane{k}")
        at = K.along(vane, 0.5)[0]
        r, z = K.rz(at)
        Q = lambda rr, zz, a=a: K.polar(rr, a + 1.5708, zz)
        add.append(K.grown(f"Yard{k}", vane["name"], [at, Q(r + 8.0, z + 3.0), Q(r + 16.0, z + 4.5), Q(r + 24.0, z + 4.0)],
                           girth=(0.9, 0.5), design="rib", step=2.0, sway={"dir": [0, 0, 1], "amp": 0.3, "waves": 0.2}))
        for i, t in enumerate((0.3, 0.6)):
            p = K.along(finger, t)[0]
            q = K.along(trail, t + 0.05)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            mid[2] += 0.8
            brace = K.grown(f"Brace{k}{i}", finger["name"], [p, mid, q], girth=(0.6, 0.4), design="rib", step=2.0)
            brace["to_limb"] = trail["name"]
            add.append(brace)
    return {"feeling": "the keel-stone: heavy, calm, old. Braced wings, a cross-tree tail.", "add": add}


def ghost():
    """SPACE, the ghost: vast, thin, lonely. Long gossamer threads drift off the outer wing against the stroke, each on
    its own, with wide gaps between."""
    add = []
    for k, a, finger, _trail in wings:
        W = frame(a)
        for i, (t, reach) in enumerate(((0.62, 18.0), (0.9, 26.0))):
            at = K.along(finger, t)[0]
            r, z, h = inwing(at, a)
            add.append(K.grown(f"Thread{k}{i}", finger["name"], [at, W(r + 2.0, z - reach * 0.2, h + reach * 0.35), W(r + 1.0, z - reach * 0.45, h + reach * 0.7),
                                                                    W(r + 3.0, z - reach * 0.7, h + reach)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 3.5, "waves": 1.4, "pow": 1.2, "phase": 0.9 + 0.6 * i}))
    return {"feeling": "the ghost: vast and thin, threads drifting off it into the dark.", "add": add}


SPEC = {
    "species": "Rhamphorhynchus",
    "premise": "Rhamphorhynchus of the HyperSea: a long toothed beak, two skin wings each stretched on one finger, "
               "and a long stiff tail flying a diamond vane.",
    "role": "predator",
    "symmetry": N,
    "sway_hz": 0.6,
    "lead": LEAD,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Rhamphorhynchus (rhamphorhynchid pterosaurs)",
              "kept": ["skin wing on one finger, with actinofibrils, a scalloped edge and a propatagium", "three wrist claws",
                       "long low head with forward-raking needle teeth", "small trailing hind limbs",
                       "long stiff tail with an upright diamond vane"],
              "changed": ["the crest on the upper jaw is mirrored by a keel under the lower (no up)",
                          "the tail's spike carries the sting"],
              "vessel": "no hull is a pterosaur"},
    "spindles": [core] + limbs + [tail] + vanes + [spike],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": comet(), "Charge": warcrest(), "Mass": keelstone(), "Space": ghost()},
    "possession": {"top_speed": 30.0, "mouth_reach": 38.0, "attack": "lunge", "turn_rate": 4.0, "speed_ease": 1.2,
                   "feel": "A slow deep flap: it holds its line on broad skin wings, then spears with the beak."},
}
