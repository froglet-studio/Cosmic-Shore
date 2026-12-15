// FrictionHunterTag.cs
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Empty marker component placed on Friction's hunter vessel prefab so impact
    /// effects (e.g. VesselLifeLossByHunterSkimmerEffectSO) can identify "this is a
    /// hunter" without coupling to Domain or VesselClassType, which can both change
    /// independently of hunter status. Also how the shared AI setup
    /// (ServerPlayerVesselInitializerWithAI.ConfigureAIPilotForMode) tells a hunter, which chases
    /// pilots, from a racer or an AI-held human hull, which collects crystals.
    /// </summary>
    public class FrictionHunterTag : MonoBehaviour
    {
    }
}
