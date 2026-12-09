using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using CosmicShore.Data;
using CosmicShore.Utility;


namespace CosmicShore.Gameplay
{
    [System.Serializable]
    public struct CellStats
    {
        public int LifeFormsInCell;
        public int LiveBlockCount;
        public CellPhase Phase;
        public Domains DominantDomain;
    }

    public class StatsManager : MonoBehaviour
    {
        [SerializeField]
        GameDataSO gameData;

        [SerializeField]
        CellRuntimeDataSO cellData;

        [SerializeField]
        NetcodeHooks _netcodeHooks;

        bool _allowRecord = true;

        /// <summary>
        /// The instance currently subscribed to OnFaunaKilled/OnCombatHitLanded/
        /// OnNetworkSpawnHook. This lives only in Bootstrap.unity and AppManager's
        /// RegisterManagerSingleton tags it DontDestroyOnLoad on first resolution - so with
        /// Domain Reload + Scene Reload both off (this project's Enter Play Mode settings),
        /// a Bootstrap re-entry can leave a stale instance alive alongside a fresh one, each
        /// independently subscribed via OnEnable. OnEnable/OnDisable are already correctly
        /// paired here, which is NOT the same guarantee as "the old instance's OnDisable ran" -
        /// see ReconnectService's own comment on what re-entering Bootstrap does to every other
        /// persistent root. Destroying the stale survivor (rather than this new one, the
        /// convention PlayerDataService.Awake uses) forces its OnDisable to run before this
        /// instance's own OnEnable wires its subscriptions, so a fauna kill or a combat hit is
        /// never double-counted into match scoring.
        /// </summary>
        static StatsManager _liveInstance;

        void Awake()
        {
            if (_liveInstance != null && _liveInstance != this)
                Destroy(_liveInstance.gameObject);

            _liveInstance = this;
        }

        void OnEnable()
        {
            if (_netcodeHooks != null)
                _netcodeHooks.OnNetworkSpawnHook += OnNetworkSpawn;

            // Subscribed in code rather than through a scene-wired EventListener, like
            // SceneLoader's SOAP subscriptions: this manager already holds the cell runtime
            // SO that owns the channel, so there is nothing per-scene to forget.
            if (cellData != null)
                cellData.OnFaunaKilled.OnRaised += LifeformKilled;

            // Same reasoning, one level up: the combat-hit channel hangs off GameDataSO (the
            // one asset every scene's StatsManager already carries) rather than a serialized
            // field here, so gunnery records in EVERY scene with nothing per-scene to wire.
            // No null guard on the CHANNEL itself, per the SOAP fail-loud policy: an unwired
            // Event_CombatHitStats must throw here rather than silently un-score every mode.
            if (gameData != null)
                gameData.OnCombatHitLanded.OnRaised += CombatHitLanded;

            PetalLedger.Credited += PetalsTaken;
        }

        void OnDisable()
        {
            if (_netcodeHooks != null)
                _netcodeHooks.OnNetworkSpawnHook -= OnNetworkSpawn;

            if (cellData != null)
                cellData.OnFaunaKilled.OnRaised -= LifeformKilled;

            if (gameData != null)
                gameData.OnCombatHitLanded.OnRaised -= CombatHitLanded;

            PetalLedger.Credited -= PetalsTaken;
        }

        void OnDestroy()
        {
            if (_liveInstance == this)
                _liveInstance = null;
        }

        void OnNetworkSpawn()
        {
            if (_netcodeHooks.IsServer)
            {
                _allowRecord = true;
                return;
            }

            _allowRecord = false;
        }

        // LifeFormsInCell has ONE writer: Cell.UpdateCellStats sets it from spawnedLifeForms.Count
        // whenever a lifeform registers or unregisters. These two handlers (wired to
        // onLifeFormCreated / onLifeFormDestroyed in StatsManager.prefab) also ++/-- the same field,
        // so a flora death - LifeForm.Die unregisters (correct count), then DieCoroutine raises
        // onLifeFormDestroyed - took a second one off: two plants, kill one, the count read 0 and
        // AllLifeFormsDestroyedTurnMonitor ended the turn with a plant still alive. Kept as no-ops so
        // the prefab's UnityEvent wiring still resolves.
        public void LifeformCreated(int cellID) { }

        public void LifeformDestroyed(int cellID) { }

        /// <summary>
        /// A fauna died to an attributed force - credit the killer. Raised on
        /// <see cref="CellRuntimeDataSO.OnFaunaKilled"/> by the sealed <c>Fauna.Die</c>, which
        /// only publishes PLAYER-attributed deaths (starvation and predation carry engine
        /// attribution and are filtered there). The roster lookup is the second filter and the
        /// authoritative one: a name that is not a player in this game simply credits nobody,
        /// so an AI-vs-AI kill, a worm devouring a tadpole, or a stray attribution string can
        /// never move a scoreboard.
        ///
        /// UNLIKE every other writer here this one has a CLIENT branch, and it has to. Every
        /// other stat originates from something that exists identically on every peer - a
        /// prism sits at the same place on the server, so the server's own physics sees a
        /// client's ram and records it. Fauna do not: they have no NetworkObject and every peer
        /// simulates its own swarm (Docs/ECOSYSTEM.md §7 caveat 4), so a creature a client just
        /// shot may not exist on the server at all. Recording server-only would mean only the
        /// host could ever score a kill.
        ///
        /// So a client forwards its OWN kill through its OWN Player object
        /// (<see cref="Player.ReportFaunaKill_ServerRpc"/>), the same owner-detects →
        /// server-records round-trip <c>NetworkVesselImpactor</c> uses for jousts. Identity
        /// comes from RPC ownership, so a client cannot credit anyone but itself.
        /// </summary>
        public void LifeformKilled(string killerName)
        {
            if (string.IsNullOrEmpty(killerName)) return;

            if (_allowRecord)
            {
                // Server: credit directly. Covers the host's own kills and every AI's (AI
                // players are server-owned, so their creatures ARE the server's simulation).
                if (gameData.TryGetRoundStats(killerName, out IRoundStats killerStats))
                {
                    killerStats.LifeformsKilled++;
                    CombatHitScoring.CreditCreatureKill(killerStats, gameData.ScoringRule);
                }
                return;
            }

            // Client: forward only this machine's own kill, and only through the Player it owns.
            var local = gameData.LocalPlayer;
            if (local is Player netPlayer && local.IsLocalUser && local.Name == killerName)
                netPlayer.ReportFaunaKill_ServerRpc();
        }

        /// <summary>
        /// A Manta cashed <paramref name="count"/> planted bombs with a crystal BEFORE their
        /// fuses ran out — "fuses beaten", Bloomrush's tiebreaker. Same machine model as
        /// <see cref="LifeformKilled"/> and for the same reason: bombs are LOCAL objects on
        /// the planter's simulation machine (like projectiles and fauna), so a client's
        /// Kabloom does not exist on the server at all and must ride the owner-detects →
        /// server-records round trip (<see cref="Player.ReportFusesBeaten_ServerRpc"/>).
        /// Timed-out bombs are deliberately never credited — beating the fuse is the stat.
        /// </summary>
        public void FusesBeaten(string playerName, int count)
        {
            if (string.IsNullOrEmpty(playerName) || count <= 0) return;

            if (_allowRecord)
            {
                if (gameData.TryGetRoundStats(playerName, out IRoundStats playerStats))
                    playerStats.FusesBeaten += count;
                return;
            }

            var local = gameData.LocalPlayer;
            if (local is Player netPlayer && local.IsLocalUser && local.Name == playerName)
                netPlayer.ReportFusesBeaten_ServerRpc(count);
        }

        /// <summary>
        /// A vessel landed a shot on an opposing vessel - credit the SHOOTER. Raised on
        /// <see cref="GameDataSO.OnCombatHitLanded"/> by the three combat-hit impact effects,
        /// already deduplicated per (shooter, victim, class) by <c>VesselCombatHitLatch</c>.
        ///
        /// LIKE the fauna path and UNLIKE every prism stat, this one has a CLIENT branch, and
        /// for the same underlying reason: <b>projectiles are not networked</b>. A bullet or a
        /// skyburst is a pooled local object spawned by whichever machine's gun fired it - it
        /// has no NetworkObject and no RPCs. A human's PRESS is replicated, so every peer flies
        /// its own copy of the round from its own lagged picture of the shooter, and the copies
        /// hit or miss independently.
        ///
        /// So exactly one machine reports a hit: the one that OWNS the shooter. The effects
        /// enforce it before they raise (<see cref="ElementalTransfer.IsDecidedHere"/>), which is
        /// also the machine that settles the hit's petal drain. On the server that is the host's
        /// own guns and every AI's (AI players are server-owned), recorded directly here; on a
        /// client it is ONLY its own shot, forwarded through the Player object it owns. Until
        /// Oct 2026 the effects raised on every copy and this method was the only filter: a
        /// client dropped a replay by name, but the server credited its replay of a client's
        /// round directly, so one client hit was scored twice (or scored on a hit only the
        /// host's copy landed). Both branches below keep a second line behind the gate: the
        /// server credits only shooters it simulates (<see cref="OwnsAttacker"/>), and a client
        /// forwards only its own name.
        ///
        /// IDENTITY COMES FROM RPC OWNERSHIP, NOT FROM THE NAME STRING: the server credits the
        /// RoundStats of the Player object <see cref="Player.ReportCombatHit_ServerRpc"/>
        /// arrived on, so a client can only ever credit itself.
        /// </summary>
        public void CombatHitLanded(CombatHitStats hit)
        {
            if (string.IsNullOrEmpty(hit.ShooterName)) return;

            if (_allowRecord)
            {
                // The server credits only shooters it simulates. A remote client's hit arrives on
                // ReportCombatHit_ServerRpc instead, which credits without coming through here, so
                // crediting the server's own replay of that client's round as well would score it
                // twice. The reporters already refuse to raise for a shooter owned elsewhere
                // (ElementalTransfer.IsDecidedHere); this is the same rule, OwnsAttacker's form,
                // kept here so a reporter that forgets the gate cannot reopen the double score.
                if (!OwnsAttacker(hit.ShooterName)) return;
                if (gameData.TryGetRoundStats(hit.ShooterName, out IRoundStats shooterStats))
                    CombatHitScoring.Credit(shooterStats, hit.HitClass, gameData.ScoringRule, hit.SupersededRank);
                return;
            }

            var local = gameData.LocalPlayer;
            if (local is Player netPlayer && local.IsLocalUser && local.Name == hit.ShooterName)
                netPlayer.ReportCombatHit_ServerRpc((int)hit.HitClass, hit.SupersededRank);
        }

        /// <summary>
        /// The per-attacker petal ledger credited <paramref name="attackerName"/> with
        /// <paramref name="petals"/> an opponent lost (<see cref="PetalLedger"/>,
        /// <c>Docs/ElementalAbilitySystem/SILENCE.md</c> §6). Server only, like every stat: a client's
        /// take reaches the server's ledger through the victim hull's relay
        /// (<c>NetworkVesselImpactor.ReportPetalsTaken</c>), so it is counted here exactly once. A
        /// name with no round stats (a creature's prism, a pilot who left) is simply not scored.
        /// </summary>
        public void PetalsTaken(string attackerName, int petals)
        {
            if (!_allowRecord) return;
            if (gameData.TryGetRoundStats(attackerName, out IRoundStats stats))
                stats.PetalsTaken += petals;
        }

        public void CrystalCollected(CrystalStats crystalStats)
        {
            if (!_allowRecord) return;

            var playerName = crystalStats.PlayerName;
            if (!gameData.TryGetRoundStats(playerName, out IRoundStats stats))
                return;
            stats.CrystalsCollected++;

            switch (crystalStats.Element)
            {
                case Element.Omni:
                    UpdateStatForPlayer(playerName, s =>
                    {
                        s.OmniCrystalsCollected++;
                    });
                    break;

                case Element.Charge:
                    UpdateStatForPlayer(playerName, s =>
                    {
                        s.ElementalCrystalsCollected++;
                        s.ChargeCrystalValue += crystalStats.Value;
                    });
                    break;

                case Element.Mass:
                    UpdateStatForPlayer(playerName, s =>
                    {
                        s.ElementalCrystalsCollected++;
                        s.MassCrystalValue += crystalStats.Value;
                    });
                    break;

                case Element.Space:
                    UpdateStatForPlayer(playerName, s =>
                    {
                        s.ElementalCrystalsCollected++;
                        s.SpaceCrystalValue += crystalStats.Value;
                    });
                    break;

                case Element.Time:
                    UpdateStatForPlayer(playerName, s =>
                    {
                        s.ElementalCrystalsCollected++;
                        s.TimeCrystalValue += crystalStats.Value;
                    });
                    break;
                case Element.None:
                    break;
                default:
                    throw new ArgumentOutOfRangeException();
            }
        }

        public void ExecuteSkimmerShipCollision(string skimmerPlayerName)
        {
            if (!_allowRecord) return;

            if (!gameData.TryGetRoundStats(skimmerPlayerName, out var roundStats))
                return;
            roundStats.SkimmerShipCollisions++;
        }

        public void ExecuteJoustCollision(string joustPlayerName)
        {
            if (!_allowRecord) return;

            if (!gameData.TryGetRoundStats(joustPlayerName, out var roundStats))
            {
                CSDebug.LogWarning($"[StatsManager] ExecuteJoustCollision: no RoundStats for '{joustPlayerName}'. " +
                    $"Available: [{string.Join(", ", gameData.RoundStatsList.Select(s => $"'{s.Name}'"))}]");
                return;
            }

            roundStats.JoustCollisions++;
            CSDebug.LogVerbose(CSLogChannel.ArcadeMatch, $"[StatsManager] JoustCollision recorded for '{joustPlayerName}': {roundStats.JoustCollisions}");
        }

        public void PrismCreated(PrismStats prismStats)
        {
            if (!_allowRecord) return;

            if (!gameData.TryGetRoundStats(prismStats.OwnName, out var roundStats))
                return;

            roundStats.BlocksCreated++;
            roundStats.PrismsRemaining++;
            roundStats.VolumeCreated += prismStats.Volume;
            roundStats.VolumeRemaining += prismStats.Volume;
            if (InBooks(prismStats)) gameData.VolumeLedger.AddCreated(roundStats.Name, prismStats.Volume);
            else return;
            MirrorBooks(roundStats.Name);
        }

        /// <summary>
        /// The books moved for these pilots: copy their lines into their replicated round stats
        /// (<see cref="IRoundStats.BooksTotal"/>), so a game scored on the books (<see cref="ScoringMetric.VolumeBooks"/>)
        /// reads the same number on every peer. Server only, like every booking.
        /// </summary>
        void MirrorBooks(string pilot, string other = null)
        {
            var books = gameData.VolumeLedger;
            if (!string.IsNullOrEmpty(pilot) && gameData.TryGetRoundStats(pilot, out var a))
                a.BooksTotal = books.Get(pilot).Total;
            if (!string.IsNullOrEmpty(other) && other != pilot && gameData.TryGetRoundStats(other, out var b))
                b.BooksTotal = books.Get(other).Total;
        }

        /// <summary>Does this event move the volume books? Only inside the mode's zone, when it set one (VolumeLedger.Counts).</summary>
        bool InBooks(in PrismStats s) => gameData.VolumeLedger.Counts(s.HasPosition, s.Position);

        /// <summary>
        /// Is a destroyed ENVIRONMENT prism (one with no roster entry - flora, fauna bodies, laid
        /// cell structure) friendly to the player who destroyed it?
        ///
        /// Friendly iff it wore that player's own colour. <see cref="Domains.Blue"/> is the
        /// platform's "no team" sentinel, so neutral mass is hostile to everyone and always
        /// scores. This is the same rule trails already followed ("your own team's mass is worth
        /// nothing"), applied to the rest of the world: before it, every prism in the arena
        /// counted as hostile to every player, including the third of a forest wearing their own
        /// colour, which made domain irrelevant to target choice.
        /// </summary>
        public static bool IsFriendlyEnvironmentPrism(Domains attackerDomain, Domains prismDomain) =>
            prismDomain != Domains.Blue && prismDomain == attackerDomain;

        public void PrismDestroyed(PrismStats prismStats)
        {
            var attackingPlayerName = prismStats.AttackerName;
            var victimPlayerName = prismStats.OwnName;

            var hasVictim = gameData.TryGetRoundStats(victimPlayerName, out IRoundStats victimPlayerStats);

            if (!_allowRecord)
            {
                // CLIENT. Only ENVIRONMENT mass is forwarded - see ForwardEnvironmentKill.
                if (!hasVictim) ForwardEnvironmentKill(prismStats);
                return;
            }

            var hasAttacker = gameData.TryGetRoundStats(attackingPlayerName, out IRoundStats attackerPlayerStats);

            if (hasAttacker && (hasVictim || OwnsAttacker(attackingPlayerName)))
            {
                CreditPrismDestruction(
                    attackerPlayerStats, prismStats.Volume,
                    isFriendly: attackingPlayerName == victimPlayerName
                                || (hasVictim && attackerPlayerStats.Domain == victimPlayerStats.Domain)
                                || (!hasVictim && IsFriendlyEnvironmentPrism(
                                        attackerPlayerStats.Domain, prismStats.OwnDomain)));
            }

            if (!hasVictim) return;
            victimPlayerStats.PrismsRemaining--;
            victimPlayerStats.VolumeRemaining -= prismStats.Volume;

            // The books (VolumeLedger): the victim loses the prism and its shell; an attacker on another team gains it
            // as VD. A pilot's own prisms are on every peer, so this server-side path sees every one of them.
            if (InBooks(prismStats))
            {
                gameData.VolumeLedger.BookLoss(victimPlayerStats.Name, victimPlayerStats.Domain,
                    hasAttacker ? attackerPlayerStats.Name : null,
                    hasAttacker ? attackerPlayerStats.Domain : Domains.Blue,
                    prismStats.Volume + prismStats.ShieldVolume, prismStats.WasSuperShielded);
                MirrorBooks(victimPlayerStats.Name, hasAttacker ? attackerPlayerStats.Name : null);
            }
        }

        /// <summary>
        /// The one place a prism kill moves an attacker's counters, shared by the server's direct
        /// path and the client round-trip (<see cref="Player.ReportEnvironmentPrismDestroyed_ServerRpc"/>)
        /// so the two can never drift apart.
        /// </summary>
        internal static void CreditPrismDestruction(IRoundStats attacker, float volume, bool isFriendly)
        {
            attacker.BlocksDestroyed++;
            attacker.TotalVolumeDestroyed += volume;

            if (isFriendly)
            {
                attacker.FriendlyPrismsDestroyed++;
                attacker.FriendlyVolumeDestroyed += volume;
            }
            else
            {
                attacker.HostilePrismsDestroyed++;
                attacker.HostileVolumeDestroyed += volume;
            }
        }

        /// <summary>
        /// Does THIS machine simulate the named player? On the server that is the host's own
        /// player plus every AI (both server-owned NetworkObjects); a remote client's player is
        /// simulated on that client.
        ///
        /// Used to decide who credits ENVIRONMENT mass. A rostered prism (a trail) exists at the
        /// same place on every peer, so the server's own physics observes a client's ram and
        /// records it - that path is unchanged. Environment mass does NOT: flora and fauna are
        /// spawned per-peer from local Random rolls and the populations diverge (see
        /// <c>CellNetworkSync</c>'s class doc, Docs/ECOSYSTEM.md §7 caveat 4), so the server's
        /// copy of a cactus is somewhere else entirely. If the server credited environment kills
        /// it saw a remote player make, a client would score for destroying trees it never flew
        /// near while the ones it actually shredded scored nothing - and it would double-count
        /// against the client's own report. So each machine credits only the players it simulates.
        ///
        /// <see cref="CombatHitLanded"/> asks the same question for the same reason: a human's
        /// press is replicated, so the server flies its own copy of a client's round, and only the
        /// client's copy (forwarded by RPC) may be credited.
        /// </summary>
        bool OwnsAttacker(string attackerName)
        {
            var players = gameData.Players;
            if (players == null) return true;

            for (int i = 0; i < players.Count; i++)
            {
                var p = players[i];
                if (p == null || p.Name != attackerName) continue;
                return p is not Player netPlayer || !netPlayer.IsSpawned || netPlayer.IsOwner;
            }

            // Unknown attacker (environment-on-environment, a lifeform husk): nobody else will
            // report it, so the server is the right place to account for it.
            return true;
        }

        /// <summary>
        /// CLIENT: forward this machine's OWN environment-mass kill to the server, the same
        /// owner-detects → server-records round-trip <see cref="LifeformKilled"/> and
        /// <see cref="CombatHitLanded"/> use, and for the same underlying reason - the thing that
        /// was destroyed does not exist on the server at the position it was destroyed at.
        ///
        /// Only the local player's own kills are forwarded: every peer simulates every vessel, so
        /// without the name check each client would report the same kill for everyone it can see.
        /// Identity still comes from RPC ownership, not the name - the server credits the Player
        /// object the RPC arrived on.
        /// </summary>
        void ForwardEnvironmentKill(PrismStats prismStats)
        {
            if (string.IsNullOrEmpty(prismStats.AttackerName)) return;

            var local = gameData.LocalPlayer;
            if (local is Player netPlayer && local.IsLocalUser && local.Name == prismStats.AttackerName)
                netPlayer.ReportEnvironmentPrismDestroyed_ServerRpc(prismStats.Volume, (int)prismStats.OwnDomain);
        }

        /// <summary>
        /// CLIENT: forward this machine's OWN steal to the server. Only the local player's, and
        /// only when the name matches - every peer simulates every vessel, so without the check
        /// each client would report the same steal on everyone's behalf. Identity on the far
        /// side still comes from RPC ownership, never from this name.
        /// </summary>
        void ForwardPrismSteal(PrismStats prismStats)
        {
            if (string.IsNullOrEmpty(prismStats.OwnName)) return;

            var local = gameData.LocalPlayer;
            if (local is Player netPlayer && local.IsLocalUser && local.Name == prismStats.OwnName)
                netPlayer.ReportPrismStolen_ServerRpc(
                    prismStats.Volume,
                    new Unity.Collections.FixedString64Bytes(prismStats.AttackerName ?? string.Empty));
        }

        public void PrismRestored(PrismStats prismStats)
        {
            if (!_allowRecord) return;

            var restoringPlayerName = prismStats.OwnName;

            if (!gameData.TryGetRoundStats(restoringPlayerName, out IRoundStats roundStats))
                return;

            roundStats.BlocksRestored++;
            roundStats.PrismsRemaining++;
            roundStats.VolumeRestored += prismStats.Volume;
            roundStats.VolumeRemaining += prismStats.Volume;
            if (InBooks(prismStats)) gameData.VolumeLedger.AddCreated(roundStats.Name, prismStats.Volume);
            else return;
            MirrorBooks(roundStats.Name);
        }

        public void PrismVolumeModified(PrismStats prismStats)
        {
            if (!_allowRecord) return;

            var ownerPlayerName = prismStats.OwnName;

            if (!gameData.TryGetRoundStats(ownerPlayerName, out IRoundStats roundStats))
                return;

            roundStats.VolumeCreated += prismStats.Volume;
            roundStats.VolumeRemaining += prismStats.Volume;

            // The books split the change by sign (Garrett, 2026-11-18): growing is created, shrinking lost. A shield's
            // shell rides ShieldVolume and nets out: up is created, off takes that credit back (VolumeLedger.AddShieldDelta).
            // VolumeCreated keeps its legacy signed sum.
            if (!InBooks(prismStats)) return;
            gameData.VolumeLedger.AddDelta(roundStats.Name, prismStats.Volume);

            // A shell broken by a pilot of another team is theirs to take: the owner's loss and the breaker's VD, as
            // if they had destroyed that much of the prism (Prism.BreakShieldsBy). Any other shell change - raised, timed
            // out, dropped by its owner or a team-mate - nets out of the owner's VC.
            if (prismStats.ShieldVolume < 0f && !string.IsNullOrEmpty(prismStats.AttackerName)
                && gameData.TryGetRoundStats(prismStats.AttackerName, out IRoundStats breaker)
                && breaker.Domain != roundStats.Domain)
            {
                gameData.VolumeLedger.BookLoss(roundStats.Name, roundStats.Domain, breaker.Name, breaker.Domain,
                    -prismStats.ShieldVolume, prismStats.WasSuperShielded);
                MirrorBooks(roundStats.Name, breaker.Name);
            }
            else
            {
                gameData.VolumeLedger.AddShieldDelta(roundStats.Name, prismStats.ShieldVolume);
                MirrorBooks(roundStats.Name);
            }
        }

        /// <summary>
        /// SERVER: credit one stolen prism to the thief. Split out of
        /// <see cref="PrismStolen"/> so the client round-trip
        /// (<c>Player.ReportPrismStolen_ServerRpc</c>) and the server's own local detection
        /// share one accounting rule instead of two copies that drift.
        /// </summary>
        /// <para>The volume books are not moved here: <see cref="BookSteal"/>.</para>
        internal static void CreditPrismSteal(IRoundStats thief, float volume)
        {
            if (thief == null) return;
            thief.PrismStolen++;
            thief.PrismsRemaining++;
            thief.VolumeStolen += volume;
            thief.VolumeRemaining += volume;
        }

        /// <summary>
        /// A steal in the volume books (Garrett, 2026-11-18: a steal counts as both): the thief's VC, and when it was
        /// taken from a pilot of another team, that pilot's loss and the thief's VD too. <paramref name="volume"/> is the
        /// box and any shell the steal carried off. Booked by the server from its OWN field for every thief, local or
        /// remote - the same field its trail destructions, nucleus control and end count are read from - so the books
        /// always describe the prisms the server holds (the client's report moves only the legacy counters).
        /// </summary>
        internal static void BookSteal(VolumeLedger ledger, IRoundStats thief, IRoundStats victim, float volume)
        {
            if (ledger == null || thief == null || volume <= 0f) return;
            ledger.AddCreated(thief.Name, volume);
            if (victim != null) ledger.BookLoss(victim.Name, victim.Domain, thief.Name, thief.Domain, volume);
        }

        /// <summary>
        /// SERVER: debit one stolen prism from its victim - the other half of
        /// <see cref="CreditPrismSteal"/>, shared the same way so the client round-trip and the
        /// server's own detection cannot drift. Before it existed the client path carried only
        /// the thief's half, so a remote client's steal inflated the victim's
        /// PrismsRemaining/VolumeRemaining (URCHIN_BACKLOG U2, Docs/ScoringSystem/BUGS.md B19).
        /// </summary>
        /// <para>The volume books are not moved here: <see cref="BookSteal"/>.</para>
        internal static void DebitPrismSteal(IRoundStats victim, float volume)
        {
            if (victim == null) return;
            victim.PrismsRemaining--;
            victim.VolumeRemaining -= volume;
        }

        public void PrismStolen(PrismStats prismStats)
        {
            // CLIENT: the server never saw this steal - Prism.Steal is entirely local, exactly
            // like the environment-kill and fauna-kill cases below and above. Forward our OWN
            // player's steal and return; without this a client's steals scored nothing at all,
            // for every steal source in the game.
            if (!_allowRecord)
            {
                ForwardPrismSteal(prismStats);
                return;
            }

            var stealingPlayerName = prismStats.OwnName;
            if (!gameData.TryGetRoundStats(stealingPlayerName, out IRoundStats stealingPlayerStats))
                return;
            var hasVictim = gameData.TryGetRoundStats(prismStats.AttackerName, out IRoundStats victimPlayerStats);

            // The volume books read the server's own field for every thief (BookSteal).
            if (InBooks(prismStats))
            {
                BookSteal(gameData.VolumeLedger, stealingPlayerStats, hasVictim ? victimPlayerStats : null,
                    prismStats.Volume + prismStats.ShieldVolume);
                MirrorBooks(stealingPlayerStats.Name, hasVictim ? victimPlayerStats.Name : null);
            }

            // The server must not double-credit a steal a REMOTE player made and then reported
            // for themselves. Same rule as environment kills: each machine accounts only for
            // the players it simulates.
            if (!OwnsAttacker(prismStats.OwnName)) return;

            CreditPrismSteal(stealingPlayerStats, prismStats.Volume);

            // A REMOTE player's steal returned at the OwnsAttacker gate above, so its victim is
            // debited where the credit lands: Player.ReportPrismStolen_ServerRpc, which carries
            // the victim's name for exactly this. Each steal is debited once on either path.
            if (!hasVictim) return;

            DebitPrismSteal(victimPlayerStats, prismStats.Volume);
        }

        public void RegisterAbilityExecuted(AbilityStats abilityStats)
        {
            if (!_allowRecord) return;

            if (!gameData.TryGetRoundStats(abilityStats.PlayerName, out IRoundStats playerStats))
                return;

            switch (abilityStats.ControlType)
            {
                case InputEvents.FullSpeedStraightAction:
                    playerStats.FullSpeedStraightAbilityActiveTime += abilityStats.Duration;
                    break;

                case InputEvents.RightStickAction:
                    playerStats.RightStickAbilityActiveTime += abilityStats.Duration;
                    break;

                case InputEvents.LeftStickAction:
                    playerStats.LeftStickAbilityActiveTime += abilityStats.Duration;
                    break;

                case InputEvents.FlipAction:
                    playerStats.FlipAbilityActiveTime += abilityStats.Duration;
                    break;

                case InputEvents.Button1Action:
                    playerStats.Button1AbilityActiveTime += abilityStats.Duration;
                    break;

                case InputEvents.Button2Action:
                    playerStats.Button2AbilityActiveTime += abilityStats.Duration;
                    break;

                case InputEvents.Button3Action:
                    playerStats.Button3AbilityActiveTime += abilityStats.Duration;
                    break;
            }
        }

        void UpdateStatForPlayer(string playerName, Action<IRoundStats> updateAction)
        {
            if (!gameData.TryGetRoundStats(playerName, out var roundStats))
                return;

            updateAction(roundStats);
        }
    }
}
