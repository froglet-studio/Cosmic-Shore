using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;
using CosmicShore.Data;
using CosmicShore.ScriptableObjects;
using CosmicShore.Utility;
using CosmicShore.Utility.PerformanceBenchmark;
using Reflex.Attributes;
using Reflex.Injectors;
using Unity.Netcode;
using UnityEngine;

namespace CosmicShore.Gameplay
{
    /// <summary>
    /// Extension of ServerPlayerVesselInitializer:
    /// spawns server-owned AI players and their vessels, then delegates
    /// human player handling to the base class via OnPlayerNetworkSpawnedUlong.
    ///
    /// OnNetworkSpawn flow:
    ///   1. SpawnAIs() - creates AI players + vessels (fires OnPlayerNetworkSpawnedUlong
    ///      for each, but we haven't subscribed yet so the base ignores them)
    ///   2. Mark AI players in _processedPlayers so the base never processes them
    ///   3. base.OnNetworkSpawn() - subscribes to event + handles human players going forward
    /// </summary>
    public class ServerPlayerVesselInitializerWithAI : ServerPlayerVesselInitializer
    {
        [Header("AI Settings")]
        [SerializeField] bool spawnAIOnServerReady = true;

        [Tooltip("NetworkObject prefab that contains your Player component (must be a registered NetworkPrefab).")]
        [SerializeField] NetworkObject aiPlayerPrefab;

        [Tooltip("The data needed to spawn AI")]
        [SerializeField] IPlayer.InitializeData[] aiInitializeDatas;

        [Header("AI Ship Selection")]
        [Inject] SO_GameList gameList;

        [Header("AI Profiles")]
        [Tooltip("Optional AI profile list for assigning unique names to AI opponents.")]
        [SerializeField] SO_AIProfileList aiProfileList;

        // Maelstrom standings are keyed by player name, but AI Player NetworkObjects are
        // destroyed and re-spawned every minigame scene - so the AI roster must stay stable
        // across the lineup. The names are seeded once (first game) into MaelstromDataSO and
        // reused for every subsequent game.
        [Inject] MaelstromDataSO tournamentData;

        protected override void OnNetworkSpawn()
        {
            if (!NetworkManager.Singleton.IsServer)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-5AI] [ServerVesselInitWithAI] OnNetworkSpawn - NOT server, disabling");
                enabled = false;
                return;
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5AI] [ServerVesselInitWithAI] OnNetworkSpawn - IsServer=true, RequestedAIBackfill={gameData.RequestedAIBackfillCount}, spawnAIOnServerReady={spawnAIOnServerReady}");

            // Set scene-specific spawn positions before AI spawning.
            // base.OnNetworkSpawn() also sets them, but AI spawns happen first
            // (before base runs), so positions must be configured here.
            // The cell-relative ring is built on first vessel spawn instead (it needs the cell's
            // nucleus), so skip the authored transforms entirely when it is enabled.
            if (!arrangeSpawnPointsAroundCell && playerSpawnPoints != null && playerSpawnPoints.Length > 0)
                gameData.SetSpawnPositions(playerSpawnPoints);
            else
                EnsureSpawnPosesReady(); // AI draw poses during SpawnAIs below - the ring must exist first

            // A HUMAN'S PICK WIDENS THE MATCH, so the domain count covers every domain someone
            // actually chose before anything is derived from it.
            //
            // This was the shipped defect. The active set is the contiguous slice
            // ActiveDomains[0..DC-1] and DC is clamped to the PLAYER COUNT
            // (ArcadeGameConfigureModal.ComputeMaxDomainCount), so a 1-human + 1-AI lobby has
            // DC 2 and an active set of {Jade, Ruby} - and a pilot who picked GOLD in the lobby
            // was silently reassigned off it here, at spawn, by NormalizeUnassignedHumans, with
            // the launch UI having accepted the pick and shown it. Jade is always slice[0], so
            // they landed on Jade, whose authored palette is teal-and-blue: reported as
            // "I selected gold and got the blue domain".
            //
            // It is the SAME principle the AI placement below already states in its own words -
            // "placing on Gold in a two-domain lobby is the host widening the match, and
            // re-balancing it away silently is exactly the 'cannot add to gold' playtest defect" -
            // applied to the half that was left behind. RequestSetDomain_ServerRpc deliberately
            // accepts any playable domain regardless of DC, because "the domain count is a
            // property of how the MATCH is scored, not a gate on which colour a player may fly";
            // that promise only holds if the pick survives spawn.
            //
            // Raising the COUNT rather than widening a local list is what keeps every consumer
            // agreeing: ScoringRuleSO sums over the same ActiveDomains[0..DC-1] prefix, so a Gold
            // pilot in a DC-2 match would otherwise be spawned Gold and then never scored. The set
            // is an ordered prefix, so covering Gold necessarily means DC 3.
            //
            // It can only ever WIDEN on a real pick: NetDomain's sole writer is that RPC, which
            // rejects Blue, and its initializer is Jade - already slice[0].
            var humans = GatherHumanPlayers();
            SeatHumansForMatch(humans, gameData, out var totalCounts, out var humanCounts);

            // Spawn AIs BEFORE subscribing to OnPlayerNetworkSpawnedUlong.
            // AI players fire the event during Spawn(), but since we haven't
            // subscribed yet (base.OnNetworkSpawn hasn't run), those events
            // are harmlessly ignored by the base.
            // Wrapped in try-catch to guarantee base.OnNetworkSpawn() always
            // runs - otherwise no human players would be processed.
            if (spawnAIOnServerReady)
            {
                try
                {
                    CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-5AI] [ServerVesselInitWithAI] Calling SpawnAIs()");
                    SpawnAIs(totalCounts, humanCounts);
                    CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5AI] [ServerVesselInitWithAI] SpawnAIs() complete. gameData.Players.Count={gameData.Players.Count}");
                }
                catch (System.Exception e)
                {
                    CSDebug.LogError($"[FLOW-5AI] [ServerVesselInitWithAI] SpawnAIs FAILED: {e.Message}\n{e.StackTrace}");
                    CSDebug.LogError($"[ServerPlayerVesselInitializerWithAI] SpawnAIs failed: {e.Message}");
                }
            }

            // Mark all AI players as processed so the base skips them
            int aiMarked = 0;
            foreach (var p in gameData.Players)
            {
                if (p is Player aiPlayer && aiPlayer.NetIsAI.Value)
                {
                    _processedPlayers.Add(aiPlayer.NetworkObjectId);
                    aiMarked++;
                }
            }
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5AI] [ServerVesselInitWithAI] Marked {aiMarked} AI players as processed. Calling base.OnNetworkSpawn()");

            // Now subscribe (via base) and handle human players going forward
            base.OnNetworkSpawn();
        }

        /// <summary>
        /// Where every human flies, decided from the launch data alone: each is seated where the launch held them
        /// (<see cref="SeatHumansWhereLaunched"/>), a pick widens the match's domain count up to the mode's own limit,
        /// and a human outside the active set is re-seated balanced (<see cref="NormalizeUnassignedHumans"/>). Writes
        /// each human's <see cref="Player.NetDomain"/> and <see cref="GameDataSO.RequestedDomainCount"/>, and returns
        /// the two tallies the AI seats are then balanced against.
        /// <para>Static, and the one body both the spawn (<see cref="OnNetworkSpawn"/>) and the launch fidelity matrix
        /// (<c>ArcadeLaunchTerms.Seated</c>, <c>ArcadeLaunchFidelityMatrixTests</c>) run, so the test seats pilots
        /// with the code the match seats them with.</para>
        /// </summary>
        internal static void SeatHumansForMatch(List<Player> humans, GameDataSO gameData,
                                                out Dictionary<Domains, int> totalCounts,
                                                out Dictionary<Domains, int> humanCounts)
        {
            SeatHumansWhereLaunched(humans, gameData.LaunchDomains);
            foreach (var h in humans)
            {
                if (h == null || h.NetIsAI.Value) continue;
                int idx = System.Array.IndexOf(GameDataSO.ActiveDomains, h.NetDomain.Value);
                if (idx < 0) continue;
                // Capped at the MODE's own limit, never just the playable set: the host's
                // DomainCount is a preference a pick may widen, but Astro League's two goals and
                // Brood Rush's two-domain shape are RULES, and a pick must not widen past those.
                // A pick BEYOND the cap is still rebalanced by NormalizeUnassignedHumans below,
                // and that is correct rather than a leftover of the bug: the mode genuinely
                // cannot seat a third team, so the pick is one it can never honour. The defect
                // was overriding a pick the mode COULD have honoured and the host had merely not
                // asked for.
                int cap = Mathf.Clamp(gameData.MaxDomainsForGame, 1, GameDataSO.ActiveDomains.Length);
                if (idx + 1 > gameData.RequestedDomainCount && idx + 1 <= cap)
                    gameData.RequestedDomainCount = idx + 1;
            }

            var activeDomains = BuildActiveDomains(gameData.RequestedDomainCount);

            // Two dicts for AI placement:
            //   humanCounts: how many humans are on each active domain (fixed across SpawnAIs)
            //   totalCounts: humans + AI assigned so far (mutated as AI spawn)
            // GetBalancedDomain breaks ties by lowest total, then fewest humans, then enum order.
            humanCounts = GameDataSO.BuildHumanCounts(humans, activeDomains);
            totalCounts = new Dictionary<Domains, int>(humanCounts);

            // Normalize humans whose domain isn't in the active set. They get a
            // balanced assignment via the same algorithm AI uses, and both dicts
            // are bumped to reflect the new placement.
            NormalizeUnassignedHumans(humans, activeDomains, totalCounts, humanCounts);
        }

        /// <summary>
        /// Each human is seated where they launched once more as their own vessel spawns, so a write that lands
        /// between this initializer's spawn and theirs cannot paint them on a domain the panel never showed
        /// (<see cref="SeatHumansWhereLaunched"/>; a no-op when they already stand there).
        /// </summary>
        protected override UniTask OnPlayerReadyToSpawnAsync(Player player, CancellationToken ct)
        {
            if (player && !player.NetIsAI.Value)
                SeatHumansWhereLaunched(new List<Player> { player }, gameData.LaunchDomains);
            return base.OnPlayerReadyToSpawnAsync(player, ct);
        }

        void SpawnAIs(Dictionary<Domains, int> totalCounts, Dictionary<Domains, int> humanCounts)
        {
            if (!aiPlayerPrefab)
            {
                CSDebug.LogError("[FLOW-5AI] [ServerVesselInitWithAI] aiPlayerPrefab is NOT assigned!");
                CSDebug.LogError("[ServerPlayerVesselInitializerWithAI] aiPlayerPrefab is not assigned.");
                return;
            }

            int aiCount = gameData.RequestedAIBackfillCount;
            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5AI] [ServerVesselInitWithAI] SpawnAIs - aiCount={aiCount}, domainCount={gameData.RequestedDomainCount}, totals={string.Join(", ", totalCounts)}, humans={string.Join(", ", humanCounts)}");
            if (aiCount <= 0)
            {
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, "[FLOW-5AI] [ServerVesselInitWithAI] No AI to spawn (aiCount <= 0)");
                return;
            }

            // Use AI profile list for names when available; fall back to aiInitializeDatas templates. Seat i flies
            // the pilot the configure panel showed on AI seat i's pedestal (SO_AIProfileList.ForSeat, the rule
            // ConfigureSeatLineup draws with); it used to be a random draw, so the pilot shown never played.
            List<AIProfile> profiles = null;
            if (aiProfileList != null)
                profiles = aiProfileList.ForSeats(aiCount);

            // Maelstrom: the AI roster is dealt ONCE and replayed into every later round, so the
            // party races the same named, same-coloured opponents all tournament instead of a
            // fresh anonymous set each time. The deal itself happens in the HUB
            // (MaelstromController.ApplyRoster), before any game scene exists - a party readying
            // up should know who it is about to race - so in practice the loop below always finds
            // a seat already dealt. The fallback deal is kept for the degraded case where a round
            // launches without a hub tick, and uses the same GetBalancedDomain against the same
            // two dictionaries, so it cannot disagree with the hub's answer.
            bool tournament = gameData.IsMaelstromMode && tournamentData != null;

            // ARENA: every hull is flown by exactly one pilot (SO_ArcadeGame.ArenaRules). The
            // humans' hulls are taken first - each human already picked and confirmed theirs in the
            // lobby (a server-arbitrated claim, Player.NetArenaHullClaim) - and each AI is dealt a
            // hull nobody has yet. Humans are resolved through the same clamp their own spawn will
            // apply (ResolveSpawnVesselType), so a bot can never be dealt the hull a human is about
            // to be clamped INTO. Outside an arena this set is still filled but never consulted.
            var hullsInUse = new HashSet<VesselClassType>();
            // Domains a human flies - after NormalizeUnassignedHumans, so a re-seated human
            // counts where they will actually fly. An AI elsewhere is an OPPONENT seat.
            var humanDomains = new HashSet<Domains>();
            PrepareAISeating(gameData, GatherHumanPlayers(), humanCounts, hullsInUse, humanDomains);

            // The whole loop runs synchronously in ONE frame — the dominant launch spike at
            // high player counts. The span makes that cost (and its scaling) visible.
            using var _ = LoadInsights.Measure(LoadInsightCategory.AiBackfill,
                $"AI backfill spawn loop ({aiCount} AI players+vessels, single frame)");

            for (int i = 0; i < aiCount; i++)
            {
                LoadInsights.Count("AI players spawned during load");
                var aiPlayerNO = Instantiate(aiPlayerPrefab);
                GameObjectInjector.InjectRecursive(aiPlayerNO.gameObject, _container);

                // destroyWithScene=false - AI spawns in same tick as scene load; see ClearPlayerVesselReferences for cleanup.
                aiPlayerNO.Spawn(false);

                var aiPlayer = aiPlayerNO.GetComponent<Player>();
                if (!aiPlayer)
                {
                    CSDebug.LogError("[ServerPlayerVesselInitializerWithAI] AI Player prefab missing Player component.");
                    aiPlayerNO.Despawn(true);
                    continue;
                }

                // Claim BEFORE the NetworkVariable writes below: they raise the deferred spawn
                // event, and this loop is only safe today because it runs before base.OnNetworkSpawn
                // subscribes. Claiming per-spawn makes that ordering non-load-bearing (the sweep
                // after the loop stays as the belt to this suspenders).
                ClaimExternallySpawnedPlayer(aiPlayer);

                // Use template data if available, otherwise derive values dynamically
                var hasTemplate = aiInitializeDatas != null && i < aiInitializeDatas.Length;

                // A seat already dealt this tournament is replayed verbatim - same bot, same team,
                // every round. It still bumps the placement counts, so any bot WITHOUT a seat yet
                // is balanced against the ones already placed rather than against an empty board.
                var seat = tournament && i < tournamentData.MaelstromAISeats.Count
                    ? tournamentData.MaelstromAISeats[i]
                    : null;

                string aiName;
                Domains aiDomain;

                if (seat != null)
                {
                    aiName = seat.Name;
                    aiDomain = DealtDomain(seat, totalCounts);
                }
                else
                {
                    aiName = profiles != null && i < profiles.Count
                        ? profiles[i].Name
                        : hasTemplate ? aiInitializeDatas[i].PlayerName : $"AI {i + 1}";

                    // A domain the host PLACED (the launch panel's Add AI mode) wins - ALWAYS, even
                    // past the DomainCount prefix: placing on Gold in a two-domain lobby is the host
                    // widening the match, and re-balancing it away silently is exactly the "cannot
                    // add to gold" playtest defect. Only Blue (unset) falls back to the balanced pick.
                    // A placed domain is never written into a count dict that lacks its key:
                    // GetBalancedDomain requires a domain in BOTH dicts, and a half-known key sets a
                    // minTotal no listed domain can then match, starving the pick to its error path.
                    aiDomain = PlacedOrBalancedDomain(i, gameData.RequestedAIDomains, totalCounts, humanCounts);

                    // Deal the seat so every later round of this tournament replays it. Appended
                    // in loop order, which is the order it is read back in.
                    if (tournament)
                        tournamentData.MaelstromAISeats.Add(new MaelstromAISeat { Name = aiName, Domain = aiDomain });
                }

                // The HULL is decided after the DOMAIN, because which kind of seat this is
                // (opponent or ally) is a question about the domain - see AIHullSeating.
                var aiVesselType = ResolveAIVesselType(i, hasTemplate, aiDomain, humanDomains, hullsInUse);

                aiPlayer.NetDefaultVesselType.Value = aiVesselType;
                aiPlayer.NetName.Value = aiName;
                aiPlayer.NetDomain.Value = aiDomain;
                aiPlayer.NetIsAI.Value = true;

                if (!TrySpawnVesselForAI(aiPlayer, out var aiVesselNO))
                {
                    aiPlayerNO.Despawn(true);
                    continue;
                }

                // Server-side initialization of the AI player-vessel pair
                if (!aiVesselNO.TryGetComponent(out IVessel vessel))
                {
                    CSDebug.LogError("[ClientPlayerVesselInitializer] Spawned vessel missing IVessel component.");
                    return;
                }

                clientPlayerVesselInitializer.InitializePlayerAndVessel(aiPlayer, vessel);

                // This seat's level: its own pick on the launch panel, else the match's. Stamped on the pilot so
                // every handicap installed later (a gate race arming its racers) reads the same one.
                var difficulty = gameData.RequestedAIDifficultyAt(i);
                gameData.SetAIPilotDifficulty(aiPlayer.PlayerNetId, difficulty);
                // Replicated too, so a guest's analytics can name the level it raced (ai_difficulty).
                aiPlayer.NetAIDifficulty.Value = (int)AIDifficultyRules.Resolve(difficulty);
                ConfigureAIPilot(aiVesselNO, difficulty);
            }
        }

        /// <summary>
        /// The domain of an AI seat a Maelstrom already dealt (replayed every round), counted into
        /// <paramref name="totalCounts"/> so a seat not yet dealt is balanced against it. Static, shared with the
        /// launch fidelity matrix (<c>ArcadeLaunchTerms.Seated</c>).
        /// </summary>
        internal static Domains DealtDomain(MaelstromAISeat seat, Dictionary<Domains, int> totalCounts)
        {
            if (totalCounts.ContainsKey(seat.Domain)) totalCounts[seat.Domain]++;
            return seat.Domain;
        }

        /// <summary>
        /// The domain AI seat <paramref name="ordinal"/> flies, counted into <paramref name="totalCounts"/>: the one
        /// the host PLACED for it on the launch panel (<c>GameDataSO.RequestedAIDomains</c>, entry i is bot i), else
        /// the balanced pick. Blue, and anything past the end of the list, means not placed.
        ///
        /// <para>ONE rule for every dealer of AI seats. The Maelstrom deals its seats in the hub
        /// (<c>MaelstromController.DealAISeats</c>) and had only the balanced half: a host who put both AI on Ruby
        /// got one on Ruby and one on Gold in every round (Garrett and Yash, 2026-11-19).</para>
        /// </summary>
        public static Domains PlacedOrBalancedDomain(int ordinal, IReadOnlyList<Domains> placedDomains,
            Dictionary<Domains, int> totalCounts, Dictionary<Domains, int> humanCounts)
        {
            var placed = placedDomains != null && ordinal >= 0 && ordinal < placedDomains.Count
                ? placedDomains[ordinal]
                : Domains.Blue;
            var domain = placed != Domains.Blue ? placed : GetBalancedDomain(totalCounts, humanCounts);
            if (totalCounts.ContainsKey(domain)) totalCounts[domain]++;
            return domain;
        }

        /// <summary>
        /// Picks the active domain for the next AI placement using a deterministic
        /// 3-tier tie-break:
        ///   1. Lowest total (humans + AI assigned so far).
        ///   2. Among ties, fewest humans (so AI fill solo-AI domains before
        ///      doubling up alongside a human).
        ///   3. Final tie-break is <see cref="GameDataSO.ActiveDomains"/> enum
        ///      order (Jade → Ruby → Gold).
        /// Identical inputs produce identical results on every machine - no shared
        /// RNG seed needed.
        /// </summary>
        public static Domains GetBalancedDomain(
            Dictionary<Domains, int> totalCounts,
            Dictionary<Domains, int> humanCounts)
        {
            int minTotal = int.MaxValue;
            foreach (var d in GameDataSO.ActiveDomains)
                if (totalCounts.TryGetValue(d, out var t) && t < minTotal)
                    minTotal = t;

            int minHumans = int.MaxValue;
            foreach (var d in GameDataSO.ActiveDomains)
                if (totalCounts.TryGetValue(d, out var t) && t == minTotal
                    && humanCounts.TryGetValue(d, out var h) && h < minHumans)
                    minHumans = h;

            foreach (var d in GameDataSO.ActiveDomains)
                if (totalCounts.TryGetValue(d, out var t) && t == minTotal
                    && humanCounts.TryGetValue(d, out var h) && h == minHumans)
                    return d;

            // Reachable only when totalCounts is empty (no active domains) -
            // degrade gracefully rather than throw.
            CSDebug.LogError("[ServerPlayerVesselInitializerWithAI] GetBalancedDomain: empty counts");
            return GameDataSO.ActiveDomains[0];
        }

        /// <summary>
        /// Gathers human Player objects from NetworkManager.ConnectedClients.
        /// gameData.Players is empty at this point (cleared by ResetRuntimeData
        /// during scene transition), so we must go directly to Netcode.
        /// </summary>
        List<Player> GatherHumanPlayers()
        {
            var humans = new List<Player>();
            var nm = NetworkManager.Singleton;
            if (nm == null) return humans;

            foreach (var kvp in nm.ConnectedClients)
            {
                var playerObj = kvp.Value.PlayerObject;
                if (playerObj == null) continue;
                if (!playerObj.TryGetComponent<Player>(out var player)) continue;
                if (player.NetIsAI.Value) continue;
                humans.Add(player);
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5AI] GatherHumanPlayers: found {humans.Count} humans");
            return humans;
        }

        /// <summary>
        /// Builds the active-domain set as the contiguous slice
        /// <see cref="GameDataSO.ActiveDomains"/>[0..DC-1] where DC is the
        /// requested domain count clamped to [1, ActiveDomains.Length]. DC < 3
        /// means lower-priority domains (Gold first, then Ruby) are unavailable.
        /// </summary>
        public static List<Domains> BuildActiveDomains(int requestedDomainCount)
        {
            int dc = Mathf.Clamp(requestedDomainCount, 1, GameDataSO.ActiveDomains.Length);
            var active = new List<Domains>(dc);
            for (int i = 0; i < dc; i++) active.Add(GameDataSO.ActiveDomains[i]);
            return active;
        }

        /// <summary>
        /// Seat every human on the domain they stood on when Start was pressed (<see cref="LaunchDomainLock"/>), before
        /// anything is derived from where the humans stand. A human found anywhere else was moved after the panel showed
        /// them - the panel is what the player chose, so it wins, and the move is reported with both domains (the write
        /// itself was reported where it happened, by <c>Player.OnNetDomainChanged</c>). A launch that held nothing (a
        /// replay, a smoke drive, a mode launched outside the arcade panel) changes nothing.
        /// </summary>
        internal static void SeatHumansWhereLaunched(List<Player> humans, LaunchDomainLock launch)
        {
            if (launch == null || !launch.IsArmed) return;
            foreach (var h in humans)
            {
                if (h == null || h.NetIsAI.Value) continue;
                if (!launch.Disagrees(h.OwnerClientId, h.NetDomain.Value, out var held)) continue;
                CSDebug.LogError($"[ArcadeLaunch] {h.NetName.Value} pressed Start on {held} but reached the match on " +
                                 $"{h.NetDomain.Value}; seated on {held}, as the panel showed.");
                h.NetDomain.Value = held;
            }
        }

        /// <summary>
        /// Reassigns any human whose <see cref="Player.NetDomain"/> is outside
        /// the active set onto a balanced active domain (same algorithm AI uses).
        /// Mutates both <paramref name="totalCounts"/> and <paramref name="humanCounts"/>
        /// so subsequent AI placement sees the rebalanced state.
        /// </summary>
        static void NormalizeUnassignedHumans(
            List<Player> humans,
            List<Domains> activeDomains,
            Dictionary<Domains, int> totalCounts,
            Dictionary<Domains, int> humanCounts)
        {
            int reassigned = 0;
            foreach (var h in humans)
            {
                var d = h.NetDomain.Value;
                if (totalCounts.ContainsKey(d)) continue;

                var assigned = GetBalancedDomain(totalCounts, humanCounts);
                totalCounts[assigned]++;
                humanCounts[assigned]++;
                h.NetDomain.Value = assigned;
                reassigned++;
                CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5AI] NormalizeUnassignedHumans: assigned {h.NetName.Value} ({d}) → {assigned}");
            }

            CSDebug.LogVerbose(CSLogChannel.NetworkFlow, $"[FLOW-5AI] NormalizeUnassignedHumans: {reassigned}/{humans.Count} humans reassigned, totals={string.Join(", ", totalCounts)}");
        }

        /// <summary>
        /// The hull AI seat <paramref name="seat"/> flies, once its domain is known.
        ///
        /// <para><b>A pick first</b>: the hull picked for this seat on the launch panel
        /// (<see cref="GameDataSO.RequestedAIVessels"/>; a teammate's for an ally, the host's for
        /// any seat) when that hull is legal, built, and - under arena seating - still free.</para>
        ///
        /// <para><b>Opponent seat</b> (a domain no human flies) with no usable pick, on a card that
        /// pins an opponent hull (<c>SO_ArcadeGame.OpponentAIVessel</c>): that hull. It is NOT added to
        /// <paramref name="hullsInUse"/> - a pinned opponent grid is exempt from arena seating
        /// and must not narrow the allies' draw.</para>
        ///
        /// <para>Otherwise the scene template, otherwise the card's draw. Every route ends in the
        /// same clamp the human path uses.</para>
        /// </summary>
        VesselClassType ResolveAIVesselType(int seat, bool hasTemplate, Domains aiDomain,
                                            ICollection<Domains> humanDomains,
                                            HashSet<VesselClassType> hullsInUse) =>
            SeatAIHull(gameData, seat, hasTemplate ? aiInitializeDatas[seat].vesselClass : VesselClassType.Random,
                       aiDomain, humanDomains, hullsInUse,
                       hull => vesselPrefabContainer.TryGetShipPrefab(hull, out _, reportMissing: false),
                       PickAIVesselType);

        /// <summary>
        /// The humans' side of the AI seating, filled before the first AI is seated: the hulls the humans fly
        /// (through the same clamp their own spawn applies) into <paramref name="hullsInUse"/>, and the domains a
        /// human flies into <paramref name="humanDomains"/> (an AI elsewhere is an opponent seat). Static, shared
        /// with the launch fidelity matrix (<c>ArcadeLaunchTerms.Seated</c>).
        /// </summary>
        internal static void PrepareAISeating(GameDataSO gameData, IEnumerable<Player> humans,
                                              Dictionary<Domains, int> humanCounts,
                                              HashSet<VesselClassType> hullsInUse, HashSet<Domains> humanDomains)
        {
            foreach (var human in humans)
                if (human) hullsInUse.Add(gameData.ClampVesselToGame(human.NetDefaultVesselType.Value));

            foreach (var kv in humanCounts)
                if (kv.Value > 0) humanDomains.Add(kv.Key);
        }

        /// <summary>
        /// The hulls a draw for AI seat <paramref name="seat"/> must leave alone: the hulls already flown, and on an
        /// arena card the hulls PICKED for the AI seats still to come. The seats are seated in order, and a seat
        /// nobody picked for used to draw among every free hull - the one picked for a later seat included, which
        /// then found its pick "already flown" and flew another than its pedestal showed (found by
        /// ArcadeLaunchFidelityMatrixTests, Broadside seed 1302414222: shown Meerkat, flown Angler).
        /// </summary>
        static ICollection<VesselClassType> HullsADrawMustLeave(GameDataSO gameData, int seat,
                                                                HashSet<VesselClassType> hullsInUse)
        {
            if (!gameData.IsArenaMatch) return hullsInUse;

            HashSet<VesselClassType> taken = null;
            int seats = Mathf.Min(gameData.RequestedAIVessels.Count, gameData.RequestedAIBackfillCount);
            for (int later = seat + 1; later < seats; later++)
            {
                var pick = gameData.RequestedAIVessels[later];
                if (!AIHullSeating.IsConcrete(pick) || hullsInUse.Contains(pick)) continue;
                taken ??= new HashSet<VesselClassType>(hullsInUse);
                taken.Add(pick);
            }
            return taken ?? hullsInUse;
        }

        /// <summary>
        /// <see cref="ResolveAIVesselType"/>'s decision with the scene's parts passed in, so the launch fidelity
        /// matrix seats an AI's hull with the code the match uses (<c>ArcadeLaunchTerms.Seated</c>).
        /// </summary>
        /// <param name="templateHull">The scene template's hull for this seat, Random when it has none.</param>
        /// <param name="isBuilt">Whether a hull has a prefab to spawn (the scene's vessel prefab container).</param>
        /// <param name="draw">The card's draw for a seat nobody decided (<see cref="PickAIVesselType"/>).</param>
        internal static VesselClassType SeatAIHull(GameDataSO gameData, int seat, VesselClassType templateHull,
                                                   Domains aiDomain, ICollection<Domains> humanDomains,
                                                   HashSet<VesselClassType> hullsInUse,
                                                   System.Func<VesselClassType, bool> isBuilt,
                                                   System.Func<ICollection<VesselClassType>, VesselClassType> draw)
        {
            var picked = seat < gameData.RequestedAIVessels.Count
                ? gameData.RequestedAIVessels[seat]
                : VesselClassType.Random;
            if (AIHullSeating.IsConcrete(picked))
            {
                bool legal = gameData.ClampVesselToGame(picked) == picked;
                bool free = !gameData.IsArenaMatch || !hullsInUse.Contains(picked);
                if (legal && free && isBuilt(picked))
                {
                    hullsInUse.Add(picked);
                    return picked;
                }

                CSDebug.LogWarning($"[ServerPlayerVesselInitializerWithAI] AI {seat} was picked " +
                                   $"{picked}, which is {(legal ? free ? "not built" : "already flown" : "not on this card")}; " +
                                   "seating it as if nobody had picked.");
            }

            var opponentHull = gameData.OpponentAIVesselClass;
            if (AIHullSeating.IsOpponentSeat(opponentHull, aiDomain, humanDomains) && isBuilt(opponentHull))
                return opponentHull;

            var aiVesselType = templateHull;
            // ARENA: a hull is flown by ONE pilot, so an authored template that names a hull
            // somebody already has (or that is picked for a seat still to come) is re-drawn like an unset one.
            var taken = HullsADrawMustLeave(gameData, seat, hullsInUse);
            if (!AIHullSeating.IsConcrete(aiVesselType) ||
                (gameData.IsArenaMatch && taken.Contains(aiVesselType)))
                aiVesselType = draw(taken);

            // A restricted-vessel mode restricts the AI too. The AI's class comes from the
            // scene's aiInitializeDatas (or the captain roll), neither of which knows the
            // mode's rules - so a scene authored with the wrong template, or a captain roll
            // in a single-vessel mode, would field opponents in an illegal hull. Same clamp
            // and same authority as the human path (ResolveSpawnVesselType); no-op when the
            // game authors no Vessels list.
            aiVesselType = gameData.ClampVesselToGame(aiVesselType);
            hullsInUse.Add(aiVesselType);
            return aiVesselType;
        }

        /// <summary>
        /// Draws an AI's hull from the card's own roster.
        ///
        /// <para><b>The card is read through <see cref="GameDataSO.AllowedVesselClasses"/>, not
        /// through <c>gameList</c>.</b> That list is published by
        /// <see cref="GameDataSO.SyncFromArcadeGame"/> at launch and is deliberately NOT cleared
        /// by <c>ResetRuntimeData()</c>, so it is the one representation of "which hulls does
        /// this mode admit" that survives the scene load and is already the authority every other
        /// server-side spawn check reads (<see cref="GameDataSO.ClampVesselToGame"/>). The
        /// <c>gameList</c> lookup below is the fallback and was the only path until 2026-09 -
        /// which is why every AI in Broadside, Regatta and Dog Fight was a Sparrow: that field is
        /// a per-scene <c>[SerializeField]</c> and those three scenes leave it null, so the
        /// lookup fell straight through to the hardcoded default and an ARENA card - whose whole
        /// premise is a mixed grid - fielded eight identical hulls.</para>
        ///
        /// <para>A single-hull card publishes a one-entry list, so the draw is that hull and
        /// nothing changes for the arcade modes. Classes with no prefab (Termite / Falcon /
        /// Shrike) are skipped rather than drawn and failed, so a roster may name a planned hull
        /// without breaking the backfill.</para>
        /// </summary>
        VesselClassType PickAIVesselType(ICollection<VesselClassType> hullsInUse = null)
        {
            var allowed = gameData?.AIDrawClasses is { Count: > 0 } draw ? draw : gameData?.AllowedVesselClasses;
            if (allowed != null && allowed.Count > 0)
            {
                // Draw from the flyable subset rather than rejecting a draw and falling through:
                // one unbuilt hull on a roster must not bias the rest toward the fallback.
                _aiVesselDrawBuffer.Clear();
                for (int i = 0; i < allowed.Count; i++)
                    if (vesselPrefabContainer.TryGetShipPrefab(allowed[i], out _, reportMissing: false))
                        _aiVesselDrawBuffer.Add(allowed[i]);

                // ARENA: only hulls nobody flies yet. If that leaves nothing (more seats than hulls,
                // which SO_ArcadeGame.MaxSeats exists to prevent at the launch modal), say so and
                // fall back to a duplicate rather than spawn no opponent at all.
                if (gameData.IsArenaMatch && hullsInUse != null && hullsInUse.Count > 0)
                {
                    int before = _aiVesselDrawBuffer.Count;
                    _aiVesselDrawBuffer.RemoveAll(hullsInUse.Contains);
                    if (_aiVesselDrawBuffer.Count == 0 && before > 0)
                    {
                        CSDebug.LogWarning($"[ServerPlayerVesselInitializerWithAI] Arena match has more seats " +
                                           $"than free hulls ({hullsInUse.Count} taken of {before}); this AI " +
                                           "shares a hull. The launch modal's MaxSeats should have prevented it.");
                        for (int i = 0; i < allowed.Count; i++)
                            if (vesselPrefabContainer.TryGetShipPrefab(allowed[i], out _))
                                _aiVesselDrawBuffer.Add(allowed[i]);
                    }
                }

                if (_aiVesselDrawBuffer.Count > 0)
                    return _aiVesselDrawBuffer[Random.Range(0, _aiVesselDrawBuffer.Count)];
            }

            if (gameList != null)
            {
                var game = FindGameByMode(gameData.GameMode);
                if (game != null && game.Vessels is { Count: > 0 })
                {
                    var vessel = game.Vessels[Random.Range(0, game.Vessels.Count)];
                    if (vessel != null && vesselPrefabContainer.TryGetShipPrefab(vessel.Class, out _, reportMissing: false))
                        return vessel.Class;
                }
            }
            return VesselClassType.Sparrow;
        }

        readonly List<VesselClassType> _aiVesselDrawBuffer = new();

        SO_ArcadeGame FindGameByMode(GameModes mode)
        {
            if (gameList?.Games == null) return null;
            foreach (var game in gameList.Games)
            {
                if (game.Mode == mode) return game;
            }
            return null;
        }

        bool TrySpawnVesselForAI(Player aiPlayer, out NetworkObject vesselNO)
        {
            vesselNO = null;
            var vesselType = aiPlayer.NetDefaultVesselType.Value;

            if (!vesselPrefabContainer.TryGetShipPrefab(vesselType, out Transform shipPrefabTransform))
            {
                CSDebug.LogError($"[ServerPlayerVesselInitializerWithAI] No prefab for AI vessel type {vesselType}");
                return false;
            }

            if (!shipPrefabTransform.TryGetComponent(out NetworkObject shipNetworkObject))
            {
                CSDebug.LogError($"[ServerPlayerVesselInitializerWithAI] Prefab {shipPrefabTransform.name} missing NetworkObject");
                return false;
            }

            using (LoadInsights.Measure(LoadInsightCategory.AiBackfill, $"AI vessel instantiate+inject+spawn ({vesselType})"))
            {
                vesselNO = Instantiate(shipNetworkObject);
                GameObjectInjector.InjectRecursive(vesselNO.gameObject, _container);
                // destroyWithScene=false matches the AI player spawn - must stay consistent for cleanup ordering.
                vesselNO.Spawn(false);
                aiPlayer.NetVesselId.Value = vesselNO.NetworkObjectId;
                LoadInsights.Count("Vessels spawned during load");
                return true;
            }
        }

        /// <summary>
        /// An adopted pilot is configured exactly like a backfill bot - same mode-aware seeking,
        /// same skill-from-intensity - so a ship that changes hands mid-match flies to the same
        /// standard as the AI that was already in it, rather than sitting on prefab defaults.
        /// </summary>
        protected override void ConfigureDepartedPilotAI(IVessel vessel)
        {
            if (vessel is not VesselController vc) return;
            ConfigureAIPilot(vc.NetworkObject);
        }

        void ConfigureAIPilot(NetworkObject aiVesselNO, AIDifficulty? difficulty = null)
        {
            var aiPilot = aiVesselNO.GetComponentInChildren<AIPilot>();
            if (aiPilot == null) return;
            ConfigureAIPilotForMode(aiPilot, gameData, difficulty);

            // Skim Race seats fly the dedicated racing pilot (input-only; it stands AIPilot down).
            if (aiVesselNO.TryGetComponent(out IVessel vessel))
                SkimRaceAIDeployment.TryInstall(aiVesselNO.gameObject, vessel, gameData);
        }

        /// <summary>
        /// Configure an autopilot for the CURRENT mode exactly as a backfill bot is configured.
        /// Static and public because a pilot can inherit a hull mid-match from two directions - a
        /// departed human (<see cref="ConfigureDepartedPilotAI"/>) and an arena pilot swap
        /// (<see cref="PilotSwap"/>) - and all three must fly to the same standard.
        /// </summary>
        /// <param name="difficulty">The level this pilot flies (its seat's own, stamped at spawn); null for the
        /// match's (a hull handed to the AI mid-match, an adopted hull).</param>
        public static void ConfigureAIPilotForMode(AIPilot aiPilot, GameDataSO gameData, AIDifficulty? difficulty = null)
        {
            if (aiPilot == null || gameData == null) return;

            // Player-seek is for the modes whose OBJECTIVE is another pilot. Joust wants to
            // sweep its skimmer past you; Dog Fight wants you in its gunsight - the steering
            // need is identical (chase the live position of a chosen opponent), so the mode
            // reuses AIPilot's existing opponent lock rather than growing a bespoke one. Dog
            // Fight then layers a stand-off distance on top via its own external target
            // provider, because a gun duel is not a ramming contest.
            // Broadside joins them for the same reason and needs nothing else: most of its
            // roster lands a hit by ARRIVING (a Rhino's sword, a Squirrel's joust, a Manta's
            // bomb), so the shared opponent lock IS the AI for those hulls. Its controller adds
            // only the two triggers that are stick gestures and therefore inert under autopilot.
            bool shouldSeekPlayers =
                gameData.GameMode == GameModes.Joust ||
                gameData.GameMode == GameModes.DogFight ||
                gameData.GameMode == GameModes.Broadside;
            // An arena card has no intensity row (it always plays SO_ArcadeGame.ArenaIntensity), so its autopilot skill
            // follows the AI difficulty the host picked instead; every other card keeps intensity x 0.25.
            float skill = gameData.IsArenaMatch
                ? VesselSelectionRules.ArenaAutopilotSkill(AIDifficultyRules.Resolve(difficulty ?? gameData.RequestedAIDifficulty))
                : Mathf.Clamp01(gameData.SelectedIntensity.Value * 0.25f);
            aiPilot.ConfigureForGameMode(gameData, shouldSeekPlayers, skill);

            // The lobby AI difficulty, on every mode whose AI is this autopilot (all but the Skim Race and the
            // gate races, which carry their own handicap): Easy, Medium and Hard fly on a belief with the Skim
            // Race's mistakes (late notice, a misjudged target), Legendary on the truth. Every other mode clears
            // it, so a pilot that changes modes or hands never carries a stale one.
            var level = AIDifficultyRules.UsesPilotBelief(gameData.GameMode)
                ? SkimRaceDifficultySO.Load().For(AIDifficultyRules.Resolve(difficulty ?? gameData.RequestedAIDifficulty))
                : default;
            aiPilot.SetTargetBelief(level.IsNone
                ? null
                : new AIPilotBelief(level, unchecked(System.Environment.TickCount * 31 + aiPilot.GetInstanceID())));
        }
    }
}
