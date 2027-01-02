using CosmicShore.Gameplay;
using UnityEngine;
using System.Collections;
using System;
using CosmicShore.Core;
using CosmicShore.Data;

namespace CosmicShore.Gameplay
{
    public enum BlockState
    {
        Normal = 0,
        Shielded = 1,
        SuperShielded = 2,
        Dangerous = 3
    }

    public class PrismStateManager : MonoBehaviour
    {
        [Header("Data Containers")] [SerializeField]
        ThemeManagerDataContainerSO _themeManagerData;

        private Prism prism;
        private MaterialPropertyAnimator materialAnimator;
        private PrismTeamManager teamManager;
        private PrismOctahedronShield octahedronShield; // auto-added in Awake so every prism gets the octahedron on shield

        // Stellated octahedron (Stella Octangula) for the SUPER-shield state - the Skim Race
        // track look. Added LAZILY on the first super-shield engage (its Awake generates the
        // stellation mesh, a cost most prisms never pay), and disengaged by ApplyNormalState so
        // a single DeactivateShields() stays the full reverse of every shield state.
        private PrismStellatedOctahedronShield stellatedShield;

        public BlockState CurrentState { get; private set; } = BlockState.Normal;

        /// <summary>Shielded with no deactivation pending: <see cref="ActivateShield"/> with no duration would
        /// change nothing but replay the shield's sound and material swap.</summary>
        public bool HoldsUntimedShield =>
            prism != null && prism.prismProperties is { IsShielded: true } &&
            !(PrismTimerManager.Instance != null && PrismTimerManager.Instance.HasShieldTimer(this));

        /// <summary>
        /// Magnitude of the impact vector that CAUSED this temporary shield, and the
        /// true-velocity ceiling that came with it — carried from the shielding blow to
        /// the timed pop that ends it (see <see cref="ExecuteTimerDeactivation"/>).
        /// 0 = nobody supplied one (an ability, a skim, a spawner), which pops at the
        /// debris band's authored floor instead.
        /// </summary>
        float _popImpactSpeed;
        float _popSpeedLimit;

        /// <summary>
        /// The shielding blow is ABSORBED, so the pop it schedules must not read as the
        /// full blast arriving late: the shed carries HALF the magnitude the explosion
        /// handed the prism. Half of an absorbed hit, in a random direction — the shield
        /// gave the rest back to the mass it was protecting.
        /// </summary>
        const float TimedPopImpactFraction = 0.5f;

        /// <summary>
        /// True while this prism is still being CREATED — a shield engaged here is part
        /// of the prism's birth, not a transition on live mass, so it engages/disengages
        /// INSTANTLY (no per-face bloom, no shatter overlay, no state SFX).
        ///
        /// Why this is the correct reading of the continuity law rather than a shortcut:
        /// the prism has never been on screen (Prism.CreateBlockCoroutine holds the
        /// renderer off until reveal), and the grow-in bloom that follows already carries
        /// its "nothing pops into existence" transition — exactly the reasoning
        /// MaterialPropertyAnimator already applies to spawn-paint ("a creation, not a
        /// recolor"). A morph here is invisible by construction, and it still costs:
        ///   • one ShieldActivate SFX per prism laid — audible even though the morph is not;
        ///   • a shield-morph stamp on a prism whose grow-in bloom is the transition that
        ///     actually carries its continuity, so the two would animate over each other.
        /// Two costs this rule used to carry are GONE with the GPU morph migration
        /// (Docs/PRISM_ANIMATION.md §5 B4) and must not be cited as reasons any more: the
        /// morph no longer holds _exoticVisualActive across the reveal instant (which was
        /// the C13 repro — the ONE-SHOT grow stamp had no companion entity to land on and
        /// the prism snapped), and it no longer strands the prism on the un-batched
        /// GameObject renderer rebuilding a per-prism mesh every frame. The rule stands on
        /// the two reasons above.
        /// A shield engaged later, on a live prism (skim/steal/ability), still blooms.
        /// </summary>
        bool IsBirthTransition => prism != null && !prism.IsCreationComplete;

        private void Awake()
        {
            prism = GetComponent<Prism>();
            materialAnimator = GetComponent<MaterialPropertyAnimator>();
            teamManager = GetComponent<PrismTeamManager>();

            // Every prism gets an octahedron shield. If the prefab already
            // carries one (e.g. BlueBlock has it wired explicitly) we reuse
            // it; otherwise we add one at runtime so existing prefabs don't
            // need to be touched individually. The component's Awake resolves
            // BoxCollider / MeshFilter / Rigidbody from the same GameObject.
            // TryGetComponent, not GetComponent: this lookup misses on most prefabs by design, and a
            // missed GetComponent allocates its error message in the editor - on every prism laid.
            if (!TryGetComponent(out octahedronShield))
                octahedronShield = gameObject.AddComponent<PrismOctahedronShield>();
        }

        /// <summary>
        /// The shed-shard palette for a shield that is about to come off: the SO_ColorSet
        /// tier pair for what the shield was SHOWING — the octahedron wears the Shielded
        /// tier; the stellation deliberately wears the OPAQUE PLAIN team material, so its
        /// pair is Plain. Same source as PrismFactory's death debris, so shed armour can
        /// never drift from the mass it guarded. The renderer cannot be read instead:
        /// every state change below binds its END-STATE material before it disengages, so
        /// by then the renderer already wears the INCOMING tier (which is exactly the
        /// plain-coloured-shards defect this fixes). Null colours (unauthored domain) fall
        /// back to RequestShatter's renderer read.
        /// </summary>
        void GetShedColors(PrismKind wornTier, out Color? bright, out Color? dark)
        {
            bright = null;
            dark = null;
            if (_themeManagerData == null || _themeManagerData.ColorSet == null || teamManager == null) return;
            if (_themeManagerData.ColorSet.TryGetPrismKindColors(teamManager.Domain, wornTier, out var b, out var d))
            {
                bright = b;
                dark = d;
            }
        }

        public void MakeDangerous()
        {
            prism.prismProperties.IsDangerous = true;
            prism.prismProperties.speedDebuffAmount = 0.1f;
            prism.prismProperties.IsShielded = false;
            // Danger is mutually exclusive with BOTH shield tiers (matching how
            // ActivateSuperShield clears IsDangerous). Leaving IsSuperShielded set
            // makes the danger prism invulnerable AND stops AOE explosions dead
            // (both the Burst batch path and ExecuteCommonPrismCommands destroy
            // the explosion on the super-shield flag).
            prism.prismProperties.IsSuperShielded = false;

            materialAnimator.UpdateMaterial(
                _themeManagerData.GetTeamTransparentDangerousBlockMaterial(teamManager.Domain, teamManager.Look),
                _themeManagerData.GetTeamDangerousBlockMaterial(teamManager.Domain, teamManager.Look)
            );
            CurrentState = BlockState.Dangerous;

            bool birth = IsBirthTransition;
            GetShedColors(PrismKind.Shielded, out var octBright, out var octDark);
            GetShedColors(PrismKind.Plain, out var stellaBright, out var stellaDark);
            // An ambient danger (SetAmbientDanger) folds a shield it replaces, as an ambient drop does.
            if (octahedronShield != null)
                octahedronShield.Disengage(birth, default, 0f, octBright, octDark,
                    quiet: _ambientTransition && AmbientDropsFold);
            if (stellatedShield != null) stellatedShield.Disengage(birth, default, 0f, stellaBright, stellaDark);

            // Mirror the cleared IsShielded flag into the spatial index so the
            // shell view retires this prism's analytic shell. Without this, a
            // danger-converted ex-shielded prism keeps its stale shell entry and
            // runs the exact shell narrowphase against every probe every frame,
            // forever (its hits are filtered on the managed side, so this is a
            // pure perf leak - but an unbounded one).
            SyncAOERegistryShieldState();
        }

        /// <param name="popImpactSpeed">
        /// Magnitude of the impact vector of whatever caused this shield, when the caller
        /// has one — an explosion's <c>Speed x Inertia</c>. A TIMED shield sheds along
        /// <see cref="TimedPopImpactFraction"/> of it when it pops; 0 falls back to the
        /// debris band's authored floor. Recorded even for an untimed shield, so a later
        /// <c>DeactivateShields(delay)</c> pops on the same terms.
        /// </param>
        /// <param name="popSpeedLimit">
        /// True-velocity ceiling that rode with that impact (<c>ExplosionImpulse.
        /// DebrisSpeedLimit</c>), as on <see cref="Prism.Damage"/>; 0 = authored band.
        /// Without it a halved AOE magnitude is meaningless — every AOE impulse sits far
        /// above the explosion prefab's 33.33 u/s clamp, so full and half both saturate
        /// to the same speed.
        /// </param>
        public void ActivateShield(float? duration = null, float popImpactSpeed = 0f,
            float popSpeedLimit = 0f)
        {
            // Cancel any pending timer before applying new state
            PrismTimerManager.EnsureInstance()?.CancelTimers(this);

            // Written unconditionally: a re-shield by a different force must not pop on
            // the previous force's magnitude.
            _popImpactSpeed = popImpactSpeed;
            _popSpeedLimit = popSpeedLimit;

            ApplyShieldState();

            if (duration.HasValue)
            {
                PrismTimerManager.EnsureInstance()?.ScheduleShieldDeactivation(this, duration.Value);
            }
        }

        public void ActivateSuperShield()
        {
            PrismTimerManager.EnsureInstance()?.CancelTimers(this);

            prism.prismProperties.IsSuperShielded = true;
            prism.prismProperties.IsShielded = false;
            prism.prismProperties.IsDangerous = false;

            // Super-shield renders as the STELLATED octahedron (the Skim Race track look), so
            // keep the OPAQUE team material - the transparent super-shield material renders over
            // the stellation and hides it (see SegmentSpawner.SuperShieldSpawnedPrisms).
            materialAnimator.UpdateMaterial(
                _themeManagerData.GetTeamTransparentBlockMaterial(teamManager.Domain, teamManager.Look),
                _themeManagerData.GetTeamBlockMaterial(teamManager.Domain, teamManager.Look)
            );
            CurrentState = BlockState.SuperShielded;

            // Restore the box pose first (a shield→super transition would otherwise let the
            // lazily-added stellation cache the octahedron mesh as its "original"), then engage
            // the stellation - lazily added so only super-shielded prisms pay its mesh cost.
            bool birth = IsBirthTransition;
            GetShedColors(PrismKind.Shielded, out var octBright, out var octDark);
            if (octahedronShield != null) octahedronShield.Disengage(birth, default, 0f, octBright, octDark);
            // TryGetComponent, never `GetComponent() ?? AddComponent()`: a missing component is a
            // fake-null object in the Editor, so the coalesce never added one and Engage threw.
            if (stellatedShield == null && !TryGetComponent(out stellatedShield))
                stellatedShield = gameObject.AddComponent<PrismStellatedOctahedronShield>();
            stellatedShield.Engage(birth);

            SyncAOERegistryShieldState();
        }

        /// <param name="breakVelocity">
        /// RAW impact vector of the force that BROKE the shield, when the caller has one
        /// (Prism.Damage's vector, the Rhino sword's contact velocity). The disengage
        /// overlay is ordinary prism-explosion debris, so this is the same vector — with
        /// the same clamp semantics — a prism death hands its own debris
        /// (Docs/PRISM_ANIMATION.md §4.8.1). Zero degrades to the impactless-death puff.
        /// A DELAYED deactivation drops the VECTOR — by the time that timer fires, that
        /// direction is a lie — and sheds along half the recorded blow's magnitude in a
        /// random direction instead (see <see cref="ExecuteTimerDeactivation"/>).
        /// </param>
        /// <param name="debrisSpeedLimit">True-velocity ceiling, as on Prism.Damage; 0 = authored band.</param>
        public void DeactivateShields(float? delay = null, Vector3 breakVelocity = default,
            float debrisSpeedLimit = 0f)
        {
            PrismTimerManager.EnsureInstance()?.CancelTimers(this);

            if (delay.HasValue)
            {
                PrismTimerManager.EnsureInstance()?.ScheduleShieldDeactivation(this, delay.Value);
            }
            else
            {
                ApplyNormalState(breakVelocity, debrisSpeedLimit);
            }
        }

        /// <summary>
        /// Called by PrismTimerManager when a scheduled deactivation timer expires — the
        /// end of every TEMPORARY shield (<c>ActivateShield(duration)</c> and
        /// <c>DeactivateShields(delay)</c> both land here), and the one and only place a
        /// shield comes off with no BREAKING force behind it.
        ///
        /// That was exactly the case the temporary shield existed for: an explosion meeting
        /// its own domain's mass shielded the prism rather than passing through it, so the
        /// blast read as ACCEPTED instead of as clipping. Since 2026-09 a blast says that
        /// with LIGHT instead (<c>ExplosionImpactor.PublishLit</c>, <c>Docs/LIT.md</c>), so
        /// no timed shield in the game carries a blow any more and every timed pop takes the
        /// impactless branch. The two timed producers left — a prism leaving a crystal's
        /// trigger, and a projectile's Shield impact effect — never had one. The pop that ends
        /// a timed shield still has to read as a pop, so the shards are shed along
        /// <see cref="TimedPopBreakVelocity"/>: a random direction on the unit sphere at
        /// HALF the magnitude of the blast that shielded it. Without it every timed pop
        /// handed the shatter a zero vector, which <c>GeometryUtils.ClampMagnitude</c>
        /// resolves to the stable <c>Vector3.up</c> fallback — the whole arena's shields
        /// drifting upward in lockstep at one speed.
        ///
        /// Cost is the pooled-debris path's, unchanged: the shed is ONE clock-stamped
        /// batched debris entity (PrismShieldMorph.RequestShatter → PrismShieldShatter →
        /// PrismRenderService), stamped once and run out on the GPU shader clock with zero
        /// further CPU writes, and the timer itself is PrismTimerManager's single
        /// scheduled end-state swap. This method adds three floats and a
        /// <c>Random.onUnitSphere</c> — no per-frame work exists here to make performant.
        /// </summary>
        internal void ExecuteTimerDeactivation()
        {
            ApplyNormalState(TimedPopBreakVelocity(), _popSpeedLimit);
        }

        /// <summary>
        /// What a timed pop sheds along: <see cref="TimedPopImpactFraction"/> of the
        /// magnitude the shielding blow carried, in a random direction on the unit sphere.
        /// The direction is randomized because the impact vector's own direction is a lie
        /// by the time the timer fires — the blast is over, and re-using it would fan every
        /// prism in the blast outward in one coherent sheet a beat after the explosion that
        /// would explain it has gone.
        ///
        /// With no magnitude recorded (an ability, a skim, a spawner — anything that
        /// shields without a blow), it falls back to the debris pipeline's OWN authored
        /// floor: the pooled <c>PrismExplosion</c> prefab's <c>minSpeed</c>, read through
        /// <see cref="CosmicShore.Utility.PrismDebris.TryGetExplosionConfig"/>, never a
        /// number of this class's own. A shield shard is ordinary prism-explosion debris
        /// (Docs/PRISM_ANIMATION.md §4.8.1), so "small" is already authored once for the
        /// whole game and a local constant would be a second, drifting copy of it. If that
        /// config is unavailable the shatter is refused upstream anyway, so the unit vector
        /// that falls out is inert.
        /// </summary>
        Vector3 TimedPopBreakVelocity() => UnityEngine.Random.onUnitSphere * TimedPopSpeed();

        float TimedPopSpeed() =>
            _popImpactSpeed > 0f
                ? _popImpactSpeed * TimedPopImpactFraction
                : (CosmicShore.Utility.PrismDebris.TryGetExplosionConfig(out _, out float minSpeed, out _)
                    ? minSpeed
                    : 1f);

        // ------------------------------------------------------------------
        // AMBIENT shield (Docs/ECOSYSTEM.md 37.12)
        // ------------------------------------------------------------------

        /// <summary>True only inside <see cref="SetAmbientShield"/>: the two state SFX stand down.</summary>
        bool _ambientTransition;

        /// <summary>
        /// Raises or drops the regular shield as an AMBIENT state change: one the world makes on
        /// its own slow clock (the quasicrystal's star field, <c>QuasicrystalStarShields</c>), not
        /// one a pilot, a blast or a creature caused. The STATE is the ordinary one in every
        /// respect a rule can read: <c>IsShielded</c>, the shielded tier material, the
        /// octahedron, the spatial index's shell, the cell's food grids and the volume books all
        /// move exactly as <see cref="ActivateShield"/> / <see cref="DeactivateShields"/> move
        /// them, so a grazer, a blast and a steal meet a real shield.
        ///
        /// <para>Two things differ, and both are about it being nobody's act:</para>
        /// <list type="bullet">
        /// <item>No ShieldActivate / ShieldDeactivate SFX. Both are non-spatial one-shots, so a
        /// colony arming a strut a second on the far side of the cell would tick in the pilot's
        /// ear for ever with nothing on screen to explain it.</item>
        /// <item>The drop FOLDS: the shield closes back into the prism where it stands, with no
        /// debris (<see cref="AmbientDropsFold"/>). Where it cannot fold, or with that off, the
        /// drop sheds along the debris band's authored FLOOR in a direction drawn from
        /// a private sequence, never <c>UnityEngine.Random</c>: this runs on a clock no gameplay
        /// event owns, and drawing from the shared sequence there would move every roll that
        /// follows it by a frame-rate-dependent amount.</item>
        /// </list>
        /// </summary>
        public void SetAmbientShield(bool armoured)
        {
            PrismTimerManager.EnsureInstance()?.CancelTimers(this);

            // An ambient shield carries no blow, so nothing may pop on a stale one.
            _popImpactSpeed = 0f;
            _popSpeedLimit = 0f;

            _ambientTransition = true;
            try
            {
                if (armoured) ApplyShieldState();
                else ApplyNormalState(AmbientShedDirection() * TimedPopSpeed(), 0f);
            }
            finally
            {
                _ambientTransition = false;
            }
        }

        /// <summary>
        /// Danger put on or taken off by an AMBIENT process (the breathing crystal's cages, Docs/ECOSYSTEM.md
        /// 37.15), under the same rules as <see cref="SetAmbientShield"/>: silent, no timers, and a strut that was
        /// armoured folds its shield away instead of shattering it. In every respect a rule can read it is the
        /// ordinary danger state, and taking it off leaves an ordinary bare prism.
        /// </summary>
        public void SetAmbientDanger(bool dangerous)
        {
            PrismTimerManager.EnsureInstance()?.CancelTimers(this);

            _popImpactSpeed = 0f;
            _popSpeedLimit = 0f;

            _ambientTransition = true;
            try
            {
                if (dangerous) MakeDangerous();
                else
                {
                    prism.prismProperties.IsDangerous = false;
                    prism.prismProperties.speedDebuffAmount = 0f;
                    ApplyNormalState();
                }
            }
            finally
            {
                _ambientTransition = false;
            }
        }

        /// <summary>
        /// Whether an ambient drop FOLDS the shield back into the prism in place
        /// (<c>PrismOctahedronShield</c>'s quiet drop: one stamp, no debris entity) where the
        /// device can. On by default; false sheds debris as every other drop does.
        /// </summary>
        public bool AmbientDropsFold { get; set; } = true;

        static uint s_ambientShedState = 0x9E3779B9u;

        static float NextAmbientUnit()
        {
            // xorshift32: three shifts, no allocation, never the shared sequence.
            uint x = s_ambientShedState;
            x ^= x << 13;
            x ^= x >> 17;
            x ^= x << 5;
            s_ambientShedState = x;
            return (x & 0xFFFFFF) / (float)0x1000000;
        }

        /// <summary>A uniform direction on the unit sphere (Archimedes: uniform height, uniform turn).</summary>
        static Vector3 AmbientShedDirection()
        {
            float z = NextAmbientUnit() * 2f - 1f;
            float turn = NextAmbientUnit() * (2f * Mathf.PI);
            float r = Mathf.Sqrt(Mathf.Max(0f, 1f - z * z));
            return new Vector3(r * Mathf.Cos(turn), r * Mathf.Sin(turn), z);
        }

        private void ApplyShieldState()
        {
            prism.prismProperties.IsShielded = true;
            prism.prismProperties.IsDangerous = false;

            materialAnimator.UpdateMaterial(
                _themeManagerData.GetTeamTransparentShieldedBlockMaterial(teamManager.Domain, teamManager.Look),
                _themeManagerData.GetTeamShieldedBlockMaterial(teamManager.Domain, teamManager.Look)
            );
            CurrentState = BlockState.Shielded;

            // Engage the octahedron visual/collider swap for the regular
            // shield state too, matching super shield behavior.
            bool birth = IsBirthTransition;
            if (octahedronShield != null) octahedronShield.Engage(birth);

            SyncAOERegistryShieldState();
            if (!birth && !_ambientTransition) AudioSystem.Instance.PlayGameplaySFX(GameplaySFXCategory.ShieldActivate);
        }

        private void ApplyNormalState(Vector3 breakVelocity = default, float debrisSpeedLimit = 0f)
        {
            var wasShielded = prism.prismProperties.IsShielded || prism.prismProperties.IsSuperShielded;

            materialAnimator.UpdateMaterial(
                _themeManagerData.GetTeamTransparentBlockMaterial(teamManager.Domain, teamManager.Look),
                _themeManagerData.GetTeamBlockMaterial(teamManager.Domain, teamManager.Look)
            );

            prism.prismProperties.IsShielded = false;
            prism.prismProperties.IsSuperShielded = false;
            CurrentState = BlockState.Normal;

            // Only THIS teardown carries a breaking force. MakeDangerous and
            // ActivateSuperShield also disengage, but those are state changes, not
            // blows — they stay impactless, which the debris path renders as the same
            // quiet minimum-speed puff an impactless prism death gets.
            bool birth = IsBirthTransition;
            GetShedColors(PrismKind.Shielded, out var octBright, out var octDark);
            GetShedColors(PrismKind.Plain, out var stellaBright, out var stellaDark);
            if (octahedronShield != null)
                octahedronShield.Disengage(birth, breakVelocity, debrisSpeedLimit, octBright, octDark,
                    quiet: _ambientTransition && AmbientDropsFold);
            if (stellatedShield != null) stellatedShield.Disengage(birth, breakVelocity, debrisSpeedLimit, stellaBright, stellaDark);

            SyncAOERegistryShieldState();

            // Spent: the next shield brings its own blow (or none). Leaving it set would
            // let an ability-granted shield pop on an explosion that happened minutes ago.
            _popImpactSpeed = 0f;
            _popSpeedLimit = 0f;

            if (wasShielded && !birth && !_ambientTransition)
                AudioSystem.Instance.PlayGameplaySFX(GameplaySFXCategory.ShieldDeactivate);
        }

        private void SyncAOERegistryShieldState()
        {
            if (prism.SpatialIndexId < 0) return;

            PrismSpatialIndex.Instance?.UpdateShieldState(
                prism.SpatialIndexId,
                prism.prismProperties.IsShielded,
                prism.prismProperties.IsSuperShielded);

            // Shielded mass is not food (Docs/ECOSYSTEM.md §16.2), so it must not be a
            // fauna steering target either: re-file the prism in its cell's targeting
            // grids on every shield transition. The cell no-ops when the classification
            // did not actually change, so re-applying an existing shield costs a compare.
            PrismSpatialIndex.Instance?.ForwardShieldChangeToCell(prism.SpatialIndexId);

            // The shell's volume is the owner's (Garrett, 2026-11-18): book it as it goes up or comes off.
            prism.BookShieldVolume();
        }

        private void OnDisable()
        {
            PrismTimerManager.Instance?.CancelTimers(this);
        }

        private void OnDestroy()
        {
            PrismTimerManager.Instance?.CancelTimers(this);
        }
    }
}
