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

        readonly UgsRequestPolicy _policy;
        List<TumultPilot> _answer;
        bool _fetched;
        bool _inFlight;

        public TumultPilotsService(AuthenticationDataVariable auth, UgsRequestPolicy policy)
        {
            _policy = policy ?? UgsRequestPolicy.CreateDefault();
            var data = auth != null ? auth.Value : null;
            if (data?.OnSignedIn == null)
            {
                CSDebug.LogWarning("[TumultPilots] No authentication data wired; Tumult pilots will not be fetched this run.");
                return;
            }
            data.OnSignedIn.OnRaised += HandleSignedIn;
            AccountInventoryStore.CrewReady += Apply;
            if (data.IsSignedIn) HandleSignedIn();
        }

        void HandleSignedIn() => FetchAsync().Forget();

        async UniTaskVoid FetchAsync()
        {
            if (_fetched || _inFlight) return;
            _inFlight = true;
            JObject answer = null;
            try
            {
                answer = await _policy.ExecuteAsync("cloudcode:" + Endpoint, () =>
                    CloudCodeService.Instance.CallEndpointAsync<JObject>(Endpoint, new Dictionary<string, object>()).AsMainThread());
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[TumultPilots] Tumult pilots could not be fetched ({e.Message}); the crew is unchanged.");
            }
            finally
            {
                _inFlight = false;
            }

            if (answer == null) return;
            _fetched = true;
            if (answer.Value<bool?>("linked") != true)
            {
                CSDebug.LogVerbose(CSLogChannel.CloudData,
                    $"[TumultPilots] Not linked ({answer.Value<string>("reason") ?? "no Tumult account"}); the crew is unchanged.");
                return;
            }
            try
            {
                _answer = answer["pilots"]?.ToObject<List<TumultPilot>>() ?? new List<TumultPilot>();
            }
            catch (Exception e)
            {
                CSDebug.LogWarning($"[TumultPilots] The answer is not a pilot list ({e.Message}); the crew is unchanged.");
                return;
            }
            Apply();
        }

        /// <summary>Makes the crew's Tumult pilots the fetched ones, once both the answer and the cloud crew are here.</summary>
        void Apply()
        {
            if (_answer == null || !AccountInventoryStore.IsCloudLoaded) return;
            var pilots = _answer;
            _answer = null;
            var result = TumultCrew.Reconcile(AccountInventoryStore.Current, pilots, UniqueId.NowMs());
            if (result.Changed) AccountInventoryStore.Save();
            CSDebug.LogVerbose(CSLogChannel.CloudData,
                $"[TumultPilots] Crew from Tumult: {result.Added} joined, {result.Updated} updated, {result.Removed} left.");
        }
    }
}
