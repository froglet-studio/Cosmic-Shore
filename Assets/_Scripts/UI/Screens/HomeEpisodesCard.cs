using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// Home's Episodes card, the third docked card under the pilot chip (spec <c>Docs/UI/specs/episodes-window.md</c>): it
    /// says that episodes are coming, and its press opens the Episodes window (<see cref="EpisodesModal"/>). It folds and
    /// opens as the Tide and the quest chain do (<see cref="HomeDockCard"/>, on the same object); its words are
    /// <see cref="UpcomingEpisodesSO"/>'s. Hidden when there is nothing to announce (<see cref="EpisodesRules.ShowsCard"/>).
    /// </summary>
    [AddComponentMenu("Cosmic Shore/UI/Home Episodes Card")]
    public class HomeEpisodesCard : MonoBehaviour
    {
        [SerializeField] Button button;
        [SerializeField] CanvasGroup group;
        [SerializeField, Tooltip("The strip's one line.")]
        TMP_Text summaryText;
        [SerializeField, Tooltip("The line under it, shown while the card is open.")]
        TMP_Text lineText;
        [SerializeField] ScreenSwitcher screenSwitcher;

        void Start()
        {
            var data = UpcomingEpisodesSO.Load();
            bool shown = EpisodesRules.ShowsCard(data, WebToybox.IsBuild);
            KitVisibility.SetShown(group, shown);
            if (!shown) return;
            VoyageKit.Set(summaryText, data.CardSummary);
            VoyageKit.Set(lineText, data.CardLine);
            button.onClick.AddListener(Open);
        }

        void OnDestroy()
        {
            if (button) button.onClick.RemoveListener(Open);
        }

        void Open() => screenSwitcher.OpenModal(ScreenSwitcher.ModalWindows.EPISODES);
    }
}
