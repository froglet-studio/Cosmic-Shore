using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Friction hunters' plan, as pure functions (FRICTION_HUNTER_AI.md; held by <c>FrictionPursuitTests</c>).
    /// A Rhino's speed is a ramp that only winds up on a straight line and cannot turn tight once it has, so a
    /// hunter that steers at where its prey IS flies a tail chase it never closes (the stock autopilot's whole
    /// repertoire). The hunter instead flies two kinds of straight leg, the shape Riposte's duelist measured:
    /// <list type="bullet">
    /// <item><b>Chase</b>: through the prey's led position and on past it, so the hull passes THROUGH the prey
    /// (a hunter's contact is the catch) instead of braking short.</item>
    /// <item><b>Extend</b>: straight on after a miss, to give the ramp room to wind up for the next pass.</item>
    /// </list>
    /// Harassment is the pack's slots: the first hunter on a prey trails it, each later one leads it further and
    /// from the side, so a prey that jinks away from one hunter flies into the next.
    /// </summary>
    public static class FrictionPursuit
    {
        public enum Leg
        {
            Chase = 0,
            Extend = 1,
        }

        /// <summary>
        /// The leg after this one. <paramref name="passed"/>: the chase went by its prey. <paramref name="arrived"/>:
        /// the run-out reached its end. <paramref name="timedOut"/>: the leg ran its time. With no prey the hunter
        /// stays on Chase, which then steers at the arena centre.
        /// </summary>
        public static Leg Next(Leg leg, bool hasPrey, bool passed, bool arrived, bool timedOut)
        {
            switch (leg)
            {
                case Leg.Chase:
                    return hasPrey && (passed || timedOut) ? Leg.Extend : Leg.Chase;
                default:
                    return arrived || timedOut || !hasPrey ? Leg.Chase : Leg.Extend;
            }
        }

        /// <summary>
        /// True when a chase is spent: the prey is behind the nose and inside <paramref name="passRadius"/>.
        /// (Unlike a sword, a Rhino's hit does not need it to be the faster hull, so there is no knot test.)
        /// </summary>
        public static bool Passed(Vector3 self, Vector3 forward, Vector3 prey, float passRadius)
        {
            Vector3 to = prey - self;
            return to.sqrMagnitude <= passRadius * passRadius && Vector3.Dot(forward, to) < 0f;
        }

        /// <summary>
        /// Whether a live non-hunter is in the pack's prey pool. A person always is. An AI racer is only when
        /// <paramref name="chaseRacers"/> is on or no person is left alive, so the pack hunts the players and does
        /// not spread itself over the AI Squirrels flying beside them.
        /// </summary>
        public static bool InPreyPool(bool isPerson, bool anyPersonLive, bool chaseRacers) =>
            isPerson || chaseRacers || !anyPersonLive;

        /// <summary>
        /// A chase whose clock ran out counts as a MISS only when it is already close to its prey
        /// (<paramref name="distanceToPrey"/> within <paramref name="closeRange"/>). A hunter still hundreds of units
        /// out has not missed anything: it has not got there yet, so its clock restarts and the chase goes on. Without
        /// this every 5 s of a long chase turned into a run-out and the hunter never closed on a prey that was racing away.
        /// </summary>
        public static bool MissedChase(bool clockRanOut, float distanceToPrey, float closeRange) =>
            clockRanOut && distanceToPrey <= closeRange;

        /// <summary>
        /// The end of a run-out: <paramref name="distance"/> straight ahead of the hunter, kept inside a ball of
        /// <paramref name="ballRadius"/> round the PREY it was chasing, so a run-out never drags a hunter away from a
        /// Squirrel that has flown far from the world origin.
        /// </summary>
        public static Vector3 RunOutPoint(Vector3 self, Vector3 forward, float distance, Vector3 prey, float ballRadius) =>
            RiposteDuel.ExtendPoint(self, forward, distance, prey, ballRadius);

        /// <summary>
        /// Where the prey will be when the hunter arrives. The flight time is the distance over the hunter's speed
        /// (never under <paramref name="minSpeed"/>: a hunter winding up from rest would otherwise lead by minutes),
        /// capped at <paramref name="maxLeadSeconds"/>, and solved twice so the prey's own motion during the lead is
        /// counted. <paramref name="leadScale"/> stretches the lead (a flanker leads further than a trailer).
        /// </summary>
        public static Vector3 InterceptPoint(Vector3 self, float selfSpeed, Vector3 prey, Vector3 preyVelocity,
                                             float maxLeadSeconds, float minSpeed, float leadScale = 1f)
        {
            float speed = Mathf.Max(Mathf.Max(selfSpeed, minSpeed), 1f);
            float cap = Mathf.Max(0f, maxLeadSeconds);
            Vector3 aim = prey;
            for (int i = 0; i < 2; i++)
            {
                float t = Mathf.Min(cap, (aim - self).magnitude / speed);
                aim = prey + preyVelocity * (t * Mathf.Max(0f, leadScale));
            }
            return aim;
        }

        /// <summary>Where a chase steers: through <paramref name="aim"/> and <paramref name="overshoot"/> on past it.</summary>
        public static Vector3 ThroughPoint(Vector3 self, Vector3 aim, float overshoot)
        {
            Vector3 run = aim - self;
            return run.sqrMagnitude > 1e-4f ? aim + run.normalized * overshoot : aim;
        }

        /// <summary>
        /// The sideways shift of a flanker's aim, perpendicular to the prey's course: slot 0 (the trailer) none, then
        /// alternating sides, a little further out each time. A prey standing still has no course, so it gets none.
        /// </summary>
        public static Vector3 FlankOffset(Vector3 preyCourse, int slot, float flankRadius)
        {
            if (slot <= 0 || flankRadius <= 0f || preyCourse.sqrMagnitude < 1e-4f) return Vector3.zero;
            Vector3 course = preyCourse.normalized;
            Vector3 side = Vector3.Cross(course, Mathf.Abs(course.y) < 0.9f ? Vector3.up : Vector3.right).normalized;
            float sign = slot % 2 == 1 ? 1f : -1f;
            return side * (sign * flankRadius * ((slot + 1) / 2));
        }

        /// <summary>How much further a slot leads than the trailer: 1 for slot 0, then <paramref name="step"/> more each.</summary>
        public static float LeadScale(int slot, float step) => 1f + Mathf.Max(0, slot) * Mathf.Max(0f, step);

        /// <summary>
        /// What choosing a prey costs; the hunter takes the cheapest. Near and ahead is cheap; a prey that was just
        /// caught (<paramref name="recovering"/>: its life-loss window is open and a touch costs it nothing) is
        /// expensive, so the hunter turns to a rival the touch still counts on; a prey other hunters are already on
        /// costs more per hunter, so the pack spreads over the party instead of piling onto one.
        /// </summary>
        public static float PreyCost(float distance, float bearingDegrees, bool recovering, int huntersAlready,
                                     float recoveringPenalty, float crowdPenalty)
        {
            float cost = Mathf.Max(0f, distance) * (1f + Mathf.Clamp(bearingDegrees, 0f, 180f) / 180f);
            if (recovering) cost *= Mathf.Max(1f, recoveringPenalty);
            return cost * (1f + Mathf.Max(0, huntersAlready) * Mathf.Max(0f, crowdPenalty));
        }

        /// <summary>The value at 1-based <paramref name="rung"/> of a per-intensity table, clamped to its ends; 0 for an empty one.</summary>
        public static float Rung(float[] table, int rung) =>
            table == null || table.Length == 0 ? 0f : table[Mathf.Clamp(rung - 1, 0, table.Length - 1)];
    }
}
