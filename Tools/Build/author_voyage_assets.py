#!/usr/bin/env python3
"""Author the voyage CONTENT asset (Docs/Voyages/SLICE.md section 3, Docs/Voyages/DEPTH.md).

A generator in the author_*_assets.py family: deterministic guids, idempotent, --check reports drift and writes
nothing, --self-test proves the checks fire. It owns:

  * Assets/Resources/Voyages/                       folder (VoyageContentSO.ResourcePath: the voyage loads it at runtime)
  * Assets/Resources/Voyages/VoyageContent.asset    the map, crew, jobs, events, seed news, rivals, sagas, the world's
                                                    rates, the Kaiju, the rules' words and the HUD lines, from
                                                    Docs/Voyages/voyage_slice.json
  * Docs/Voyages/voyage_content.json                the SAME content as the C# classes read it (field names, enums as
                                                    numbers): the headless depth harness and the edit-mode depth tests load
                                                    it (Tools/Build/voyage_depth_harness), so the asset and the tests can
                                                    never disagree about what ships
  * Assets/Resources/Voyages/Voyage.asset           the voyage settings (the spec's "toy" block; VoyageToyDefinitionSO.Load)
  * Assets/Resources/Toybox.asset                   one line kept OFF: voyages have their own scene, freestyle stands no harbour

The content asset's `cellPool` (which worlds the locations and lanes are) and the settings' `arkEscort` (the escort asset)
are hand-authored: the generator keeps whatever the assets already hold there.

The model (`to_model`) is built once from the spec with the C# field names, and both the YAML and the JSON are
written from it, so the two outputs are one table.

Usage:
    python3 Tools/Build/author_voyage_assets.py             # write
    python3 Tools/Build/author_voyage_assets.py --check     # report drift, write nothing
    python3 Tools/Build/author_voyage_assets.py --self-test # negative controls
"""
import copy
import functools
import glob
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from author_pilot_assets import (  # noqa: E402  (shared YAML and enum helpers)
    ASSET_META, FOLDER_META, SO_HEADER, ROOT, ascii_ok, enum_values, fnum, read, script_guid, yaml_any,
)
from author_callsign_assets import CALLSIGNS  # noqa: E402

SPEC = "Docs/Voyages/voyage_slice.json"
VOYAGE_CATALOG = "Assets/_SO_Assets/Cell Catalogs/Voyage Cell Catalog.asset"
PILOT_SPEC = "Docs/Pilots/pilots_and_artifacts.json"
OUT_DIR = "Assets/Resources/Voyages"
OUT = OUT_DIR + "/VoyageContent.asset"
TWIN = "Docs/Voyages/voyage_content.json"
SO_CS = "Assets/_Scripts/ScriptableObjects/Voyages/VoyageContentSO.cs"
TOY_CS = "Assets/_Scripts/ScriptableObjects/Voyages/VoyageToyDefinitionSO.cs"
TOY = "Assets/Resources/Voyages/Voyage.asset"
TOYBOX = "Assets/Resources/Toybox.asset"
ARKWAY_SETTINGS_META = "Assets/_SO_Assets/Toys/Wander_WithArk.asset.meta"
ARK_ESCORT_META = "Assets/_SO_Assets/Toys/ArkEscort.asset.meta"
# The Missions cell rules (Frenzy on one domain, the fauna cadence, the nucleus read; Garrett, 2026-12-01): a reference the
# generator writes from the asset's own meta, as it does withArk.
CELL_RULES_META = "Assets/_SO_Assets/Toys/MissionCellRules.asset.meta"
ENUMS_CS = "Assets/_Scripts/Data/Voyages/VoyageEnums.cs"
DOMAINS_CS = "Assets/_Scripts/Data/Enums/Domains.cs"
ELEMENT_CS = "Assets/_Scripts/Data/Enums/Element.cs"

# Every line the voyage HUD and the Voyage window show (VoyageLines in VoyageContentSO.cs). A missing key is a typo.
LINES_FIELDS = [
    "VoyageName", "Depart", "Arrived", "Vaults", "Wreck", "Hold", "HoldProgress", "Done", "Failed", "WaypointSaved", "WaypointResumed", "Stowed", "Extracted",
    "ArkLost", "NoWork", "Following", "FollowerArkLost", "EscortHoldFallen", "EscortHoldThrough", "GuestStays", "ChooseNext",
    "Lair", "Hoard", "Nursery", "Derelict", "Pen", "Shrine", "KaijuHere", "HostileWater", "RivalHere", "RivalOpened",
    "Charted", "Relic", "Delivered", "Convoy", "ProgressStow", "ProgressHold", "ProgressGather", "ProgressCull",
    "ProgressLay", "ProgressRaze", "ProgressObserve", "ProgressMeet",
    "CardRoute", "CardHomeRoute", "CardUnderway", "CardCourse",
    "SeaSpray", "SeaFroth", "SeaWater", "SeaThick", "SeaReef", "CardOpen", "CardClose", "CardDetails", "CardHomeDetails",
    "CardWarnings", "CardWarningSeparator", "CardSquadSeat", "CardSquadSeparator", "MapPlace", "EdgeCaption",
    "EdgeAbove", "EdgeBelow", "EdgeMidplane",
    "MapTierGalaxy", "MapTierArm", "MapTierSector", "MapTierRegion", "MapTierNeighbourhood", "MapTierCell", "MapTierSystem",
    "MapTierGalaxyWhat", "MapTierArmWhat", "MapTierSectorWhat", "MapTierRegionWhat", "MapTierNeighbourhoodWhat",
    "MapTierCellWhat", "MapTierSystemWhat", "MapDiveSol", "MapDiveTumult", "MapReadout", "MapReadoutSlab", "MapLy",
    "MapAbove", "MapBelow", "MapMidplane", "MapInspect", "MapWhere", "MapMinutes", "MapHours", "MapKindStar",
    "MapKindModelStar", "MapKindTumultStar", "MapKindGlobular", "MapKindOpen", "MapUnnamedStar", "MapUnchartedStar",
    "MapStarBody", "MapStarAlso", "MapLight", "MapTypeOB", "MapTypeB", "MapTypeA", "MapTypeF", "MapTypeG", "MapTypeK",
    "MapTypeM", "MapTypeRedSupergiant", "MapTypeGiant", "MapGlobularBody", "MapOpenBody", "MapOpenBodyYoung", "MapOpenAge",
    "MapAgeBillion", "MapAgeMillion", "MapSourceCatalog", "MapSourceModel", "MapSourceTumult", "MapSourceReal",
    "MapSourceProposed", "MapCellLabel", "MapKindCell", "MapCellName", "MapCellBody", "MapCellBerth", "MapSourceCell",
    "MapCellNucleus", "MapCellNucleusHeart", "MapCellNucleusBody", "MapCellNucleusAbove", "MapCellNucleusBelow", "MapCellCytoplasm", "MapCellCytoplasmBody", "MapCellMembrane", "MapCellMembraneHeart", "MapCellMembraneBody", "EdgeCaptionCells", "EdgeSlice",
    "CardBack", "CardPager", "CardPrevious", "CardNext", "CardLevelVoyage", "CardLevelCrew", "CardLevelStory",
    "CardCourseChip", "CardFoundBy", "CardKicker", "CardCourseLabel", "CardCourseValue", "CardSailLabel", "CardSailValue",
    "CardIntensityLabel", "CardIntensityValue", "CardCells", "CardYourArk", "CardDestination", "CardSquadLabel",
    "CardPresetsLabel", "CardNoSquad", "CardConfigure", "CardSetSail", "CardCrew", "CardStory", "CardVoyage", "CardCrewHead",
    "CardCrewNote", "CardCrewJoined", "CardSaveSquad", "CardSaved", "CardSeatLeader", "CardSeatRogueOne", "CardSeatRogueTwo",
    "CardSeatYou", "CardSeatAi", "CardSeatOpen", "CardSettingVessel", "CardSettingPilot", "CardSettingElement",
    "CardSettingArtifact", "CardNoArtifact", "ElementCharge", "ElementMass", "ElementSpace", "ElementTime", "CardStoryHead",
    "CardStoryOptional", "StoryNews", "StoryPlace", "StoryCrew", "StoryCrewBy", "StoryWater", "StoryWaterLine",
    "StoryWaterBy", "StoryWorld", "StoryWorldBy", "StoryLog", "StoryLogLine",
    "BoardRowTitle", "BoardRowBy", "BoardRowMeta", "BoardDistanceLabel", "BoardSailLabel", "BoardIntensityLabel", "BoardIntensityValue", "BoardSquadLabel", "BoardSquadJoined", "BoardSeatWho", "BoardSeatKit", "BoardSeatNotYours", "BoardEditorTitle", "BoardPilotLine", "BoardPilotSwaps", "BoardPilotFlying", "BoardElementLine", "BoardNoArtifactLine", "BoardDone", "BoardUnderway", "BoardSailKey", "BoardDoneKey",
    "BoardKicker", "BoardKickerAlone", "BoardStats", "BoardStepBack", "BoardStepOn", "BoardZoomIn", "BoardZoomOut", "BoardConfigure", "BoardConfigureKey", "BoardBack", "BoardBackKey", "BoardSavePreset", "BoardSavePresetKey", "BoardHangarNote", "BoardPresetWho", "BoardSwapsWith", "SlabChip", "SlabSagaPart", "SlabSagaKicker", "SlabSagaForm", "SlabQuestsKicker", "SlabQuestsName", "SlabQuestsProgress", "SlabQuestKicker", "SlabQuestClaimed", "SlabQuestReady", "SlabQuestNext", "SlabQuestLocked", "SlabQuestClaim", "SlabQuestPlay", "SlabEpisodesKicker", "SlabEpisodesName", "SlabEpisodesSoon", "SlabEpisodesLine", "SlabEpisodesFace", "SlabEpisodesBack", "SlabEpisodesBackKey", "SlabSagaLockedKicker", "SlabSagaLockedLine", "SlabSagaLockedFace",
    "QuestsTitle", "QuestsBack", "QuestsBackKey", "QuestsReady", "QuestsOpen", "QuestsTier3", "QuestsTier4", "QuestsTierFeature", "QuestsGoalDone", "QuestsGoalNext", "QuestsClaimStep", "QuestsClaimUnlocks", "QuestsClaimReady", "QuestsRewardKicker", "QuestsRewardKickerYours", "QuestsRewardKind", "QuestsRewardYours", "QuestsRewardReady", "QuestsRewardLater", "QuestsDomainJade", "QuestsDomainRuby", "QuestsDomainGold", "QuestsDomainBlue", "QuestsAlsoOpens", "QuestsOpened", "QuestsPlayNote",
    "StripSagaKicker", "StripSagaName", "StripEpisodesKicker", "StripEpisodesName", "StripSoon", "StripNotOpen",
    "StepSea", "StepVoyage", "StepArk", "PageBack", "PageBackKey", "SeaFullScreen", "SeaFullScreenBack", "SeaCrew", "SeaCrewHide", "SeaTierWidth", "SeaOpenVoyage", "SeaOfferKicker", "SeaOfferPay", "SeaCrewRecommends", "SeaCrewDrawer", "BriefKicker", "BriefStats", "BriefDifficulty", "BriefRecommended", "BriefRewards", "BriefCrystals", "BriefCrystalsBy", "BriefStanding", "BriefStandingBy", "BriefRole", "BriefStop", "BriefReady", "ArkLobby", "ArkLobbyWith", "ArkSquadHead", "ArkSquadLine", "ArkSquadLineLobby", "ArkYou", "ArkWingmate", "ArkInLobby", "ArkFriendLine", "ArkArtifact", "ArkFlySquad", "ArkFlySquadKey", "ArkBackToLobby", "ArkVoyageLine", "ArkSeatAiShort", "ArkSquadSeparator", "ArkNoSquad", "ArkAiFor", "ArkAiLine", "PickTitle", "PickTitleSeat", "PickKits", "PickKitVoyage", "PickKitLast", "PickKitWho", "PickSees", "PickSeesAll", "PickSeesCrystals", "PickSeesPrisms", "PickSeesLife", "PickSeesVessels", "PickSeesPaths", "PickCount", "PickForVoyage", "PickNote", "PickClose", "SeaOpenNow", "SeaCrewButton", "SeaCrewKey", "SeaLockedLine", "CrewTitle", "CrewLine", "CrewAll", "CrewLeftOut", "CrewOpenNow", "CrewVoyages", "CrewLocked", "CrewOpen", "CrewStops", "CrewLockedPress", "CrewArk", "CrewArkAsks", "CrewAsks", "CrewQuote", "CrewWorlds", "CrewRewards", "CrewTake", "CrewInstead", "CrewInsteadKey", "FactionNone", "FactionMerchant", "FactionHunter", "FactionAristocrat", "FactionPirate", "FactionBountyHunter", "FactionExplorer", "FactionActivist", "FactionThief", "FactionGatherer", "FactionContractor", "FactionSport", "FactionResearcher", "FactionPreservationist", "FactionFirstResponder", "FactionPriest", "FactionDiplomat", "ArkLobbyLine", "ArkFlies", "ArkInvite", "ArkChangeWingmate", "ArkFillSquad", "ArkFillKey", "ArkFillNone", "ArkSailAs", "ArkLobbyLineGuest", "ArkHostSails", "ArkDomainHead", "ArkDomainHeadGuest", "ArkDomainJade", "ArkDomainRuby", "ArkDomainGold", "ArkDomainVotes", "ArkChangeSeat", "ArkChangeSeatKey", "PickSavedHere", "PickSeatNow", "PickSeatLine", "PickSaved", "PickSavedSeat", "PickWordVessel", "PickWordPilot", "PickWordElement", "PickWordArtifact", "KindCourier", "KindHunt", "KindSalvage", "KindDefence", "KindSurvey", "KindHarvest", "KindStudy", "KindRescue", "KindLiberate", "KindBuild", "KindLift", "KindBounty", "KindRite", "KindParley", "KindRaid", "KindTend", "KindExhibition", "KindConvoy", "KindCull", "KindHome", "KindEscort",
]

# The Milestone 2 run screens (Frogma Rev 134 / Rev 137): pause chart, detour vote, rival plate, feed, awards.
LINES_FIELDS += [
    "PauseKicker", "PauseCount", "PauseGoal", "PauseWhere", "PauseWhereCalm", "PauseResume", "PauseResumeKey", "PauseSettings", "PauseLeave", "PauseLeaveParty", "PauseParty", "ChartYou", "ChartYouNext", "ChartStop", "ChartTimer", "ChartWreck", "ChartBloom", "ChartDistress", "ChartPredators", "ChartRivalCrew", "ChartRivalArk", "ChartRunaway", "ChartRivalArkLine", "ChartRunawayLine", "ChartRivalRacing", "ChartRivalAttacking", "ChartRivalRouted", "ChartRivalBroken", "ChartLegendArk", "ChartLegendEvent", "ChartLegendRival", "ChartLegendSquad", "ChartSquadYou", "ChartSquadFriend", "ChartSquadWingmate", "SeaDifficulty", "ToastCoreAnchor", "ToastCoreAnchorSub", "ToastCoreYours", "ToastCoreYoursSub", "ToastCoreWave", "ToastCoreWaveSub", "ToastCoreRetake", "ToastCoreRetakeSub", "ToastCoreTurning", "ToastCoreTurningSub", "ObjectiveCoreGoal", "ObjectiveCoreFigure", "ObjectiveCoreReach", "ObjectiveCoreBuild", "ObjectiveCoreYours", "ObjectiveCoreTurning", "ScoreCoreTitle", "ScoreCoreLostTitle", "ScoreCoreStats", "ScoreVentureCore", "ToastRivalEscaped", "ToastRivalEscapedSub", "ToastRivalTurnBack", "ToastRivalTurnBackSub", "ObjectiveBountyGoal", "ObjectiveBountyReach", "ObjectiveBountyRunaway", "ObjectiveBountyArk", "ObjectiveBountyOpen", "ObjectiveBountyFigure", "ObjectiveBountyArkFigure", "ScoreBountyTitle", "ScoreBountyLostTitle", "ScoreBountyStats", "ScoreBountyRouted", "ScoreBountyBroken", "ScoreBountyEscaped", "ScoreVentureBounty", "SidePort", "SideStarboard", "VerbArrive", "VerbStow", "VerbHold", "VerbGather", "VerbCull", "VerbLay", "VerbRaze", "VerbObserve", "VerbMeet", "VoteAsker", "VoteAskerYours", "VoteAskerFriend", "VoteAskerWingmate", "VoteQuoteWreck", "VoteQuoteBloom", "VoteQuoteDistress", "VoteQuotePredators", "VoteQuoteRival", "VoteQuoteSolo", "VoteCost", "VoteGainWreck", "VoteGainBloom", "VoteGainDistress", "VoteGainPredators", "VoteGainRival", "VoteDetour", "VotePressOn", "VoteDetourWord", "VotePressOnWord", "VoteNoBallot", "VoteBallotHost", "VoteRuleParty", "VoteRuleSolo", "VoteEndChosen", "VoteEndTie", "VoteEndNoPress", "RivalTemper", "TemperCareful", "TemperBold", "TemperGreedy", "RivalHold", "RivalCarrying", "RivalHull", "RivalHullValue", "RivalGuarding", "RivalSilenced", "RivalSilencedFor", "RivalRunning", "RivalTurningBack", "RivalNoteArk", "RivalNoteArkOpen", "RivalNoteBroken", "RivalNoteRunaway", "RivalNoteRunawayPart", "RivalNoteRouted", "ToastCellNamed", "ToastCellNamedSub", "ToastCellNamedSubCalm", "ToastEventNext", "ToastEventNextSub", "ToastDetour", "ToastDetourSub", "ToastJoins", "ToastJoinsSub", "ToastRivalHere", "ToastRivalHereSub", "ToastRivalAttack", "ToastRivalAttackSub", "ToastRivalArk", "ToastRivalArkSub", "ToastRivalOpen", "ToastRivalOpenSub", "ToastRivalBurst", "ToastRivalBurstSub", "ToastRunaway", "ToastRunawaySub", "ToastRout", "ToastRoutSub", "AwardsKicker", "AwardsTitleDone", "AwardsTitleMissed", "AwardsYou", "AwardsSeat", "AwardsPay", "AwardTopSalvager", "AwardTopSalvagerLine", "AwardWall", "AwardWallLine", "AwardRivalBreaker", "AwardRivalBreakerLine", "AwardHunter", "AwardHunterLine", "AwardCrew", "AwardCrewLine", "AwardsLostKicker", "AwardsLostTitle", "AwardsLostLine",
]

# Crystal Run (Docs/Voyages/CRYSTAL_RUN.md): the objective box, the toasts and the end-of-voyage scoreboard.
LINES_FIELDS += [
    "ObjectiveRaidKicker", "ObjectiveVoyageKicker", "ObjectiveRaidGoal", "ObjectiveCrystals", "ObjectiveCount", "ObjectiveElement",
    "ObjectiveElementSeparator", "ObjectiveHull", "ObjectiveBreach", "ObjectiveCell", "ObjectiveCalm", "ObjectiveHostile",
    "ObjectiveGoalMet", "ObjectiveHomeKicker", "ObjectiveHomeGoal", "ObjectiveAtStake",
    "ToastCellCalm", "ToastCellHostile", "ToastFinalCell", "ToastGoalReached",
    "ScoreKickerDone", "ScoreKickerFailed", "ScoreKickerLost", "ScoreKickerDocked", "ScoreRaidTitle", "ScoreRaidStats", "ScoreVoyageStats",
    "ScoreEscortTitle", "ScoreEscortStats", "ScoreEscortVoyageStats", "ScoreLostTitle", "ScoreDockedTitle", "ScoreDockedStats", "ScoreHull",
    "ScoreHullValue", "ScoreColSeat", "ScoreColCrystals", "ScoreColKills", "ScoreRowSeat", "ScoreRowYou", "ScoreRewards",
    "ScoreStolen", "ScoreStolenBy", "ScoreStolenSeparator", "ScorePay", "ScoreEscortPay", "ScoreRewardValue",
    "ScoreAtStake", "ScoreBanked", "ScoreFinish", "ScoreFinishLine", "ScoreVenture", "ScoreVentureRaid",
    "ScoreVentureEscort", "ScoreDone", "ScoreDoneLine", "ScoreHostChooses", "ScoreKeepFlying", "ScoreFinishKey", "ScoreVentureKey",
    "ToastCellHostileSub", "ToastCellCalmSub", "ToastSetOff", "ToastSetOffSub", "ToastHome",
    "ToastHomeSub", "ObjectiveDestinationTag", "ObjectiveCalmTag", "ObjectiveHostileTag", "ObjectiveCellName",
    "ToastArkUnderAttack", "ToastArkUnderAttackSub", "ToastBreachClose", "ToastBreachCloseSub", "ObjectiveEscortKicker", "ObjectiveEscortGoal", "ObjectiveEscortGoalNoBreach", "ObjectiveArkBound", "ObjectiveArkInside", "ObjectiveActionAssault", "ObjectiveActionIncoming", "ObjectiveActionUnderAttack", "ObjectiveActionHealing", "ObjectiveEscortHostile", "ObjectiveEscortCalm", "ObjectiveStripEscort", "ObjectiveStripHull", "ObjectiveStripPlace", "ObjectiveStripHostile", "ObjectiveStripCalm", "ObjectiveStripElement", "ScoreColGuarded", "ScoreColScore", "ScoreTryAgain", "ScoreTryAgainLine",
    "ToastAnchored", "ToastAnchoredSub", "ToastAnchorClosing", "ToastAnchorClosingSub", "ToastWeighed", "ToastBanked", "ToastBankedSub", "ToastCrystal", "ToastCrystalCarrySub", "ToastSpilled", "ToastSpilledSub", "ObjectiveStripAnchor", "ObjectiveStripCarried", "ToastGoalReachedSub", "PauseCompleteAndSail", "ObjectiveStripComplete", "ObjectiveStripArkHull", "ObjectiveRailLabel", "ObjectiveStripLeaking", "PlateCount", "PlateGoal", "PlateAboard", "PlateHull", "PlateHullTag", "PlateCarried", "PlateSails", "PlateUnderAttack", "PlateLeaking", "PlateAssault", "PlateIncoming", "PlateGoalMet", "PlateHome", "PlatePlace", "ChipCount", "ChipCarried", "ChipHull", "ChipClock", "ToastHullLeaking", "ToastHullLeakingSub", "ToastRaiders", "ToastRaidersSub", "ToastKaiju", "ToastKaijuSub", "PilotBriefTitle", "PilotBrief", "ScoreQuoteMet", "ScoreQuoteMissed", "ScoreQuoteDocked", "ScoreQuoteLost", "ToastGoalMissed", "ToastGoalMissedSub", "ScoreRetryRaid", "ToastStray", "ToastStraySub", "ToastStrayCarrySub", "ToastRecalled", "ToastRecalledSub", "ToastRecalledLostSub", "ScoreFinishHere", "ScoreFinishHereLine", "ScoreFinishHereKey", "ScoreSailHome", "ScoreSailHomeLine",
]

# The Heist and the Leviathan (Docs/Voyages/HEIST_AND_LEVIATHAN.md; Shombith 2026-11-29): toasts, objective box, end board.
LINES_FIELDS += [
    "ToastHeistArk", "ToastHeistArkSub", "ToastHeistTaken", "ToastHeistTakenSub", "ToastHeistDropped", "ToastHeistDroppedSub", "ToastHeistReturned", "ToastHeistReturnedSub", "ToastHeistBanked", "ToastHeistBankedSub", "ToastHeistEscaped", "ToastHeistEscapedSub", "ObjectiveHeistGoal", "ObjectiveHeistReach", "ObjectiveHeistGuarded", "ObjectiveHeistCarried", "ObjectiveHeistCarriedYou", "ObjectiveHeistLoose", "ObjectiveHeistFigure", "ObjectiveHeistFigureOut", "ScoreHeistTitle", "ScoreHeistLostTitle", "ScoreHeistStats", "ScoreVentureHeist", "ToastLeviathanWakes", "ToastLeviathanWakesSub", "ToastLeviathanGrows", "ToastLeviathanGrowsSub", "ToastLeviathanCornered", "ToastLeviathanCorneredSub", "ToastLeviathanFelled", "ToastLeviathanFelledSub", "ToastLeviathanEscaped", "ToastLeviathanEscapedSub", "ObjectiveLeviathanGoal", "ObjectiveLeviathanWaking", "ObjectiveLeviathanLured", "ObjectiveLeviathanHull", "ObjectiveLeviathanCornered", "ObjectiveLeviathanFigure", "ScoreLeviathanTitle", "ScoreLeviathanLostTitle", "ScoreLeviathanStats", "ScoreVentureLeviathan",
]

# The Ark Race (Docs/Voyages/ARK_RACE.md; Shombith 2026-11-30): start panel, toasts, pause orders, objective box, end board.
LINES_FIELDS += [
    "KindRace", "RaceArkJade", "RaceArkRuby", "RaceArkGold", "RaceRouteThicket", "RaceRouteBadlands", "RaceRouteKaiju", "RaceCellStop", "RaceCellStopLine", "RaceCellChoice", "RaceCellChoiceLine", "RaceReady", "RaceReadyKey", "RaceReadyWaiting", "RaceGo", "RaceReadyHint", "RaceBoardKicker", "RaceBoardYou", "RaceBoardHold", "RaceBoardHull", "RaceBoardHeld", "RaceBoardRunIn", "RaceBoardLeg", "RaceBoardStop", "RaceBoardAnchored", "RaceBoardIn", "RaceBoardOut", "ToastRaceLeg", "ToastRaceThicketSub", "ToastRaceBadlandsSub", "ToastRaceKaijuSub", "ToastRaceStop", "ToastRaceStopSub", "ToastRaceSailOn", "ToastRaceSailOnSub", "ToastRaceHookwater", "ToastRaceHookwaterSub", "ToastRaceAnchored", "ToastRaceAnchoredSub", "PauseRaceStop", "PauseRaceStopCancel", "PauseRaceSailOn", "ToastRaceBank", "ToastRaceBankSub", "ToastRaceArkIn", "ToastRaceArkInSub", "ToastRaceArkOut", "ToastRaceArkOutSub", "ToastRaceHullLow", "ToastRaceHullLowSub", "ObjectiveRaceGoal", "ObjectiveRaceFigure", "ObjectiveRaceHeld", "ObjectiveRaceCount", "ObjectiveRaceRoute", "ObjectiveRaceStop", "ObjectiveRaceAnchored", "ObjectiveRaceBank", "ObjectiveRaceWaitBank", "ObjectiveRaceHull", "ScoreRaceTitle", "ScoreRaceLostTitle", "ScoreRaceOutTitle", "ScoreRaceNoneTitle", "ScoreRaceStats", "ScoreRaceStanding", "ScoreRaceStandingOut", "ScoreRaceStandingSeparator", "ScoreRaceFinish", "ScoreRaceFinishLine", "ScoreRaceAgain", "ScoreRaceAgainLine", "RaceStripStart", "RaceStripRunIn", "RaceStripLeg", "RaceStripStop", "RaceStripAnchored", "RaceStripHookwater", "RaceStripBank", "RaceStripOut", "RaceMapTitle", "RaceMapYou", "RaceOrdersTitle", "RaceOrderKey", "RacePanelsKey", "RacePanelsHide", "RaceMenuKey", "RaceMenuOrders", "RaceHoldStop", "RaceHoldStopLine", "RaceHoldCancel", "RaceHoldCancelLine", "RaceHoldSailOn", "RaceHoldSailOnLine", "RaceBankKicker", "RaceHeldLine", "RaceLegendNext", "RaceLegendHoops", "RaceLegendPassed",
]

# Ark Race round 5 (Shombith 2026-12-03): the boost, the pass calls, the finish card and the race end board.
LINES_FIELDS += [
    "ToastRaceBoost", "ToastRaceBoostSub", "RaceBoostIn", "RaceBoostOn", "ToastRacePassYou", "ToastRaceYouPass", "ToastRacePass", "ToastRacePassSub", "RacePlace1", "RacePlace2", "RacePlace3", "RacePlaceOut", "RaceFinishKicker", "RaceFinishTitle", "RaceFinishLine", "RaceEndKicker", "RaceEndTitleWon", "RaceEndTitle", "RaceEndTitleOut", "RaceEndBanked", "RaceEndBankedOut", "RaceEndIn", "RaceEndInYou", "RaceEndOut", "RaceEndSailing", "RaceEndCrew", "RaceEndCollected", "RaceEndYou", "RaceEndWingmate", "RaceEndAi", "RaceEndFriend", "RaceEndTop", "RaceEndBest",
]

# The Lamplighter at Lastlight (Docs/Voyages/LAMPLIGHTER.md; Shombith 2026-12-08, Frogma Rev 180 A, HUD A).
LINES_FIELDS += [
    "ToastLampMet", "ToastLampMetMend", "ToastLampMetStrip", "ToastLampElement", "ToastLampElementSub", "ToastLampRelit", "ToastLampRelitSub", "ToastLampBroke", "ToastLampBrokeSub", "ToastLampTaken", "ToastLampTakenSub", "ToastLampDropped", "ToastLampDroppedSub", "ToastLampBanked", "ToastLampBankedSub", "ToastLampLost", "ToastLampLostSub", "ObjectiveLampGoal", "ObjectiveLampReach", "ObjectiveLampMend", "ObjectiveLampMendCarried", "ObjectiveLampStrip", "ObjectiveLampLoose", "ObjectiveLampCarried", "ObjectiveLampCarriedYou", "ObjectiveLampFigure", "ScoreLampMendTitle", "ScoreLampStripTitle", "ScoreLampLostTitle", "ScoreLampStats", "ScoreLampLamp", "ScoreLampMood", "ScoreLampMove", "ScoreLampLeaves", "BriefForkHead", "BriefForkMood", "BriefForkMove",
]

# Crystal Run's job keys (JobTemplate in VoyageContent.cs): an always-offered job counted from the moment the Ark sails.
def crystal_run_fields(j):
    return {"Always": bool(j.get("always", False)), "CountsUnderway": bool(j.get("countsUnderway", False)),
            "Cells": int(j.get("cells", 0)), "VentureGoal": j.get("ventureGoal", 0), "VentureCells": int(j.get("ventureCells", 0)),
            "GoalPerCell": j.get("goalPerCell", 0)}


def crystal_run_errors(j):
    errors = []
    if int(j.get("cells", 0)) < 0 or int(j.get("ventureCells", 0)) < 0 or float(j.get("ventureGoal", 0)) < 0:
        errors.append(f"{j['id']}: cells, ventureCells and ventureGoal are 0 or more")
    if j.get("countsUnderway") and j.get("verb", "Arrive") != "Gather":
        errors.append(f"{j['id']}: countsUnderway counts crystals, so its verb is Gather")
    for key, kind in (("cellWorlds", str), ("cellAnchorSeconds", (int, float)), ("cellLife", (int, float))):
        vals = j.get(key, [])
        if not isinstance(vals, list) or any(isinstance(v, bool) or not isinstance(v, kind) for v in vals):
            errors.append(f"{j['id']}: {key} must be a list, one entry per cell of the leg")
        elif kind is not str and any(v < 0 for v in vals):
            errors.append(f"{j['id']}: {key} entries are 0 or more")
    if j.get("always") and j["id"] == "job.return":
        errors.append("job.return is the way home, never an always-offered job")
    return errors


# The world's rates (VoyageWorldRules in VoyageContent.cs): spec key -> (C# field, kind). Every one is written.
WORLD_FIELDS = [
    ("boardSize", "BoardSize", int), ("newsLifeDays", "NewsLifeDays", int), ("restockDays", "RestockDays", int),
    ("wreckDays", "WreckDays", int), ("bloomDays", "BloomDays", int), ("notorietyDecayDays", "NotorietyDecayDays", int),
    ("bountyAt", "BountyAt", int), ("ladenRumourAt", "LadenRumourAt", int), ("rivalVaultSeconds", "RivalVaultSeconds", float),
    ("legProfile", "LegProfile", list), ("tierThresholds", "TierThresholds", list), ("intensityPay", "IntensityPay", list),
    ("hopsPay", "HopsPay", float), ("tierPay", "TierPay", list), ("freshnessPerDay", "FreshnessPerDay", float),
    ("freshnessFloor", "FreshnessFloor", float), ("maxTicksAway", "MaxTicksAway", int), ("pressureDrift", "PressureDrift", float),
    ("rivalSuccessBase", "RivalSuccessBase", float), ("rivalStrengthWeight", "RivalStrengthWeight", float),
    ("rivalIntensityWeight", "RivalIntensityWeight", float), ("rivalPressureWeight", "RivalPressureWeight", float),
    ("rivalWreckChance", "RivalWreckChance", float), ("rivalRespawnDays", "RivalRespawnDays", int),
    ("lairPopulation", "LairPopulation", float), ("penPopulation", "PenPopulation", float),
    ("pressurePopulation", "PressurePopulation", float), ("bloomPopulation", "BloomPopulation", float),
    ("aidPressure", "AidPressure", float), ("breachPressure", "BreachPressure", float), ("failurePressure", "FailurePressure", float),
]

# The rules' own words (VoyageWords): spec key -> C# field.
WORDS_FIELDS = [
    ("restockNews", "RestockNews"), ("bountyOnYou", "BountyOnYou"), ("bountyOnRival", "BountyOnRival"),
    ("ladenRumour", "LadenRumour"), ("aidNews", "AidNews"), ("breachNews", "BreachNews"), ("harvestNews", "HarvestNews"),
    ("heldNews", "HeldNews"), ("rivalFellNews", "RivalFellNews"), ("rivalRace", "RivalRace"), ("nemesis", "Nemesis"),
    ("charted", "Charted"), ("relicFound", "RelicFound"), ("standingUp", "StandingUp"), ("wanted", "Wanted"),
    ("warningPressure", "WarningPressure"), ("warningRival", "WarningRival"), ("warningKaiju", "WarningKaiju"),
    ("warningBounty", "WarningBounty"), ("warningLaden", "WarningLaden"), ("warningHeld", "WarningHeld"),
    ("chronicleDelivered", "ChronicleDelivered"), ("roleAny", "RoleAny"), ("roleGuardian", "RoleGuardian"),
    ("roleDestroyer", "RoleDestroyer"), ("roleCultivator", "RoleCultivator"), ("tierStranger", "TierStranger"),
    ("tierKnown", "TierKnown"), ("tierTrusted", "TierTrusted"), ("relationCoOp", "RelationCoOp"),
    ("relationRace", "RelationRace"), ("relationHostile", "RelationHostile"),
]

KAIJU_FIELDS = [
    ("enabled", "Enabled", bool), ("name", "Name", str), ("huntJob", "HuntJob", str), ("respawnDays", "RespawnDays", int),
    ("moveDays", "MoveDays", int), ("cullGoal", "CullGoal", float), ("cullStep", "CullStep", float),
    ("populationPerTier", "PopulationPerTier", float), ("sighted", "SightedLine", str), ("moved", "MovedLine", str),
    ("felled", "FelledLine", str),
]

TOY_COLORS = ("routeColor", "hereColor", "portColor", "vaultColor", "coreColor", "lairColor", "nurseryColor", "shrineColor",
              "unchartedColor", "laneColor")
TOKENS = {"from", "to", "about", "pilot", "rival", "n", "kaiju", "relic", "saga", "faction", "tier", "holder", "home",
          "count", "seconds", "done", "goal", "percent"}
SEALED = ("VaultField", "Hoard")
# A voyage type's own name is never a voyage's title (Docs/Voyages/MILESTONE_2.md section 2).
TYPE_NAMES = {"salvage", "escort", "escort the ark", "bounty", "hold the core", "piracy", "crystal run", "heist", "leviathan",
              "lure the leviathan", "race", "ark race"}
PORTS = ("Port", "Harbour")


def variants(v):
    """A line in the spec is one string or a list of ways to say it; the model keeps the first as the line and all of them."""
    if v is None or v == "":
        return []
    return [v] if isinstance(v, str) else list(v)


def first(v):
    vs = variants(v)
    return vs[0] if vs else ""


def guid_for(name):
    return hashlib.md5(f"CosmicShore/Voyages/{name}".encode()).hexdigest()


def load(rel):
    return json.loads(read(rel))


def pilot_ids():
    return {f"pilot.callsign.{word.lower()}" for _, word, _ in CALLSIGNS}


def artifact_ids():
    return {a["id"] for a in load(PILOT_SPEC)["artifacts"]}


def enums():
    return {
        "exp": enum_values(ENUMS_CS, "VoyageExperience"),
        "fac": enum_values(ENUMS_CS, "FactionType"),
        "kinds": enum_values(ENUMS_CS, "JobKind"),
        "verbs": enum_values(ENUMS_CS, "WorkVerb"),
        "roles": enum_values(ENUMS_CS, "SquadRole"),
        "tags": enum_values(ENUMS_CS, "NewsTag"),
        "places": enum_values(ENUMS_CS, "NewsPlace"),
        "abouts": enum_values(ENUMS_CS, "NewsAbout"),
        "tempers": enum_values(ENUMS_CS, "RivalTemper"),
        "domains": enum_values(DOMAINS_CS, "Domains"),
        "elements": enum_values(ELEMENT_CS, "Element"),
    }


# ── Validation ───────────────────────────────────────────────────────────────

@functools.lru_cache(maxsize=1)
def sea_worlds():
    """The names (CellName) of the cells the voyage scene lists, which are the worlds a location may name."""
    paths = {}
    for meta in glob.glob(os.path.join(ROOT, "Assets/_SO_Assets/Cell Configs/**/*.asset.meta"), recursive=True):
        with open(meta, encoding="utf-8") as fh:
            paths[re.search(r"guid: (\w{32})", fh.read()).group(1)] = meta[:-5]
    names = set()
    # The scene's Cell names a catalog, which lists its worlds by guid and loads each on demand (Docs/ON_DEMAND_ASSETS.md).
    keys = re.search(r"(?m)^    keys:\n((?:    - \w{32}\n)+)", read(VOYAGE_CATALOG).replace("\r\n", "\n"))
    for g in re.findall(r"- (\w{32})", keys.group(1) if keys else ""):
        if g in paths:
            with open(paths[g], encoding="utf-8") as fh:
                names.add(re.search(r"(?m)^  CellName: *(.*?)\s*$", fh.read()).group(1))
    return names


def validate(spec):
    """Problems an author must fix, one per line (the C# VoyageContent.Validate checks the structural ones at runtime)."""
    errors = []
    e = enums()
    pilots, artifacts = pilot_ids(), artifact_ids()

    def text(where, t, tokens=True):
        if not isinstance(t, str) or not ascii_ok(t):
            errors.append(f"{where}: text must be printable ASCII")
            return
        # The rules fill a fixed vocabulary; the Voyage window's own lines (hud.*) carry the window's tokens.
        if tokens:
            for tok in re.findall(r"\{(\w+)\}", t):
                if tok not in TOKENS:
                    errors.append(f"{where}: unknown token {{{tok}}}")

    locs = {}
    for l in spec["locations"]:
        if l["id"] in locs:
            errors.append(f"location id {l['id']} is used twice")
        locs[l["id"]] = l
        if l["experience"] not in e["exp"]:
            errors.append(f"{l['id']}: unknown experience {l['experience']}")
        text(l["id"], l["name"])
        text(l["id"], l.get("blurb", ""))
        if len(l.get("chart", [])) != 3:
            errors.append(f"{l['id']}: chart needs three numbers")
        g = l.get("galaxy")
        if g is not None:
            if len(g) != 3 or not all(isinstance(v, (int, float)) for v in g):
                errors.append(f"{l['id']}: galaxy needs three numbers (x, y, z in light years)")
            elif abs(g[2]) > 500:
                errors.append(f"{l['id']}: galaxy z {g[2]} is outside the disk (500 ly either side of the midplane)")
            elif (g[0] ** 2 + g[1] ** 2) ** 0.5 < 80:
                errors.append(f"{l['id']}: galaxy position is inside the Heart's closed well")
        if l.get("world") and l["world"] not in sea_worlds():
            errors.append(f"{l['id']}: {VOYAGE_CATALOG} lists no cell named {l['world']}")
        if l["experience"] in SEALED:
            if l.get("vaults", 0) < 1 or not l.get("finds"):
                errors.append(f"{l['id']}: a vault field or hoard needs vaults and finds")
            for a in l.get("finds", []):
                if a not in artifacts:
                    errors.append(f"{l['id']}: find {a} is no artifact in {PILOT_SPEC}")
        if l["experience"] == "Harbour" and l.get("home") not in ("Jade", "Ruby", "Gold"):
            errors.append(f"{l['id']}: a harbour needs a home domain (Jade, Ruby or Gold)")
        if not 0 <= float(l.get("restPressure", 0)) <= 3:
            errors.append(f"{l['id']}: restPressure must be 0 to 3")
        if not 0 <= int(l.get("restBloom", 0)) <= 3:
            errors.append(f"{l['id']}: restBloom must be 0 to 3")
        if l.get("uncharted") and l["experience"] in PORTS:
            errors.append(f"{l['id']}: an uncharted port makes no sense (every port is known)")
    for d in ("Jade", "Ruby", "Gold"):
        if not any(l["experience"] == "Harbour" and l.get("home") == d for l in spec["locations"]):
            errors.append(f"no harbour for {d}")

    adj = {k: set() for k in locs}
    for lane in spec["lanes"]:
        for end in ("from", "to"):
            if lane[end] not in locs:
                errors.append(f"a lane names unknown location {lane[end]}")
        if lane["from"] in adj and lane["to"] in adj:
            adj[lane["from"]].add(lane["to"])
            adj[lane["to"]].add(lane["from"])
        if lane.get("cells", 1) < 0:
            errors.append(f"lane {lane['from']}-{lane['to']} has a negative length")
        profile = lane.get("profile", [])
        if profile and len(profile) != lane.get("cells", 1):
            errors.append(f"lane {lane['from']}-{lane['to']}: profile has {len(profile)} entries for {lane.get('cells', 1)} cells")
        if any(p <= 0 for p in profile):
            errors.append(f"lane {lane['from']}-{lane['to']}: a profile entry must be above 0")
    # Every location can be reached from every harbour: a job may point anywhere.
    if locs:
        start = next(iter(locs))
        seen, todo = {start}, [start]
        while todo:
            for n in adj.get(todo.pop(), ()):
                if n not in seen:
                    seen.add(n)
                    todo.append(n)
        for k in locs:
            if k not in seen:
                errors.append(f"{k} cannot be reached by any lane")
        # The charted sea holds together without the uncharted places: they are leaves found from it.
        charted = [k for k, l in locs.items() if not l.get("uncharted")]
        if charted:
            seen, todo = {charted[0]}, [charted[0]]
            while todo:
                for n in adj.get(todo.pop(), ()):
                    if n in seen or locs[n].get("uncharted"):
                        continue
                    seen.add(n)
                    todo.append(n)
            for k in charted:
                if k not in seen:
                    errors.append(f"{k} can only be reached through an uncharted place")
        for k, l in locs.items():
            if l.get("uncharted") and not any(not locs[n].get("uncharted") for n in adj.get(k, ())):
                errors.append(f"uncharted {k} has no lane to a charted place: nobody could ever find it")

    seen_pilots = set()
    crew_types = set()
    for p in spec["crew"]:
        if p["pilot"] not in pilots:
            errors.append(f"crew {p['name']}: {p['pilot']} is no callsign pilot")
        if p["pilot"] in seen_pilots:
            errors.append(f"two crew people on {p['pilot']} (one person per callsign per crew)")
        seen_pilots.add(p["pilot"])
        if p["faction"] not in e["fac"] or p["faction"] == "None":
            errors.append(f"crew {p['name']}: unknown faction type {p['faction']}")
        crew_types.add(p["faction"])
        text(p["name"], p["name"])
        text(p["name"], p.get("story", ""))
    for missing in sorted(pilots - seen_pilots):
        errors.append(f"no crew person on {missing}: every callsign pilot brings work")

    events = {ev["id"] for ev in spec["events"]}
    job_ids = set()
    jobs = {}
    for j in spec["jobs"]:
        if j["id"] in job_ids:
            errors.append(f"job id {j['id']} is used twice")
        job_ids.add(j["id"])
        jobs[j["id"]] = j
        if j["kind"] not in e["kinds"]:
            errors.append(f"{j['id']}: unknown kind {j['kind']}")
        if j["faction"] not in e["fac"] or (j["faction"] == "None" and j["id"] != "job.return" and not j.get("always")):
            errors.append(f"{j['id']}: unknown faction type {j['faction']}")
        if j["needs"] not in e["tags"]:
            errors.append(f"{j['id']}: unknown news tag {j['needs']}")
        if j["goes"] not in e["exp"]:
            errors.append(f"{j['id']}: unknown experience {j['goes']}")
        if j["element"] not in e["elements"]:
            errors.append(f"{j['id']}: unknown element {j['element']}")
        verb = j.get("verb", "Arrive")
        if verb not in e["verbs"]:
            errors.append(f"{j['id']}: unknown verb {verb}")
        if j.get("role", "Any") not in e["roles"]:
            errors.append(f"{j['id']}: unknown role {j.get('role')}")
        if verb not in ("Arrive", "Meet") and float(j.get("goal", 0)) <= 0 and not (verb == "Hold" and j.get("goal", 0) == 0):
            errors.append(f"{j['id']}: {verb} needs a goal above 0")
        if not 0 <= float(j.get("hullFloor", 0)) <= 1:
            errors.append(f"{j['id']}: hullFloor must be 0 to 1")
        if not 0 <= float(j.get("breachHull", 0)) <= 0.95:
            errors.append(f"{j['id']}: breachHull must be 0 to 0.95")
        cells = j.get("hostileCells", [])
        if not isinstance(cells, list) or any(not isinstance(c, bool) for c in cells):
            errors.append(f"{j['id']}: hostileCells must be a list of true/false, one per cell of the leg")
        if not 0 <= int(j.get("tier", 0)) <= 2:
            errors.append(f"{j['id']}: tier must be 0 to 2")
        errors.extend(crystal_run_errors(j))
        for k in ("onSuccess", "onFail"):
            if j[k] and j[k] not in events:
                errors.append(f"{j['id']}: {k} names unknown event {j[k]}")
        for k in ("title", "summary"):
            text(j["id"], j[k])
        for k in ("success", "fail"):
            for v in variants(j[k]):
                text(j["id"], v)
        text(j["id"], j.get("chronicle", ""))
    if "job.return" not in job_ids:
        errors.append("no job.return (the way home every board offers)")
    # Every faction type on the crew brings some work (DEPTH.md section 4: every pilot card matters).
    for f in sorted(crew_types):
        if f != "None" and not any(j["faction"] == f and j["id"] != "job.return" for j in spec["jobs"]):
            errors.append(f"faction type {f} has no job template: its pilots would bring nothing anywhere")

    for ev in spec["events"]:
        for w in ev["writes"]:
            if w["tag"] not in e["tags"] or w["at"] not in e["places"] or w["about"] not in e["abouts"]:
                errors.append(f"{ev['id']}: a write names an unknown tag, place or subject")
            if w["about"] == "AnotherOf" and w.get("aboutExperience", "Harbour") not in e["exp"]:
                errors.append(f"{ev['id']}: a write names an unknown aboutExperience")
            if w["tag"] != "None" and not variants(w.get("line", "")):
                errors.append(f"{ev['id']}: a news write with no line")
            for v in variants(w.get("line", "")):
                text(ev["id"], v)
    for s in spec["seeds"]:
        if s["port"] not in locs or s["about"] not in locs:
            errors.append(f"seed news at {s['port']} about {s['about']} names an unknown location")
        elif locs[s["port"]]["experience"] not in PORTS:
            errors.append(f"seed news at {s['port']}: only ports and harbours keep news")
        if s["tag"] not in e["tags"]:
            errors.append(f"seed news: unknown tag {s['tag']}")
        text("seed", s["line"])
    for w in spec["seedWrecks"]:
        if w["at"] not in locs:
            errors.append(f"seed wreck at unknown location {w['at']}")
        for a in w["artifacts"]:
            if a not in artifacts:
                errors.append(f"seed wreck at {w['at']}: {a} is no artifact")
    for k, v in spec.get("lines", {}).items():
        text(f"lines.{k}", v)

    rival_ids = set()
    for r in spec.get("rivals", []):
        if r["id"] in rival_ids:
            errors.append(f"rival id {r['id']} is used twice")
        rival_ids.add(r["id"])
        if r["home"] not in locs:
            errors.append(f"rival {r['id']}: unknown home {r['home']}")
        if r["faction"] not in e["fac"] or r["faction"] == "None":
            errors.append(f"rival {r['id']}: unknown faction type {r['faction']}")
        if r["domain"] not in ("Jade", "Ruby", "Gold"):
            errors.append(f"rival {r['id']}: domain must be Jade, Ruby or Gold")
        if not 1 <= int(r.get("strength", 1)) <= 3:
            errors.append(f"rival {r['id']}: strength must be 1 to 3")
        if r.get("temper", "Careful") not in e["tempers"]:
            errors.append(f"rival {r['id']}: unknown temper {r.get('temper')}")
        if not r.get("hulls"):
            errors.append(f"rival {r['id']}: no hulls")
        for k in ("name", "story", "arrive", "fall", "win"):
            text(r["id"], r.get(k, ""))

    chapter_ids = set()
    for s in spec.get("sagas", []):
        if s.get("startPort") and s["startPort"] not in locs:
            errors.append(f"saga {s['id']}: unknown startPort {s['startPort']}")
        elif s.get("startPort") and locs[s["startPort"]]["experience"] not in PORTS:
            errors.append(f"saga {s['id']}: startPort must be a port or harbour")
        relic = s.get("relic", {})
        if relic.get("kind") not in artifacts:
            errors.append(f"saga {s['id']}: relic kind {relic.get('kind')} is no artifact")
        if not relic.get("name"):
            errors.append(f"saga {s['id']}: the relic has no name")
        text(s["id"], s.get("name", ""))
        text(s["id"], relic.get("name", ""))
        text(s["id"], relic.get("lore", ""))
        chapters = s.get("chapters", [])
        if not chapters:
            errors.append(f"saga {s['id']}: no chapters")
        ids_here = {c["id"] for c in chapters}
        for c in chapters:
            if c["id"] in chapter_ids:
                errors.append(f"chapter id {c['id']} is used twice")
            chapter_ids.add(c["id"])
            if c["faction"] not in e["fac"] or c["faction"] == "None":
                errors.append(f"chapter {c['id']}: unknown faction type {c['faction']}")
            if c["job"] not in jobs:
                errors.append(f"chapter {c['id']}: unknown job {c['job']}")
            elif jobs[c["job"]]["faction"] != c["faction"]:
                errors.append(f"chapter {c['id']}: asks a {c['faction']} but {c['job']} is {jobs[c['job']]['faction']} work")
            if c.get("at") and c["at"] not in locs:
                errors.append(f"chapter {c['id']}: unknown location {c['at']}")
            if not c.get("at") and c.get("atExperience", "Harbour") not in e["exp"]:
                errors.append(f"chapter {c['id']}: unknown atExperience")
            if c.get("opens") and c["opens"] not in ids_here:
                errors.append(f"chapter {c['id']}: opens unknown chapter {c['opens']}")
            if not 0 <= int(c.get("tier", 0)) <= 2:
                errors.append(f"chapter {c['id']}: tier must be 0 to 2")
            text(c["id"], c.get("line", ""))
            text(c["id"], c.get("done", ""))
            # A chapter's work must be possible where it goes.
            if c.get("at") and c["job"] in jobs:
                verb = jobs[c["job"]].get("verb", "Arrive")
                exp = locs[c["at"]]["experience"]
                if verb == "Stow" and exp not in SEALED:
                    errors.append(f"chapter {c['id']}: a Stow at {c['at']} ({exp}) has nothing sealed to open")
                if verb == "Hold" and exp not in ("Core", "Shrine", "Nursery", "Derelict"):
                    errors.append(f"chapter {c['id']}: a Hold at {c['at']} ({exp}) has nothing to hold")
                if jobs[c["job"]]["kind"] == "Lift" and exp not in PORTS:
                    errors.append(f"chapter {c['id']}: a lift at {c['at']} ({exp}) has no ledger to lift from")
        # The chain from the first chapter ends in a finale without looping.
        if chapters:
            seen, at = set(), chapters[0]
            by_id = {c["id"]: c for c in chapters}
            while at is not None:
                if at["id"] in seen:
                    errors.append(f"saga {s['id']}: the chapters loop at {at['id']}")
                    break
                seen.add(at["id"])
                at = by_id.get(at.get("opens")) if at.get("opens") else None

    world = spec.get("world", {})
    for key, _, kind in WORLD_FIELDS:
        if key not in world:
            errors.append(f"world.{key} is missing")
    if len(world.get("tierThresholds", [])) != 2 or world.get("tierThresholds", [0, 0])[0] >= world.get("tierThresholds", [0, 1])[1]:
        errors.append("world.tierThresholds must be two rising numbers")
    if len(world.get("intensityPay", [])) != 4:
        errors.append("world.intensityPay must have four multipliers")
    if len(world.get("tierPay", [])) != 3:
        errors.append("world.tierPay must have three multipliers")
    if world.get("boardSize", 0) < 1:
        errors.append("world.boardSize must be at least 1")

    kaiju = spec.get("kaiju", {})
    for key, _, kind in KAIJU_FIELDS:
        if key not in kaiju:
            errors.append(f"kaiju.{key} is missing")
    if kaiju.get("enabled") and kaiju.get("huntJob") not in jobs:
        errors.append(f"kaiju.huntJob {kaiju.get('huntJob')} is no job")
    for key in ("name", "sighted", "moved", "felled"):
        text(f"kaiju.{key}", kaiju.get(key, ""))

    words = spec.get("words", {})
    for key, _ in WORDS_FIELDS:
        if key not in words:
            errors.append(f"words.{key} is missing")
        else:
            text(f"words.{key}", words[key])

    for k in LINES_FIELDS:
        if k not in spec.get("hud", {}):
            errors.append(f"hud.{k} is missing (an empty string deletes a line; a missing key is a typo)")
        else:
            text(f"hud.{k}", spec["hud"][k], tokens=False)
    for extra in sorted(set(spec.get("hud", {})) - set(LINES_FIELDS)):
        errors.append(f"hud.{extra} is not a VoyageLines field (a typo, or add it to LINES_FIELDS and VoyageLines)")

    toy = spec.get("toy", {})
    for key in ("cullRadius", "observeRadius", "rivalAbeam") + TOY_COLORS:
        if key not in toy:
            errors.append(f"toy.{key} is missing")

    # The named voyages (Milestone 2): a type is a job template or the escort card; a voyage's name is its own, never a
    # type's (Shombith 2026-11-24: "Bounty, salvage, piracy are voyage types they cannot be names").
    job_ids = {j["id"] for j in spec["jobs"]}
    voyage_ids = set()
    for v in spec.get("voyages", []):
        vid = v.get("id", "")
        if not vid or vid in voyage_ids:
            errors.append(f"voyage id {vid!r} is empty or used twice")
        voyage_ids.add(vid)
        if v.get("type") != "escort" and v.get("type") not in job_ids:
            errors.append(f"voyage {vid}: type {v.get('type')} is no job and not 'escort'")
        if v.get("type") == "job.return":
            errors.append(f"voyage {vid}: the way home is never a named voyage")
        if v.get("to") not in locs:
            errors.append(f"voyage {vid}: unknown destination {v.get('to')}")
        if v.get("from") and v["from"] not in locs:
            errors.append(f"voyage {vid}: unknown start {v['from']}")
        if v.get("from") and v.get("from") == v.get("to"):
            errors.append(f"voyage {vid}: starts where it ends")
        if v.get("type") == "escort" and not v.get("from"):
            errors.append(f"voyage {vid}: an escort names where it sets out from")
        if not 1 <= int(v.get("difficulty", 0)) <= 9:
            errors.append(f"voyage {vid}: difficulty must be 1 to 9")
        if not 1 <= int(v.get("cells", 0)) <= 6:
            errors.append(f"voyage {vid}: cells must be 1 to 6")
        name = v.get("name", "")
        if not name.strip():
            errors.append(f"voyage {vid}: no name")
        elif name.strip().lower() in TYPE_NAMES:
            errors.append(f"voyage {vid}: '{name}' is a voyage type, not a name")

    # Each voyage type's giver: a crew pilot gives it, known faction types, and every type a named voyage sails has one
    # (the archetypes it asks for are VoyageArchetypesSO's, Tools/Build/author_voyage_archetypes.py).
    crew_ids = {p["pilot"] for p in spec["crew"]}
    typed = set()
    for t in spec.get("voyageTypes", []):
        ty = t.get("type", "")
        if ty in typed:
            errors.append(f"voyage type {ty}: described twice")
        typed.add(ty)
        if ty != "escort" and ty not in job_ids:
            errors.append(f"voyage type {ty}: no job and not 'escort'")
        if t.get("giver") not in crew_ids:
            errors.append(f"voyage type {ty}: giver {t.get('giver')} is no crew pilot")
        sides = {}
        for side in ("keen", "reluctant", "refuse"):
            for f in t.get(side, []):
                if f not in e["fac"] or f == "None":
                    errors.append(f"voyage type {ty}: unknown faction type {f} in {side}")
                if f in sides:
                    errors.append(f"voyage type {ty}: {f} is both {sides[f]} and {side}")
                sides[f] = side
        for k in ("say", "lore"):
            if not t.get(k, "").strip():
                errors.append(f"voyage type {ty}: no {k}")
    # A fork (Frogma Rev 180 A): two named voyages of one lore, one card, the briefing picks the path. Each names the
    # other, both go to the same place under the same name, and each has its path's button words.
    by_id = {v.get("id"): v for v in spec.get("voyages", [])}
    for v in spec.get("voyages", []):
        fork = v.get("fork", "")
        if not fork:
            continue
        other = by_id.get(fork)
        if other is None or other is v:
            errors.append(f"voyage {v.get('id')}: fork {fork!r} is no other voyage")
        elif other.get("fork") != v.get("id"):
            errors.append(f"voyage {v.get('id')}: fork {fork} does not fork back")
        elif other.get("to") != v.get("to") or other.get("name") != v.get("name"):
            errors.append(f"voyage {v.get('id')}: fork {fork} goes elsewhere or by another name")
        if not v.get("path", "").strip() or not v.get("pathLine", "").strip():
            errors.append(f"voyage {v.get('id')}: a fork needs its path and pathLine")
    for v in spec.get("voyages", []):
        if v.get("type") not in typed:
            errors.append(f"voyage {v.get('id')}: its type {v.get('type')} has no giver")
        text(f"voyage {vid}", name, tokens=False)
        text(f"voyage {vid}", v.get("line", ""), tokens=False)
    return errors


# ── The model: the content as the C# classes hold it ─────────────────────────

def galaxy(l):
    g = l.get("galaxy")
    if g is None:
        return {"Charted": False, "GalaxyX": 0, "GalaxyY": 0, "GalaxyZ": 0}
    return {"Charted": True, "GalaxyX": g[0], "GalaxyY": g[1], "GalaxyZ": g[2]}


def to_model(spec):
    """The VoyageContent as C# holds it: field names, enums as numbers, every field written."""
    e = enums()
    m = {"Locations": [], "Lanes": [], "Crew": [], "Jobs": [], "Events": [], "Seeds": [], "SeedWrecks": []}
    for l in spec["locations"]:
        x, y, z = l["chart"]
        loc = {"Id": l["id"], "Name": l["name"], "Blurb": l.get("blurb", ""), "Experience": e["exp"][l["experience"]],
               "Home": e["domains"][l.get("home", "Blue")], "ChartX": x, "ChartY": y, "ChartZ": z}
        loc.update(galaxy(l))
        loc.update({"Cell": l["cell"], "WorldName": l.get("world", ""), "Vaults": l.get("vaults", 0), "Finds": list(l.get("finds", [])),
                    "HoldSeconds": l.get("hold", 60), "RestPressure": l.get("restPressure", 0),
                    "RestBloom": l.get("restBloom", 0), "Uncharted": bool(l.get("uncharted", False)),
                    "RestockDays": l.get("restockDays", 0)})
        m["Locations"].append(loc)
    for lane in spec["lanes"]:
        m["Lanes"].append({"From": lane["from"], "To": lane["to"], "Cells": lane.get("cells", 1), "Profile": list(lane.get("profile", []))})
    for p in spec["crew"]:
        m["Crew"].append({"PilotId": p["pilot"], "Name": p["name"], "Faction": e["fac"][p["faction"]], "Story": p.get("story", "")})
    for j in spec["jobs"]:
        m["Jobs"].append({
            "Id": j["id"], "Kind": e["kinds"][j["kind"]], "Faction": e["fac"][j["faction"]], "Needs": e["tags"][j["needs"]],
            "Goes": e["exp"][j["goes"]], "Title": j["title"], "Summary": j["summary"], "SuccessLine": first(j["success"]),
            "FailLine": first(j["fail"]), "SuccessLines": variants(j["success"]), "FailLines": variants(j["fail"]),
            "Reward": j["reward"], "RewardElement": e["elements"][j["element"]],
            "OnSuccess": j["onSuccess"], "OnFail": j["onFail"], "Verb": e["verbs"][j.get("verb", "Arrive")],
            "Goal": j.get("goal", 1), "HullFloor": j.get("hullFloor", 0), "NoKill": bool(j.get("noKill", False)),
            "Role": e["roles"][j.get("role", "Any")], "Tier": j.get("tier", 0), "StandingDelta": j.get("standing", 1),
            "NotorietyDelta": j.get("notoriety", 0), "GoesUncharted": bool(j.get("goesUncharted", False)),
            "AvoidsOwnDomain": bool(j.get("avoidsOwnDomain", False)), "RivalsMayTake": bool(j.get("rivalsMayTake", True)),
            "ChronicleLine": j.get("chronicle", ""),
        })
        # The leg's hostile cells and breach line (Milestone 1): written only when the job names them, so the jobs that
        # do not keep their serialized shape (Unity reads an absent field as its default: no pattern, no breach line).
        if j.get("hostileCells"):
            m["Jobs"][-1]["HostileCells"] = [1 if c else 0 for c in j["hostileCells"]]
        if float(j.get("breachHull", 0)) > 0:
            m["Jobs"][-1]["BreachHull"] = j["breachHull"]
        # The leg cell by cell (Shombith's storyboard, 2026-11-17): written only when the job names them.
        if j.get("cellWorlds"):
            m["Jobs"][-1]["CellWorlds"] = list(j["cellWorlds"])
        if j.get("cellAnchorSeconds"):
            m["Jobs"][-1]["CellAnchorSeconds"] = list(j["cellAnchorSeconds"])
        if j.get("cellLife"):
            m["Jobs"][-1]["CellLife"] = list(j["cellLife"])
        m["Jobs"][-1].update(crystal_run_fields(j))
    for ev in spec["events"]:
        writes = []
        for w in ev["writes"]:
            writes.append({
                "Tag": e["tags"][w["tag"]], "At": e["places"][w["at"]], "About": e["abouts"][w["about"]],
                "AboutExperience": e["exp"][w.get("aboutExperience", "Harbour")], "Line": first(w.get("line", "")),
                "Lines": variants(w.get("line", "")),
                "PressureDelta": w.get("pressure", 0), "BloomDelta": w.get("bloom", 0),
                "HolderToSquad": bool(w.get("holderToSquad", False)), "ChartsDestination": bool(w.get("charts", False)),
                "RivalGrudgeDelta": w.get("grudge", 0),
            })
        m["Events"].append({"Id": ev["id"], "Writes": writes, "SpendsNews": bool(ev.get("spendsNews", False))})
    for s in spec["seeds"]:
        m["Seeds"].append({"Port": s["port"], "Tag": e["tags"][s["tag"]], "About": s["about"], "Line": s["line"]})
    for w in spec["seedWrecks"]:
        m["SeedWrecks"].append({"At": w["at"], "Artifacts": list(w["artifacts"]), "Line": w["line"]})
    lines = spec.get("lines", {})
    m["WreckLine"] = lines.get("wreck", "")
    m["WreckNewsLine"] = lines.get("wreckNews", "")
    m["Rivals"] = [{
        "Id": r["id"], "Name": r["name"], "Faction": e["fac"][r["faction"]], "Domain": e["domains"][r["domain"]],
        "Home": r["home"], "Strength": r.get("strength", 1), "Temper": e["tempers"][r.get("temper", "Careful")],
        "Hulls": list(r.get("hulls", [])), "Story": r.get("story", ""), "ArriveLine": r.get("arrive", ""),
        "FallLine": r.get("fall", ""), "WinLine": r.get("win", ""), "ArkName": r.get("ark", ""),
    } for r in spec.get("rivals", [])]
    m["Sagas"] = [{
        "Id": s["id"], "Name": s.get("name", ""), "StartPort": s.get("startPort", ""), "StartTier": s.get("startTier", 0),
        "StartDay": s.get("startDay", 0),
        "Relic": {"Kind": s["relic"]["kind"], "Name": s["relic"]["name"], "Lore": s["relic"].get("lore", ""), "Seed": s["relic"].get("seed", "")},
        "Chapters": [{
            "Id": c["id"], "Faction": e["fac"][c["faction"]], "Tier": c.get("tier", 0), "Job": c["job"], "At": c.get("at", ""),
            "AtExperience": e["exp"][c.get("atExperience", "Harbour")], "Line": c.get("line", ""), "Opens": c.get("opens", ""),
            "DoneLine": c.get("done", ""),
        } for c in s.get("chapters", [])],
    } for s in spec.get("sagas", [])]
    world = spec.get("world", {})
    m["World"] = {field: (list(world[key]) if kind is list else world[key]) for key, field, kind in WORLD_FIELDS}
    kaiju = spec.get("kaiju", {})
    m["Kaiju"] = {field: (bool(kaiju[key]) if kind is bool else kaiju[key]) for key, field, kind in KAIJU_FIELDS}
    # Who gives each voyage type and what it wants (Milestone 2, the Voyage Codex: the quay's givers).
    m["VoyageTypes"] = [{"Type": t["type"], "Giver": t["giver"], "Say": t.get("say", ""), "Lore": t.get("lore", ""),
                         "Keen": [e["fac"][f] for f in t.get("keen", [])],
                         "Reluctant": [e["fac"][f] for f in t.get("reluctant", [])],
                         "Refuse": [e["fac"][f] for f in t.get("refuse", [])],
                         "OnBoard": bool(t.get("onBoard", False))}
                        for t in spec.get("voyageTypes", [])]
    words = spec.get("words", {})
    m["Words"] = {field: words.get(key, "") for key, field in WORDS_FIELDS}
    # The named voyages (Milestone 2, Docs/Voyages/MILESTONE_2.md section 2).
    m["Voyages"] = [{"Id": v["id"], "Type": v["type"], "Name": v["name"], "From": v.get("from", ""), "To": v["to"],
                     "Difficulty": int(v.get("difficulty", 2)), "Cells": int(v.get("cells", 1)), "Line": v.get("line", ""),
                     "Rival": v.get("rival", ""), "Fork": v.get("fork", ""), "Path": v.get("path", ""),
                     "PathLine": v.get("pathLine", "")}
                    for v in spec.get("voyages", [])]
    return m


# ── YAML from the model ──────────────────────────────────────────────────────

def scalar(v):
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return fnum(v)
    return yaml_any(v)


def emit_field(key, value, indent):
    """One serialized field the way Unity writes it: nested classes indented, lists as `- ` items."""
    pad = " " * indent
    if isinstance(value, dict):
        out = f"{pad}{key}:\n"
        for k, v in value.items():
            out += emit_field(k, v, indent + 2)
        return out
    if isinstance(value, list):
        if not value:
            return f"{pad}{key}: []\n"
        out = f"{pad}{key}:\n"
        for item in value:
            if isinstance(item, dict):
                first = True
                for k, v in item.items():
                    if first:
                        if isinstance(v, (dict, list)):
                            raise ValueError(f"{key}: a list item's first field must be a scalar ({k})")
                        out += f"{pad}- {k}: {scalar(v)}\n"
                        first = False
                    else:
                        out += emit_field(k, v, indent + 2)
            else:
                out += f"{pad}- {scalar(item)}\n"
        return out
    return f"{pad}{key}: {scalar(value)}\n"


def emit(spec, cell_pool_block):
    model = to_model(spec)
    o = SO_HEADER.format(script=script_guid(SO_CS), name="VoyageContent")
    o += "  content:\n"
    for k, v in model.items():
        o += emit_field(k, v, 4)
    o += cell_pool_block
    o += "  lines:\n"
    hud = spec.get("hud", {})
    for k in LINES_FIELDS:
        o += f"    {k}: {yaml_any(hud.get(k, ''))}\n"
    return o


def emit_twin(spec):
    return json.dumps(to_model(spec), indent=1, ensure_ascii=True) + "\n"


CELL_POOL = re.compile(r"^  cellPool:(?: \[\]\n|\n(?:  - .*\n(?:    .*\n)*)*)", re.M)


def color(c):
    return "{" + f"r: {fnum(c[0])}, g: {fnum(c[1])}, b: {fnum(c[2])}, a: {fnum(c[3])}" + "}"


def vec3(v):
    return "{" + f"x: {fnum(v[0])}, y: {fnum(v[1])}, z: {fnum(v[2])}" + "}"


def meta_guid(rel):
    return re.search(r"^guid: ([0-9a-f]{32})", read(rel), re.M).group(1)


def emit_toy(spec):
    t = spec["toy"]
    out = SO_HEADER.format(script=script_guid(TOY_CS), name="Voyage")
    out += (f"  displayName: {yaml_any(t['displayName'])}\n  description: {yaml_any(t['description'])}\n"
            f"  accentColor: {color(t['accent'])}\n"
            f"  withArk: {{fileID: 11400000, guid: {meta_guid(ARKWAY_SETTINGS_META)}, type: 2}}\n"
            f"  content: {{fileID: 11400000, guid: {guid_for('VoyageContent.asset')}, type: 2}}\n")
    out += current_ark_escort()
    out += f"  cellRules: {{fileID: 11400000, guid: {meta_guid(CELL_RULES_META)}, type: 2}}\n"
    out += f"  seedElementLevel: {fnum(t['seedElementLevel'])}\n  wingmateLeash: {fnum(t['wingmateLeash'])}\n"
    out += (f"  strayRadiusCells: {fnum(t.get('strayRadiusCells', 1.25))}\n"
            f"  strayCountdownSeconds: {fnum(t.get('strayCountdownSeconds', 5))}\n")
    out += f"  findDistance: {fnum(t['findDistance'])}\n  vaultRadius: {fnum(t['vaultRadius'])}\n"
    out += f"  vaultPrisms: {int(t['vaultPrisms'])}\n  vaultPrismScale: {vec3(t['vaultPrismScale'])}\n"
    out += f"  vaultOpenShare: {fnum(t['vaultOpenShare'])}\n  holdRadius: {fnum(t['holdRadius'])}\n"
    out += f"  cullRadius: {fnum(t['cullRadius'])}\n  observeRadius: {fnum(t['observeRadius'])}\n  rivalAbeam: {fnum(t['rivalAbeam'])}\n"
    out += (f"  escortCrystalsPerDifficulty: {int(t.get('escortCrystalsPerDifficulty', 30))}\n"
            f"  escortRewardElement: {enums()['elements'][t.get('escortRewardElement', 'Omni')]}\n")
    for k in TOY_COLORS:
        out += f"  {k}: {color(t[k])}\n"
    return out


def without_toy(toybox_text):
    """The toybox asset with the voyage settings OFF its list (freestyle stands no harbour); everything else unchanged.
    The guid is still the one the settings asset was first authored under, as Toy_Voyage."""
    entry = "  - {fileID: 11400000, guid: " + guid_for("Toy_Voyage.asset") + ", type: 2}\n"
    return toybox_text.replace(entry, "")


ARK_ESCORT = re.compile(r"^  arkEscort: .*\n", re.M)


def current_ark_escort():
    full = os.path.join(ROOT, TOY)
    if os.path.exists(full):
        m = ARK_ESCORT.search(read(TOY))
        if m:
            return m.group(0)
    return "  arkEscort: {fileID: 0}\n"


def current_cell_pool():
    full = os.path.join(ROOT, OUT)
    if os.path.exists(full):
        m = CELL_POOL.search(read(OUT))
        if m:
            return m.group(0)
    return "  cellPool: []\n"


def build(spec=None):
    spec = spec or load(SPEC)
    return {
        OUT_DIR + ".meta": FOLDER_META.format(guid=guid_for("folder")),
        OUT: emit(spec, current_cell_pool()),
        OUT + ".meta": ASSET_META.format(guid=guid_for("VoyageContent.asset")),
        TWIN: emit_twin(spec),
        TOY: emit_toy(spec),
        TOY + ".meta": ASSET_META.format(guid=guid_for("Toy_Voyage.asset")),
        TOYBOX: without_toy(read(TOYBOX)),
    }


def drift(files):
    return [rel for rel, text in files.items()
            if not os.path.exists(os.path.join(ROOT, rel)) or read(rel) != text]


def crystal_run(spec):
    return next(j for j in spec["jobs"] if j.get("countsUnderway"))


def self_test():
    failures = []
    spec = load(SPEC)
    if validate(spec):
        failures.append("the shipped spec does not validate: " + "; ".join(validate(spec)))

    def vault_field(s):
        return next(l for l in s["locations"] if l["experience"] == "VaultField")

    def uncharted(s):
        return next(l for l in s["locations"] if l.get("uncharted"))

    plants = {
        "an unknown lane end": lambda s: s["lanes"].append({"from": "loc.nowhere", "to": "loc.tollmoor", "cells": 1}),
        "an unreachable location": lambda s: s["locations"].append(dict(s["locations"][3], id="loc.island")),
        "a missing harbour": lambda s: s["locations"].pop(0),
        "a vault field with nothing to find": lambda s: vault_field(s).update(finds=[]),
        "a find that is no artifact": lambda s: vault_field(s).update(finds=["artifact.nope"]),
        "two people on one callsign": lambda s: s["crew"].append(dict(s["crew"][0], name="Twin")),
        "a callsign with no person": lambda s: s["crew"].pop(),
        "an unknown event": lambda s: s["jobs"][1].update(onSuccess="ev.nope"),
        "a job with no faction": lambda s: s["jobs"][1].update(faction="None"),
        "no way home": lambda s: s["jobs"].pop(0),
        "text the font cannot draw": lambda s: s["jobs"][1].update(title="carry → home"),
        "an unknown token": lambda s: s["jobs"][1].update(title="carry {nowhere}"),
        "seed news at a vault field": lambda s: s["seeds"].append({"port": "loc.lantern", "tag": "Aid", "about": "loc.verdigris", "line": "x"}),
        "a galaxy position with two numbers": lambda s: s["locations"][3].update(galaxy=[1300, 2360]),
        "a galaxy position above the disk": lambda s: s["locations"][3].update(galaxy=[1300, 2360, 900]),
        "a galaxy position in the Heart": lambda s: s["locations"][3].update(galaxy=[10, 20, 0]),
        "a missing sea name": lambda s: s["hud"].pop("SeaReef"),
        "a hud key that is no field": lambda s: s["hud"].update(NoSuchLine="x"),
        "a lane profile of the wrong length": lambda s: s["lanes"][0].update(profile=[1.0, 1.0, 1.0]),
        "a world the voyage scene does not list": lambda s: s["locations"][3].update(world="Atlantis Two"),
        "a rest pressure past 3": lambda s: s["locations"][3].update(restPressure=4),
        "an uncharted port": lambda s: s["locations"][3].update(uncharted=True),
        "an uncharted place no lane reaches from charted water": lambda s: [ln.update(cells=1) for ln in s["lanes"] if False] or s["lanes"].append({"from": uncharted(s)["id"], "to": "loc.harbour.jade", "cells": 1}) or [s["lanes"].remove(ln) for ln in list(s["lanes"]) if uncharted(s)["id"] in (ln["from"], ln["to"]) and not s["locations"][0]["id"] in (ln["from"], ln["to"])] and uncharted(s).update(dummy=1) if False else s["locations"].append({"id": "loc.lost", "name": "Lost", "experience": "Lair", "chart": [0, 0, 0], "galaxy": [2000, 2000, 0], "cell": 0, "uncharted": True, "blurb": "x"}),
        "a verb with no goal": lambda s: next(j for j in s["jobs"] if j.get("verb") == "Gather").update(goal=0),
        "a hull floor past 1": lambda s: s["jobs"][2].update(hullFloor=2),
        "a tier past 2": lambda s: s["jobs"][2].update(tier=5),
        "a crystal run that counts a verb other than Gather": lambda s: crystal_run(s).update(verb="Hold"),
        "a crystal run of negative cells": lambda s: crystal_run(s).update(cells=-1),
        "a factionless job that is not always offered": lambda s: crystal_run(s).update(always=False),
        "a crew type with no work": lambda s: [s["jobs"].remove(j) for j in list(s["jobs"]) if j["faction"] == "Sport"],
        "a news write with no line": lambda s: s["events"][0]["writes"][0].update(line=""),
        "a rival at an unknown home": lambda s: s["rivals"][0].update(home="loc.nowhere"),
        "a rival of strength 4": lambda s: s["rivals"][0].update(strength=4),
        "a rival with no hulls": lambda s: s["rivals"][0].update(hulls=[]),
        "a voyage named for its type": lambda s: s["voyages"][0].update(name="Salvage"),
        "a voyage of seven cells": lambda s: s["voyages"][0].update(cells=7),
        "a voyage type given by a stranger": lambda s: s["voyageTypes"][0].update(giver="pilot.nobody"),
        "a faction both keen and reluctant": lambda s: s["voyageTypes"][0].update(keen=["Pirate"], reluctant=["Pirate"]),
        "a voyage type with no giver": lambda s: s["voyageTypes"].pop(0),
        "a voyage at difficulty 10": lambda s: s["voyages"][0].update(difficulty=10),
        "a voyage of an unknown type": lambda s: s["voyages"][0].update(type="job.nope"),
        "a voyage to nowhere": lambda s: s["voyages"][0].update(to="loc.nowhere"),
        "a fork that does not fork back": lambda s: next(v for v in s["voyages"] if v.get("fork")).update(
            fork=next(v["id"] for v in s["voyages"] if not v.get("fork") and v["type"] != "escort")),
        "an escort from nowhere": lambda s: next(v for v in s["voyages"] if v["type"] == "escort").update(**{"from": ""}),
        "a rival with an unknown temper": lambda s: s["rivals"][0].update(temper="Sleepy"),
        "a saga chapter whose job is another type's work": lambda s: s["sagas"][0]["chapters"][0].update(job="job.courier.dispatch"),
        "a saga chapter opening an unknown chapter": lambda s: s["sagas"][0]["chapters"][0].update(opens="ch.nope"),
        "a saga that loops": lambda s: s["sagas"][0]["chapters"][2].update(opens="ch.lantern.1"),
        "a saga whose relic is no artifact": lambda s: s["sagas"][0]["relic"].update(kind="artifact.nope"),
        "a saga whose relic has no name": lambda s: s["sagas"][0]["relic"].update(name=""),
        "a saga starting at a vault field": lambda s: s["sagas"][0].update(startPort="loc.lantern"),
        "a stow chapter where nothing is sealed": lambda s: s["sagas"][3]["chapters"][0].update(at="loc.tollmoor"),
        "a kaiju hunt naming an unknown job": lambda s: s["kaiju"].update(huntJob="job.nope"),
        "a missing world rate": lambda s: s["world"].pop("boardSize"),
        "three intensity multipliers": lambda s: s["world"].update(intensityPay=[1, 2, 3]),
        "a missing word": lambda s: s["words"].pop("nemesis"),
        "a missing toy colour": lambda s: s["toy"].pop("lairColor"),
        "a line variant the font cannot draw": lambda s: s["jobs"][2].update(success=["fine", "not \u2192 fine"]),
        "a news write whose variants are all empty": lambda s: s["events"][0]["writes"][0].update(line=[]),
    }
    for what, fn in plants.items():
        s = copy.deepcopy(spec)
        fn(s)
        if not validate(s):
            failures.append(f"validate missed: {what}")
    files = build(spec)
    tampered = dict(files)
    tampered[OUT] = files[OUT].replace("Cell: 0", "Cell: 9")
    if os.path.exists(os.path.join(ROOT, OUT)) and OUT not in drift(tampered):
        failures.append("drift() did not report a tampered asset")
    # The hand-authored cell pool survives a regeneration.
    pool = "  cellPool:\n  - {fileID: 11400000, guid: 0123456789abcdef0123456789abcdef, type: 2}\n"
    text = emit(spec, pool)
    m = CELL_POOL.search(text)
    if not m or m.group(0) != pool:
        failures.append("the cell pool block is not kept as authored")
    if without_toy(without_toy(read(TOYBOX))) != without_toy(read(TOYBOX)):
        failures.append("the toybox line is not idempotent")
    if without_toy(read(TOYBOX)).count(guid_for("Toy_Voyage.asset")) != 0:
        failures.append("the voyage settings are still on the toybox list")
    if emit(spec, current_cell_pool()) != emit(spec, current_cell_pool()):
        failures.append("emit is not deterministic")
    # The twin is the model: every top-level C# field, enums as numbers, and it round-trips.
    twin = json.loads(emit_twin(spec))
    for field in ("Locations", "Lanes", "Crew", "Jobs", "Events", "Seeds", "SeedWrecks", "WreckLine", "WreckNewsLine",
                  "Rivals", "Sagas", "World", "Kaiju", "Words", "Voyages", "VoyageTypes"):
        if field not in twin:
            failures.append(f"the twin lacks {field}")
    if twin["Jobs"] and not isinstance(twin["Jobs"][0]["Verb"], int):
        failures.append("the twin writes enums as names, not numbers")
    for f in failures:
        print("SELF-TEST FAIL:", f)
    print("self-test:", "FAILED" if failures else f"OK ({len(plants)} planted spec defects caught)")
    return 1 if failures else 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    spec = load(SPEC)
    problems = validate(spec)
    if problems:
        for p in problems:
            print("SPEC:", p)
        return 1
    files = build(spec)
    changed = drift(files)
    if "--check" in sys.argv:
        for rel in changed:
            print("DRIFT:", rel)
        print(f"check: {len(files)} files, {len(changed)} drifted")
        return 1 if changed else 0
    for rel in changed:
        full = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="") as f:
            f.write(files[rel])
        print("wrote", rel)
    print(f"{len(changed)} written, {len(files) - len(changed)} already current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
