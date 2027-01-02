using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The nucleus shows who holds the cell and when it is in a Frenzy, under a mode's rule set
    /// (<see cref="CosmicShore.Utility.CellRuleSetSO.ShowControlAndFrenzy"/>; Garrett, 2026-12-01):
    /// <list type="bullet">
    /// <item>held: the claimant's domain colour (<see cref="Cell.TryGetNucleusClaim"/>), from the worn colour set;</item>
    /// <item>Frenzy: the colour set's danger colour (Fire), pulsing so it reads in every colour set;</item>
    /// <item>unclaimed, or no rule set: the nucleus's authored colours (white where the nucleus is the
    /// goal, <see cref="Cell.ShowControlAsGoal"/>).</item>
    /// </list>
    /// Every colour is a hue from the worn <see cref="SO_ColorSet"/> at the authored cage's own brightness and alpha, so the
    /// nucleus glows as it was authored to and only its hue says who holds it. It recolours DRAWS through property blocks
    /// (the cage's material is shared), never the asset, and eases between colours. Idle and settled, it samples four
    /// times a second and writes nothing. A <see cref="CellVisualTint"/> (Tandava) owns the same properties, so this
    /// stands down on a cell that has one. A mode with no rule set can turn it on for one cell (<see cref="Cell.ShowControl"/>,
    /// the Ark escort's worlds: no Frenzy pulse there), and a won claim flares it (<see cref="Flare"/>).
    /// </summary>
    public sealed class NucleusControlTint : MonoBehaviour
    {
        static readonly int EdgeColorId = Shader.PropertyToID("_Edge_Color");
        static readonly int StraightColorId = Shader.PropertyToID("_Straight_Color");
        static readonly int CentreId = Shader.PropertyToID("_mutonPosition");
        const float SampleSeconds = 0.25f;

        Cell _cell;
        Renderer[] _renderers;
        MaterialPropertyBlock _block;
        Color _baseEdge = Color.white, _baseStraight = Color.white;
        bool _hasBase, _overriding;

        // The hue shown and the one eased toward; alpha is the blend from the authored colours (0) to the hue (1).
        Color _from, _to, _shown;
        Color _targetKey;          // the last target asked for (alpha 0: the authored colours)
        float _easeStart = -1f;
        bool _frenzy, _active;
        float _nextSampleAt;
        float _flareStart = -1f, _flareSeconds, _flareGain;

        float _heldGain = 1f;

        /// <summary>
        /// Glow <paramref name="gain"/> times brighter now and settle back over <paramref name="seconds"/>, already in the
        /// NEW holder's colour (<paramref name="holder"/>, from the worn colour set). The colour snaps rather than eases and
        /// holds through the flare: easing from the old holder made the Gbox take of 2026-12-15 flare in the ENEMY's red,
        /// and re-sampling mid-flare restarted the ease, which read as a flicker.
        /// </summary>
        public void Flare(float seconds, float gain, Domains holder)
        {
            if (seconds <= 0f || gain <= 0f || !_cell) return;
            _flareStart = Time.time;
            _flareSeconds = seconds;
            _flareGain = gain;
            var colors = _cell.WornColorSet;
            if (!colors) return;
            var c = colors.GetDomainSignalColor(holder);
            if (c.a <= 0f) return;
            _from = _to = _shown = _targetKey = c;
            _easeStart = -1f;
            _heldGain = HeldGainFor(holder);
            _nextSampleAt = Time.time + seconds;   // the colour holds through the flare
        }

        /// <summary>The steady glow for a nucleus <paramref name="holder"/> holds: brighter for the domain a mode
        /// highlights (the escort's squad), so a taken core does not vanish into trails of its own colour.</summary>
        float HeldGainFor(Domains holder) =>
            !_cell || !_cell.ShowsControl ? 1f
            : _cell.ControlHeldGlow * (holder == _cell.ControlHighlightDomain ? _cell.ControlHighlightGain : 1f);

        /// <summary>1 with no flare; up to 1 + gain at its start, easing out.</summary>
        float FlareGain()
        {
            if (_flareStart < 0f) return 1f;
            float t = (Time.time - _flareStart) / Mathf.Max(0.01f, _flareSeconds);
            if (t >= 1f) { _flareStart = -1f; return 1f; }
            float k = 1f - t;
            return 1f + _flareGain * k * k;
        }

        /// <summary>The tint of <paramref name="cell"/>, added on first use.</summary>
        public static NucleusControlTint For(Cell cell)
        {
            if (!cell) return null;
            if (!cell.TryGetComponent(out NucleusControlTint tint)) tint = cell.gameObject.AddComponent<NucleusControlTint>();
            tint._cell = cell;
            return tint;
        }

        void Update()
        {
            if (!_cell) return;
            if (Time.time >= _nextSampleAt)
            {
                _nextSampleAt = Time.time + SampleSeconds;
                Sample();
            }

            var rules = Cell.ModeRules;
            if (!_active)
            {
                if (_overriding) ClearOverrides();
                return;
            }

            bool easing = _easeStart >= 0f;
            bool flaring = _flareStart >= 0f;
            if (!easing && !_frenzy && !flaring) return;   // settled, not pulsing, not flaring: nothing to write

            float ease = UsesRules(rules) ? rules.NucleusEaseSeconds : _cell.ShowControlEaseSeconds;
            float t = easing ? Mathf.Clamp01((Time.time - _easeStart) / ease) : 1f;
            float eased = t * t * (3f - 2f * t);
            _shown = Color.Lerp(_from, _to, eased);
            if (t >= 1f) _easeStart = -1f;

            float pulse = _frenzy && rules && !flaring
                ? CosmicShore.Utility.CellRuleSetSO.Pulse(Time.time, rules.FrenzyPulseHz, rules.FrenzyPulseDepth)
                : 1f;
            pulse *= FlareGain() * _heldGain;

            if (_shown.a <= 0.001f && Mathf.Abs(pulse - 1f) <= 0.001f)
            {
                if (_overriding) ClearOverrides();
                return;
            }
            Apply(_shown, pulse);
        }

        /// <summary>Reads the rule set, the cell (claim, phase) and the worn colour set, and starts an ease when the
        /// target or the Frenzy state moved.</summary>
        void Sample()
        {
            var rules = Cell.ModeRules;
            bool wasActive = _active;
            _active = (UsesRules(rules) || _cell.ShowsControl) && _cell.NucleusVisual
                      && !_cell.TryGetComponent(out CellVisualTint _);
            if (!_active)
            {
                _frenzy = false;
                _easeStart = -1f;
                _from = _to = _shown = _targetKey = default;
                return;
            }

            bool wasFrenzy = _frenzy;
            _frenzy = UsesRules(rules) && _cell.IsInFrenzy;   // the Frenzy read is the rule set's; a lone cell shows its holder only
            var colors = _cell.WornColorSet;
            Color target = default;   // alpha 0: the authored colours
            float heldGain = 1f;
            if (colors)
            {
                if (_frenzy)
                {
                    target = colors.GetDangerSignalColor();
                    // A palette with no danger colour keeps the claimant's colour; the pulse still says Frenzy.
                    if (target.a <= 0f && _cell.TryGetNucleusClaim(out var held)) target = colors.GetDomainSignalColor(held);
                }
                else if (_cell.TryGetNucleusClaim(out var claimant))
                {
                    target = colors.GetDomainSignalColor(claimant);
                    heldGain = HeldGainFor(claimant);
                }
                else if (_cell.ShowsControl && _cell.ControlFreeGlow > 0f)
                {
                    target = Color.white;   // free to take, the same in every colour set (Cell.ShowControlAsGoal)
                    heldGain = _cell.ControlFreeGlow;
                }
            }

            if (wasActive && target == _targetKey && wasFrenzy == _frenzy) return;
            _targetKey = target;
            _heldGain = heldGain;
            // Ease from what shows now; from the authored look (alpha 0) in the target's hue when nothing is painted.
            var start = _overriding ? _shown : new Color(target.r, target.g, target.b, 0f);
            _from = start;
            _to = target.a > 0f ? target : new Color(start.r, start.g, start.b, 0f);
            _easeStart = Time.time;
        }

        static bool UsesRules(CosmicShore.Utility.CellRuleSetSO rules) => rules && rules.ShowControlAndFrenzy;

        void CaptureBase()
        {
            if (_hasBase) return;
            var nucleus = _cell.NucleusVisual;
            if (!nucleus) return;
            _renderers = nucleus.GetComponentsInChildren<Renderer>();
            var material = _renderers.Length > 0 ? _renderers[0].sharedMaterial : null;
            if (material)
            {
                if (material.HasProperty(EdgeColorId)) _baseEdge = material.GetColor(EdgeColorId);
                if (material.HasProperty(StraightColorId)) _baseStraight = material.GetColor(StraightColorId);
            }
            _block = new MaterialPropertyBlock();
            _hasBase = true;
        }

        void Apply(Color hue, float pulse)
        {
            CaptureBase();
            if (!_hasBase || _renderers == null) return;
            // hue.a is the blend from the authored colour to the hue (0 = authored, 1 = the hue)
            var edge = Paint(_baseEdge, hue) * pulse;
            var straight = Paint(_baseStraight, hue) * pulse;
            edge.a = _baseEdge.a;
            straight.a = _baseStraight.a;
            for (int i = 0; i < _renderers.Length; i++)
            {
                var r = _renderers[i];
                if (!r) continue;
                r.GetPropertyBlock(_block);
                _block.SetColor(EdgeColorId, edge);
                _block.SetColor(StraightColorId, straight);
                r.SetPropertyBlock(_block);
            }
            _overriding = true;
        }

        /// <summary>
        /// Tells the cage's shader where its nucleus is. CageGraph moves every vertex by its distance from this point, which
        /// is the world's origin unless somebody says so: a nucleus far from it is drawn smaller than it is, and one as far as
        /// a card's preview (120,000 units) is drawn inside out round the camera.
        /// </summary>
        public static void TellCentre(Renderer nucleus, MaterialPropertyBlock block, Vector3 centre)
        {
            nucleus.GetPropertyBlock(block);
            block.SetVector(CentreId, centre);
            nucleus.SetPropertyBlock(block);
        }

        /// <summary>The same look on a nucleus with no cell (a card's model): <paramref name="hue"/> at the material's own
        /// brightness, times <paramref name="gain"/>.</summary>
        public static void Wear(Renderer nucleus, MaterialPropertyBlock block, Color hue, float gain)
        {
            var material = nucleus.sharedMaterial;
            if (!material || !material.HasProperty(EdgeColorId) || !material.HasProperty(StraightColorId)) return;
            Color edge = material.GetColor(EdgeColorId), straight = material.GetColor(StraightColorId);
            hue.a = 1f;
            var e = Paint(edge, hue) * gain;
            var s = Paint(straight, hue) * gain;
            e.a = edge.a;
            s.a = straight.a;
            nucleus.GetPropertyBlock(block);
            block.SetColor(EdgeColorId, e);
            block.SetColor(StraightColorId, s);
            nucleus.SetPropertyBlock(block);
        }

        /// <summary>The authored colour's brightness in <paramref name="hue"/>'s hue, blended from the authored colour by hue.a.</summary>
        static Color Paint(Color authored, Color hue)
        {
            float peak = Mathf.Max(authored.r, Mathf.Max(authored.g, authored.b));
            var painted = new Color(hue.r * peak, hue.g * peak, hue.b * peak, authored.a);
            return Color.LerpUnclamped(authored, painted, Mathf.Clamp01(hue.a));
        }

        void ClearOverrides()
        {
            _overriding = false;
            if (_renderers == null) return;
            for (int i = 0; i < _renderers.Length; i++)
                if (_renderers[i]) _renderers[i].SetPropertyBlock(null);
        }

        void OnDisable()
        {
            if (_overriding) ClearOverrides();
        }
    }
}
