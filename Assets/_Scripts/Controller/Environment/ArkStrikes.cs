using CosmicShore.Gameplay.Audio;
using FMODUnity;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// An Ark that shows every strike on its hull (Shombith's pick A for the Ark Race, 2026-12-07: "struck ark, that's when
    /// I need these"). Each plate it carries tells it of a pilot's hit (<see cref="Prism.StrikeListener"/>), and the strike
    /// is shown on the Ark itself, in the world:
    /// <list type="bullet">
    /// <item>a super-shielded plate steps down to a one-hit shield, shedding its super shield as debris (when
    /// <see cref="CracksSuperShields"/>); a shielded plate sheds its shield (<see cref="Prism.Damage"/> already does); a
    /// plain one breaks, and its slot stays empty, so a beaten Ark reads as broken from afar;</item>
    /// <item>a light flashes at the struck plate in the Ark's own domain colour;</item>
    /// <item>the model's jets and wings flinch away from the blow (<see cref="ArkModel.Flinch"/>);</item>
    /// <item>the strike sound plays at the plate (an empty slot is silent).</item>
    /// </list>
    /// Arms the hull as laid and every plate the reactor regrows. Nothing here changes what a hit does to a vessel.
    /// </summary>
    public sealed class ArkStrikes : MonoBehaviour, IPrismStrikeListener
    {
        const float SoundGapSeconds = 0.08f;   // full-auto fire lands many hits a second: one crack per gap is enough

        Ark _ark;
        bool _cracks;
        float _flinch, _lightIntensity, _lightSeconds;
        EventReference _sound;
        Light _light;
        float _lightUntil, _nextSoundAt;

        public bool CracksSuperShields => _cracks;

        /// <summary>Arm <paramref name="ark"/> (its hull laid) to show its strikes. Calling again re-tunes it.</summary>
        public static ArkStrikes Arm(Ark ark, bool cracks, float flinch, float lightIntensity, float lightRange,
            float lightSeconds, EventReference sound)
        {
            if (!ark) return null;
            if (!ark.TryGetComponent(out ArkStrikes strikes)) strikes = ark.gameObject.AddComponent<ArkStrikes>();
            strikes.Bind(ark, cracks, flinch, lightIntensity, lightRange, lightSeconds, sound);
            return strikes;
        }

        void Bind(Ark ark, bool cracks, float flinch, float lightIntensity, float lightRange, float lightSeconds,
            EventReference sound)
        {
            if (_ark != ark)
            {
                if (_ark) _ark.HullPrismRegrown -= ArmPlate;
                _ark = ark;
                _ark.HullPrismRegrown += ArmPlate;
            }
            _cracks = cracks;
            _flinch = flinch;
            _lightIntensity = lightIntensity;
            _lightSeconds = Mathf.Max(0.05f, lightSeconds);
            _sound = sound;

            var plates = ark.HullPrisms;
            for (int i = 0; i < plates.Count; i++) ArmPlate(plates[i]);

            if (lightIntensity > 0f && !_light)
            {
                var go = new GameObject("ArkStrikeLight");
                go.transform.SetParent(transform, false);
                _light = go.AddComponent<Light>();
                _light.type = LightType.Point;
                _light.shadows = LightShadows.None;
                _light.enabled = false;
            }
            if (_light)
            {
                _light.range = lightRange;
                // No worn colour set, no light: every colour comes from the set (CLAUDE.md).
                if (TryDomainColour(out var colour)) _light.color = colour;
                else _lightIntensity = 0f;
            }
        }

        void ArmPlate(Prism plate)
        {
            if (plate && !plate.destroyed) plate.StrikeListener = this;
        }

        /// <summary>The Ark's own domain's trail highlight, from the worn colour set.</summary>
        bool TryDomainColour(out Color colour)
        {
            colour = default;
            var colours = _ark && _ark.Theme ? _ark.Theme.ColorSet : null;
            if (colours != null && colours.TryGetColorSetByDomain(_ark.Domain, out var set) && set != null)
            {
                var c = set.TrailHighlightColor;
                float peak = Mathf.Max(c.r, Mathf.Max(c.g, c.b));
                colour = peak > 1f ? new Color(c.r / peak, c.g / peak, c.b / peak, 1f) : c;   // a light takes LDR colour
                return true;
            }
            return false;
        }

        public void OnStruck(Prism prism, Vector3 impactVector, string attackerName)
        {
            if (!_ark || !prism) return;
            Vector3 at = prism.transform.position;

            if (_light && _lightIntensity > 0f)
            {
                _light.transform.position = at + (at - _ark.Position).normalized * 6f;   // just off the plate
                _light.intensity = _lightIntensity;
                _light.enabled = true;
                _lightUntil = Time.time + _lightSeconds;
            }

            var model = _ark.Model;
            if (model && _flinch > 0f)
            {
                // Away from the blow, about the Ark's own axes: a hit from the right yaws and rolls her left, one from
                // above pitches her nose down.
                var local = _ark.transform.InverseTransformDirection(impactVector.sqrMagnitude > 1e-6f
                    ? impactVector.normalized : (at - _ark.Position).normalized * -1f);
                model.Flinch(new Vector4(local.y, local.x, -local.x, -Mathf.Abs(local.z)) * _flinch);
            }

            float now = Time.time;
            if (!_sound.IsNull && now >= _nextSoundAt)
            {
                _nextSoundAt = now + SoundGapSeconds;
                FMODOneShotVolumeHelper.PlaySFXOneShot(_sound, at, 1f);
            }
        }

        void Update()
        {
            if (!_light || !_light.enabled) return;
            float left = _lightUntil - Time.time;
            if (left <= 0f)
            {
                _light.enabled = false;
                return;
            }
            _light.intensity = _lightIntensity * (left / _lightSeconds);
        }

        void OnDestroy()
        {
            if (!_ark) return;
            _ark.HullPrismRegrown -= ArmPlate;
            var plates = _ark.HullPrisms;
            for (int i = 0; i < plates.Count; i++)
                if (plates[i] && ReferenceEquals(plates[i].StrikeListener, this)) plates[i].StrikeListener = null;
        }
    }
}
