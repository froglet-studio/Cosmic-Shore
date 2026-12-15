#!/usr/bin/env python3
"""The AI Stoat on the orbit alone (2026-11-02, Yash): how fast it races Slingshot with only Time mode's catch.

2026-11-21: the catch orbit, its aimed exit, the trampoline and the field dipole this file models were DELETED from the game
(Yash: the swing is the Stoat's only slingshot, for every AI). Only --swing / --swing-grid model what ships; the other
modes keep their last shipped numbers as the record. The C# names below (AutopilotSling, StepOrbit, CatchPair, Catches,
OrbitRadius, SweetSpot, TimedKick, ...) are the deleted code at 4e5df7090a, not the tree today.

Since the field dipole was parked (Docs/Studios/STOAT_FIELD_TRAJECTORY_PARKED.md) the catch sling is the Stoat's only
speed: the hull's flight clock warps only while a pair is held (StoatSlingExecutor.WarpsFlight, from the press). So the
AI's press rule decides its pace, and this model picks its numbers (StoatSlingConfig's ai* rows and autopilotHold01).

Ported line for line: StoatSlingExecutor.AutopilotSling and StepOrbit, StoatSlingMath (CatchPair, Catches, OrbitRadius,
ClearOfRepulsor, OrbitHeading, SettleHeading, RadialCorrection, SlingBoost, SweetSpot, TimedKick),
StoatDipoleMath.StepBoost and AutopilotGauge, GateRaceController's gate steering with AICommitFromApproachPoint on
(through switchback_dolphin_sim's constants), SlingshotCourse.ForIntensity through the shared HeadlongCircuit port
(Tools/Compute/evaluators/course_port.py). The clock warp scales the hull's turn with its speed
(VesselTransformer.FlightDeltaTime), so the 72 u turning circle holds at any warp.

NOT modelled: rivals, prisms, the look of the catch, the human. It is a model: the editor race is the measurement.

    py -3 Tools/Build/stoat_orbit_sim.py               # the table of the shipped and tuned rows
    py -3 Tools/Build/stoat_orbit_sim.py --grid        # the search that chose the tuned row
    py -3 Tools/Build/stoat_orbit_sim.py --nose-lead 2.5   # every row again with the AI nose lead on
    py -3 Tools/Build/stoat_orbit_sim.py --self-test

The AI nose lead (AIPilot.NoseLeadGain, PR #1786; Tools/Build/ai_nose_lead.py is the shared piece) is race()'s
`nose_lead` knob, OFF by default: a gain over 0 judges the stick's error from the COMMAND and steers it onto the nose
turned toward the aim by the gain times its error, past it (at most max_extra_deg, 40), where the lagging nose is pulled
from; off while the field flies the nose (the orbit, the shell) and on the launch frame, on through the break-off.
"""
import argparse, math, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "Compute", "evaluators"))
from rhino_drive_sim import add, sub, mul, dot, norm, unit, ang, rotate_toward
from scarab_drive_sim import ai_stick
from ai_nose_lead import NoseLead, effective_gain, judge_and_want   # the AI nose lead (AIPilot.NoseLeadGain), one shared piece
import regatta_line_sim as L
import course_port as CP

CRUISE, TURN = 42.0, 48.0                       # Stoat.prefab DefaultThrottleScaler (60 until 2026-12-05, 48 until 2026-12-10), Pitch/Yaw
COMMIT, LEAD, THROUGH = 160.0, 180.0, 120.0     # MinigameSlingshot.unity aiCommitDistance, aiApproachLead, aiThroughDistance
LEAD_SHARE, LEAD_INSIDE_SHARE = 0.4, 0.8        # GateRaceController.ApproachLeadShareOfLeg, the approach-point cap
LAPS = 2                                        # EndConditionOverridesSO.slingshotGateTarget 16 = 2 x 8
# StoatSlingConfig.asset
CATCH_AHEAD, CATCH_SIDE, CATCH_REACH, CATCH_DEGREES = 150.0, 45.0, 2.0, 40.0
WIDE, TIGHT, HOLD_EXP, WHITE_CLEAR = 150.0, 55.0, 1.5, 0.8
FOLLOW_RATE, EASE_RATE, RADIAL_RATE, SETTLE_RATE, MAX_ORBIT = 3.0, 0.8, 5.0, 3.0, 720.0
BOOST_MIN, BOOST_MAX, BOOST_SECONDS, MISS_SHARE = 0.25, 0.9, 1.5, 0.35
SWEET, SWEET_HALF, SWEET_FALL = 90.0, 30.0, 40.0
# the aimed exit (2026-11-03): a release after about a second of orbit launches the ENTRY heading turned 30-45 deg
EXIT_MIN, EXIT_MAX, EXIT_T, EXIT_HALF, EXIT_FALL = 30.0, 45.0, 1.1, 0.3, 0.4
CATCH_WARP_SHARE = 0.8    # 1.15 until 2026-12-10 (Yash: slower, more controlled)
# The trampoline (Yash, 2026-11-04: "remove the whole orbit ... just keep white hole, make it so that vessels can bounce off
# with extra boost, it will be a 3D trampoline"): a soft shell round a lone white hole, laid AHEAD and line x R to the side
# away from the bounce; inside it a spring pushes the hull out along the shell's normal (StoatSlingMath.TrampolineStep).
# the shell halved 60 -> 30 u (Yash, 2026-11-07: "it moves the vessel too much"); its hard core at 0.2 x R
TRAMP_AHEAD, TRAMP_R, TRAMP_LINE, TRAMP_SOFT, TRAMP_LIFE, TRAMP_PREDICT_MAX = 140.0, 30.0, 0.75, 0.35, 4.0, 90.0
TRAMP_CORE = 0.2
# The swing (Yash, 2026-11-11: "change it to a black hole only as before, then make the slingshot angle dynamic based on our
# controller's axis"): a lone black hole laid ahead on the pressed side; pass beside it and it bends you round it at
# min(v / d, SWING_RATE), toward itself, until you have turned the angle the stick asks (SWING_MIN..SWING_MAX), then the kick.
SWING_AHEAD, SWING_SIDE, SWING_REACH, SWING_CATCH, SWING_MIN, SWING_MAX, SWING_RATE, SWING_LIFE = \
    150.0, 35.0, 70.0, 40.0, 15.0, 90.0, 200.0, 4.0
# The pair (Yash, 2026-12-03: "if we press both LT and RT, then spawn two black holes"): a hole per trigger, up while it is
# held (it collapses SWING_RELEASE s after the release, SWING_LIFE at most); each pulling hole turns the nose toward itself,
# so between two the pulls cancel and the cancelled pull is paid as flight clock.
# STRAIGHTENED (Yash, 2026-12-03, later: "passing through them from an approximate middle position should always slingshot
# straight ... using one black hole should give a more bending effect"): while both holes are up and near (within
# PAIR_PRESENCE x their reach), the hull's turn is cut by PAIR_STRAIGHTEN x smoothstep(balance / PAIR_FULL_BALANCE), where
# balance is how evenly the two would pull. One hole alone, or a pass beside one, keeps the full bend.
SWING_RELEASE, PAIR_SPEED_BONUS, PAIR_FLING, SPEED_CAP_SHARE = 0.35, 0.25, 0.3, 1.6
PAIR_STRAIGHTEN, PAIR_FULL_BALANCE, PAIR_PRESENCE = 0.9, 0.5, 2.0
# Steering at speed (Yash, 2026-12-03: "the faster the vessels move, the more controlled its orientation should be"): the
# stick's turn keeps clock^-STEER_STEADINESS of its rate (StoatSlingMath.SteerScale), never under STEER_FLOOR. A PERSON's
# thumb only: every row here is an AI, which keeps the warped turn (steady 0); a row's "steady" shows what it would cost.
STEER_STEADINESS, STEER_FLOOR = 1.0, 0.3
# the turn a graze of the 30 u shell gives at 150 u/s: 0.5 -> 49, 0.75 -> 23, 0.9 -> 8 deg, head-on 180 (about (1 - line) x 100)
TRAMP_TURN_SCALE, TRAMP_LINE_MIN, TRAMP_LINE_MAX = 140.0, 0.3, 0.92


def tramp_line_for(turn_deg, scale=TRAMP_TURN_SCALE):
    """StoatSlingMath.TrampolineLineFor: how far off the centre to graze for a bounce of turn_deg."""
    return max(TRAMP_LINE_MIN, min(TRAMP_LINE_MAX, 1.0 - turn_deg / scale))
# StoatDipoleConfig.asset: the boost at Time 0 (x2.5) and its rise and fade
BOOST_TOP, BOOST_RISE, BOOST_FADE = 2.5, 20.0, 0.6
WARP_TOP = 1.0 + (BOOST_TOP - 1.0) * CATCH_WARP_SHARE   # StoatSlingConfigSO.CatchWarpTarget

# The rows as they shipped before the orbit-only kit: nothing presses for the warp, Mass mode's dipole did that job.
HULL_ROW = {"hold": 0.5, "min_turn": 30.0, "cone": 20.0, "give_up": 4.0, "interval": 3.0, "min_dist": 120.0, "warp_dist": 0.0}
VARIANT_ROW = {"hold": 1.0, "min_turn": 7.84, "cone": 15.999, "give_up": 4.0, "interval": 0.941, "min_dist": 123.282, "warp_dist": 0.0}
# What ships since: those numbers (learned from Yash's races) plus the warp press, chosen by --grid (2026-11-02). The hull's
# StoatSlingConfig and StoatSlingConfig_Slingshot both carry it.
TUNED_ROW = dict(VARIANT_ROW, warp_dist=280.0)
# The orbit after Yash's 2026-11-02 play test (StoatSlingConfig's new rows): caught, the hull is drawn in to 0.6 of the
# squeeze's circle at 1.5 /s and flies 15% faster round it; only its own side catches (right = clockwise). The flick launch is
# a person's gesture (the AI lets go by its cone), and the launch's aim and Mass power are not modelled: the kick is x1 at rest.
ORBIT_ROW = dict(TUNED_ROW, inner=0.6, pull=1.5, bonus=0.15, side=True)
# EARNED speed (Grok's review, 2026-11-02, StoatSlingConfig's earned rows): a held pair alone warps to 0.2 of the catch's warp,
# the orbit to all of it, a timed launch keeps it as momentum over 2.5 s (the larger wins, never the sum); a release before 30
# degrees pays nothing; the kick never passes 1.6 x the release speed. The AI lets go in the window whenever its aim (the
# launch's 60 degree cone) reaches the target, and the launch turns toward where its stick points.
EARNED = dict(press_share=0.5, min_sweep=30.0, momentum_s=6.0, cap=1.6, aim_cone=60.0)
EARNED_ROW = dict(ORBIT_ROW, **EARNED)
# What ships (--grid-earned chose it): no warp-only presses, and the AI holds for the window (aiHoldForWindowDegrees 120).
SHIPPED_ROW = dict(EARNED_ROW, warp_dist=0.0, window_ai=120.0)
# The easier sling (Yash, 2026-11-03: "the slingshot mechanic is little hard"; the constants above carry its catch and
# window): drawn in to 0.75 of the circle at 1 /s, so the orbit turns slower and the window lasts 2-3x as long.
SHIPPED_ROW = dict(SHIPPED_ROW, inner=0.75, pull=1.0)
# The aimed exit (Yash, 2026-11-03: "slingshot at 30-45 degrees from angle of entry after a second of orbiting").
SLING_ROW = SHIPPED_ROW
SHIPPED_ROW = dict(SHIPPED_ROW, aimed=True, min_turn=20.0)   # the AI slings only for a turn of 20 deg or more (was 7.84)
# Regatta (MinigameRegatta.unity's approach numbers, three laps of RegattaCourse): the race line and the rails are not
# modelled, so this is the gate steering only. Time 10 is the level regatta_balance.py gives the Stoat on the card.
REGATTA_STEER = {"commit": 420.0, "lead": 480.0, "through": 320.0}


def slingshot_settings(intensity):
    """SlingshotCourse.ForIntensity: 600 u base circle, floors 2 / 1.6 / 1.3 / 1.2 x the 179 u slung circle."""
    i = min(max(int(intensity), 1), 4) - 1
    full = 179.0
    return {
        "GateCount": 8, "BaseRadius": 600.0,
        "CornerProfile": [[90, 72, 58, 48, 38, 28, 16, 10], [110, 90, 60, 40, 25, 18, 12, 5],
                          [150, 135, 60, 6, 4, 3, 2, 1], [140, 135, 70, 6, 4, 3, 2, 1]][i],
        "CornerRadiusFactor": 0.0, "CornerFloorRadius": max(2 * CRUISE / math.radians(TURN), [2.0, 1.6, 1.3, 1.2][i] * full),
        "RadialSwing": 0.42, "AngularSpread": [1.2, 3.0, 2.0, 4.0][i],
        "LateralPerturbation": [80.0, 120.0, 160.0, 200.0][i], "RingRadius": [48.0, 40.0, 32.0, 26.0][i],
        "AxisJitterDegrees": [20.0, 28.0, 36.0, 44.0][i], "MaxPresentDegrees": [50.0, 60.0, 76.0, 76.0][i],
        "InnerRadius": 480.0, "OuterRadius": 1080.0, "FirstGateDirection": (0.0, 1.0, 0.0),
    }


def course(intensity, seed):
    gates = CP.generate(seed, slingshot_settings(intensity))
    return [{"p": [float(x) for x in g["p"]], "a": unit([float(x) for x in g["a"]]), "r": float(g["r"])} for g in gates]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def rotate_about(v, axis, rad):
    """Rodrigues: v turned rad about the unit axis (Quaternion.AngleAxis * v)."""
    c, s = math.cos(rad), math.sin(rad)
    return add(add(mul(v, c), mul(cross(axis, v), s)), mul(axis, dot(axis, v) * (1 - c)))


# ---- the pair's arithmetic (StoatSlingMath, the same names in snake case; angles in degrees as there)

def steer_scale(clock, steadiness=STEER_STEADINESS, floor=STEER_FLOOR):
    return 1.0 if clock <= 1 or steadiness <= 0 else min(1.0, max(min(1.0, max(0.0, floor)), clock ** -steadiness))


def swing_pull_rate(speed, distance): return max(0.0, speed) / max(1.0, distance) * 180 / math.pi


def pull_scale(strongest, cap): return max(0.0, cap) / strongest if strongest > max(0.0, cap) and strongest > 1e-6 else 1.0


def pair_balance(a, b): return min(1.0, max(0.0, min(a, b) / max(a, b))) if max(a, b) > 1e-6 else 0.0


def pair_pull_degrees(alone, lo, hi, balance): return alone + (0.5 * (lo + hi) - alone) * min(1.0, max(0.0, balance))


def pair_cancel(net, pulled): return min(1.0, max(0.0, 1 - abs(net) / pulled)) if pulled > 1e-4 else 0.0


def smoothstep01(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def pair_straighten(balance, straighten=PAIR_STRAIGHTEN, full=PAIR_FULL_BALANCE):
    """StoatSlingMath.PairStraighten: the share of the turn a pair takes away, 0..straighten."""
    if straighten <= 0: return 0.0
    return min(1.0, max(0.0, straighten)) * smoothstep01(balance / full if full > 1e-4 else (1.0 if balance > 0 else 0.0))


def pair_close(pulled, seconds, cap): return min(1.0, max(0.0, 0.5 * pulled / (cap * seconds))) if seconds > 1e-5 and cap > 0 else 0.0


def pair_push(cancel, close): return min(1.0, max(0.0, cancel)) * min(1.0, max(0.0, close))


def pair_fling_clock(clock, push, share, cap_share):
    return max(1.0, clock) * min(1 + max(0.0, share) * min(1.0, max(0.0, push)), max(1.0, cap_share))


def hole_collapses(held, since_release, release_s, age, max_s, pulling):
    return not pulling and (age >= max_s or (not held and since_release >= max(0.0, release_s)))


def presence_balance(holes, speed, presence=PAIR_PRESENCE):
    """StoatSlingMath.PresenceBalance01: how evenly two UP holes near the hull (within presence x reach, pulling or not)
    would pull it. 0 with fewer than two."""
    r = [swing_pull_rate(speed, h["d"]) for h in holes if h["d"] <= presence * h.get("reach", SWING_REACH)] + [0.0, 0.0]
    return pair_balance(r[0], r[1])


def swing_step(holes, speed, cap, dt, straighten=PAIR_STRAIGHTEN, full=PAIR_FULL_BALANCE, presence=PAIR_PRESENCE):
    """StoatSlingMath.SwingStep: holes = dicts (pulling, axis, d, reach, want, turned), every hole that is up. Returns (the
    hull's turn this frame as axis x degrees, the degrees the holes spent, the raw turn before the pair straightened it)."""
    rates = [swing_pull_rate(speed, h["d"]) if h["pulling"] else 0.0 for h in holes]
    scale = pull_scale(max(rates + [0.0]), cap) * max(0.0, dt)
    raw = [0.0, 0.0, 0.0]; pulled = 0.0
    for h, r in zip(holes, rates):
        if not h["pulling"]: continue
        s = min(r * scale, max(0.0, h["want"] - h["turned"]))
        h["turned"] += s; pulled += s; raw = add(raw, mul(h["axis"], s))
    net = mul(raw, 1 - pair_straighten(presence_balance(holes, speed, presence), straighten, full))
    top = max(0.0, cap) * max(0.0, dt); turn = norm(net)
    return (mul(net, top / turn) if turn > top and turn > 1e-8 else net), pulled, raw


def swing_wants(pulls, speed, alone, lo, hi):
    rates = [swing_pull_rate(speed, h["d"]) if h["pulling"] else 0.0 for h in pulls] + [0.0, 0.0]
    balance = pair_balance(rates[0], rates[1])
    for h, a in zip(pulls, alone): h["want"] = pair_pull_degrees(a, lo, hi, balance)


def stick_degrees(stick_x, hole_x, lo, hi):
    """StoatSlingMath.SwingTurnDegrees on the hull's horizontal: the stick's share toward the hole picks the angle."""
    toward = stick_x * (1.0 if hole_x > 0 else -1.0) if abs(hole_x) > 1e-4 else 0.0
    return lo + (hi - lo) * (0.5 + 0.5 * max(-1.0, min(1.0, toward)))


def pair_pass(offset=0.0, right_lag=0.0, left=True, right=True, straighten=PAIR_STRAIGHTEN, stick_x=0.0, speed=150.0, reach=55.0,
              rate=150.0, dt=1 / 240, clock=2.0):
    """StoatSlingTests.Fly: a hull flying +z from x = offset; LT's hole at (-SWING_SIDE, SWING_AHEAD), RT's at
    (+SWING_SIDE, SWING_AHEAD + right_lag) - laid that much later. Returns the yaw (deg, + right), the cancelled share, the
    forward push and the flight clock it is thrown at from a swing clock of `clock`."""
    holes = [h for h, on in (({"p": [-SWING_SIDE, 0.0, SWING_AHEAD]}, left), ({"p": [SWING_SIDE, 0.0, SWING_AHEAD + right_lag]}, right)) if on]
    for h in holes: h.update(pulling=False, axis=[0.0, 1.0, 0.0], d=0.0, reach=reach, want=0.0, turned=0.0)
    pos, fwd = [offset, 0.0, 0.0], [0.0, 0.0, 1.0]
    net = [0.0, 0.0, 0.0]; pulled = seconds = 0.0; flung = False
    for _ in range(2400):
        hull_right = unit(cross([0.0, 1.0, 0.0], fwd)); alone = []
        for h in holes:
            to_h = sub(h["p"], pos); h["d"] = norm(to_h)
            alone.append(stick_degrees(stick_x, dot(to_h, hull_right), SWING_MIN, SWING_MAX))
            if not h["pulling"] and h["d"] <= reach and ang(fwd, to_h) >= SWING_CATCH:
                h["pulling"] = True; ax = cross(fwd, to_h); h["axis"] = unit(ax) if norm(ax) > 1e-6 else [0.0, 1.0, 0.0]
        if any(h["pulling"] for h in holes):
            swing_wants(holes, speed, alone, SWING_MIN, SWING_MAX)
            if any(h["pulling"] and h["turned"] >= h["want"] for h in holes): flung = True; break
            step, spent, raw = swing_step(holes, speed, rate, dt, straighten)
            if norm(step) > 1e-9: fwd = unit(rotate_about(fwd, unit(step), math.radians(norm(step))))
            net = add(net, raw); pulled += spent; seconds += dt
        pos = add(pos, mul(fwd, speed * dt))
    cancel = pair_cancel(norm(net), pulled)
    push = pair_push(cancel, pair_close(pulled, seconds, rate))
    return {"yaw": math.degrees(math.atan2(fwd[0], fwd[2])), "cancel": cancel, "push": push, "flung": flung,
            "clock": pair_fling_clock(clock, push, PAIR_FLING, SPEED_CAP_SHARE)}


def orbit_radius(hold):
    t = max(0.0, min(1.0, hold)) ** max(0.01, HOLD_EXP)
    r = WIDE + (min(max(TIGHT, 1.0), WIDE) - WIDE) * t
    return min(r, max(1.0, WHITE_CLEAR * 2.0 * CATCH_SIDE))     # ClearOfRepulsor at the poles' distance


def catches(pos, fwd, attractor, r):
    to = sub(attractor, pos); d = norm(to)
    if d <= r: return True
    if d > r * CATCH_REACH: return False
    return ang(fwd, to) >= CATCH_DEGREES


def sweet_spot(deg):
    off = abs(abs(deg) - SWEET)
    if off <= SWEET_HALF: return 1.0
    t = min(1.0, (off - SWEET_HALF) / SWEET_FALL)
    return 1.0 - t * t * (3.0 - 2.0 * t)


def exit_timing(seconds):
    """StoatSlingConfigSO.ExitTiming: the sweet spot's curve in seconds of orbit."""
    off = abs(seconds - EXIT_T)
    if off <= EXIT_HALF: return 1.0
    t = min(1.0, (off - EXIT_HALF) / EXIT_FALL)
    return 1.0 - t * t * (3.0 - 2.0 * t)


def aimed_exit(entry, radial, fwd, to):
    """StoatSlingMath.AimedExit at the angle the AI's stick picks: the one of 30-45 deg nearest its aim."""
    axis = cross(radial, fwd)
    if norm(axis) < 1e-6: return list(entry)
    axis = unit(axis)
    best = None
    for k in range(7):
        d = rotate_about(entry, axis, math.radians(EXIT_MIN + (EXIT_MAX - EXIT_MIN) * k / 6))
        if best is None or ang(d, to) < ang(best, to): best = d
    return unit(best)


def tramp_centre(pos, fwd, right, bounce_left, omega, speed, line=TRAMP_LINE, radius=TRAMP_R, ahead=TRAMP_AHEAD):
    """StoatSlingMath.TrampolineCentre: on the line the hull is flying (its turn carried on, up to 90 deg, when omega is
    given), line x R to the side AWAY from the bounce, so a hull flying on grazes the shell's near flank."""
    p, f = list(pos), list(fwd)
    rate = norm(omega) if omega is not None else 0.0
    if rate > 1e-4:
        axis = unit(omega); turn = min(math.radians(TRAMP_PREDICT_MAX), rate * ahead / max(speed, 1.0)); steps = 12
        for _ in range(steps):
            p = add(p, mul(f, ahead / steps)); f = rotate_about(f, axis, turn / steps)
    else:
        p = add(p, mul(f, ahead))
    side = sub(right, mul(f, dot(right, f)))
    side = unit(side) if norm(side) > 1e-6 else right
    return add(p, mul(side, line * radius if bounce_left else -line * radius))


def tramp_flank(pos, centre, right, bounce_left, line=TRAMP_LINE, radius=TRAMP_R):
    """StoatSlingMath.TrampolineFlank: the point line x R from the centre toward the bounce side, square to the line from
    the hull - where a hull flying at it grazes the shell's near flank and is turned toward the bounce."""
    to = sub(centre, pos); f = unit(to)
    side = sub(right, mul(f, dot(right, f)))
    side = unit(side) if norm(side) > 1e-6 else right
    return add(centre, mul(side, -line * radius if bounce_left else line * radius))


def tramp_step(vel, radial, radius, soft, dt):
    """StoatSlingMath.TrampolineStep: inside the shell the spring (pi / soft)^2 x depth pushes the velocity out along the
    normal. The velocity is carried from the touch, so a head-on hull is stopped and sent back; the hull flies its
    direction at its own speed."""
    d = norm(radial)
    depth = radius - d
    if depth <= 0 or d < 1e-6: return list(vel)
    k = (math.pi / soft) ** 2
    n = mul(radial, 1.0 / d)
    vel = add(vel, mul(n, k * depth * dt))
    inward = dot(vel, n)
    if d <= TRAMP_CORE * radius and inward < 0: vel = sub(vel, mul(n, 2 * inward))   # the hard core
    return vel


def race(gates, row, laps=LAPS, warp=True, T=300.0, dt=1 / 60, orrery=None, nose_lead=None):
    """row: StoatSlingConfig's AI numbers. warp=False is the floor: the hull's cruise, never a press.
    nose_lead: AIPilot.NoseLeadGain (ai_nose_lead.NoseLead.from_config: None = OFF, today's steering; a gain, a
    {"gain", "max_extra_deg"} dict or a NoseLead), stated at the fleet lag and scaled once to this model's nose rate."""
    n = len(gates); total = n * laps
    commit_r, lead_r, through_r = row.get("commit", COMMIT), row.get("lead", LEAD), row.get("through", THROUGH)
    warp_top, kick_rate = row.get("warp_top", WARP_TOP), row.get("kick_rate", 1.0)
    knob = NoseLead.from_config(nose_lead)
    # AIPilot.EffectiveNoseLeadGain ONCE a race, from this model's own nose rate: L.NOSE_FOLLOW, the fleet's 1.5/s that
    # turn_with_lag follows the command at (on the flight clock, like the turn), so it is max(1, gain) here and 0 when off
    lead_gain, lead_extra = effective_gain(knob.gain, L.NOSE_FOLLOW), knob.max_extra_deg
    fwd = unit(gates[0]["p"]); pos = [0.0, 0.0, 0.0]; cmd = list(fwd)   # the hull starts inside the shell, heading to gate 0
    clock = 1.0; R = CRUISE / math.radians(TURN); run = max(max(0.0, 2 * R - 18), CRUISE * 1.5)
    idx = 0; locked = -1; side = 1.0; lead = LEAD; t = 0.0
    extending = False; ext_t = 0.0; breaks = 0; misses = 0; orbit = L.Orbit()
    laid = caught = False; attractor = None; orbit_side_left = False; radius = 0.0; swept = 0.0; last_radial = None; laid_at = 0.0
    steered_out = False
    orbit_s = 0.0; entry = None; aimed = bool(row.get("aimed"))
    swing = bool(row.get("swing")); holes = []; pass_net = [0.0, 0.0, 0.0]; pass_pulled = pass_s = pair_now = 0.0; pair_flings = 0
    tramp = bool(row.get("tramp")); tramp_c = None; tramp_aim = None; bounces = 0; tramp_misses = 0; prev_fwd = list(fwd); omega = [0.0, 0.0, 0.0]
    t_line, t_r, t_ahead = row.get("line", TRAMP_LINE), row.get("radius", TRAMP_R), row.get("ahead", TRAMP_AHEAD)
    # The Orrery (orrery_port.layout): its static prisms in a 24 u hash for contacts, its moons the AI's anchors.
    moons, hits, grid = [], set(), {}
    if orrery is not None:
        moons, prisms, _ = orrery
        for k, pr in enumerate(prisms):
            grid.setdefault(tuple(int(math.floor(c / 24.0)) for c in pr["p"]), []).append(k)
    anchor_presses = 0
    momentum_clock, momentum_at = 1.0, -1e9
    earned = "press_share" in row
    last_press = -1e9; warped_t = 0.0; caught_t = 0.0; presses = 0; catches_n = 0; dist = 0.0; timed = 0
    kick = None
    while t < T and idx < total:
        launched = False   # the frame the sling sets the nose and the command itself: the nose lead stays out of it
        g = gates[idx % n]; ring, ax = g["p"], g["a"]
        if idx != locked:
            locked = idx
            side = 1.0 if dot(sub(pos, ring), ax) >= 0 else -1.0
            leg_from = gates[(idx - 1) % n]["p"] if idx > 0 else pos
            lead = min(lead_r, LEAD_SHARE * norm(sub(leg_from, ring)), LEAD_INSIDE_SHARE * commit_r)
        commit = min(commit_r, lead + 0.5 * R)
        approaching = norm(sub(ring, pos)) > commit
        through = add(ring, mul(unit(sub(ring, pos)), through_r))
        aim = add(ring, mul(ax, side * lead)) if approaching else through
        to = sub(aim, pos)
        desired = unit(to) if norm(to) > 1.0 else list(fwd)
        # AIPilot.UpdateOrbitBreak
        if extending:
            ext_t += dt
            if (norm(to) >= run and ext_t >= 0.6) or ext_t >= 6: extending = False
        elif (dot(desired, fwd) <= 0.5 and L.inside_turning_circle(to, fwd, R)) or orbit.tick(to):
            extending = True; ext_t = 0.0; breaks += 1; orbit.reset()
        # StoatSlingExecutor.AutopilotSling
        if warp:
            if laid and (tramp or swing):
                pass   # the AI holds the trigger while its hole is up (a hole lives while it is held, 2026-12-03)
            elif laid:
                if not caught:
                    let_go = t - laid_at >= row["give_up"]
                else:
                    off = ang(fwd, to)
                    wide = max(3 * row["cone"], row.get("aim_cone", 0.0))
                    if aimed:
                        # StoatSlingExecutor.AutopilotSling: the exit is set by the entry; let go as the window opens
                        let_go = exit_timing(orbit_s) >= 0.999 or orbit_s >= EXIT_T + EXIT_HALF
                    elif row.get("window_ai"):
                        # hold for the window, then launch whenever the aim can reach the target; past it, let go anyway
                        let_go = (sweet_spot(math.degrees(swept)) >= 0.999 and off <= wide) or math.degrees(swept) >= row["window_ai"]
                    else:
                        let_go = steered_out or off <= row["cone"] or (sweet_spot(math.degrees(swept)) >= 0.999 and off <= wide)
                    steered_out = False
                if let_go:
                    if caught:
                        timing = exit_timing(orbit_s) if aimed else sweet_spot(math.degrees(swept))
                        timed += timing >= 0.999
                        amount = CRUISE * (BOOST_MIN + (BOOST_MAX - BOOST_MIN) * row["hold"]) * (MISS_SHARE + (1 - MISS_SHARE) * timing) * kick_rate
                        if earned:
                            # StoatSlingExecutor.Slingshot: aimed by the stick (toward the AI's aim), nothing before the minimum
                            # sweep, momentum by the timing, the kick under the cap (StoatSlingMath.CappedKick)
                            if aimed:
                                fwd = aimed_exit(entry, last_radial, fwd, to); cmd = list(fwd); launched = True
                            else:
                                reach = min(ang(fwd, to), row["aim_cone"] * ai_stick(ang(fwd, to)))
                                fwd = rotate_toward(fwd, unit(to), math.radians(reach)); cmd = list(fwd); launched = True
                            if math.degrees(swept) < row["min_sweep"]:
                                amount = 0.0
                            else:
                                amount = min(amount, (row["cap"] - 1) * CRUISE * clock)
                                momentum_clock, momentum_at = 1 + (clock - 1) * timing, t
                        if amount > 0: kick = (list(fwd), amount, t)
                    laid = caught = False
            elif row["min_turn"] > 0 and t - last_press >= row["interval"]:
                ring_range = norm(sub(ring, pos))
                f, up = fwd, [0.0, 1.0, 0.0]
                right = unit(cross(up, f)) if abs(dot(up, f)) < 0.999 else [1.0, 0.0, 0.0]
                # StoatSlingExecutor.AutopilotSling's ORBIT ANCHOR: the moon beside this ring; press only where the pair lands
                anchor_state = None
                if moons and row.get("anchor"):
                    near = min(moons, key=lambda m: norm(sub(m["centre"], ring)))
                    if norm(sub(near["centre"], ring)) <= row.get("anchor_reach", 120.0):
                        rel = sub(near["centre"], pos)
                        lz, lx = dot(rel, f), dot(rel, right)
                        ly = dot(rel, unit(cross(f, right)))
                        w = row["anchor"]
                        if lz > CATCH_AHEAD + w: anchor_state = "wait"
                        elif lz >= CATCH_AHEAD - w:
                            ok = CATCH_SIDE - w <= abs(lx) <= CATCH_SIDE + w and abs(ly) <= w
                            anchor_state = ("left" if lx < 0 else "right") if ok else "wait"
                if anchor_state == "wait":
                    pass
                elif anchor_state in ("left", "right"):
                    left = anchor_state == "left"
                    last_press = t; presses += 1; anchor_presses += 1
                    mid = add(pos, mul(f, CATCH_AHEAD))
                    attractor = add(mid, mul(right, -CATCH_SIDE if left else CATCH_SIDE))
                    laid = True; caught = False; orbit_side_left = left
                    radius = orbit_radius(row["hold"]); swept = 0.0; laid_at = t
                off_nose = math.degrees(math.atan2(dot(to, right), dot(to, f)))
                turn = ring_range >= row["min_dist"] and abs(off_nose) >= row["min_turn"]
                warp_press = row["warp_dist"] > 0 and ring_range >= row["warp_dist"]   # StoatSlingMath.WantsWarp
                if anchor_state is None and norm(to) > 1e-3 and (turn or warp_press):
                    left = dot(to, right) < 0
                    last_press = t; presses += 1
                    mid = add(pos, mul(f, CATCH_AHEAD))
                    attractor = add(mid, mul(right, -CATCH_SIDE if left else CATCH_SIDE))
                    laid = True; caught = False; orbit_side_left = left
                    radius = orbit_radius(row["hold"]); swept = 0.0; laid_at = t
                    if swing:
                        # StoatSlingMath.SwingHole: ahead, swingSide toward the pressed side. A press for the warp alone lays
                        # BOTH (StoatSlingConfigSO.aiWarpPressesPair, the row's warp_pair): the AI flies between them
                        sides = (True, False) if row.get("warp_pair") and warp_press and not turn else (left,)
                        ahead_p = add(pos, mul(f, row.get("ahead", SWING_AHEAD)))
                        holes = [{"p": add(ahead_p, mul(right, -row.get("side", SWING_SIDE) if lft else row.get("side", SWING_SIDE))),
                                  "pulling": False, "axis": [0.0, 1.0, 0.0], "d": 0.0, "reach": row.get("reach", SWING_REACH), "want": 0.0, "turned": 0.0}
                                 for lft in sides]
                    if tramp:
                        tramp_c = tramp_centre(pos, f, right, left, omega if row.get("predict") else None, CRUISE * clock,
                                               t_line, t_r, t_ahead)
                        # StoatSlingMath.TrampolineAim: the point on the shell's flank the line passes (line x R off the centre,
                        # toward the bounce); the AI steers at it until it touches (StoatSlingExecutor's borrowed steering)
                        tramp_aim = tramp_flank(pos, tramp_c, right, left, t_line, t_r)
        # the flight clock (StoatPathfinderExecutor, StoatDipoleMath.StepBoost): warped while a pair is held, from the press
        if earned:
            # StoatPathfinderExecutor: the press's small warp, the orbit's full one, the launch's momentum - the larger
            held = warp_top * (1 + row.get("bonus", 0.0) + PAIR_SPEED_BONUS * pair_now) if caught else (1 + (warp_top - 1) * row["press_share"]) if laid else 1.0
            age = t - momentum_at
            mom = 1 + (momentum_clock - 1) * (1 - age / row["momentum_s"]) if 0 <= age < row["momentum_s"] else 1.0
            target = max(held, mom)
            if target > 1.001:
                clock += (target - clock) * (1 - math.exp(-BOOST_RISE * dt)); warped_t += dt
            else:
                clock = 1.0 + (clock - 1.0) * math.exp(-dt / BOOST_FADE)
        elif laid:
            top = warp_top * (1 + row.get("bonus", 0.0) if caught else 1.0)
            clock += (top - clock) * (1 - math.exp(-BOOST_RISE * dt)); warped_t += dt
        else:
            clock = 1.0 + (clock - 1.0) * math.exp(-dt / BOOST_FADE)
        dtf = dt * clock
        v = CRUISE * clock
        # StoatSlingExecutor.StepOrbit
        correction = [0.0, 0.0, 0.0]
        # StoatSlingExecutor.StepTrampoline: touch the shell moving in and the spring turns you; out again moving out, the
        # bounce (the kick and the momentum, every bounce timed); moving away untouched, or its life out, it is passed
        if laid and tramp:
            rad = sub(pos, tramp_c); d = norm(rad); outward = dot(fwd, rad) > 0
            if not caught and d < t_r and not outward:
                caught = True; catches_n += 1; tvel = mul(fwd, v)
            if caught:
                caught_t += dt
                if d < t_r:
                    tvel = tramp_step(tvel, rad, t_r, row.get("soft", TRAMP_SOFT), dt)
                    before = list(fwd); fwd = unit(tvel) if norm(tvel) > 1e-3 else fwd
                    applied = ang(before, fwd); ax2 = cross(before, fwd)
                    if norm(ax2) > 1e-6 and applied > 1e-5: cmd = rotate_about(cmd, unit(ax2), math.radians(applied))
                else:   # out of the shell again: the bounce
                    amount = min(CRUISE * (BOOST_MIN + (BOOST_MAX - BOOST_MIN) * row["hold"]) * kick_rate, (row["cap"] - 1) * CRUISE * clock)
                    momentum_clock, momentum_at = clock, t
                    kick = (list(fwd), amount, t); bounces += 1; timed += 1
                    laid = caught = False
            elif outward or t - laid_at >= TRAMP_LIFE:
                laid = False; tramp_misses += 1
        # StoatSlingExecutor.StepSwing / StepPull: passing beside a hole (inside the reach, the hole far enough off the nose)
        # starts its pull; every pulling hole turns the heading toward itself (swing_step: one hole is min(v / d, rate), two
        # cancel on the middle line). One hole: the AI's stick asks for the turn to its target (it lets go once facing it), at
        # least SWING_MIN, at most SWING_MAX. Two: the first to pull its angle ends the pass. Then the fling
        if laid and swing:
            reach = row.get("reach", SWING_REACH)
            for h in holes:
                rad = sub(pos, h["p"]); h["d"] = norm(rad)
                if h["pulling"]: continue
                if h["d"] <= reach and ang(fwd, mul(rad, -1.0)) >= SWING_CATCH:
                    h["pulling"] = True; h["turned"] = 0.0
                    ax = cross(fwd, mul(rad, -1.0)); h["axis"] = unit(ax) if norm(ax) > 1e-6 else [0.0, 1.0, 0.0]
                    if not caught:
                        caught = True; catches_n += 1; pass_net = [0.0, 0.0, 0.0]; pass_pulled = pass_s = pair_now = 0.0
                elif (dot(fwd, rad) > 0 and h["d"] > reach) or t - laid_at >= SWING_LIFE:
                    h["gone"] = True
            holes = [h for h in holes if not h.get("gone")]
            pulling = [h for h in holes if h["pulling"]]
            if not holes: laid = caught = False
            if caught and pulling:
                caught_t += dt
                cap_deg, lo, hi = row.get("rate", SWING_RATE), row.get("min", SWING_MIN), row.get("max", SWING_MAX)
                swing_wants(pulling, v, [hi] * len(pulling), lo, hi)
                if len(pulling) == 1:
                    only = pulling[0]
                    facing = ang(fwd, to) <= row.get("face", 8.0)
                    on_side = dot(cross(fwd, to), only["axis"]) > 0   # StoatSlingMath.OnSwingSide: turning on brings the target nearer
                    done = (only["turned"] >= lo and (facing or not on_side)) or only["turned"] >= only["want"]
                else:
                    done = any(h["turned"] >= h["want"] for h in pulling)
                if not done and all(h["d"] <= 2 * reach for h in pulling):
                    step, spent, raw = swing_step(holes, v, cap_deg, dt)
                    if norm(step) > 1e-9:
                        axis, rad_step = unit(step), math.radians(norm(step))
                        fwd = unit(rotate_about(fwd, axis, rad_step)); cmd = rotate_about(cmd, axis, rad_step)
                    pass_net = add(pass_net, raw); pass_pulled += spent; pass_s += dt
                    pair_now = pair_push(pair_cancel(norm(pass_net), pass_pulled), pair_close(pass_pulled, pass_s, cap_deg))
                else:
                    # StoatSlingExecutor.Fling: swingKickShare of the old kick (0 since 2026-11-19: one slingshot, the swing's
                    # warp), the momentum raised by the pull that cancelled (StoatSlingMath.PairFlingClock)
                    amount = row.get("swing_kick", 1.0) * min(CRUISE * (BOOST_MIN + (BOOST_MAX - BOOST_MIN) * row["hold"]) * kick_rate,
                                                               (row["cap"] - 1) * CRUISE * clock)
                    momentum_clock, momentum_at = pair_fling_clock(clock, pair_now, PAIR_FLING, row["cap"]), t
                    if amount > 0: kick = (list(fwd), amount, t)
                    timed += 1; pair_flings += len(pulling) == 2
                    holes = [h for h in holes if not h["pulling"]]; pair_now = 0.0
                    caught = False; laid = bool(holes)
        if laid and not tramp and not swing:
            squeeze_r = orbit_radius(row["hold"])
            want = squeeze_r * row.get("inner", 1.0) if caught else squeeze_r
            follow = (row.get("pull", 0.0) or EASE_RATE) if caught else FOLLOW_RATE
            radius += (want - radius) * (1 - math.exp(-follow * dt))
            hull_right = unit(cross([0.0, 1.0, 0.0], fwd)) if abs(fwd[1]) < 0.999 else [1.0, 0.0, 0.0]
            own_side = (dot(sub(attractor, pos), hull_right) < 0) == orbit_side_left       # StoatSlingMath.OnSpinSide
            if not caught and (own_side or not row.get("side")) and catches(pos, fwd, attractor, radius):
                caught = True; catches_n += 1; swept = 0.0; last_radial = sub(pos, attractor); radius = norm(last_radial)
                orbit_s = 0.0; entry = list(fwd)
            if caught:
                caught_t += dt; orbit_s += dt
                to_c = sub(attractor, pos); d = norm(to_c)
                if row.get("steer_out") and d > 1e-3:
                    # StoatSlingMath.SteersOut: the AI's stick turns toward its aim; away from the hole by 90+ deg lets go
                    inward = sub(to_c, mul(fwd, dot(to_c, fwd))); turn_dir = sub(to, mul(fwd, dot(to, fwd)))
                    if norm(inward) > 1e-6 and norm(turn_dir) > 1e-6 and ai_stick(ang(fwd, to)) >= 0.5 and ang(turn_dir, inward) >= 90:
                        steered_out = True
                if d > 1e-3:
                    correction = mul(to_c, (d - radius) * (1 - math.exp(-RADIAL_RATE * dt)) / d)
                step = v / max(1.0, radius) * dt
                u = unit(to_c)
                tangent = sub(fwd, mul(u, dot(fwd, u)))
                if norm(tangent) > 1e-4:
                    tangent = unit(tangent)
                    axis = unit(cross(tangent, u))
                    tangent = rotate_about(tangent, axis, step)
                    miss = ang(fwd, tangent)
                    settle = 1 - math.exp(-SETTLE_RATE * dt)
                    deg = min(miss, max(math.degrees(step), miss * settle))
                    if miss > 1e-4:
                        before = list(fwd)
                        fwd = tangent if deg >= miss else rotate_toward(fwd, tangent, math.radians(deg))
                        applied = ang(before, fwd)
                        ax2 = cross(before, fwd)
                        if norm(ax2) > 1e-6 and applied > 1e-5:
                            cmd = rotate_about(cmd, unit(ax2), math.radians(applied))
                radial = sub(pos, attractor)
                swept += math.radians(ang(last_radial, radial)); last_radial = radial
                if math.degrees(swept) >= MAX_ORBIT:
                    laid = caught = False
        # the stick (AIPilot on the flight clock: the turn scales with the warp)
        steer = add(fwd, mul(desired, -0.35)) if extending else to
        if tramp and laid and not caught and row.get("aim") and tramp_aim is not None:
            if row.get("aim_turn"):
                # the AI grazes as deep as the turn it wants: the angle from its heading to its target picks the line
                hull_r = unit(cross([0.0, 1.0, 0.0], fwd)) if abs(fwd[1]) < 0.999 else [1.0, 0.0, 0.0]
                tramp_aim = tramp_flank(pos, tramp_c, hull_r, orbit_side_left, tramp_line_for(ang(fwd, to), row.get("turn_scale", TRAMP_TURN_SCALE)), t_r)
            steer = sub(tramp_aim, pos)
        if lead_gain > 0 and not (laid and caught) and not launched:
            # the nose lead (AIPilot.NoseLeadGain): judge the error from the COMMAND and steer the command onto the nose
            # turned toward the steer direction by the effective gain times its error, past it (capped) - where the lagging
            # nose is pulled from. On whatever the steer is (the break-off's escape leg, the flank approach), as the game's
            # is; OFF while the field flies the nose (the orbit, the shell: laid and caught) and on the launch frame.
            judge, want = judge_and_want(fwd, cmd, steer, lead_gain, lead_extra)
        else:
            judge, want = fwd, steer
        s = ai_stick(ang(judge, want))
        # StoatPathfinderExecutor writes ExternalTurnRateMultiplier = SteerScale(clock) with the clock
        fwd, cmd = L.turn_with_lag(fwd, cmd, want, math.radians(TURN * s) * dtf * steer_scale(clock, row.get("steady", 0.0)), dtf, True)
        shift = [0.0, 0.0, 0.0]
        if kick is not None:
            age = (t - kick[2]) / BOOST_SECONDS
            if age >= 1: kick = None
            else: shift = mul(kick[0], kick[1] * (1 - age) * dt)
        newpos = add(add(add(pos, mul(fwd, v * dt)), correction), shift)
        a0 = dot(sub(pos, ring), ax); a1 = dot(sub(newpos, ring), ax)
        if a0 * a1 <= 0 and a0 != a1:
            k = a0 / (a0 - a1); hit = add(pos, mul(sub(newpos, pos), k))
            if norm(sub(hit, ring)) <= g["r"]:
                idx += 1
            else:
                misses += 1; locked = -1; extending = True; ext_t = 0.0   # re-latch, BreakOffNow
        if grid:
            cell = tuple(int(math.floor(c / 24.0)) for c in newpos)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for k in grid.get((cell[0] + dx, cell[1] + dy, cell[2] + dz), ()):
                            pr = orrery[1][k]
                            if k not in hits and norm(sub(newpos, pr["p"])) < pr["size"] * 0.5 + 3.0: hits.add(k)
        dist += norm(sub(newpos, pos))
        # the hull's turn rate (rad/s about an axis), eased: what a trampoline laid now predicts the line with
        omega = add(mul(omega, 0.8), mul(cross(prev_fwd, fwd), 0.2 / dt)); prev_fwd = list(fwd)
        pos = newpos; t += dt
    return {"time": round(t, 1) if idx >= total else None, "rings": idx, "misses": misses, "breaks": breaks,
            "warped": round(warped_t / max(t, 1e-6), 2), "caught": round(caught_t / max(t, 1e-6), 2),
            "speed": round(dist / max(t, 1e-6), 1), "presses": presses, "catches": catches_n, "timed": timed,
            "hits": len(hits), "moon_hits": sum(1 for k in hits if orrery[1][k]["size"] < 5.0) if orrery else 0,
            "anchor_presses": anchor_presses, "bounces": bounces, "tramp_misses": tramp_misses, "pair_flings": pair_flings}


def score(row, seeds=6, intensities=(1, 2, 3, 4), dt=1 / 30, warp=True, nose_lead=None):
    """Median race seconds per intensity (an unfinished race counts 300 s + 10 per ring left), misses, finishes."""
    out = {}
    for i in intensities:
        rs = [race(course(i, 20260000 + 97 * s + i), row, dt=dt, warp=warp, nose_lead=nose_lead) for s in range(seeds)]
        out[i] = {"median": statistics.median(r["time"] if r["time"] else 300 + 10 * (16 - r["rings"]) for r in rs),
                  "finished": sum(1 for r in rs if r["time"]), "misses": statistics.mean(r["misses"] for r in rs),
                  "speed": statistics.mean(r["speed"] for r in rs), "warped": statistics.mean(r["warped"] for r in rs),
                  "ppm": statistics.mean(60 * r["presses"] / max(1.0, r["time"] or 300.0) for r in rs),
                  "timed": statistics.mean(r["timed"] / max(1, r["catches"]) for r in rs), "n": len(rs),
                  "hit": statistics.mean(r["bounces"] / max(1, r["presses"]) for r in rs)}
    return out


def score_regatta(row, intensities=(1, 2, 3, 4), dt=1 / 30, nose_lead=None):
    """One race per intensity on the shipped Regatta course (three laps), as regatta_balance.py measures it."""
    out = {}
    for i in intensities:
        gates = [{"p": g["p"], "a": unit(g["a"]), "r": g["r"]} for g in CP.regatta_course(i, rails=False)["gates"]]
        r = race(gates, dict(row, **REGATTA_STEER), laps=3, dt=dt, nose_lead=nose_lead)
        out[i] = {"median": r["time"] if r["time"] else 300.0 + 10 * (3 * len(gates) - r["rings"]), "finished": int(bool(r["time"])),
                  "misses": r["misses"], "speed": r["speed"], "warped": r["warped"],
                  "ppm": 60 * r["presses"] / max(1.0, r["time"] or 300.0), "timed": r["timed"] / max(1, r["catches"]), "n": 1}
    return out


def line(name, s):
    cells = " ".join(f"I{i} {v['median']:6.1f}s {v['finished']}/{v['n']} {v['misses']:4.1f}m {v['speed']:4.0f}u/s "
                     f"{v.get('ppm', 0):4.1f}/min {100 * v.get('timed', 0):3.0f}%t" + (f" {100 * v['hit']:3.0f}%hit" if v.get('hit') else "") for i, v in s.items())
    return f"{name:<34} {cells}"


def grid(seeds=4, nose_lead=None):
    rows = []
    for warp_dist in (160.0, 220.0, 280.0, 360.0):
        for min_turn in (7.84, 15.0, 30.0):
            for interval in (0.7, 0.941):
                for min_dist in (123.282, 200.0):
                    for cone in (16.0, 30.0):
                        row = {"hold": 1.0, "min_turn": min_turn, "cone": cone, "give_up": 4.0, "interval": interval,
                               "min_dist": min_dist, "warp_dist": warp_dist}
                        s = score(row, seeds=seeds, nose_lead=nose_lead)
                        loss = sum(math.log(v["median"]) for v in s.values()) / len(s) + 0.05 * sum(v["misses"] for v in s.values()) / len(s)
                        rows.append((loss, row, s))
    rows.sort(key=lambda r: r[0])
    for loss, row, s in rows[:10]:
        print(f"{loss:.3f} {row}")
        print("    " + line("", s))


def score_orrery(row, seeds=8, intensities=(1, 2, 3, 4), dt=1 / 30, nose_lead=None):
    """Slingshot with the Orrery laid (orrery_port.layout): race seconds, prisms hit, moons hit, anchor presses."""
    import orrery_port as O
    out = {}
    for i in intensities:
        rs = []
        for s in range(seeds):
            c = course(i, 20260000 + 97 * s + i)
            rs.append(race(c, row, dt=dt, orrery=O.layout(c, i), nose_lead=nose_lead))
        out[i] = {"median": statistics.median(r["time"] if r["time"] else 300 + 10 * (16 - r["rings"]) for r in rs),
                  "finished": sum(1 for r in rs if r["time"]), "misses": statistics.mean(r["misses"] for r in rs),
                  "speed": statistics.mean(r["speed"] for r in rs), "ppm": statistics.mean(60 * r["presses"] / max(1.0, r["time"] or 300.0) for r in rs),
                  "timed": statistics.mean(r["timed"] / max(1, r["catches"]) for r in rs), "n": len(rs),
                  "hits": statistics.mean(r["hits"] for r in rs), "moon_hits": statistics.mean(r["moon_hits"] for r in rs),
                  "anchor": statistics.mean(r["anchor_presses"] for r in rs)}
    return out


def line_orrery(name, s):
    return f"{name:<30} " + " ".join(f"I{i} {v['median']:5.1f}s {v['finished']}/{v['n']} hit {v['hits']:4.1f} (moon {v['moon_hits']:3.1f}) "
                                      f"anchor {v['anchor']:4.1f} {100 * v['timed']:3.0f}%t" for i, v in s.items())


def grid_earned(seeds=4, nose_lead=None):
    rows = []
    for window_ai in (0, 120.0, 150.0):
        for min_turn in (7.84, 30.0):
            for press_share in (0.2, 0.4):
                for momentum_s in (2.5, 4.0):
                    row = dict(EARNED_ROW, warp_dist=0.0, min_turn=min_turn, press_share=press_share, momentum_s=momentum_s)
                    if window_ai: row["window_ai"] = window_ai
                    sc = score(row, seeds=seeds, nose_lead=nose_lead)
                    loss = sum(math.log(v["median"]) for v in sc.values()) / len(sc) + 0.05 * sum(v["misses"] for v in sc.values()) / len(sc)
                    rows.append((loss, {k: row[k] for k in ("min_turn", "press_share", "momentum_s")} | {"window_ai": window_ai}, sc))
    rows.sort(key=lambda r: r[0])
    for loss, row, sc in rows[:8]:
        print(f"{loss:.3f} {row}")
        print("    " + line("", sc))


def self_test():
    bad = []
    # the geometry: the circle stays clear of the repulsor, a press catches a straight pass at every squeeze
    if abs(orbit_radius(1.0) - 55.0) > 1e-6 or abs(orbit_radius(0.0) - 72.0) > 1e-6: bad.append(f"radius {orbit_radius(1.0)}, {orbit_radius(0.0)}")
    if abs(WARP_TOP - 2.2) > 1e-6: bad.append(f"warp top {WARP_TOP}")
    if abs(sweet_spot(90) - 1) > 1e-9 or sweet_spot(0) > 1e-9 or sweet_spot(180) > 1e-9: bad.append("sweet spot")
    # the course port against SLINGSHOT.md section 2's harness numbers: eight gates, the mouths, a lap near 3700 u
    for i, mouth in zip((1, 2, 3, 4), (48, 40, 32, 26)):
        g = course(i, 20260000 + i)
        lap = sum(norm(sub(g[(k + 1) % 8]["p"], g[k]["p"])) for k in range(8))
        if len(g) != 8 or abs(g[0]["r"] - mouth) > 1e-3 or not 3000 < lap < 4600: bad.append(f"course I{i}: {len(g)} gates, lap {lap:.0f}")
    # negative control: a hull that never presses cruises at 60 u/s, and pressing makes it faster
    wide = [{"p": [0.0, 0.0, 400.0 * (k + 1)], "a": [0.0, 0.0, 1.0], "r": 60.0} for k in range(8)]
    floor = race(wide, HULL_ROW, laps=1, warp=False)
    if not floor["time"] or abs(floor["speed"] - CRUISE) > 3: bad.append(f"the floor is not cruise: {floor}")
    # a press rule that needs a turn never fires dead ahead: that is the hole the warp press closes
    still = race(wide, VARIANT_ROW, laps=1)
    if still["presses"] != 0: bad.append(f"a straight course should not need a turn press: {still}")
    fast = race(wide, dict(VARIANT_ROW, warp_dist=220.0), laps=1)
    if not fast["time"] or fast["time"] >= floor["time"]: bad.append(f"pressing did not beat cruising: {fast} vs {floor}")
    # the nose lead is OFF by default: NoseLead() (gain 0) is the unset knob, and a gain changes a turning race (the knob
    # is live); on the straight course nothing turns, so the lead changes nothing there
    c = course(2, 20260000 + 2)
    today = race(c, ORBIT_ROW, dt=1 / 60)
    if race(c, ORBIT_ROW, dt=1 / 60, nose_lead=NoseLead()) != today: bad.append("NoseLead() (gain 0) is not the unset lead")
    if race(c, ORBIT_ROW, dt=1 / 60, nose_lead=2.5) == today: bad.append("the nose lead at 2.5 changed nothing (the knob is dead)")
    if race(wide, HULL_ROW, laps=1, warp=False, nose_lead=2.5) != floor: bad.append("the lead moved a straight cruise")
    # the pair (StoatSlingTests' pair tests, the same numbers): one hole swings as before; through the middle of two the
    # pulls cancel and the throw is the full forward push; off the middle it turns that way, with no flat band and no jump;
    # holes laid at different moments throw weaker and skewed; a hole collapses a little after its trigger is let go
    lt, rt, mid = pair_pass(right=False), pair_pass(left=False), pair_pass()
    if abs(lt["yaw"] + 52.5) > 1 or abs(rt["yaw"] - 52.5) > 1 or lt["push"] > 1e-3 or abs(lt["clock"] - 2.0) > 1e-3: bad.append(f"one hole: {lt} {rt}")
    if abs(pair_pass(right=False, stick_x=-1.0)["yaw"] + 90) > 1: bad.append("the stick no longer picks a single swing's angle")
    if abs(mid["yaw"]) > 0.05 or abs(mid["push"] - 1) > 0.02 or abs(mid["clock"] - 2.6) > 0.02: bad.append(f"the middle: {mid}")
    if abs(pair_pass(stick_x=1.0)["yaw"]) > 0.05: bad.append("the stick turned a pass through the middle")
    if not (-1.5 < pair_pass(-5.0)["yaw"] < 0 < pair_pass(5.0)["yaw"] < 1.5 and abs(pair_pass(12.0)["yaw"]) < 3
            and pair_pass(-20.0)["yaw"] < -10 and abs(abs(pair_pass(-5.0, straighten=0.0)["yaw"]) - 11.5) < 0.5): bad.append("the pair does not fly straight about the middle")
    sweep = [pair_pass(float(x)) for x in range(-16, 16)]
    if any(not 0 < b["yaw"] - a["yaw"] < 3 or abs(b["push"] - a["push"]) >= 0.1 for a, b in zip(sweep, sweep[1:])):
        bad.append("the pair is not continuous across the middle: " + " ".join(f"{s['yaw']:.1f}" for s in sweep))
    if not mid["push"] > pair_pass(4.0)["push"] > pair_pass(10.0)["push"]: bad.append("the push does not fall off the middle")
    late, later = pair_pass(right_lag=20.0), pair_pass(right_lag=40.0)
    if not (abs(late["yaw"]) < 4 and abs(later["yaw"]) < 6 and late["yaw"] < 0 < pair_pass(right_lag=-20.0)["yaw"]
            and abs(pair_pass(right_lag=20.0, straighten=0.0)["yaw"]) > 35 and later["push"] < late["push"] < mid["push"] - 0.2):
        bad.append(f"holes laid at different moments: {late} {later}")
    if abs(pair_straighten(0.25) - 0.45) > 1e-9 or pair_straighten(0.0) != 0 or pair_straighten(1.0, 0.0) != 0: bad.append("pair_straighten")
    if hole_collapses(True, 0, SWING_RELEASE, 2, SWING_LIFE, False) or hole_collapses(False, 0.2, SWING_RELEASE, 1, SWING_LIFE, False) \
            or not hole_collapses(False, SWING_RELEASE, SWING_RELEASE, 1, SWING_LIFE, False) or not hole_collapses(True, 0, SWING_RELEASE, SWING_LIFE, SWING_LIFE, False) \
            or hole_collapses(False, 5, SWING_RELEASE, 9, SWING_LIFE, True): bad.append("a hole's life")
    # the AI's pair (aiWarpPressesPair): a warp press on a straight lays both holes and is thrown from between them, faster
    swing_row = dict(SHIPPED_ROW, aimed=False, swing=True, rate=150.0, reach=55.0, swing_kick=0.0, warp_dist=220.0)
    one, two = race(wide, swing_row, laps=1), race(wide, dict(swing_row, warp_pair=True), laps=1)
    if one["pair_flings"] != 0 or two["pair_flings"] == 0 or not (two["time"] and one["time"] and two["time"] < one["time"]):
        bad.append(f"the AI's pair on a straight: one side {one}, both {two}")
    # steering at speed: 1 at cruise, the cruise rate in real time at steadiness 1, never under the floor, off at 0
    if steer_scale(1.0) != 1.0 or abs(steer_scale(2.5) - 0.4) > 1e-9 or steer_scale(2.5, 0.0) != 1.0 or steer_scale(9.0, 2.0) != STEER_FLOOR:
        bad.append("steer_scale")
    print("stoat_orbit_sim self-test:", "FAIL " + "; ".join(bad) if bad else "ok")
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", action="store_true"); ap.add_argument("--self-test", action="store_true"); ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--earned", action="store_true"); ap.add_argument("--grid-earned", action="store_true")
    ap.add_argument("--orrery", action="store_true"); ap.add_argument("--trampoline", action="store_true")
    ap.add_argument("--swing", action="store_true"); ap.add_argument("--swing-grid", action="store_true")
    ap.add_argument("--pair", action="store_true", help="the pass between two holes: the turn and the forward push by where you fly")
    ap.add_argument("--nose-lead", metavar="G[,EXTRA]", default=None,
                    help="the AI nose lead (AIPilot.NoseLeadGain, stated at the fleet lag; EXTRA = NoseLeadMaxExtraDegrees, 40): "
                         "every table row is printed again with the lead on; --grid / --grid-earned search with it on")
    a = ap.parse_args()
    if a.self_test: sys.exit(self_test())
    lead = NoseLead.from_cli(a.nose_lead)
    if a.grid: grid(nose_lead=lead); sys.exit(0)
    if a.grid_earned: grid_earned(nose_lead=lead); sys.exit(0)

    def put(name, scored, fmt=line):
        """Print a row (scored(nose_lead) -> score dict) and, with --nose-lead, the same row with the lead on."""
        s = scored(None); print(fmt(name, s))
        if lead is not None: print(fmt(f"  + nose lead {lead.gain:g}", scored(lead)))
        return s
    if a.pair:
        print(f"a pass at 150 u/s, LT's hole at (-35, 150), RT's at (+35, 150 + lag); swing clock 2.0; straighten {PAIR_STRAIGHTEN} (raw in brackets)")
        print(f"  LT alone: {pair_pass(right=False)['yaw']:+.1f} deg   RT alone: {pair_pass(left=False)['yaw']:+.1f} deg   clock 2.00")
        for lag in (0.0, 20.0, 40.0):
            print(f"  RT's hole laid {lag:.0f} u later:")
            for x in (-20, -15, -10, -5, -2, -1, 0, 1, 2, 5, 10, 15, 20):
                s = pair_pass(float(x), right_lag=lag)
                r = pair_pass(float(x), right_lag=lag, straighten=0.0)
                print(f"    x {x:+3d} u: turn {s['yaw']:+6.1f} deg ({r['yaw']:+6.1f})  cancelled {s['cancel']:4.0%}  forward push {s['push']:4.0%}  clock {s['clock']:.2f}")
        sys.exit(0)
    if a.swing:
        print(line("floor: no press, cruise only", score(HULL_ROW, seeds=a.seeds, warp=False)))
        print(line("the aimed exit (shipped 11-03)", score(SHIPPED_ROW, seeds=a.seeds, dt=1 / 60)))
        # the Slingshot copy's rows as Garrett's promotion wrote them for the trampoline (c39317a6b6)
        trained = dict(SHIPPED_ROW, aimed=False, swing=True, rate=150.0, reach=55.0, hold=0.012, min_turn=147.951, interval=2.896,
                       min_dist=13.329, warp_dist=310.106)
        print(line("SWING x the Slingshot copy's trained rows", score(trained, seeds=a.seeds, dt=1 / 60)), flush=True)
        print(line("ONE SLINGSHOT (no exit kick), trained rows", score(dict(trained, swing_kick=0.0), seeds=a.seeds, dt=1 / 60)), flush=True)
        print(line("ONE SLINGSHOT (no exit kick), hull rows", score(dict(SHIPPED_ROW, aimed=False, swing=True, rate=150.0, reach=55.0,
                                                                          min_turn=20.0, swing_kick=0.0), seeds=a.seeds, dt=1 / 60)), flush=True)
        print(line("SWING rate 150 reach 55, turn>=20, hold 1", score(dict(SHIPPED_ROW, aimed=False, swing=True, rate=150.0, reach=55.0,
                                                                           min_turn=20.0), seeds=a.seeds, dt=1 / 60)), flush=True)
        print(line("  if the AI were steadied too (steady 1), trained rows",
                   score(dict(trained, swing_kick=0.0, steady=STEER_STEADINESS), seeds=a.seeds, dt=1 / 60)), flush=True)
        print(line("  + the AI's pair on warp presses, trained rows", score(dict(trained, swing_kick=0.0, warp_pair=True), seeds=a.seeds, dt=1 / 60)), flush=True)
        if not a.swing_grid:
            sys.exit(0)
        for mt in (20.0, 35.0):
            for rate in (150.0, 200.0, 300.0):
                for reach in (55.0, 70.0):
                    row = dict(SHIPPED_ROW, aimed=False, swing=True, min_turn=mt, rate=rate, reach=reach)
                    print(line(f"SWING turn>={mt:.0f} rate {rate:.0f} reach {reach:.0f}", score(row, seeds=a.seeds, dt=1 / 60)), flush=True)
        sys.exit(0)
    if a.trampoline:
        put("floor: no press, cruise only", lambda nl: score(HULL_ROW, seeds=a.seeds, warp=False, nose_lead=nl))
        put("the aimed exit (shipped 11-03)", lambda nl: score(SHIPPED_ROW, seeds=a.seeds, dt=1 / 60, nose_lead=nl))
        for name, extra in (("TRAMP, laid on the straight line", {}), ("TRAMP, laid on the turning line", {"predict": True}),
                            ("TRAMP, straight line, AI aims at the flank", {"aim": True}),
                            ("TRAMP, turning line, AI aims at the flank", {"predict": True, "aim": True})):
            row = dict(SHIPPED_ROW, aimed=False, tramp=True, **extra)
            put(name, lambda nl, row=row: score(row, seeds=a.seeds, dt=1 / 60, nose_lead=nl))
        shipped = dict(SHIPPED_ROW, aimed=False, tramp=True, aim=True, aim_turn=True, turn_scale=55.0, min_turn=50.0)
        put("SHIPPED 11-07: the 30 u shell, x55, turn >= 50", lambda nl, row=shipped: score(row, seeds=a.seeds, dt=1 / 60, nose_lead=nl))
        for sc_ in (40.0, 55.0, 100.0, 160.0, 220.0):
            for mt in (20.0, 35.0, 50.0):
                row = dict(SHIPPED_ROW, aimed=False, tramp=True, aim=True, aim_turn=True, turn_scale=sc_, min_turn=mt)
                put(f"  aims for its turn, x{sc_:.0f}, turn >= {mt:.0f}", lambda nl, row=row: score(row, seeds=a.seeds, dt=1 / 60, nose_lead=nl))
        sys.exit(0)
    if a.orrery:
        print(line_orrery("no Orrery (the shipped AI)", score(SHIPPED_ROW, seeds=a.seeds) and score_orrery(SHIPPED_ROW, seeds=0) or {}) if False else "")
        put("Orrery, the shipped AI", lambda nl: score_orrery(SHIPPED_ROW, seeds=a.seeds, nose_lead=nl), line_orrery)
        for w in (15.0, 22.0, 30.0):
            put(f"Orrery, anchor window {w:.0f} u", lambda nl, w=w: score_orrery(dict(SHIPPED_ROW, anchor=w), seeds=a.seeds, nose_lead=nl), line_orrery)
        sys.exit(0)
    put("floor: no press, cruise only", lambda nl: score(HULL_ROW, seeds=a.seeds, warp=False, nose_lead=nl))
    put("hull's own AI row (30 deg, 3 s)", lambda nl: score(HULL_ROW, seeds=a.seeds, nose_lead=nl))
    put("the learned variant, no warp press", lambda nl: score(VARIANT_ROW, seeds=a.seeds, nose_lead=nl))
    tuned = put("SHIPPED: + warp press at 280 u", lambda nl: score(TUNED_ROW, seeds=a.seeds, dt=1 / 60, nose_lead=nl))
    print("  share of the race with a pair held:", {i: round(v["warped"], 2) for i, v in tuned.items()})
    orbit = put("SHIPPED 11-02: + inner orbit, spin side, steer out", lambda nl: score(ORBIT_ROW, seeds=a.seeds, dt=1 / 60, nose_lead=nl))
    put("Regatta at Time 10, the 11-02 orbit", lambda nl: score_regatta(dict(ORBIT_ROW, warp_top=5.6), dt=1 / 60, nose_lead=nl))
    if a.earned:
        for name, row in (("EARNED, the old AI (press spam)", EARNED_ROW), ("SHIPPED: EARNED, the window AI", SHIPPED_ROW)):
            put(name, lambda nl, row=row: score(row, seeds=a.seeds, dt=1 / 60, nose_lead=nl))
        put("Regatta Time 10, SHIPPED", lambda nl: score_regatta(dict(SHIPPED_ROW, warp_top=5.6), dt=1 / 60, nose_lead=nl))
