using CosmicShore.Titles;
using CosmicShore.UI;
using Unity.Collections;
using Unity.Netcode;

namespace CosmicShore.Gameplay
{
    // The title card a person shows to everyone in the match (Docs/MENU_REDESIGN_B.md 268, Docs/Titles/UNITY_API.md):
    // their banner, badges, theme and trackers as TitleCardData's compact form, written by the person's own machine and
    // read by the match intro and the scoreboard to draw their card.
    public partial class Player
    {
        /// <summary>
        /// The person's title card, <see cref="TitleCardData.ToCompact"/>'s form (at most 480 bytes). Owner-written
        /// when the person spawns and whenever their picks or titles change; empty for an AI and before the first write.
        /// Read it with <see cref="TryGetTitleCard"/>.
        /// </summary>
        public NetworkVariable<FixedString512Bytes> NetTitleCard =
            new(default, NetworkVariableReadPermission.Everyone, NetworkVariableWritePermission.Owner);

        bool _titleCardListening;
        PlayerDataService _titleCardProfiles;   // the service subscribed to, so the same one is let go

        /// <summary>
        /// This person's card, with their team and You/AI from this machine's view. False when they have published
        /// none (an AI, or a person whose payload has not arrived): draw <see cref="TitleCardData.Plain"/> then.
        /// </summary>
        public bool TryGetTitleCard(out TitleCardData card)
        {
            card = default;
            if (!IsSpawned || !TitleCardData.TryFromCompact(NetTitleCard.Value.ToString(), out card)) return false;
            card.Domain = NetDomain.Value;
            card.IsAI = NetIsAI.Value;
            card.IsYou = IsLocalUser;
            return true;
        }

        // Called from OnNetworkSpawn: the local person publishes their card and keeps it current.
        void SpawnTitleCard()
        {
            if (!IsLocalUser || _titleCardListening) return;
            _titleCardListening = true;
            TitleDataService.Changed += PublishTitleCard;
            _titleCardProfiles = playerDataService;
            if (_titleCardProfiles != null) _titleCardProfiles.OnProfileChanged += HandleProfileChangedForTitleCard;
            PublishTitleCard();
        }

        // Called from OnNetworkDespawn.
        void DespawnTitleCard()
        {
            if (!_titleCardListening) return;
            _titleCardListening = false;
            TitleDataService.Changed -= PublishTitleCard;
            if (_titleCardProfiles != null) _titleCardProfiles.OnProfileChanged -= HandleProfileChangedForTitleCard;
            _titleCardProfiles = null;
        }

        void HandleProfileChangedForTitleCard(PlayerProfileData _) => PublishTitleCard();

        void PublishTitleCard()
        {
            if (!IsSpawned || !IsOwner || !IsLocalUser) return;
            var compact = TitleCardData.ForLocalPlayer().ToCompact();
            if (NetTitleCard.Value.ToString() != compact) NetTitleCard.Value = new FixedString512Bytes(compact);
        }
    }
}
