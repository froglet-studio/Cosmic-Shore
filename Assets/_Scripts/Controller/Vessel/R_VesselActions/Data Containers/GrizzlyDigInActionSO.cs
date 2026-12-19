using CosmicShore.Data;
using CosmicShore.Gameplay;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Grizzly Stop — Dig In (Button1). See GRIZZLY_DIG_IN.md.
    /// Halt movement to dig in and BRACE: while planted the Grizzly fills faster, energy and cannon alike.
    ///
    /// <para><b>Time is how fast it refills</b> (2026-12-11, canon finding tempo-leaks: a faster refill is a rate,
    /// Time's verb, so the dial moved from Charge to Time with its numbers kept). One dial, <see cref="dugInFill"/>:
    /// x2 at rest -> x5 at Time 10, half strength at -5. It multiplies the energy regeneration (and the retired charged
    /// cannon's charge rate) while dug in: dig in, refill, rush out - and Time also refills a spent Rush faster.</para>
    ///
    /// <para><b>Charge is how hard it bombards</b> (2026-12-11): a trigger bomb fired while dug in blasts wider, x1 at
    /// rest -> x1.5 at Charge 10 (<see cref="GrizzlyTriggerBombConfigSO.DugInBlastFor"/>). Charge 5 = Battle Sight.</para>
    /// </summary>
    [CreateAssetMenu(fileName = "GrizzlyDigInAction", menuName = "ScriptableObjects/Vessel Actions/Grizzly Dig In")]
    public class GrizzlyDigInActionSO : ShipActionSO
    {
        [SerializeField, Tooltip("Index of the Grizzly's single Energy resource.")]
        int energyIndex = 0;
        [SerializeField, Tooltip("TIME: how much faster a dug-in Grizzly fills - energy regeneration and the charged " +
                                 "cannon's wind-up alike (x2 at rest -> x5 at level 10, x1 at level -5). A refill rate is " +
                                 "Time's verb (canon finding tempo-leaks, 2026-12-11); Charge's reading on Dig In is the " +
                                 "dug-in bomb blast (GrizzlyTriggerBombConfigSO.dugInBlast).")]
        ElementalFloat dugInFill = ElementalFloat.Multiplier(2f, 5f, Element.Time, 1f);

        public int EnergyIndex => energyIndex;

        /// <summary>The dug-in fill multiplier for this vessel's live Time level (never below 1).</summary>
        public float FillFor(IVesselStatus status) => Mathf.Max(1f, dugInFill.EvaluateLive(status));

        public override void StartAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
            => execs?.Get<GrizzlyDigInActionExecutor>()?.Toggle(this, vesselStatus);

        public override void StopAction(ActionExecutorRegistry execs, IVesselStatus vesselStatus)
        {
            // NO-OP for toggle
        }
    }
}
