using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// One arcade game told in a glance: its picture, its name, its one short line, the hull it is flown in and the
    /// element it teaches (the five-petal flower). The Maelstrom window draws one per dealt game (the Rev 166 B board,
    /// through <see cref="MaelstromPoolEntry"/>) and the hub between rounds draws the next round with one (the Rev 165 D
    /// board, through <c>MaelstromSceneView</c>).
    ///
    /// <para>Every slot is optional: a slot that is not wired draws nothing, and a game that has no answer for a slot
    /// (no short line, several hulls, a Party game with no element) leaves it empty instead of guessing.</para>
    /// </summary>
    public class ArcadeGameBrief : MonoBehaviour
    {
        [Header("Picture")]
        [SerializeField, Tooltip("The game's card picture (SO_ArcadeGame.CardBackground), fitted to cover its slot.")]
        KitCoverImage art;

        [Header("Words")]
        [SerializeField, Tooltip("The game's DisplayName.")]
        TMP_Text nameText;

        [SerializeField, Tooltip("The game's one short line (SO_Game.ShortDescription). Empty shows nothing.")]
        TMP_Text shortText;

        [SerializeField, Tooltip("One line naming the hull and the element together.")]
        TMP_Text detailText;

        [SerializeField, Tooltip("The detail line. {hull} is the hull's name, {element} the element's. " +
                                 "Empty shows nothing.")]
        string detailLine = "{hull} · {element}";

        [SerializeField, Tooltip("The detail line for a game with no element (a Party game). {hull} is the hull's name.")]
        string detailNoElementLine = "{hull}";

        [Header("Hull")]
        [SerializeField, Tooltip("The hull the game is flown in (SO_Vessel.IconActive). Hidden when the game takes " +
                                 "several hulls.")]
        Image hullImage;

        [SerializeField, Tooltip("The hull's name on its own.")]
        TMP_Text hullText;

        [SerializeField, Tooltip("The hull's line. {hull} is the hull's name. Empty shows nothing.")]
        string hullLine = "{hull}";

        [SerializeField, Tooltip("What stands for the hull when the game takes more than one.")]
        string anyHullName = "Any vessel";

        [Header("Element")]
        [SerializeField, Tooltip("The element's five-petal flower, at the player's level for it on this hull. Hidden " +
                                 "for a game with no element.")]
        KitElementFlower flower;

        [SerializeField, Tooltip("The element's name on its own.")]
        TMP_Text elementText;

        [SerializeField, Tooltip("The element's line. {element} is the element's name. Empty shows nothing.")]
        string elementLine = "{element}";

        [SerializeField, Tooltip("The elements' names, in the Element enum's order after None: Charge, Mass, Space, Time.")]
        string[] elementNames = { "Charge", "Mass", "Space", "Time" };

        [SerializeField, Tooltip("Between the two names of a game that teaches two elements (Mass-Space).")]
        string elementJoin = "-";

        /// <summary>The game this brief shows, or null after <see cref="Clear"/>.</summary>
        public SO_ArcadeGame Game { get; private set; }

        /// <summary>Draw <paramref name="game"/>. A null game clears every slot.</summary>
        public void Show(SO_ArcadeGame game)
        {
            Game = game;
            if (!game)
            {
                Clear();
                return;
            }

            if (art)
            {
                art.SetSprite(game.CardBackground);
                if (art.Image) art.Image.enabled = game.CardBackground;
            }

            var vessel = SingleVessel(game);
            string hull = vessel
                ? string.IsNullOrEmpty(vessel.CardName) ? vessel.Class.ToString() : vessel.CardName
                : anyHullName;

            bool hasElement = ArcadeGridOrder.TryGenres(game.Mode, out var first, out var second)
                              && first != Element.None;
            string element = hasElement ? ElementName(first) : string.Empty;
            if (hasElement && second != Element.None && second != first)
                element += elementJoin + ElementName(second);

            if (nameText) nameText.text = game.DisplayName;
            if (shortText) shortText.text = game.ShortDescription;
            if (detailText)
                detailText.text = TemplateText.Fill(hasElement ? detailLine : detailNoElementLine,
                                                    "hull", hull, "element", element);
            if (hullText) hullText.text = TemplateText.Fill(hullLine, "hull", hull);
            if (elementText)
                elementText.text = hasElement ? TemplateText.Fill(elementLine, "element", element) : string.Empty;

            if (hullImage)
            {
                var sprite = vessel ? vessel.IconActive : null;
                hullImage.sprite = sprite;
                hullImage.enabled = sprite;
            }

            if (flower)
            {
                if (flower.gameObject.activeSelf != hasElement) flower.gameObject.SetActive(hasElement);
                if (hasElement)
                    flower.Set(first, vessel ? HangarUpgradeStore.GetLevel(vessel.Class, first)
                                             : HangarUpgradeStore.StartLevel);
            }
        }

        /// <summary>Empty every slot (no game to tell).</summary>
        public void Clear()
        {
            Game = null;
            if (art && art.Image) art.Image.enabled = false;
            if (nameText) nameText.text = string.Empty;
            if (shortText) shortText.text = string.Empty;
            if (detailText) detailText.text = string.Empty;
            if (hullText) hullText.text = string.Empty;
            if (elementText) elementText.text = string.Empty;
            if (hullImage) hullImage.enabled = false;
            if (flower && flower.gameObject.activeSelf) flower.gameObject.SetActive(false);
        }

        string ElementName(Element element)
        {
            int i = (int)element - 1;
            return elementNames != null && i >= 0 && i < elementNames.Length ? elementNames[i] : string.Empty;
        }

        /// <summary>The one hull a game is flown in, or null when it takes several (or none).</summary>
        static SO_Vessel SingleVessel(SO_ArcadeGame game)
        {
            if (game.Vessels == null) return null;
            SO_Vessel only = null;
            foreach (var vessel in game.Vessels)
            {
                if (!vessel) continue;
                if (only && only.Class != vessel.Class) return null;
                only = vessel;
            }
            return only;
        }
    }
}
