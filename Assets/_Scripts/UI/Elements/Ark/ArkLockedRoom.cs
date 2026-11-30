using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// A tab of the Ark that opens on its room, veiled, with one line and nothing to press (Shombith, 2026-11-29, Round 2:
    /// ARTIFACTS "The vault opens later" and DECOR "The window room opens later"; Docs/MENU_REDESIGN_B.md section 247).
    /// It names the room the Ark's picture shows behind the tab (<see cref="ElementalConverterView"/> reads it); the words are
    /// the page's own authored text. Opening the room for real is giving the tab its page back
    /// (<c>Tools/Build/author_menu_ark.py</c>, LOCKED_ROOMS).
    /// </summary>
    public sealed class ArkLockedRoom : MonoBehaviour, IArkTabPage
    {
        [Tooltip("The room of the Ark shown behind this tab (its still in ArkBackdropConfig).")]
        [SerializeField] private ArkRoom room = ArkRoom.Artifacts;

        public ArkRoom Room => room;

        public void SetPageShown(bool shown) { }
    }
}
