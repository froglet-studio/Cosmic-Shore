using System;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// How the Friction hunters pursue (<see cref="FrictionHunterPilot"/>, FRICTION_HUNTER_AI.md). Authored on
    /// <see cref="FrictionController"/>; the per-intensity tables are read at the match's intensity, I1 first.
    /// The hunters' own COUNT and SKILL by intensity stay on <c>FrictionHunterVesselInitializer</c>; these are the
    /// pursuit's numbers. Hand-set from the Riposte duelist's measured shape, not searched: a search is a proposal
    /// to the AI plan's owner (<c>Docs/AI_SYSTEM/AI_PLAN.md</c>).
    /// </summary>
    [Serializable]
    public sealed class FrictionHunterTuning
    {
        [Header("Master switch")]
        [Tooltip("Off hands the hunters back to the platform autopilot exactly as they flew before this pilot " +
                 "existed (it aims at the prey's current position at the skill's throttle).")]
        public bool useHunterPilot = true;

        [Header("By intensity (I1, I2, I3, I4)")]
        [Tooltip("The least throttle a hunter flies. The platform's skill throttle (0.6 at skill 0) holds a 50 u/s " +
                 "Rhino at 30 u/s, slower than a cruising Squirrel, so a hunter at skill 0 could never close.")]
        public float[] throttleFloor = { 0.9f, 1f, 1f, 1f };

        [Tooltip("The most seconds of lead a hunter aims ahead of its prey (the prey's course x speed x this).")]
        public float[] maxLeadSeconds = { 0.6f, 1f, 1.4f, 1.8f };

        [Tooltip("Units a chase runs on past the prey, so the hull passes THROUGH it instead of braking short.")]
        public float[] overshoot = { 90f, 130f, 170f, 210f };

        [Tooltip("Units a hunter runs straight on after a miss, giving the ramp room to wind up again.")]
        public float[] runOutDistance = { 140f, 180f, 220f, 260f };

        [Tooltip("Units a hunter's aim is thrown off a Squirrel's line at random (a pilot that always aims dead " +
                 "centre is as easy to jink as a pilot that never does). 0 = dead on.")]
        public float[] missRadius = { 24f, 14f, 6f, 0f };

        [Header("Prey")]
        [Tooltip("Off: the pack hunts the people, and turns on the AI racers only once no person is left alive. " +
                 "On: racers are prey like people, so the pack spreads over them too and fewer hunters come for " +
                 "the players.")]
        public bool chaseRacers = false;

        [Header("Harassment (the pack)")]
        [Tooltip("Extra lead each later hunter on the same prey flies, as a fraction of the trailer's: the second " +
                 "hunter leads 1 + this, the third 1 + 2x this. They cut the prey off instead of following it.")]
        public float flankLeadStep = 0.5f;

        [Tooltip("Units a later hunter's aim is held to the side of the prey's course, alternating sides, further " +
                 "out each time, so a prey that jinks from one hunter meets the next.")]
        public float flankRadius = 45f;

        [Tooltip("Cost multiplier on a prey other hunters are already chasing, per hunter. Above 0 the pack " +
                 "spreads across the party; 0 piles every hunter onto the nearest one.")]
        public float crowdPenalty = 0.6f;

        [Header("Catching")]
        [Tooltip("Seconds after a catch during which that prey cannot lose another life. A catch is now the " +
                 "Rhino's scored gore, so this window belongs to the gore reporter, not to Friction: keep it " +
                 "equal to VesselCombatHitByGore.sameVictimCooldownSeconds (1.4). Too SHORT and the pack " +
                 "stops spreading (it crowds a prey it cannot hurt); too LONG and it gives up on a prey that " +
                 "is catchable again.")]
        public float preyInvulnerableSeconds = 1.4f;

        [Tooltip("Cost multiplier on a prey inside that window: a touch on it costs it nothing, so a hunter that " +
                 "has another rival to chase takes that one. With no other it stays on it and keeps the pressure.")]
        public float recoveringPenalty = 3f;

        [Tooltip("A chase is spent when its prey is behind the nose inside this many units.")]
        public float passRadius = 90f;

        [Tooltip("A chase whose clock ran out counts as a miss (and gives way to a run-out) only when the prey is " +
                 "within this many units. Farther out the hunter has not got there yet, so the chase goes on.")]
        public float closeRange = 400f;

        [Tooltip("A run-out is arrived when its end is this close.")]
        public float arriveRadius = 40f;

        [Tooltip("Seconds either leg runs before it gives way to the other.")]
        public float legSeconds = 5f;

        [Tooltip("Seconds between a hunter's choices of prey.")]
        public float retargetSeconds = 0.35f;

        [Tooltip("The hunter's speed when working out the lead, if it is slower (a hunter winding up from rest " +
                 "would otherwise lead by minutes). A Rhino's empty-tank ramp tops out at 125 u/s.")]
        public float minLeadSpeed = 90f;

        [Tooltip("A run-out is kept inside a ball this radius around the prey the hunter was chasing, so it never " +
                 "drags the hunter away from a Squirrel that has flown far from the world origin.")]
        public float arenaRadius = 1000f;
    }
}
