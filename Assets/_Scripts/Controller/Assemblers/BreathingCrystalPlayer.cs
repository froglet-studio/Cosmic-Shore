namespace CosmicShore.Gameplay
{
    /// <summary>What a <see cref="BreathingCrystalPlayer"/> asks of the crystal it plays: one call per event.</summary>
    public interface IBreathingCrystalBody
    {
        /// <summary>A strut stands up on a place: formed there (growth) or out of the place's heart.</summary>
        void StandUp(int place, bool fromHeart);

        /// <summary>The strut on a place is drawn back into the place's heart and is gone.</summary>
        void DrawIn(int place);

        /// <summary>The strut on one place glides to another, which is empty.</summary>
        void Glide(int from, int to);

        /// <summary>The strut on a place now belongs to a cage class (BreathingCrystalTable.NoCage ..).</summary>
        void Wear(int place, int cageClass);
    }

    /// <summary>
    /// One crystal's cursor through the shared <see cref="BreathingCrystalTable"/>: growth once, then the loop for
    /// good. It keeps what the TIMELINE says of every place - occupied or not, and the cage class its strut wears -
    /// whether or not the game still has a prism there, so a strut a pilot destroyed can be regrown in the right
    /// state and the loop never loses its place.
    ///
    /// <para><b>Cost.</b> An event is a few array reads and one call on the body. Nothing is allocated after the
    /// constructor. A frame that cannot afford every event due stops and the crystal's clock waits at that moment
    /// of the timeline, so a slow device plays the same breathing, only slower. It never stops inside a set of
    /// struts setting off together, so the five-, three- and two-fold sets stay whole.</para>
    /// </summary>
    public sealed class BreathingCrystalPlayer
    {
        const byte OccupiedBit = 0x80;
        const byte ClassMask = 0x03;

        readonly BreathingCrystalTable _table;
        readonly byte[] _place;

        BreathingCrystalTable.Timeline _line;
        int _cursor;
        double _clock;
        int _struts;

        public BreathingCrystalPlayer(BreathingCrystalTable table)
        {
            _table = table;
            _place = new byte[table.PlaceCount];
            _line = table.Growth;
        }

        public BreathingCrystalTable Table => _table;

        /// <summary>True once growth has played out and the loop has begun.</summary>
        public bool Grown { get; private set; }

        /// <summary>Whole loops finished.</summary>
        public int Laps { get; private set; }

        /// <summary>Seconds into growth, or into the current loop, at pace 1.</summary>
        public double Clock => _clock;

        /// <summary>Struts the timeline holds standing now.</summary>
        public int StrutCount => _struts;

        /// <summary>Events played since the crystal was founded.</summary>
        public long EventsPlayed { get; private set; }

        public bool IsOccupied(int place) => (_place[place] & OccupiedBit) != 0;

        public int ClassOf(int place) => _place[place] & ClassMask;

        /// <summary>
        /// Carries the crystal forward by <paramref name="seconds"/> of its own clock, playing every event that
        /// falls due, and returns how many it played. It stops early - with the clock held at the last moment
        /// played - once it has played <paramref name="maxEvents"/> or <paramref name="outOfTime"/> says so; neither
        /// is asked inside a set of struts setting off together.
        /// </summary>
        public int Advance(double seconds, IBreathingCrystalBody body, int maxEvents = int.MaxValue,
                           System.Func<bool> outOfTime = null)
        {
            if (!(seconds > 0.0)) return 0;
            double target = _clock + seconds;
            int played = 0;

            while (true)
            {
                var line = _line;
                float[] times = line.Time;
                int count = times.Length;

                byte[] kinds = line.Kind;
                while (_cursor < count && times[_cursor] <= target)
                {
                    float moment = times[_cursor];
                    Play(line, _cursor, body);
                    _cursor++;
                    played++;

                    // Struts that set off at one moment are one symmetric set and go together. Changes of
                    // state may be shared out over frames: a cage that takes a few frames to light reads the same.
                    if (_cursor < count && times[_cursor] == moment && kinds[_cursor] != BreathingCrystalTable.State)
                        continue;

                    if (played >= maxEvents || (outOfTime != null && outOfTime()))
                    {
                        _clock = moment;
                        EventsPlayed += played;
                        return played;
                    }
                }

                // The list is not finished: the clock simply arrives.
                double end = Grown ? _table.Period : _table.GrownAt;
                if (_cursor < count || target < end)
                {
                    _clock = target;
                    EventsPlayed += played;
                    return played;
                }

                // Growth hands over to the loop, and the loop to itself, carrying the time left over.
                target -= end;
                _cursor = 0;
                if (Grown) Laps++;
                Grown = true;
                _line = _table.Loop;
            }
        }

        void Play(BreathingCrystalTable.Timeline line, int index, IBreathingCrystalBody body)
        {
            int a = line.A[index];
            switch (line.Kind[index])
            {
                case BreathingCrystalTable.Appear:
                case BreathingCrystalTable.Rise:
                    if ((_place[a] & OccupiedBit) == 0) _struts++;
                    _place[a] = OccupiedBit;
                    body.StandUp(a, line.Kind[index] == BreathingCrystalTable.Rise);
                    break;

                case BreathingCrystalTable.Sink:
                    if ((_place[a] & OccupiedBit) != 0) _struts--;
                    _place[a] = 0;
                    body.DrawIn(a);
                    break;

                case BreathingCrystalTable.Move:
                {
                    int b = line.B[index];
                    // A strut carries what it wears.
                    if ((_place[b] & OccupiedBit) != 0) _struts--;
                    _place[b] = _place[a];
                    _place[a] = 0;
                    body.Glide(a, b);
                    break;
                }

                case BreathingCrystalTable.State:
                {
                    int cageClass = line.B[index];
                    if ((_place[a] & OccupiedBit) == 0) break;
                    _place[a] = (byte)(OccupiedBit | cageClass);
                    body.Wear(a, cageClass);
                    break;
                }
            }
        }
    }
}
