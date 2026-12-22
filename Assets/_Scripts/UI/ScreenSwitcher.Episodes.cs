using System.Collections.Generic;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Reflex.Injectors;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>The Episodes window's part of the switcher (spec <c>Docs/UI/specs/episodes-window.md</c>).</summary>
    public partial class ScreenSwitcher
    {
        /// <summary>
        /// Builds the Episodes window (<see cref="EpisodesModal"/>) with the Voyage window's kit, as
        /// <see cref="EnsureWhatsNewModal"/> builds its own. It stands down where Home carries no Episodes card
        /// (<see cref="EpisodesRules.ShowsCard"/>) and when an EPISODES modal is already registered.
        /// </summary>
        private void EnsureEpisodesModal()
        {
            var data = UpcomingEpisodesSO.Load();
            if (!EpisodesRules.ShowsCard(data, WebToybox.IsBuild)) return;
            Modals ??= new List<ModalWindowManager>();
            foreach (var authored in Modals)
                if (authored != null && authored.ModalType == ModalWindows.EPISODES)
                    return;

            var style = VoyageBoardStyleSO.Load();
            if (!style)
            {
                CSDebug.LogWarning("[ScreenSwitcher] No voyage board style, so Home's Episodes card opens nothing.");
                return;
            }
            var mission = FindModal(ModalWindows.MISSION);
            var view = mission ? mission.GetComponentInChildren<VoyageJobsView>(true) : null;

            var go = new GameObject("EpisodesWindow", typeof(RectTransform));
            var rt = (RectTransform)go.transform;
            rt.SetParent(mission ? mission.transform.parent : _canvasRect, false);
            VoyageKit.Stretch(rt);
            rt.SetAsLastSibling();
            var modal = go.AddComponent<EpisodesModal>();
            // Hidden from the first frame; the window's own Start keeps it so until it is opened.
            var group = go.GetComponent<CanvasGroup>();
            group.alpha = 0f;
            group.interactable = false;
            group.blocksRaycasts = false;
            var lines = VoyageContentSO.Load() is { } content ? content.Lines : null;
            modal.Setup(new VoyageKit(style, lines, view ? view.FontTemplate : null), data);
            if (_container != null)
                GameObjectInjector.InjectRecursive(go, _container);
            modal.ModalType = ModalWindows.EPISODES;
            modal.AttachScreenSwitcher(this);
            Modals.Add(modal);
        }
    }
}
