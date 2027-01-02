"""The Grizzly's ability-row icons (Resources/ElementalAbilityMaps/Grizzly.asset), angular, one object each.

  Charge  Dig In          the Grizzly (its REAL mesh, side-on, in its own `dig` take: the anchor raked forward, the
                          claws down) planted on a ground plate, the anchor's tines sunk into it - stop, dig in,
                          reload (before: SmashIcon-PLACEHOLDER.png, a fist)
  Mass    Weapon Systems  the plasma claw's flame licking a rival prism that comes apart in two halves - Mass is the
                          claw's weight, its reach and its bite (2026-11-16, the weakest-abilities pass; the Mass 5
                          card is the same flame with the prism WHOLE, claimed). Before that: the rotary drum of the
                          weapon cycle, which named the button but not what Mass does (and before it ZapIcon)
  Space   Trigger Bombs   (2026-12-15) a faceted bomb in hand at the bottom left, the dashes of its throw, and the
                          blast far up and to the right where it went off: pull to throw, pull to freeze, let go to blow,
                          and Space is how FAR it flies. Before: the Charged Cannon's shell (retired with the cannon; the
                          file was Grizzly_ChargedCannon.png, renamed with its guid kept), and before that
                          CannonIcon-PLACEHOLDER.png
  Omni    Resupply        (2026-12-15) a bomb and a plus: an omni crystal fills the energy tank and the bomb rack
  Time    Rush            the RAM (2026-11-16): the Grizzly (its REAL mesh, side-on) leaning nose-down into the
                          charge, a motion bar behind it, and a prism ahead of its nose bursting apart - the rush
                          smashes what it ploughs into. Before: the same hull and two bars, a burst with nothing to
                          hit (and before that BoostIcon-PLACEHOLDER.png, three chevrons)

The hull is Grizzly.fbx (2026-10-27, Docs/VesselModels/Grizzly.md). Its HUD is GrizzlyHUD, embedded in Grizzly.prefab under its
ShipHUDContainer canvas (no <Hull>HUDVariant yet), whose four AbilityIconBinding entries draw the placeholders: REBIND swaps
each placeholder's guid there for the icon's, once per file. CannonIcon-PLACEHOLDER.png is also a ModeControlsLibrary
icon (another screen's): left to its owner. Single white sprites, not tinted parts: GrizzlyHUDView is jtgjones's,
in flight on grizzly-v3, so the view is not touched here.
"""
import numpy as np

import mesh_silhouette
from canvas import W_SECONDARY, band, disc, fill, ngon, rect, ring, rotate
from motifs import arrowhead, burst, prism, trail

HULL = "Grizzly"
FBX = "Assets/_Models/Vessel Models/Grizzly.fbx"
PREFAB = "Assets/_Prefabs/Spacevessels/Grizzly.prefab"
PH = "Assets/_Graphics/{PLACEHOLDERS}/Icons/"


def _dilate(mask, px):
    """Grow a mask by `px` icon px (a square structuring element on the supersampled grid)."""
    from canvas import SS
    r = int(round(px * SS))
    out = mask.copy()
    for dx in range(-r, r + 1, max(1, r // 4)):
        for dy in range(-r, r + 1, max(1, r // 4)):
            out |= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
    return out


GROUND_TOP = 90      # 7 px under the engine pods; the plunged anchor's tines reach 10 px into the plate


def dig_in():
    """The hull side-on (pitch -90: the hump up, the nose right; +90 looks from below) in its `dig` take, standing
    on a ground plate. Its anchor tines reach below the plate's top: the plate is cut 6 px round them, so they read
    as SUNK into it, not welded to it."""
    hull = mesh_silhouette.silhouette(FBX, pitch=-90, yaw=0, box=114, cx=64, cy=62, dilate_px=1.4, take="rig|dig")
    from canvas import GY
    below = hull & (GY > GROUND_TOP)
    plate = rect(6, GROUND_TOP, 122, 108)
    plate &= ~_dilate(below, 6)
    return hull | plate


def _split_prism(cx, cy, s, spread, tilt):
    """A prism coming apart: its two halves (motifs.prism) pushed `spread` px apart and each turned `tilt` degrees
    outward about its own centre - broken, not cut (LESSONS: a broken state is real pieces apart)."""
    w = s * 0.8
    left = [(cx - spread / 2, cy - s), (cx - spread / 2, cy + s), (cx - spread / 2 - w, cy)]
    right = [(cx + spread / 2, cy - s), (cx + spread / 2, cy + s), (cx + spread / 2 + w, cy)]
    return (fill(rotate(left, -tilt, cx - spread / 2 - w / 3, cy)) |
            fill(rotate(right, tilt, cx + spread / 2 + w / 3, cy)))


def _flame():
    """The plasma claw's flame (the Mass 5 card's), its hollow core cut so it stays a fire at 40 px."""
    flame = disc(38, 90, 24) | fill([(14, 92), (14, 64), (24, 76), (28, 46), (38, 64), (46, 18), (54, 56), (62, 44),
                                      (62, 92)])
    core = fill([(30, 104), (28, 88), (36, 94), (40, 72), (46, 92), (50, 86), (48, 104)])
    return flame & ~core


def weapon_systems():
    """Mass, the claw's weight: the flame and, beside it, the rival prism it burns coming apart - the base card of the
    pair whose Mass 5 twin (claimed_fire) keeps the prism whole."""
    broken = _split_prism(92, 74, 24, spread=26, tilt=30)
    return (_flame() & ~_dilate(broken, 6)) | broken


def _bomb(cx, cy, r):
    """A Grizzly bomb: a faceted round (an octagon, the house's angular hand) with its cap standing proud up and to
    the right, the way it is thrown, so it reads as a bomb and not as a stop sign or a coin."""
    body = fill(ngon(8, r, cx, cy, rot=22.5))
    cap = fill(rotate([(cx - r * 0.34, cy - r * 1.38), (cx + r * 0.34, cy - r * 1.38),
                       (cx + r * 0.34, cy - r * 0.8), (cx - r * 0.34, cy - r * 0.8)], 45, cx, cy))
    return body | cap


def trigger_bombs():
    """Space, the throw: a bomb in hand at the bottom left, the dashes of its throw, and the blast where it went off,
    far up and to the right - pull to throw, pull to freeze, let go to blow, and Space is how far it flies."""
    bomb = _bomb(31, 97, 20)
    blast = burst(93, 35, 31, spikes=9, inner=0.52, rot=12)
    line = trail([(53, 75), (74, 54)], w=12, seg=11, gap=6)
    return bomb | blast | (line & ~_dilate(bomb, 6) & ~_dilate(blast, 6))


def resupply():
    """Omni, Resupply (2026-12-15): a bomb and a plus - the crystal fills the tank and the bomb rack back up."""
    bomb = _bomb(46, 80, 31)
    plus = rect(90, 10, 105, 58) | rect(73, 26, 122, 41)
    return bomb | (plus & ~_dilate(bomb, 6))


def rush():
    """The RAM: the hull side-on, leaning nose-down into the charge (rolled 12 degrees), and just off its nose a prism
    bursting apart - the rush smashes what it ploughs into. No motion bar: the lean is the motion, and at 40 px the bar
    and the shards fought for the card (round 1 of 2026-11-16)."""
    lean, box, cx, cy = 12, 76, 49, 60
    hull = mesh_silhouette.silhouette(FBX, pitch=-90, yaw=0, box=box, cx=cx, cy=cy, dilate_px=1.4, roll=lean)
    shards = _split_prism(102, 80, 14, spread=12, tilt=24)
    return hull | (shards & ~_dilate(hull, 6))


# ---- level-5 cards (2026-11-13): each card's upgraded picture, bound as its binding's upgradedSprite ----

def battle_sight():
    """Charge 5 Battle Sight: the Grizzly dug in on its plate (small, bottom left) and, up and away, a rival's chevron
    inside the ring the sight marks it with - while dug in, it sees who is coming."""
    hull = mesh_silhouette.silhouette(FBX, pitch=-90, yaw=0, box=70, cx=42, cy=80, dilate_px=1.4, take="rig|dig")
    from canvas import GY
    plate = rect(8, 104, 76, 115) & ~_dilate(hull & (GY > 104), 5)
    mark = ring(88, 40, 29, w=7)
    from motifs import hull as chevron
    rival = chevron(88, 40, 16, heading=200)
    return (hull | plate) | mark | rival


def claimed_fire():
    """Mass 5 Claimed Fire: the plasma claw's flame, and beside it the prism it burnt standing whole and solid - the
    claw claims what it burns instead of destroying it. The flame's hollow core keeps it a fire at 40 px."""
    flame = _flame()
    prism_m = prism(96, 72, 26)
    return (flame & ~_dilate(prism_m, 6)) | prism_m


def wide_pop():
    """Space 5 Wide Pop (2026-12-31): the bomb's blast low and behind, two fronts widening out of it, and the Grizzly
    (its REAL mesh, side-on, nose up and away) beyond the outer one - a clean pop still counts, and still pays powder
    back, from further behind you (25 u, not 15 u: GrizzlyTriggerBombConfig.widePopRadius). The blast is the base
    card's own burst, so the pair reads as one bomb: thrown out on the base card, popped far behind on this one. What
    grows is the reach, so the fronts carry it and the blast keeps its size (LESSONS 59). Before: Safe Detonation, a
    shield inside a blast, for a friendly-fire rule that only the retired cannon ever gated (the file was
    Grizzly_SafeDetonation.png, renamed with its guid kept)."""
    bx, by = 28, 96
    blast = burst(bx, by, 24, spikes=9, inner=0.52, rot=12)
    hull = mesh_silhouette.silhouette(FBX, pitch=-90, yaw=0, box=52, cx=91, cy=40, dilate_px=1.4, roll=-24)
    fronts = band(bx, by, 35, -72, -12, w=8) | band(bx, by, 49, -66, -18, w=8)
    return blast | hull | (fronts & ~_dilate(hull, 5))


def vector_control():
    """Time 5 Vector Control: the Grizzly mid-rush, its motion bar bending up behind it - it steers the charge."""
    lean, box, cx, cy = -30, 80, 82, 46
    hull = mesh_silhouette.silhouette(FBX, pitch=-90, yaw=0, box=box, cx=cx, cy=cy, dilate_px=1.4, roll=lean)
    path = band(92, 106, 66, 182, 232, w=13)
    return hull | (path & ~_dilate(hull, 6))


ICONS = [
    dict(name="Grizzly_DigIn", element="Charge", act="Dig In", draw=dig_in, before=PH + "SmashIcon-PLACEHOLDER.png",
         exempt={"gap": "the hull's real mesh: the pods, ears and claw blades float across even gaps by design "
                        "(vessel-model SKILL 0.5), as on the Squirrel's joust"}),
    dict(name="Grizzly_WeaponSystems", element="Mass", act="Weapon Systems: the claw's flame breaking a prism",
         draw=weapon_systems, exempt={"components": "the flame and the broken prism's two halves",
                                      "gap": "the broken prism's halves and the flame's tongues"}),
    dict(name="Grizzly_TriggerBombs", element="Space", act="Trigger Bombs: a bomb in hand, its throw, the blast",
         draw=trigger_bombs, exempt={"components": "the bomb, the dashes of its throw and the blast",
                                     "gap": "the throw's dashes"}),
    dict(name="Grizzly_Resupply", element="Omni", act="Omni Resupply: a bomb and a plus, energy and bombs refilled",
         draw=resupply, exempt={"components": "the bomb and the plus"}),
    dict(name="Grizzly_Rush", element="Time", act="Rush: the ram, a prism bursting at the nose", draw=rush,
         exempt={"gap": "the hull's real mesh: the pods, ears and claw blades float across even gaps by design "
                        "(vessel-model SKILL 0.5)",
                 "components": "the hull and the broken prism's two halves"}),
    dict(name="Grizzly_BattleSight", element="Charge", act="Charge 5 Battle Sight: dug in, a rival marked in its ring",
         draw=battle_sight, exempt={"gap": "the hull's real mesh (vessel-model SKILL 0.5)",
                                    "components": "the hull, its plate and the marked rival"}),
    dict(name="Grizzly_ClaimedFire", element="Mass", act="Mass 5 Claimed Fire: the claw's flame and the prism it claims",
         draw=claimed_fire, exempt={"components": "the flame and the prism's two halves",
                                    "gap": "the prism's cut between its halves and the flame's tongues"}),
    dict(name="Grizzly_WidePop", element="Space", act="Space 5 Wide Pop: a far blast's fronts reaching the hull",
         draw=wide_pop, exempt={"gap": "the hull's real mesh (vessel-model SKILL 0.5) and the even gaps between the fronts"}),
    dict(name="Grizzly_VectorControl", element="Time", act="Time 5 Vector Control: the rush's bar bending, steered",
         draw=vector_control, exempt={"gap": "the hull's real mesh (vessel-model SKILL 0.5)"}),
]

REBIND = [
    dict(file=PREFAB, old="377abf4d2118f4f488b8bff68e4f713c", icon="Grizzly_DigIn", expect=1),
    dict(file=PREFAB, old="a59bb0ac607ec7747838b0af208c6568", icon="Grizzly_WeaponSystems", expect=1),
    dict(file=PREFAB, old="9414cd56ce4e0404fb8693afb41a9729", icon="Grizzly_TriggerBombs", expect=1),
    dict(file=PREFAB, old="138fe9e88ccdae140ab320fd38ff30fe", icon="Grizzly_Rush", expect=1),
]
