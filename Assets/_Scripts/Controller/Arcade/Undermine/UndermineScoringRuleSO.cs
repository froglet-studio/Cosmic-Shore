using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Undermine scoring - Treeline's rule unchanged (<see cref="TreelineScoringRuleSO"/>): a TIMED round, highest wins,
    /// on the Mass-Space VOLUME BOOKS (<see cref="VolumeLedger"/>, Garrett 2026-11-18). A pilot's score is VC, the
    /// volume they added to their own domain (trail, exit portals, plates and rival prisms a soliton stole), plus VD,
    /// the volume they took from the other domains (rival prisms their fired prisms broke, or their soliton stole). A
    /// team's score is its pilots' added.
    ///
    /// <para>The second mode on the books rule, so it is the same class: the fold, the results and the reveal are
    /// Treeline's, and only the authored words on the asset are Undermine's. A plate broken while still neutral is on
    /// nobody's books (it was nobody's volume); it scores when a soliton steals it or fires it into a rival.</para>
    /// </summary>
    [CreateAssetMenu(menuName = "ScriptableObjects/Scoring Rules/Undermine", fileName = "UndermineScoringRule")]
    public class UndermineScoringRuleSO : TreelineScoringRuleSO
    {
    }
}
