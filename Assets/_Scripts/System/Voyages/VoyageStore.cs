using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The galaxy as this device knows it (<see cref="VoyageState"/>): kept in PlayerPrefs as JSON until the backend
    /// holds voyage records (Docs/Voyages/VOYAGES.md §8, Shombith's). A voyage left mid-leg loads as given up: the next
    /// embark starts at home with nothing aboard (<see cref="VoyageRules.Embark"/>).
    ///
    /// <para>A plain copy roams with the account (VOYAGE_STATE, <see cref="AttachCloud"/>, Backend Codex step 11) on
    /// <see cref="RoamingRule"/>: the newer galaxy wins, and at a first meeting the account's does. A galaxy is one
    /// story and cannot be merged, so one flown before the pilot signed in is kept only by an account without one.</para>
    /// </summary>
    public static class VoyageStore
    {
        const string Key = "voyage.state.v1";
        const string TicksKey = "voyage.state.modifiedUtcTicks";

        static VoyageState _state;
        static VoyageRepository s_repo;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            _state = null;
            s_repo = null;
        }

        /// <summary>Starts roaming the galaxy with <paramref name="repo"/> (loaded) and settles which copy wins.</summary>
        public static void AttachCloud(VoyageRepository repo)
        {
            if (repo == null) return;
            s_repo = repo;
            var cloud = repo.Data;
            string localJson = PlayerPrefs.GetString(Key, string.Empty);
            long localTicks = RoamingRule.ReadTicks(TicksKey);
            if (RoamingRule.AwaitsFirstMeeting(localTicks, CloudAnswered)) return;

            var direction = RoamingRule.Decide(cloud.ModifiedUtcTicks, localTicks, !string.IsNullOrEmpty(localJson));
            if (direction == RoamingRule.Direction.FirstMeeting)
                direction = string.IsNullOrEmpty(cloud.StateJson) ? RoamingRule.Direction.PushLocal : RoamingRule.Direction.TakeCloud;

            switch (direction)
            {
                case RoamingRule.Direction.TakeCloud:
                    if (string.IsNullOrEmpty(cloud.StateJson)) break;
                    _state = null;   // re-read from the copy below on the next Load
                    PlayerPrefs.SetString(Key, cloud.StateJson);
                    RoamingRule.WriteTicks(TicksKey, cloud.ModifiedUtcTicks);
                    CSDebug.LogVerbose(CSLogChannel.CloudData, "[Voyage] Galaxy taken from the account.");
                    break;
                case RoamingRule.Direction.PushLocal:
                    PushToCloud(localJson, localTicks == 0 ? RoamingRule.Stamp(TicksKey) : localTicks);
                    break;
            }
        }

        /// <summary>Drops this device's galaxy without telling the cloud: it belongs to another player
        /// (<see cref="DeviceDataOwner"/>). The next <see cref="AttachCloud"/> takes the signed-in player's copy.</summary>
        public static void ForgetDevice()
        {
            s_repo = null;
            _state = null;
            PlayerPrefs.DeleteKey(Key);
            PlayerPrefs.DeleteKey(TicksKey);
            PlayerPrefs.Save();
        }

        /// <summary>The cloud has said what the signed-in account holds.</summary>
        static bool CloudAnswered => s_repo is { CloudAnswerPending: false };

        /// <summary>Stamps the change just saved and sends it, or neither before this device has met an account.</summary>
        static void StampAndPush(string json)
        {
            if (RoamingRule.AwaitsFirstMeeting(RoamingRule.ReadTicks(TicksKey), CloudAnswered)) return;
            PushToCloud(json, RoamingRule.Stamp(TicksKey));
        }

        static void PushToCloud(string json, long ticks)
        {
            if (s_repo == null) return;
            s_repo.Data.StateJson = json ?? string.Empty;
            s_repo.Data.ModifiedUtcTicks = ticks;
            s_repo.MarkDirty();
        }

        /// <summary>The saved galaxy, or null on a device that has never voyaged (or whose record will not read).</summary>
        public static VoyageState Load()
        {
            if (_state != null) return _state;
            var json = PlayerPrefs.GetString(Key, string.Empty);
            if (string.IsNullOrEmpty(json)) return null;
            try
            {
                _state = JsonUtility.FromJson<VoyageState>(json);
                _state?.Normalize();
            }
            catch (System.ArgumentException e)
            {
                CSDebug.LogWarning($"[Voyage] The saved voyage record would not read ({e.Message}); starting a new galaxy.");
                _state = null;
            }
            return _state;
        }

        public static void Save(VoyageState state)
        {
            if (state == null) return;
            _state = state;
            var json = JsonUtility.ToJson(state);
            PlayerPrefs.SetString(Key, json);
            PlayerPrefs.Save();
            StampAndPush(json);
        }

        /// <summary>Forget the galaxy (dev tooling): the next voyage starts from the content's seed news.</summary>
        public static void Clear()
        {
            _state = null;
            PlayerPrefs.DeleteKey(Key);
            PlayerPrefs.Save();
            StampAndPush(string.Empty);   // or the account's copy brings it back
        }
    }
}
