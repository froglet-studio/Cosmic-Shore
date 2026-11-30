using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The crew's recommended swap on Your Ark (Frogma Rev 151 D, Docs/MENU_REDESIGN_B.md section 242): a ghost card in the
    /// gap beside the seats showing the vessel the crew would put in, the asked archetype it fills and the fit it adds,
    /// pressed to swap, with Keep under it; once swapped, Undo swap stands where the card stood. The page decides what to
    /// offer (<see cref="CosmicShore.Data.VoyageSwapAdvice"/>) and what the buttons do; this only draws.
    /// </summary>
    public sealed class VoyageSwapCard
    {
        // Rev 151 D, in the page's units: the card 200 x 250, Keep 270 under its top, Undo swap 210 under it.
        public const float Width = 200f, Height = 250f, KeepY = 270f, UndoY = 210f, ButtonHeight = 44f;

        readonly RectTransform _card, _keep, _undo;
        readonly VoyageSeats.HullView _hull;
        readonly TMP_Text _name, _gain, _swapIn;
        readonly Button _keepButton, _undoButton;

        public VoyageSwapCard(VoyageKit kit, RectTransform parent, float x, float y, string keep, string undo,
            Action onSwap, Action onKeep, Action onUndo)
        {
            _card = At("SwapCard", parent, x, y, Width, Height);
            // The ghost: a faint plate in a light line, the whole card the press.
            var (fill, _) = kit.Box(_card, VoyageKit.Fade(kit.Light, 0.05f), VoyageKit.Fade(kit.Light, 0.55f), hit: true);
            var press = _card.gameObject.AddComponent<Button>();
            press.targetGraphic = fill;
            press.transition = Selectable.Transition.None;
            press.onClick.AddListener(() => onSwap?.Invoke());

            // The vessel's render, faint (a vessel not yet in the seat).
            _hull = VoyageSeats.HullBox(At("Hull", _card, 20f, 22f, 160f, 120f));
            _name = Text(kit, "Name", 16f, 152f, 22f, 17, kit.Light);
            _gain = Text(kit, "Gain", 16f, 178f, 20f, 14, kit.Sub);
            _swapIn = Text(kit, "SwapIn", 16f, 204f, 22f, 14, kit.Light);

            _keep = At("Keep", parent, x, y + KeepY, Width, ButtonHeight);
            _keepButton = kit.Quiet(_keep, null, keep, onKeep, out var keepWords);
            keepWords.fontSize = 14;
            _undo = At("UndoSwap", parent, x, y + UndoY, Width, ButtonHeight);
            _undoButton = kit.Quiet(_undo, null, undo, onUndo, out var undoWords);
            undoWords.fontSize = 14;
            Hide();
        }

        public RectTransform Card => _card;
        public Button KeepButton => _keepButton;
        public Button UndoButton => _undoButton;
        /// <summary>True while the card or its Undo stands between the seats (the seats leave room for it).</summary>
        public bool Standing => _card.gameObject.activeSelf || _undo.gameObject.activeSelf;

        static RectTransform At(string name, RectTransform parent, float x, float y, float w, float h)
        {
            var rt = VoyageKit.Node(name, parent);
            VoyageKit.At(rt, x, y, w, h);
            return rt;
        }

        TMP_Text Text(VoyageKit kit, string name, float x, float y, float h, float size, Color color)
        {
            var t = kit.Text(At(name, _card, x, y, Width - 2f * x, h), size, color, TextAlignmentOptions.Left);
            VoyageKit.Stretch(t.rectTransform);
            t.overflowMode = TextOverflowModes.Ellipsis;
            return t;
        }

        /// <summary>Offer <paramref name="vessel"/>: its render, its name, what it fills and adds, and "Swap in"; Keep under it.</summary>
        public void Offer(VoyageSeats rules, Sprite hull, string vessel, string gain, string swapIn)
        {
            _card.gameObject.SetActive(true);
            _keep.gameObject.SetActive(true);
            _undo.gameObject.SetActive(false);
            rules.SetHull(_hull, hull);
            var faint = _hull.Image.color;
            faint.a = 0.6f;
            _hull.Image.color = faint;
            VoyageKit.Set(_name, vessel);
            VoyageKit.Set(_gain, gain);
            VoyageKit.Set(_swapIn, swapIn);
        }

        /// <summary>The swap is made: only Undo swap stands.</summary>
        public void Swapped()
        {
            _card.gameObject.SetActive(false);
            _keep.gameObject.SetActive(false);
            _undo.gameObject.SetActive(true);
        }

        public void Hide()
        {
            _card.gameObject.SetActive(false);
            _keep.gameObject.SetActive(false);
            _undo.gameObject.SetActive(false);
        }
    }
}
