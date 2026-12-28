"""The Stoat's ability row - the orbit-only kit (Yash, 2026-11-02; R_VesselActions/STOAT.md §6) - through the REAL hull.

The roster pass (2026-11-07). The shipped row still drew the retired kit (the Mass/Time mode switch, the field dipole, the
pathfinder); these draw what the Stoat flies today, in parts `StoatHUDView.RefreshParts` paints. `Stoat.fbx` is a long thin
hull, so it is dilated (lesson 82) and drawn side-on where its legs read (Ripple, Heavy Launch) and from above on the orbit.
Picks made by the session on Garrett's go-ahead to choose:

  Charge  Neck Bite         (redrawn 2026-12-27, Yash: "fix the Charge card icon"; the card still drew the ripple, retired
                            2026-12-10.) The Stoat (domain, side-on so its legs read) lunging left to right onto the neck
                            of its prey (a creature, danger) inside the LOCK RING (white, four arcs: faint with nothing in
                            the ring, bright while a prey is locked - StoatLatchExecutor.HasLock). Big Game (Charge 5): the
                            ring holds a school, the giant the bite is taken out of. The plate is the latch's cooldown,
                            full when the left trigger will jump (StoatLatchExecutor.Ready01). The parts keep the ripple's
                            file and field names so no guid, prefab or view field moves; RipplePair is the retired hole
                            pair, which StoatHUDView never draws.
  Mass    Heavy Hole        (redrawn 2026-12-28, Yash: "Redraw them".) Rival prisms (danger) falling into the Stoat's black
                            hole (white; faint with no hole up) and the STONE it leaves when it dies (a prism of your
                            domain). Neutron Star (Mass 5): a thick white shell over the stone, a small core left showing -
                            small and super-shielded. The plate is how near the fullest hole is to leaving its stone
                            (StoatSlingExecutor.MassGauge01).
  Space   Catch Orbit       The Stoat (domain) swung round its placed hole on the half circle it can turn you through
                            (white arc; bright while it swings you). Until the hole is placed the card shows the RETICLE
                            (a wire ring) where it will go; placed, the solid hole. Accretion (Space 5): one rival prism at
                            the hole, its far half still the rival's (danger), its near half already yours (domain). The
                            plate is Accretion's steal count.
  Time    Timed Slingshot   The hole behind, the Stoat (domain) thrown off it left to right; one white bar while the throw
                            is fresh. While the swing turns it, the Stoat rides a short arc at the hole instead. Chain
                            (Time 5): a second ring linked to the hole. The plate is how far through the turn the swing is.
  Omni    Lookout           the omni crystal and the Lookout's ring on a prey (one white sprite). Stoat_Fulmen.png stays
                            in this folder and in ICONS because the Meerkat's omni card binds its guid.

The Mass, Space and Time parts keep the orbit-only kit's file and field names (Launch*, Orbit*, Sling*), so no guid or
prefab child moves; StoatHUDView.RefreshParts says what each one is painted as now. Stoat_SlingWindow (the 90 degree
window) is retired and never drawn, like Stoat_RipplePair.
"""
import importlib
import math

import mesh_silhouette
import toy_portraits
from canvas import band, disc, empty, fill, rect, ring, stroke
from motifs import prism_halves

HULL = "Stoat"
FBX = "Assets/_Models/Vessel Models/Stoat.fbx"
ICON_DIR = "Assets/_Graphics/Icons/AbilityIcons/Stoat/"
_S = {}


def stoat(box, cx, cy, roll=0.0, dil=2.6, side=False):
    """The hull from above (or side-on, legs down), nose right, turned `roll` clockwise, dilated so the stick has mass."""
    k = (box, cx, cy, roll, dil, side)
    if k not in _S:
        _S[k] = mesh_silhouette.silhouette(FBX, pitch=-90 if side else 0, yaw=0, box=box, cx=cx, cy=cy, roll=roll,
                                           dilate_px=dil)
    return _S[k].copy()


def grown(m, px):
    return toy_portraits.grown(m, px)


# ---- Charge: Neck Bite (the parts keep the ripple's names) --------------------------------------------------------------
RC = (40, 64)                # the retired hole pair's centre (RipplePair only)
LOCK, LOCK_R = (90, 76), 32  # the lock ring round the prey
PREY, PREY_S = (92, 70), 12


def r_stoat():
    """The lunge: side-on, nose down onto the prey's neck, flying left to right."""
    return stoat(80, 56, 44, roll=20, dil=3.0, side=True)


def r_pair():
    return disc(RC[0] - 7, RC[1], 9) | ring(RC[0] + 9, RC[1], 7, w=4.5)


def r_rings():
    """The lock ring: four arcs with a gap on each axis, cut clear of the Stoat that crosses it."""
    out = empty()
    for k in range(4):
        out |= band(LOCK[0], LOCK[1], LOCK_R, 90 * k + 14, 90 * k + 76, w=5.5)
    return out & ~grown(r_stoat(), 3)


def r_fauna():
    return toy_portraits.fish(PREY[0], PREY[1], PREY_S) & ~grown(r_stoat(), 2.5)


def r_siphon():
    """Big Game: the rest of the school the ring now holds, under the one being bitten."""
    return toy_portraits.fish(80, 93.5, 6.2) | toy_portraits.fish(102, 93.5, 6.2)


# ---- Mass: Heavy Hole (the parts keep Heavy Launch's names) ----------------------------------------------------------------
MH, MH_R = (56, 74), 19
STONE, STONE_S = (102, 74), 21


def _diamond(cx, cy, s, k=1.0):
    w = (s * 0.8 + 1.1) * k
    return fill([(cx - w, cy), (cx, cy - s * k), (cx + w, cy), (cx, cy + s * k)])


def h_stoat():
    """The STONE a dead hole leaves: one prism of your domain."""
    return prism_halves(STONE[0], STONE[1], STONE_S, gap=2.2)


def h_kick():
    """The black hole."""
    return disc(MH[0], MH[1], MH_R)


def h_wake():
    """Rival prisms spiralling in over the hole, smaller the nearer it."""
    out = empty()
    for deg, dist, r in ((215, 44, 10.0), (250, 40, 8.5), (285, 33, 7.0)):
        a = math.radians(deg)
        out |= prism_halves(MH[0] + dist * math.cos(a), MH[1] + dist * math.sin(a), r, gap=1.8)
    return out


def h_shield():
    """Neutron Star: a thick shell over the stone, a small core left showing."""
    return grown(_diamond(STONE[0], STONE[1], STONE_S), 1.5) & ~_diamond(STONE[0], STONE[1], STONE_S, 0.5)


# ---- Space: Catch Orbit -----------------------------------------------------------------------------------------------------
AT, OR = (60, 90), 42


C_AT = 245                    # where on the half circle the Stoat is drawn, degrees clockwise from the right


def c_stoat():
    """Climbing the swing: on the half circle, nose along it."""
    a = math.radians(C_AT)
    return stoat(58, AT[0] + OR * math.cos(a), AT[1] + OR * math.sin(a), roll=C_AT - 270, dil=2.8, side=True)


def c_attractor():
    """The placed hole."""
    return disc(*AT, 14)


def c_repulsor():
    """The reticle, a wire hole, until the hole is placed (the slot was the repulsor's)."""
    return ring(*AT, 12, w=5.5)


def c_orbit():
    """The half circle the hole can swing you through."""
    return band(AT[0], AT[1], OR, 180, 360, w=5.5) & ~grown(c_stoat(), 3.5)


def _steal(half):
    m = prism_halves(89, 97, 8.5, gap=2.0)
    side = rect(0, 0, 89, 128) if half == "near" else rect(89, 0, 128, 128)
    return m & side


def c_prey():
    """Accretion: the half of a rival prism that is still the rival's."""
    return _steal("far")


def c_pull():
    """Accretion: its half nearest the hole, already yours."""
    return _steal("near")


# ---- Time: Timed Slingshot --------------------------------------------------------------------------------------------------
TA, TR = (30, 66), 24


def t_attractor():
    return disc(*TA, 12)


def t_stoat_orbit():
    a = math.radians(290)
    return stoat(50, TA[0] + TR * math.cos(a), TA[1] + TR * math.sin(a), roll=20, dil=2.8, side=True)


def t_orbit():
    return band(TA[0], TA[1], TR, 180, 262, w=5.5) & ~grown(t_stoat_orbit(), 3)


def t_window():
    """Retired with the 90 degree window (the swing has none); never drawn."""
    return band(TA[0], TA[1], TR, -110, -70, w=13)


def t_stoat_gone():
    return stoat(54, 91, TA[1], dil=2.8, side=True)


def t_speed():
    """The throw: one chamfered bar between the hole and the Stoat."""
    return fill([(49, 62), (58, 62), (61, 66), (58, 70), (49, 70), (52, 66)])


def t_foresight():
    """Chain (Time 5): a second ring linked to the hole (the slot was Foresight's)."""
    return ring(TA[0] + 7, TA[1] + 27, 11, w=5.0) & ~grown(t_attractor(), 3)


# ---- Omni -------------------------------------------------------------------------------------------------------------------
_scarab = importlib.import_module("specs.scarab")


def fulmen():
    """The Meerkat's omni card (it binds this guid): one jagged, tapering zigzag from the crystal, with a fork off its middle."""
    crystal = _scarab.omni_crystal(32, 30, 48)
    bolt = fill([(52, 44), (70, 46), (60, 66), (82, 66), (64, 92), (74, 92), (50, 122), (56, 98), (46, 98),
                 (54, 76), (36, 76)])
    fork = fill([(66, 80), (98, 78), (112, 100), (92, 88), (70, 90)])
    return crystal | ((bolt | fork) & ~grown(crystal, 3))


def lookout():
    """The Stoat's omni card: the crystal, and the Lookout's ring on the prey it lets you pick."""
    crystal = _scarab.omni_crystal(32, 30, 48)
    c = (80, 80)
    arcs = empty()
    for k in range(4):
        arcs |= band(c[0], c[1], 34, 90 * k + 14, 90 * k + 76, w=8)
    prey = toy_portraits.fish(c[0] + 3, c[1], 15)
    return crystal | ((arcs | prey) & ~grown(crystal, 3.5))


PART_EXEMPT = {"at40": "a part: the HUD draws the card whole", "components": "a part", "gap": "a part",
               "coverage": "a part", "box_fill": "a part", "in_box": "a part", "thin": "a part", "specks": "a part"}

RIPPLE_PARTS = [("RippleStoat", "Stoat_RippleStoat", "rippleStoatIcon", r_stoat,
                 "Neck Bite: the Stoat lunging onto its prey's neck (domain)"),
                ("RipplePair", "Stoat_RipplePair", "ripplePairIcon", r_pair,
                 "the retired hole pair (never drawn since 2026-12-10)"),
                ("RippleRings", "Stoat_RippleRings", "rippleRingsIcon", r_rings,
                 "Neck Bite: the lock ring (white; faint with nothing in the ring, bright on a lock)"),
                ("RippleFauna", "Stoat_RippleFauna", "rippleFaunaIcon", r_fauna, "Neck Bite: the prey (danger)"),
                ("RippleSiphon", "Stoat_RippleSiphon", "rippleSiphonIcon", r_siphon,
                 "Big Game: the school the ring holds (danger; Charge 5)")]
LAUNCH_PARTS = [("LaunchStoat", "Stoat_LaunchStoat", "launchStoatIcon", h_stoat,
                 "Heavy Hole: the stone a dead hole leaves (domain)"),
                ("LaunchKick", "Stoat_LaunchKick", "launchKickIcon", h_kick,
                 "Heavy Hole: the black hole (white; faint with no hole up)"),
                ("LaunchWake", "Stoat_LaunchWake", "launchWakeIcon", h_wake,
                 "Heavy Hole: rival prisms falling in (danger; faint with no hole up)"),
                ("LaunchShield", "Stoat_LaunchShield", "launchShieldIcon", h_shield,
                 "Neutron Star: the stone's thick shell (white; Mass 5)")]
ORBIT_PARTS = [("OrbitStoat", "Stoat_OrbitStoat", "orbitStoatIcon", c_stoat, "Catch Orbit: the Stoat on the swing (domain)"),
               ("OrbitAttractor", "Stoat_OrbitAttractor", "orbitAttractorIcon", c_attractor,
                "Catch Orbit: the placed hole (white; only while a hole is up)"),
               ("OrbitRepulsor", "Stoat_OrbitRepulsor", "orbitRepulsorIcon", c_repulsor,
                "Catch Orbit: the reticle (white; only with no hole up)"),
               ("OrbitRing", "Stoat_OrbitRing", "orbitRingIcon", c_orbit,
                "Catch Orbit: the half circle it swings you through (white; bright while it swings you)"),
               ("OrbitPrey", "Stoat_OrbitPrey", "orbitPreyIcon", c_prey,
                "Accretion: a rival prism's far half (danger; Space 5)"),
               ("OrbitPull", "Stoat_OrbitPull", "orbitPullIcon", c_pull,
                "Accretion: its near half, already yours (domain; Space 5)")]
SLING_PARTS = [("SlingAttractor", "Stoat_SlingAttractor", "slingAttractorIcon", t_attractor,
                "Timed Slingshot: the hole (white; faint with no hole up)"),
               ("SlingOrbit", "Stoat_SlingOrbit", "slingOrbitIcon", t_orbit,
                "Timed Slingshot: the swing's arc (white; only while it swings you)"),
               ("SlingWindow", "Stoat_SlingWindow", "slingWindowIcon", t_window,
                "the retired 90-degree window (never drawn)"),
               ("SlingStoatOrbit", "Stoat_SlingStoatOrbit", "slingStoatOrbitIcon", t_stoat_orbit,
                "Timed Slingshot: the Stoat on the swing (domain; while it swings you)"),
               ("SlingStoatGone", "Stoat_SlingStoatGone", "slingStoatGoneIcon", t_stoat_gone,
                "Timed Slingshot: the Stoat thrown off the hole (domain)"),
               ("SlingSpeed", "Stoat_SlingSpeed", "slingSpeedIcon", t_speed,
                "Timed Slingshot: the throw (white; just let go)"),
               ("SlingForesight", "Stoat_SlingForesight", "slingForesightIcon", t_foresight,
                "Chain: a second ring linked to the hole (white; Time 5)")]

ICONS = []
for element, parts in (("Charge", RIPPLE_PARTS), ("Mass", LAUNCH_PARTS), ("Space", ORBIT_PARTS), ("Time", SLING_PARTS)):
    ICONS += [dict(name=i, element=element, act=act, draw=draw, subdir="Parts", family=False, exempt=PART_EXEMPT)
              for _n, i, _f, draw, act in parts]
_OMNI_EXEMPT = {"components": "the crystal's plates, projected from its own mesh",
                "specks": "the omni crystal's small triangle plates (as Scarab_BallForge)",
                "gap": "the omni crystal's plate seams, small beside the main shape"}
ICONS += [dict(name="Stoat_Fulmen", element="Omni", subdir="Core", family=False, draw=fulmen, exempt=_OMNI_EXEMPT,
               act="Fulmen, the Meerkat's OMNI crystal card (it binds this guid): the crystal's branching thunderbolt"),
          dict(name="Stoat_Lookout", element="Omni", subdir="Core", family=False, draw=lookout, before=ICON_DIR + "Core/Stoat_Fulmen.png",
               exempt=_OMNI_EXEMPT,
               act="The Stoat's OMNI crystal card: Lookout - the crystal and the ring on the prey you pick (one white sprite)")]

_parts = lambda lst: {n: d for n, _i, _f, d, _a in lst}   # noqa: E731
LOCKED = [("RippleRings", "white"), ("RippleFauna", "danger"), ("RippleStoat", "domain")]
HOLE_UP = [("LaunchWake", "danger"), ("LaunchKick", "white"), ("LaunchStoat", "domain")]
SWUNG = [("OrbitRing", "white"), ("OrbitAttractor", "white"), ("OrbitStoat", "domain")]
THROWN = [("SlingAttractor", "white"), ("SlingSpeed", "white"), ("SlingStoatGone", "domain")]

CARDS = [
    dict(name="bite", element="Charge", before=ICON_DIR + "Stoat_Ripple.png", before_gauge=True,
         gauge={"nothing in the ring": (1.0, None), "a prey locked": (1.0, None), "just bitten": (0.25, None),
                "Charge 5: Big Game": (1.0, None)},
         title="Neck Bite (Charge): the Stoat (domain) lunges onto the neck of the prey (danger) in its lock ring "
               "(white, bright on a lock); Big Game: the ring holds a school; the plate is the latch's cooldown",
         parts=_parts(RIPPLE_PARTS),
         states=[("nothing in the ring", [("RippleRings", "white", 0.35), ("RippleFauna", "danger"),
                                          ("RippleStoat", "domain")]),
                 ("a prey locked", LOCKED),
                 ("just bitten", [("RippleRings", "white", 0.35), ("RippleFauna", "danger"), ("RippleStoat", "domain")]),
                 ("Charge 5: Big Game", [("RippleRings", "white"), ("RippleSiphon", "danger"), ("RippleFauna", "danger"),
                                         ("RippleStoat", "domain")])],
         lockup_state=1),
    dict(name="hole", element="Mass", before=ICON_DIR + "Stoat_Modes.png", before_gauge=True,
         gauge={"no hole up": (0.0, None), "a hole up, fed twice": (0.67, None), "Mass 5: Neutron Star": (0.67, None)},
         title="Heavy Hole (Mass): rival prisms (danger) fall into the black hole (white), which leaves a stone of your "
               "domain; Neutron Star shells the stone; the plate is how near the hole is to leaving its stone",
         parts=_parts(LAUNCH_PARTS),
         states=[("no hole up", [("LaunchWake", "danger", 0.35), ("LaunchKick", "white", 0.35), ("LaunchStoat", "domain")]),
                 ("a hole up, fed twice", HOLE_UP),
                 ("Mass 5: Neutron Star", HOLE_UP + [("LaunchShield", "white")])],
         lockup_state=1),
    dict(name="orbit", element="Space", before=ICON_DIR + "Stoat_ModeTime.png", before_gauge=True,
         gauge={"no hole placed": (0.0, None), "the hole swings you": (0.0, None), "Space 5: Accretion": (0.5, None)},
         title="Catch Orbit (Space): the reticle until the hole is placed, then the hole swinging the Stoat round it; "
               "Accretion: a rival prism turning yours at the hole; the plate is Accretion's steal count",
         parts=_parts(ORBIT_PARTS),
         states=[("no hole placed", [("OrbitRing", "white", 0.35), ("OrbitRepulsor", "white"), ("OrbitStoat", "domain")]),
                 ("the hole swings you", SWUNG),
                 ("Space 5: Accretion", SWUNG + [("OrbitPrey", "danger"), ("OrbitPull", "domain")])],
         lockup_state=1),
    dict(name="sling", element="Time", before=ICON_DIR + "Stoat_Pathfinder.png", before_gauge=True,
         gauge={"no hole up": (0.0, None), "swinging": (0.6, None), "just thrown": (0.0, None),
                "Time 5: Chain": (0.0, None)},
         title="Timed Slingshot (Time): the Stoat thrown off its hole, one bar while the throw is fresh; on the swing it "
               "rides a short arc at the hole; Chain links a second ring; the plate is how far through the turn it is",
         parts=_parts(SLING_PARTS),
         states=[("no hole up", [("SlingAttractor", "white", 0.35), ("SlingStoatGone", "domain")]),
                 ("swinging", [("SlingAttractor", "white"), ("SlingOrbit", "white"), ("SlingStoatOrbit", "domain")]),
                 ("just thrown", THROWN),
                 ("Time 5: Chain", [("SlingForesight", "white")] + THROWN)],
         lockup_state=2),
    dict(name="omni", element="Omni", title="The OMNI crystal card: Lookout",
         parts=dict(i=lookout), states=[("an omni crystal collected", [("i", "white")])]),
]
LOCKUP = dict(
    Charge=dict(parts=_parts(RIPPLE_PARTS), state=LOCKED, gauge=1.0),
    Mass=dict(parts=_parts(LAUNCH_PARTS), state=HOLE_UP, gauge=0.67),
    Space=dict(parts=_parts(ORBIT_PARTS), state=SWUNG),
    Time=dict(parts=_parts(SLING_PARTS), state=THROWN),
    Omni=dict(parts=dict(i=lookout), state=[("i", "white")]),
)

VARIANT = "Assets/_Prefabs/UI Elements/VesselHUD/StoatHUDVariant.prefab"
VIEW = "5875684227236902712"            # StoatHUDView on the variant (the Thresher clone's fileIDs)
SLOT = dict(Charge="7700000000000001105", Mass="7700000000000001115", Space="7700000000000001125",
            Time="7700000000000001135")
REBIND = [
    dict(file=VARIANT, pair=dict(container=SLOT[el], view=VIEW, after="colorBlendRate",
                                 children=[(n, i, f) for n, i, f, _d, _a in parts],
                                 **({"fields": {"omniAbilitySprite": ("icon", "Stoat_Lookout")}} if el == "Time" else {})))
    for el, parts in (("Charge", RIPPLE_PARTS), ("Mass", LAUNCH_PARTS), ("Space", ORBIT_PARTS), ("Time", SLING_PARTS))
]
