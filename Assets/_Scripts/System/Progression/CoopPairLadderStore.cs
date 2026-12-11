using System;
using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Utility;
using UnityEngine;

namespace CosmicShore.Core
{
    /// <summary>
    /// The coop pair ladder as this device has seen it (Loop Atlas arc.social hole 4): for each pair of players and
    /// each card, the highest AI level the two beat together on the ladder (<see cref="CoopPairLadder"/>). Kept in
    /// PlayerPrefs as JSON, the way the device stores beside it keep theirs; nothing is posted anywhere (the analytics
    /// rebuilds its own ladder from game_completed). The pair is a hash of the two player ids
    /// (<see cref="CoopPairLadder.PairKey"/>), so no partner's id is written to the device.
    /// </summary>
    public static class CoopPairLadderStore
    {
        const string Key = "coop.pair.ladder.v1";

        [Serializable]
        class Rung
        {
            public string Pair;
            public string Mode;
            public int Beaten;
        }

        [Serializable]
        class State
        {
            public List<Rung> Rungs = new();
        }

        static State _state;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => _state = null;

        /// <summary>The highest level <paramref name="pair"/> beat on the ladder of <paramref name="mode"/> (0: none).</summary>
        public static int Beaten(string pair, GameModes mode)
        {
            var rung = Find(pair, mode);
            return rung?.Beaten ?? 0;
        }

        /// <summary>Record a win at <paramref name="level"/> and return what it did (the rule is the analytics').</summary>
        public static CoopRungResult RecordWin(string pair, GameModes mode, int level, out int beaten)
        {
            int before = Beaten(pair, mode);
            beaten = CoopPairLadder.Climb(before, level, out var result);
            if (beaten != before && !string.IsNullOrEmpty(pair))
            {
                var rung = Find(pair, mode);
                if (rung == null) Load().Rungs.Add(rung = new Rung { Pair = pair, Mode = mode.ToString() });
                rung.Beaten = beaten;
                PlayerPrefs.SetString(Key, JsonUtility.ToJson(_state));
                PlayerPrefs.Save();
            }
            return result;
        }

        /// <summary>Forget the record (dev tooling and tests).</summary>
        public static void Clear()
        {
            _state = null;
            PlayerPrefs.DeleteKey(Key);
            PlayerPrefs.Save();
        }

        static Rung Find(string pair, GameModes mode)
        {
            if (string.IsNullOrEmpty(pair)) return null;
            string name = mode.ToString();
            foreach (var rung in Load().Rungs)
                if (rung != null && rung.Pair == pair && rung.Mode == name) return rung;
            return null;
        }

        static State Load()
        {
            if (_state != null) return _state;
            string json = PlayerPrefs.GetString(Key, string.Empty);
            if (!string.IsNullOrEmpty(json))
            {
                try
                {
                    _state = JsonUtility.FromJson<State>(json);
                }
                catch (ArgumentException e)
                {
                    CSDebug.LogWarning($"[CoopLadder] The saved coop ladder would not read ({e.Message}); starting it again.");
                }
            }
            _state ??= new State();
            _state.Rungs ??= new List<Rung>();
            return _state;
        }
    }
}
