using System.Collections.Generic;
using CosmicShore.Editor.Froglet;
using CosmicShore.Titles;
using UnityEditor;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Gives the local player a sample set of held titles in Play Mode, as if the server's TITLE_DATA had answered,
    /// so every title screen (Home chip, Profile Customize and Record, Friends, the match intro and scoreboard cards)
    /// can be looked at before the backend script is deployed. Held in memory only: writes no asset, saves nothing,
    /// and is gone when Play Mode ends. Docs/Titles/UNITY_API.md.
    /// </summary>
    public static class TitleSamplePreviewTool
    {
        [MenuItem("FrogletTools/Interface/Preview Sample Titles", false, 242)]
        [FrogletTool(FrogletToolCategory.Interface, Importance = 2,
            Description = "In Play Mode, holds a sample set of titles (one per rarity and more) for the local player, so the title card screens show without the backend.",
            DocPath = "Docs/Titles/UNITY_API.md")]
        public static void Preview()
        {
            var catalog = TitleCatalogSO.Load();
            if (!catalog)
            {
                Debug.LogWarning($"[TitleSamplePreview] No title catalog at Resources/{TitleCatalogSO.ResourcePath}.");
                return;
            }

            var data = new TitleData
            {
                titles = new List<TitleCount>
                {
                    new() { key = "mvp", count = 60 },
                    new() { key = "jouster", count = 15 },
                    new() { key = "drifter", count = 12 },
                    new() { key = "magpie", count = 3 },
                    new() { key = "scenic", count = 2 },
                    new() { key = "wingman", count = 11, unbroken = true },
                },
                runKey = "jouster",
                runLength = 2,
            };

            var earned = new List<TitleRef>();
            AddLadder(catalog, earned, "joust", TitleRarity.Legendary);
            AddLadder(catalog, earned, "crystals", TitleRarity.Epic);
            AddLadder(catalog, earned, "mvps", TitleRarity.Rare);
            foreach (var count in data.titles)
                if (TitleProgress.TryMatchRarity(count.count, count.unbroken, catalog.RareAt, catalog.EpicAt,
                        out var rarity) && catalog.Has(count.key))
                    earned.Add(new TitleRef(count.key, rarity));

            if (catalog.TryGetGift("welcome", out var welcome)) earned.Add(new TitleRef(welcome.Key, welcome.Rarity));

            TitleDataService.SetForTests(data, earned);
        }

        static void AddLadder(TitleCatalogSO catalog, List<TitleRef> earned, string ladder, TitleRarity rarity)
        {
            var key = TitleCatalogSO.LadderPrefix + ladder;
            if (catalog.Has(key)) earned.Add(new TitleRef(key, rarity));
        }

        [MenuItem("FrogletTools/Interface/Preview Sample Titles", true)]
        static bool CanPreview() => EditorApplication.isPlaying;
    }
}
