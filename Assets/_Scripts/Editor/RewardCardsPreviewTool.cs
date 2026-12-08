using CosmicShore.Editor.Froglet;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Shows the reward popup (Frogma Rev 173, Docs/MENU_REDESIGN_B.md section 264.1) in Play Mode with the preview deal
    /// authored on <c>Assets/Resources/RewardCards.asset</c>: it queues the deal, and the menu opens the popup once it is
    /// at rest. Writes no asset; grants nothing.
    /// </summary>
    public static class RewardCardsPreviewTool
    {
        [MenuItem("FrogletTools/Interface/Preview Reward Cards", false, 240)]
        [FrogletTool(FrogletToolCategory.Interface, Importance = 2,
            Description = "In Play Mode on the menu, deals the preview rewards (one card per rarity) into the reward popup.",
            DocPath = "Docs/UI/specs/rev173-reward-cards.md")]
        public static void Preview()
        {
            var words = RewardCardsSO.Load();
            if (!words || words.Preview.Count == 0)
            {
                Debug.LogWarning($"[RewardCardsPreview] No preview deal at Resources/{RewardCardsSO.ResourcePath}.");
                return;
            }
            RewardCardsQueue.Enqueue(new RewardDeal(words.PreviewKicker, words.PreviewResult, words.Preview));
        }

        [MenuItem("FrogletTools/Interface/Preview Reward Cards", true)]
        static bool CanPreview() => EditorApplication.isPlaying;
    }
}
