using CosmicShore.Editor.Froglet;
using CosmicShore.ScriptableObjects;
using CosmicShore.UI;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Shows every generic reward (Frogma Rev 186, Docs/UI/specs/rev186-generic-rewards.md) in Play Mode, one popup per
    /// reward with its own header, as authored on <c>Assets/Resources/GenericRewards.asset</c>. Ignores the asset's Live
    /// switch and what was already earned; records nothing, grants nothing, writes no asset.
    /// </summary>
    public static class GenericRewardsPreviewTool
    {
        [MenuItem("FrogletTools/Interface/Preview Generic Rewards", false, 241)]
        [FrogletTool(FrogletToolCategory.Interface, Importance = 2,
            Description = "In Play Mode on the menu, deals each generic reward (welcome, training, first win, on a roll, ladder step, unbroken) into the reward popup.",
            DocPath = "Docs/UI/specs/rev186-generic-rewards.md")]
        public static void Preview()
        {
            var words = GenericRewardsSO.Load();
            if (!words || words.Rewards.Count == 0)
            {
                Debug.LogWarning($"[GenericRewardsPreview] No generic rewards at Resources/{GenericRewardsSO.ResourcePath}.");
                return;
            }
            foreach (var entry in words.Rewards)
                if (entry is { Cards: { Count: > 0 } })
                    RewardCardsQueue.Enqueue(GenericRewards.DealOf(entry, entry.Kind.ToString()), ownHeader: true);
        }

        [MenuItem("FrogletTools/Interface/Preview Generic Rewards", true)]
        static bool CanPreview() => EditorApplication.isPlaying;
    }
}
