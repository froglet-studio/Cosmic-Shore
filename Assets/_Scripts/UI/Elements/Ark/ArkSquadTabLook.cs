using UnityEngine;

namespace CosmicShore.UI
{
    /// <summary>
    /// How a squad's tab (the chips on the Squads seats) and its row (the squad list) look, active or not: Rev 156 C,
    /// picked by Shombith 2026-11-29 (Docs/MENU_REDESIGN_B.md section 249). Pressing a squad's tab makes it the squad that
    /// sails; the active one is solid cyan (the kit's active-squad colour) with dark words, and its domain dot is ringed
    /// dark so a Jade squad's dot still shows on the cyan. Idle ones keep their dark plate, outline and soft words.
    /// Every colour comes in from <see cref="VoyageKit"/> (the worn colour set); none is authored here.
    /// </summary>
    public readonly struct ArkSquadTabLook
    {
        public readonly Color Plate, Edge, Words, Mark, DotLine, DotFill;

        ArkSquadTabLook(Color plate, Color edge, Color words, Color mark, Color dotLine, Color dotFill)
        {
            Plate = plate;
            Edge = edge;
            Words = words;
            Mark = mark;
            DotLine = dotLine;
            DotFill = dotFill;
        }

        /// <param name="active">The squad that sails next.</param>
        /// <param name="idlePlate">The plate an idle tab or row keeps.</param>
        /// <param name="idleWords">An idle tab's or row's words.</param>
        /// <param name="cyan">The active squad's colour (<see cref="VoyageKit.Cyan"/>).</param>
        /// <param name="dark">The words on the cyan (<see cref="VoyageKit.CtaText"/>).</param>
        /// <param name="outline">An idle edge (<see cref="VoyageKit.Outline"/>).</param>
        /// <param name="domain">The squad's domain colour, from the colour set.</param>
        /// <param name="idleDotFilled">True where an idle dot is filled (the list rows), false where it is a ring (the tabs).</param>
        public static ArkSquadTabLook For(bool active, Color idlePlate, Color idleWords, Color cyan, Color dark,
            Color outline, Color domain, bool idleDotFilled)
        {
            if (active) return new ArkSquadTabLook(cyan, cyan, dark, dark, dark, domain);
            var fill = idleDotFilled ? domain : VoyageKit.Fade(domain, 0f);
            return new ArkSquadTabLook(idlePlate, outline, idleWords, cyan, domain, fill);
        }
    }
}
