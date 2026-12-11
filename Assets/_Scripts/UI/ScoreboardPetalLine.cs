using CosmicShore.Core;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// The scoreboard's petal line (Loop Atlas P8 and breath hole 0): when a round lights a new petal of the hull's
    /// flower (<see cref="VesselFlower"/>), one line under the header says so, once - "Squirrel's Time petal is lit". So the
    /// breath between rounds shows progress the round really made before it offers the next step.
    ///
    /// <para>A copy of the board's mode line made in code, the way <see cref="ScoreboardBreath"/> copies Play again, so it
    /// wears the mode line's type and theme colour and no prefab carries a second label to keep in step. It sits centred on
    /// the header's bottom edge, in the gap between the header's rule and the pilot list. The words are authored on
    /// <c>Assets/Resources/BreathConfig.asset</c>; an empty line shows nothing.</para>
    /// </summary>
    public sealed class ScoreboardPetalLine : MonoBehaviour
    {
        TMP_Text _text;
        KitText _kitText;

        /// <summary>The line beside <paramref name="modeText"/>, made once and reused; null when there is no mode line.</summary>
        public static ScoreboardPetalLine Ensure(TMP_Text modeText)
        {
            if (!modeText || !modeText.transform.parent) return null;
            var host = modeText.transform.parent;
            var existing = host.GetComponentInChildren<ScoreboardPetalLine>(true);
            if (existing) return existing;

            var copy = Instantiate(modeText.gameObject, host);
            copy.name = "PetalLine";
            copy.transform.SetSiblingIndex(modeText.transform.GetSiblingIndex() + 1);

            // Centred on the header's bottom edge, the full width of the header.
            if (copy.transform is RectTransform rt)
            {
                rt.anchorMin = new Vector2(0f, 0f);
                rt.anchorMax = new Vector2(1f, 0f);
                rt.pivot = new Vector2(0.5f, 0.5f);
                rt.anchoredPosition = Vector2.zero;
                rt.sizeDelta = new Vector2(0f, ((RectTransform)modeText.transform).rect.height);
            }

            var line = copy.AddComponent<ScoreboardPetalLine>();
            line._text = copy.GetComponent<TMP_Text>();
            line._kitText = copy.GetComponent<KitText>();
            if (line._text) line._text.alignment = TextAlignmentOptions.Center;
            copy.SetActive(false);
            return line;
        }

        /// <summary>Says <paramref name="hull"/>'s <paramref name="petal"/> is lit; hides when the words are empty.</summary>
        public void Show(VesselClassType hull, ArcadeCategory petal)
        {
            var config = BreathConfigSO.Load();
            string name = config ? config.PetalName(petal) : string.Empty;
            if (!config || string.IsNullOrEmpty(config.PetalLitLine) || string.IsNullOrEmpty(name)) { Hide(); return; }

            string line = TemplateText.Fill(config.PetalLitLine,
                "vessel", PauseMenu.SpacedName(hull.ToString()), "petal", name);
            if (_kitText) _kitText.SetText(line);
            else if (_text) _text.text = line;
            gameObject.SetActive(true);
        }

        public void Hide() => gameObject.SetActive(false);
    }
}
