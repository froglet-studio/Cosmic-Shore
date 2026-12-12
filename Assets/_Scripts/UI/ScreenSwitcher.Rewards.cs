using System.Collections;
using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Injectors;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>The reward popup's part of the switcher (Docs/MENU_REDESIGN_B.md section 264): building the popup and
    /// opening it whenever a deal waits in <see cref="RewardCardsQueue"/> and the menu is at rest.</summary>
    public partial class ScreenSwitcher
    {
        const float RewardCheckSeconds = 0.5f;

        RewardCardsModal _rewardCards;

        /// <summary>
        /// Shows each waiting deal (<see cref="RewardCardsQueue"/>) once the menu is Ready, the boot world's veil has lifted
        /// and nothing else holds the menu (<see cref="RewardCardsQueue.ShouldOpen"/>); deals that arrive while a window
        /// is open wait for it to close. Runs for the menu's life.
        /// </summary>
        private IEnumerator ShowRewardsWhenCalmCoroutine()
        {
            var wait = new WaitForSecondsRealtime(RewardCheckSeconds);
            var menu = FindAnyObjectByType<MainMenuController>();
            while (true)
            {
                yield return wait;
                if (!_rewardCards || !RewardCardsQueue.HasWaiting) continue;
                if (menu && menu.CurrentState != MainMenuState.Ready) continue;
                if (EnvironmentLoadVeil.IsCovering) continue;
                if (!RewardCardsQueue.ShouldOpen(RewardCardsQueue.HasWaiting,
                        guided: MenuGuide.IsActive || QuestArcadeConstraints.Active,
                        inFreestyle: InFreestyle,
                        windowOpen: HasActiveModal,
                        returningToCard: false))
                    continue;
                if (RewardCardsQueue.TryTake(out var deal))
                    _rewardCards.Show(deal);
            }
        }

        /// <summary>
        /// Where a reward's own button goes (Frogma Rev 190: the Welcome reward's Wear it opens Profile > Customize). The
        /// reward popup calls it as it closes.
        /// </summary>
        public void GoFromReward(RewardDealGoTo goTo)
        {
            if (goTo != RewardDealGoTo.ProfileCustomize) return;
            var profile = FindAnyObjectByType<ProfileColorSetsPanel>(FindObjectsInactive.Include);
            if (profile) profile.ShowCustomiseWhenOpen();
            OnClickProfileNav();
        }

        /// <summary>
        /// Builds the reward popup and starts showing waiting deals whenever the menu is at rest (the reward popup,
        /// Docs/MENU_REDESIGN_B.md section 264, Frogma Rev 169 C and Rev 173; Shombith, 2026-12-08). Kept here so
        /// ScreenSwitcher.cs grows by one call.
        /// </summary>
        private void EnsureRewardCardsModal()
        {
            BuildRewardCardsModal();
            if (_rewardCards) StartCoroutine(ShowRewardsWhenCalmCoroutine());
            // The welcome reward (Frogma Rev 186): once ever, at the menu's first calm moment. On a new account that is
            // after the guided path, which no popup may cover.
            GenericRewards.Earn(GenericRewardKind.Welcome);
        }

        /// <summary>
        /// Builds the reward popup (<see cref="RewardCardsModal"/>) beside the What's new window when the scene has none,
        /// with the Voyage window's kit, as <see cref="EnsureWhatsNewModal"/> does. Stands down when a REWARDS modal is
        /// already registered, or when Resources holds no reward words.
        /// </summary>
        private void BuildRewardCardsModal()
        {
            if (WebToybox.IsBuild) return;
            Modals ??= new List<ModalWindowManager>();
            foreach (var authored in Modals)
                if (authored != null && authored.ModalType == ModalWindows.REWARDS)
                {
                    _rewardCards = authored as RewardCardsModal;
                    return;
                }

            var words = RewardCardsSO.Load();
            var style = VoyageBoardStyleSO.Load();
            var lines = VoyageContentSO.Load() is { } content ? content.Lines : null;
            if (!words || !style)
            {
                CSDebug.LogWarning($"[ScreenSwitcher] No reward words at Resources/{RewardCardsSO.ResourcePath} or no " +
                                   "voyage board style; rewards wait unshown.");
                return;
            }
            var mission = FindModal(ModalWindows.MISSION);
            var view = mission ? mission.GetComponentInChildren<VoyageJobsView>(true) : null;

            // In the Voyage window's layer, last in it, so it draws over every window.
            Transform parent = mission ? mission.transform.parent : _canvasRect;
            var go = new GameObject("RewardCardsWindow", typeof(RectTransform));
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = rt.offsetMax = Vector2.zero;
            rt.SetAsLastSibling();
            var modal = go.AddComponent<RewardCardsModal>();
            // Hidden from the first frame; the window's own Start keeps it so until it is opened.
            var group = go.GetComponent<CanvasGroup>();
            group.alpha = 0f;
            group.interactable = false;
            group.blocksRaycasts = false;
            modal.Setup(new VoyageKit(style, lines, view ? view.FontTemplate : null), words);
            if (_container != null)
                GameObjectInjector.InjectRecursive(go, _container);
            modal.ModalType = ModalWindows.REWARDS;
            modal.AttachScreenSwitcher(this);
            Modals.Add(modal);
            _rewardCards = modal;
        }
    }
}
