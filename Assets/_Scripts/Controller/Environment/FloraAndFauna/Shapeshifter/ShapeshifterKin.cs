namespace CosmicShore.Gameplay
{
    /// <summary>
    /// When a shapeshifter MERGES or SPLITS (Garrett, 2026-12-13: "shape shifter grow instead of breeding. they can split
    /// and merge as well. when their count is too high they merge, too low and they split. this is why the big and
    /// giant fauna are useful"). The count is its SCHOOL's: how many like-sized companions it swims among, against the
    /// company a body of its size keeps (<see cref="ShapeshifterSchool.Manner.Company"/>: ten small ones, two large).
    /// A crowded school fuses into larger bodies, which keep less company; a thin one splits into smaller bodies,
    /// which keep more. Pure C# (no Unity type), so the harness can hold it.
    /// </summary>
    public static class ShapeshifterKin
    {
        public enum Verdict
        {
            Stay = 0,
            Merge = 1,
            Split = 2,
        }

        /// <summary>The least likeness (<see cref="ShapeshifterSchool.Likeness"/>) at which another body counts as company.</summary>
        public const float LikeEnough = 0.5f;

        /// <summary>How many like-sized companions of its own school swimmer <paramref name="me"/> sees: within its
        /// manner's sight (a multiple of the two reaches added), and at least <see cref="LikeEnough"/> alike.</summary>
        public static int Company(ShapeshifterSchool.Swimmer[] all, int count, int me, float small, float large)
        {
            var a = all[me];
            if (!(a.Reach > 0f)) return 0;
            float sight = ShapeshifterSchool.MannerOf(ShapeshifterSchool.SizeShare(a.Reach, small, large)).Sight;
            int n = 0;
            for (int j = 0; j < count; j++)
            {
                if (j == me) continue;
                var b = all[j];
                if (b.School != a.School || !(b.Reach > 0f)) continue;
                if (ShapeshifterSchool.Likeness(a.Reach, b.Reach) < LikeEnough) continue;
                float dx = b.X - a.X, dy = b.Y - a.Y, dz = b.Z - a.Z, r = sight * (a.Reach + b.Reach);
                if (dx * dx + dy * dy + dz * dz <= r * r) n++;
            }
            return n;
        }

        /// <summary>The company a body of <paramref name="reach"/> keeps.</summary>
        public static int Wanted(float reach, float small, float large) =>
            ShapeshifterSchool.MannerOf(ShapeshifterSchool.SizeShare(reach, small, large)).Company;

        /// <summary>Merge when the company is over <paramref name="crowdedAt"/> times what it wants, split when it is
        /// under <paramref name="sparseAt"/> times, otherwise stay.</summary>
        public static Verdict Judge(int company, int wanted, float crowdedAt, float sparseAt)
        {
            if (wanted <= 0) return Verdict.Stay;
            if (company > wanted * crowdedAt) return Verdict.Merge;
            if (company < wanted * sparseAt) return Verdict.Split;
            return Verdict.Stay;
        }
    }
}
