using System.Collections.Generic;
using CosmicShore.Data;
using CosmicShore.Gameplay;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using UnityEngine;
using UnityEngine.UI;

namespace CosmicShore.UI
{
    /// <summary>
    /// The launch panel for the Maelstrom — the meta-mode that draws OTHER modes.
    ///
    /// <para>It differs from <see cref="MinigameLaunchPanel"/> in exactly three ways, and each one
    /// follows from that sentence:</para>
    /// <list type="bullet">
    /// <item>A <b>clip</b> instead of the live preview window — a mode with no arena of its own has
    /// nothing to stand up, which is why the preview library excludes it in code.</item>
    /// <item><b>No controls block</b> — the hull changes every round (four of the pool's modes are
    /// vessel-locked), so there is no one set of controls to teach here.</item>
    /// <item>A <b>pool list</b> in that space instead, because the question this card actually
    /// raises is "what am I going to end up playing?" - it lists the games dealt for this run. Since Rev 166 B
    /// (Shombith 2026-12-02) the list is a wall of posters where the clip was, and the right column is the Arcade
    /// window's card (the seat lineup and the picked seat's Difficulty and Domain).</item>
    /// </list>
    /// <para>And one control of its own, the <b>Games</b> row (the Rev 147 A board, Shombith 2026-11-28): the host
    /// picks the set the run deals from (All, Time, Mass-Space, Charge - the chips the row carries), each
    /// intensity deals <see cref="MaelstromDataSO.GameSetSizes"/> of it at random, and Deal again rolls another.</para>
    /// <para><b>One deal for the whole party.</b> Only the host rolls. Every deal it makes goes into the replicated lobby
    /// (<see cref="ArcadeConfigSyncManager.NotifyMaelstromDeal"/>), and a guest's panel takes the host's games from it
    /// (<see cref="MaelstromDataSO.ApplyDeal"/>) instead of dealing its own, so every peer lists, and the tournament
    /// draws from, the same set.</para>
    /// </summary>
    public class MaelstromLaunchPanel : ArcadeLaunchPanel
    {
        [Header("Video")]
        [SerializeField, Tooltip("The clip shown where a playable mode would show its live arena. " +
                                 "Reads SO_ArcadeGame.PreviewVideo off the Maelstrom card.")]
        ModeVideoView videoView;

        [Header("Pool")]
        [SerializeField, Tooltip("Which modes the chosen intensity can draw. Redrawn on every " +
                                 "intensity change.")]
        MaelstromPoolListView poolList;

        /// <summary>Only the meta-mode.</summary>
        [Header("Format (optional)")]
        [SerializeField, Tooltip("The tournament's rules, read for the format block: race target, game " +
                                 "cap, points by place and seats.")]
        MaelstromDataSO tournamentData;

        [SerializeField, Tooltip("\"6 points\" - the race target (EffectiveWinTarget).")]
        TMPro.TMP_Text winTargetText;

        [SerializeField, Tooltip("\"up to 7\" - the game cap.")]
        TMPro.TMP_Text gameCapText;

        [SerializeField, Tooltip("The race target's line. {points} is the target. Empty shows nothing.")]
        string winTargetLine = "{points} points";
        [SerializeField, Tooltip("The game cap's line. {games} is the cap. Empty shows nothing.")]
        string gameCapLine = "up to {games}";
        [SerializeField, Tooltip("The game cap's line on a tournament with no cap. Empty shows nothing.")]
        string noGameCapLine = "no cap";

        [SerializeField, Tooltip("\"2 / 1 / 0\" - placement points, first to last.")]
        TMPro.TMP_Text pointsByPlaceText;

        [SerializeField, Tooltip("\"4\" - the most pilots a round seats (SeatCount). The field itself is the " +
                                 "lobby built here, kept for every round.")]
        TMPro.TMP_Text seatsText;

        [Header("Game set")]
        [SerializeField, Tooltip("The Games row: one chip per set, in MaelstromGameSets.All order. The panel wires " +
                                 "their clicks.")]
        List<MaelstromGameSetChip> gameSetChips = new();

        [SerializeField, Tooltip("The Games section's value: the picked set's name.")]
        TMPro.TMP_Text gameSetValueText;

        [SerializeField, Tooltip("Under each intensity node, how many games it deals of the picked set: " +
                                 "intensity 1 first.")]
        List<TMPro.TMP_Text> intensityGameTexts = new(4);

        [SerializeField, Tooltip("An intensity's count while it deals part of the set. {games} is the count. " +
                                 "Empty shows nothing.")]
        string intensityGamesLine = "{games} games";

        [SerializeField, Tooltip("An intensity's count while it deals the whole set. {games} is the count. " +
                                 "Empty shows nothing.")]
        string intensityAllLine = "All {games}";

        [SerializeField, Tooltip("The summary chip beside START: \"Time - 6 games\". {set} and {games}. " +
                                 "Empty shows nothing.")]
        TMPro.TMP_Text gameSetChipText;

        [SerializeField, Tooltip("The summary chip's line. {set} is the set's name, {games} the games dealt.")]
        string gameSetChipLine = "{set} - {games} games";

        [SerializeField, Tooltip("Deals the set again (a new random pick). Hidden while the intensity deals " +
                                 "every game of the set.")]
        Button dealAgainButton;

        public override bool Handles(SO_ArcadeGame game)
            => game != null && game.Mode == GameModes.Maelstrom;

        int _intensity = 1;
        bool _wired;
        bool _hostControls = true;
        ArcadeConfigSyncManager _sync;

        /// <summary>A guest in a party lobby: the host deals, this peer only shows the host's deal.</summary>
        bool IsGuest => _sync && _sync.IsSpawned && !_sync.IsServer;

        public override void Bind(SO_ArcadeGame game, int intensity)
        {
            base.Bind(game, intensity);

            if (videoView)
                videoView.Show(game ? game.PreviewVideo : null);

            WireGameSet();
            FollowSync();
            _intensity = Mathf.Clamp(intensity <= 0 ? 1 : intensity, 1, 4);
            if (IsGuest)
                ApplyHostDeal();
            else if (tournamentData && (!IsOffered(tournamentData.GameSet)
                                        || !tournamentData.HasDealFor(tournamentData.GameSet, _intensity)))
                DealSet(Offered(tournamentData.GameSet));
            else
            {
                PublishDeal();
                DrawGameSet();
            }

            DrawFormat();
        }

        void WireGameSet()
        {
            if (_wired) return;
            _wired = true;
            foreach (var chip in gameSetChips)
            {
                if (!chip || !chip.Button) continue;
                var set = chip.Set;
                chip.Button.onClick.AddListener(() => PickSet(set));
            }
            if (dealAgainButton) dealAgainButton.onClick.AddListener(DealAgain);
        }

        /// <summary>The host picked a game set: deal it at the current intensity.</summary>
        public void PickSet(MaelstromGameSet set)
        {
            if (!_hostControls || !tournamentData) return;
            DealSet(set);
        }

        /// <summary>Deal the picked set again (a new random pick of the same size).</summary>
        public void DealAgain()
        {
            if (!_hostControls || !tournamentData) return;
            DealSet(tournamentData.GameSet);
        }

        void DealSet(MaelstromGameSet set)
        {
            if (!tournamentData) return;
            if (IsGuest) { ApplyHostDeal(); return; }
            tournamentData.Deal(set, _intensity, new System.Random(Random.Range(int.MinValue, int.MaxValue)));
            PublishDeal();
            DrawGameSet();
        }

        /// <summary>Subscribe to the party's lobby once it exists (it is spawned with the network, after the panel).</summary>
        void FollowSync()
        {
            var sync = ArcadeConfigSyncManager.Instance;
            if (sync == _sync) return;
            if (_sync) _sync.OnMaelstromDealChangedOnClient -= ApplyHostDeal;
            _sync = sync;
            if (_sync) _sync.OnMaelstromDealChangedOnClient += ApplyHostDeal;
        }

        /// <summary>HOST: put the current deal into the lobby so every guest lists the same games.</summary>
        void PublishDeal()
        {
            if (!tournamentData || !_sync || !_sync.IsSpawned || !_sync.IsServer) return;
            if (!tournamentData.DealtMask(out ulong lo, out ulong hi))
                CSDebug.LogWarning($"[MaelstromLaunchPanel] A dealt game is not on the first {MaelstromGameSets.MaskCapacity} " +
                                   "places of MaelstromDataSO.GameQueue, so the guests' list leaves it out.");
            _sync.NotifyMaelstromDeal((int)tournamentData.GameSet, _intensity, lo, hi);
        }

        /// <summary>GUEST: take the host's deal from the lobby and draw it. Waits (shows the last deal) until one arrives.</summary>
        void ApplyHostDeal()
        {
            if (!tournamentData || !_sync) return;
            var lobby = _sync.CurrentLobby;
            if (lobby.IsOpen && lobby.HasMaelstromDeal)
                tournamentData.ApplyDeal((MaelstromGameSet)lobby.MaelstromGameSet, lobby.MaelstromDealIntensity,
                                         lobby.MaelstromDealtLo, lobby.MaelstromDealtHi);
            DrawGameSet();
        }

        void OnDestroy()
        {
            if (_sync) _sync.OnMaelstromDealChangedOnClient -= ApplyHostDeal;
        }

        /// <summary>True when the Games row carries a chip for <paramref name="set"/> (or carries no chips at all).</summary>
        bool IsOffered(MaelstromGameSet set)
        {
            bool any = false;
            foreach (var chip in gameSetChips)
            {
                if (!chip) continue;
                if (chip.Set == set) return true;
                any = true;
            }
            return !any;
        }

        /// <summary>
        /// <paramref name="set"/> when the Games row offers it, else the row's first set: a set kept from an earlier
        /// build (the curated squad, a test set the row no longer shows) is never dealt from a row that cannot show it.
        /// </summary>
        MaelstromGameSet Offered(MaelstromGameSet set)
        {
            if (IsOffered(set)) return set;
            foreach (var chip in gameSetChips)
                if (chip) return chip.Set;
            return set;
        }

        string SetName(MaelstromGameSet set)
        {
            foreach (var chip in gameSetChips)
                if (chip && chip.Set == set) return chip.DisplayName;
            return string.Empty;
        }

        void DrawGameSet()
        {
            if (!tournamentData) return;
            var set = tournamentData.GameSet;
            int total = tournamentData.GamesInSet(set).Count;
            string name = SetName(set);

            foreach (var chip in gameSetChips)
                if (chip) chip.Draw(tournamentData.GamesInSet(chip.Set).Count, chip.Set == set);

            if (gameSetValueText) gameSetValueText.text = name;

            for (int i = 0; i < intensityGameTexts.Count; i++)
            {
                if (!intensityGameTexts[i]) continue;
                int games = tournamentData.SetSizeAt(set, i + 1);
                intensityGameTexts[i].text = TemplateText.Fill(games >= total ? intensityAllLine : intensityGamesLine,
                                                               "games", games.ToString());
            }

            var dealt = tournamentData.DealtGames;
            if (poolList) poolList.Show(dealt, total, name);
            if (gameSetChipText)
                gameSetChipText.text = TemplateText.Fill(gameSetChipLine, "set", name, "games", dealt.Count.ToString());
            if (dealAgainButton) dealAgainButton.gameObject.SetActive(dealt.Count < total);
        }

        void DrawFormat()
        {
            if (!tournamentData) return;
            if (winTargetText) winTargetText.text = TemplateText.Fill(winTargetLine, "points", tournamentData.EffectiveWinTarget.ToString());
            if (gameCapText) gameCapText.text = tournamentData.MaxGames > 0
                ? TemplateText.Fill(gameCapLine, "games", tournamentData.MaxGames.ToString())
                : noGameCapLine;
            if (pointsByPlaceText && tournamentData.PointsByPlace != null)
                pointsByPlaceText.text = string.Join(" / ", tournamentData.PointsByPlace);
            if (seatsText) seatsText.text = tournamentData.SeatCount.ToString();
        }

        public override void HandleIntensityChanged(int intensity)
        {
            base.HandleIntensityChanged(intensity);
            _intensity = Mathf.Clamp(intensity <= 0 ? 1 : intensity, 1, 4);
            // Each intensity deals its own size of the set, so a new intensity is a new deal (the host's, on a guest).
            DealSet(tournamentData ? Offered(tournamentData.GameSet) : MaelstromGameSet.All);

            CSDebug.LogVerbose(CSLogChannel.ArcadeLaunch,
                $"[ArcadeLaunch] Maelstrom intensity {intensity} → " +
                $"{(poolList ? poolList.UnlockedCount : 0)} games dealt.");
        }

        /// <summary>The Games row and Deal again are the host's, like the intensity.</summary>
        public override void SetHostControlsInteractable(bool interactable)
        {
            base.SetHostControlsInteractable(interactable);
            _hostControls = interactable;
            foreach (var chip in gameSetChips)
                if (chip && chip.Button) chip.Button.interactable = interactable;
            if (dealAgainButton) dealAgainButton.interactable = interactable;
        }

        public override void Show()
        {
            base.Show();
            if (videoView) videoView.Resume();
        }

        public override void Hide()
        {
            if (videoView) videoView.Stop();
            base.Hide();
        }
    }
}
