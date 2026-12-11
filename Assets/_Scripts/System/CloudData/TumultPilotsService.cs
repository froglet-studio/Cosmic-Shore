using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using Cysharp.Threading.Tasks;
using Newtonsoft.Json.Linq;
using Unity.Services.CloudCode;

namespace CosmicShore.Core
{
    /// <summary>
    /// Brings the player's own Tumult pilots into their crew (Docs/Pilots/TUMULT_PILOTS.md; Shombith, 2026-12-02). Once
    /// per run, when UGS sign-in completes, it asks the <c>tumult-pilots</c> Cloud Code script (which asks Tumult's
    /// server) through the shared <see cref="UgsRequestPolicy"/>; once the account's cloud inventory is loaded, the
    /// answer is made the crew's Tumult pilots (<see cref="TumultCrew.Reconcile"/>) and saved. An account no Tumult
    /// account signs in with, a script not set up, or a failure leaves the crew exactly as it is. Registered by
    /// <c>AppManager</c> beside <see cref="LaunchFlagsService"/> and resolved at bootstrap so its subscriptions exist
    /// from the start.
    /// </summary>
    public sealed class TumultPilotsService
    {
        /// <summary>The Cloud Code script's name (its file name, Tools/UGS/CloudCode/tumult-pilots.js).</summary>
        public const string Endpoint = "tumult-pilots";

        /// <summary>Where the last ask stands, for the Pilots tab's Tumult list.</summary>
        public enum LinkState
        {
            /// <summary>Not asked yet (the player is not signed in to UGS).</summary>
            Waiting = 0,
            Asking = 1,
            /// <summary>Tumult answered: <see cref="Pilots"/> is this player's list (it may be empty).</summary>
            Linked = 2,
            /// <summary>No Tumult account signs in with this Cosmic Shore account (in this UGS environment).</summary>
            NotLinked = 3,
            /// <summary>The script has no <c>TUMULT_SYNC_SECRET</c> in this environment.</summary>
            NotSetUp = 4,
            /// <summary>The script could not reach Tumult.</summary>
            Unreachable = 5,
            /// <summary>The call to the script failed; <see cref="Detail"/> says how.</summary>
            Failed = 6,
        }

        /// <summary>The one service of the run (the Pilots tab reads it); null until AppManager resolves it.</summary>
        public static TumultPilotsService Current { get; private set; }

        /// <summary>Raised on the main thread whenever <see cref="State"/> or <see cref="Pilots"/> changes.</summary>
        public event Action Changed;

        public LinkState State { get; private set; } = LinkState.Waiting;

        /// <summary>The script's reason or the call's error, for a person reading the Tumult list; empty otherwise.</summary>
        public string Detail { get; private set; } = string.Empty;

        /// <summary>The player's Tumult pilots from the last answer (empty until one is linked).</summary>
        public IReadOnlyList<TumultPilot> Pilots => _pilots;

        readonly UgsRequestPolicy _policy;
        readonly AuthenticationData _auth;
        List<TumultPilot> _pilots = new();
        List<TumultPilot> _pending;
        bool _inFlight;

        public TumultPilotsService(AuthenticationDataVariable auth, UgsRequestPolicy policy)
        {
            _policy = policy ?? UgsRequestPolicy.CreateDefault();
            Current = this;
            _auth = auth != null ? auth.Value : null;
            if (_auth?.OnSignedIn == null)
            {
                CSDebug.LogWarning("[TumultPilots] No authentication data wired; Tumult pilots will not be fetched this run.");
                return;
            }
            _auth.OnSignedIn.OnRaised += HandleSignedIn;
            AccountInventoryStore.CrewReady += Apply;
            if (_auth.IsSignedIn) HandleSignedIn();
        }

        void HandleSignedIn()
        {
            if (State == LinkState.Waiting) FetchAsync().Forget();
        }

        /// <summary>Asks Tumult again (the Tumult list's Refresh) and brings the crew level with the answer.</summary>
        public void Refresh()
        {
            if (_auth == null || !_auth.IsSignedIn) return;
            FetchAsync().Forget();
        }

        /// <summary>Adds one listed pilot to the crew by hand and saves (<see cref="TumultCrew.Redeem"/>).</summary>
        public AccountInventory.AddResult Redeem(TumultPilot pilot)
        {
            if (!AccountInventoryStore.IsCloudLoaded) return AccountInventory.AddResult.Invalid;
            var result = TumultCrew.Redeem(AccountInventoryStore.Current, pilot, UniqueId.NowMs());
            if (result == AccountInventory.AddResult.Added) AccountInventoryStore.Save();
            Changed?.Invoke();
            return result;
        }

        /// <summary>Whether the crew already holds this listed pilot.</summary>
        public static bool InCrew(TumultPilot pilot) =>
            AccountInventoryStore.IsCloudLoaded && TumultCrew.Holds(AccountInventoryStore.Current, pilot);

        void Set(LinkState state, string detail)
        {
            State = state;
            Detail = detail ?? string.Empty;
            Changed?.Invoke();
        }

        async UniTaskVoid FetchAsync()
        {
            if (_inFlight) return;
            _inFlight = true;
            Set(LinkState.Asking, null);
            JObject answer = null;
            try
            {
                answer = await _policy.ExecuteAsync("cloudcode:" + Endpoint, () =>
                    CloudCodeService.Instance.CallEndpointAsync<JObject>(Endpoint, new Dictionary<string, object>()).AsMainThread());
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[TumultPilots] Tumult pilots could not be fetched ({e.Message}); the crew is unchanged.");
                _inFlight = false;
                Set(LinkState.Failed, e.Message);
                return;
            }
            _inFlight = false;
            if (answer == null)
            {
                Set(LinkState.Failed, "no answer");
                return;
            }

            if (answer.Value<bool?>("linked") != true)
            {
                string reason = answer.Value<string>("reason") ?? string.Empty;
                CSDebug.LogVerbose(CSLogChannel.CloudData,
                    $"[TumultPilots] Not linked ({(reason.Length > 0 ? reason : "no Tumult account")}); the crew is unchanged.");
                Set(reason == "not_set_up" ? LinkState.NotSetUp : reason == "unreachable" ? LinkState.Unreachable : LinkState.NotLinked,
                    answer.Value<string>("detail") ?? reason);
                return;
            }
            try
            {
                _pilots = answer["pilots"]?.ToObject<List<TumultPilot>>() ?? new List<TumultPilot>();
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[TumultPilots] The answer is not a pilot list ({e.Message}); the crew is unchanged.");
                Set(LinkState.Failed, e.Message);
                return;
            }
            _pending = _pilots;
            Set(LinkState.Linked, null);
            Apply();
        }

        /// <summary>Makes the crew's Tumult pilots the fetched ones, once both the answer and the cloud crew are here.</summary>
        void Apply()
        {
            if (_pending == null || !AccountInventoryStore.IsCloudLoaded) return;
            var pilots = _pending;
            _pending = null;
            var result = TumultCrew.Reconcile(AccountInventoryStore.Current, pilots, UniqueId.NowMs());
            if (result.Changed) AccountInventoryStore.Save();
            CSDebug.LogVerbose(CSLogChannel.CloudData,
                $"[TumultPilots] Crew from Tumult: {result.Added} joined, {result.Updated} updated, {result.Removed} left.");
            Changed?.Invoke();
        }
    }
}
