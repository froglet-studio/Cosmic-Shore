using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// The Rhino's Rush state (<see cref="RhinoRushActionSO"/>): the cooldown, whether a rush is live, and the Time
    /// level-5 ward. Per-vessel state, so it lives here and never on the shared asset (vessel skill rule 1). Presses
    /// replicate through <c>R_VesselActionHandler</c>, so every peer rushes and breaks super-shielded mass alike.
    /// This component kept the retired plough-steer executor's guid and slot on the prefab.
    /// </summary>
    public sealed class RhinoRushExecutor : ShipActionExecutorBase
    {
        IVesselStatus _status;
        float _readyAt;
        float _breaksUntil = -1f;
        float _lastCooldown = 1f;

        /// <summary>Raised on every rush (the HUD flashes the Time card).</summary>
        public event System.Action Rushed;

        /// <summary>True while the horn and cone break super-shielded mass: the burst plus its grace.</summary>
        public bool BreaksSuperShielded => Time.time < _breaksUntil;

        /// <summary>The cooldown still to run, 1 just after a rush to 0 when ready (the Time card's veil).</summary>
        public float Cooldown01 => _readyAt <= Time.time ? 0f : Mathf.Clamp01((_readyAt - Time.time) / Mathf.Max(0.01f, _lastCooldown));

        public override void Initialize(IVesselStatus shipStatus)
        {
            _status = shipStatus;
            _readyAt = 0f;
            _breaksUntil = -1f;
        }

        public void TryRush(RhinoRushActionSO so, IVesselStatus status)
        {
            if (!so || status == null) return;
            if (Time.time < _readyAt) return;
            _status ??= status;
            _lastCooldown = so.Cooldown(status);
            _readyAt = Time.time + _lastCooldown;
            _breaksUntil = Time.time + so.RushSeconds + so.RushGraceSeconds;

            if (status.VesselTransformer is RhinoVesselTransformer rhino)
                rhino.BeginRush(RhinoThrottleMath.RushKick(status.Speed, so.KickFloor, so.KickShare), so.RushSeconds);

            if (so.InvulnerableUnlocked(status) && status is Component c)
            {
                var ward = c.GetComponentInChildren<VesselTimedElementalWard>(true);
                if (ward) ward.Grant(so.RushSeconds + so.InvulnerableTailSeconds);
            }
            Rushed?.Invoke();
        }

        void OnDisable()
        {
            _readyAt = 0f;
            _breaksUntil = -1f;
        }
    }
}
