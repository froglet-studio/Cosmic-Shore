using System;
using Cysharp.Threading.Tasks;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Keeps the party session's name-and-avatar save from flooding UGS (Docs/PartySystem/BUGS.md B56). The profile
    /// changes on every crystal picked up and every spend, and each change used to save the player record, so one pilot
    /// sent hundreds of saves a minute, spent the shared retry budget and left their presence row stale ("PARTY FULL"
    /// for a pilot in nobody's party).
    /// <list type="bullet">
    /// <item>A save of what was last saved to the same session is skipped.</item>
    /// <item>One save at a time; changes made while it runs are merged and the latest is saved after it.</item>
    /// <item>A failed save is not retried for <see cref="RetryAfterFailure"/> unless the name or avatar changes.</item>
    /// </list>
    /// </summary>
    public sealed class IdentitySaveCoalescer
    {
        /// <summary>How long a failed save of the same values waits before another profile change may try it again.</summary>
        public static readonly TimeSpan RetryAfterFailure = TimeSpan.FromSeconds(15);

        readonly Func<DateTime> _now;
        string _savedKey, _failedKey;
        DateTime _failedAt;
        (string session, string name, int avatar, string key) _wanted;
        bool _running;

        /// <summary>Saves actually sent, and requests skipped as repeats (read by the tests and the overlay).</summary>
        public int Sent { get; private set; }
        public int Skipped { get; private set; }

        public IdentitySaveCoalescer(Func<DateTime> now = null) => _now = now ?? (() => DateTime.UtcNow);

        /// <summary>
        /// Asks for <paramref name="name"/> and <paramref name="avatar"/> to be saved to <paramref name="sessionId"/>.
        /// <paramref name="save"/> returns whether the save landed; it is called at most once at a time.
        /// </summary>
        public async UniTask RequestAsync(string sessionId, string name, int avatar,
            Func<string, string, int, UniTask<bool>> save)
        {
            string key = $"{sessionId}\n{name}\n{avatar}";
            _wanted = (sessionId, name, avatar, key);
            if (_running) return; // the running save picks up the latest after it lands
            if (!NeedsSave(key)) { Skipped++; return; }

            _running = true;
            try
            {
                while (NeedsSave(_wanted.key))
                {
                    var w = _wanted;
                    Sent++;
                    if (await save(w.session, w.name, w.avatar))
                    {
                        _savedKey = w.key;
                        _failedKey = null;
                    }
                    else
                    {
                        _failedKey = w.key;
                        _failedAt = _now();
                    }
                }
            }
            finally { _running = false; }
        }

        bool NeedsSave(string key) =>
            key != _savedKey && !(key == _failedKey && _now() - _failedAt < RetryAfterFailure);
    }
}
