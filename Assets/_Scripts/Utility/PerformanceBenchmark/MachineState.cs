#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Threading;

namespace CosmicShore.Utility.PerformanceBenchmark
{
    /// <summary>One other process that was busy during a run. <see cref="cpuPct"/>: 100 = one logical core.</summary>
    [Serializable]
    public class MachineProcess
    {
        public string name;
        public float cpuPct;
        public int ramMB;
    }

    /// <summary>
    /// What the COMPUTER was doing while a run was measured, saved with the run (Yash, 2026-12-01: "is the stutter a
    /// system issue or a game issue"). A frame time says how long a frame took, not who took it: free memory, a
    /// throttled CPU, another busy process or code compiled into the editor while it played all read as "the game
    /// is slow" unless the report says otherwise. <see cref="Suspects"/> is the list of those that were true.
    ///
    /// <para>Windows only (the editor and Windows players): the numbers come from the operating system through
    /// <see cref="MachineStateSampler"/>. Elsewhere <see cref="available"/> is false and <see cref="note"/> says why.
    /// Docs/DIAGNOSTICS.md § "The machine block".</para>
    /// </summary>
    [Serializable]
    public class MachineState
    {
        public const int LowFreePhysicalMB = 1024;
        public const int LowFreeCommitMB = 2048;
        public const float ThrottledSpeedPct = 70f;
        public const float SaturatedSystemPct = 90f;
        public const float BusyOthersPct = 100f;

        /// <summary>False when the operating system could not be asked (not Windows, or a call failed).</summary>
        public bool available;
        /// <summary>Why a number is missing. Empty when everything was read.</summary>
        public string note = "";
        /// <summary>Seconds between the two samples the CPU numbers are measured over.</summary>
        public float windowSec;

        /// <summary>Every process together. 100 = every logical core busy.</summary>
        public float systemCpuPct;
        /// <summary>This process (the editor or the player). 100 = one logical core.</summary>
        public float processCpuPct;
        /// <summary>Every other process together. 100 = one logical core.</summary>
        public float otherCpuPct;
        /// <summary>This process's working set at the end of the run.</summary>
        public int processRamMB;

        public int freePhysicalMB, totalPhysicalMB;
        /// <summary>Commit = physical memory plus the page file. When it runs out, allocations fail or stall.</summary>
        public int freeCommitMB, totalCommitMB;
        /// <summary>Windows' own "memory in use" percentage.</summary>
        public int memoryLoadPct;

        /// <summary>Mean clock speed of the logical cores at the end of the run, and their rated speed.</summary>
        public int cpuMhz, cpuMaxMhz;
        /// <summary>cpuMhz as a percentage of cpuMaxMhz. Well under 100 = throttled (power plan, heat, battery).</summary>
        public float cpuSpeedPct;

        public string powerPlan = "";
        public bool onBattery;
        public bool batterySaver;

        /// <summary>Filled by the caller from Unity (the sampler has no Unity in it).</summary>
        public int displayHz, displayCount;

        /// <summary>
        /// Assemblies loaded from memory into this process during the run. Nothing in the game does that; code
        /// compiled into a playing editor does (a `unity eval` from a session, each one a compile on the main thread).
        /// </summary>
        public int dynamicAssembliesLoaded;
        public string lastDynamicAssembly = "";

        /// <summary>The busiest other processes, busiest first (at most five, each at 1% of a core or more).</summary>
        public List<MachineProcess> busiestOthers = new List<MachineProcess>();

        /// <summary>
        /// What on this computer, outside the game's own work, could explain a slow or stuck frame in this run.
        /// Empty means the machine looked idle and healthy: look in the game.
        /// </summary>
        public List<string> Suspects()
        {
            var found = new List<string>();
            if (!available) return found;

            if (totalPhysicalMB > 0 && freePhysicalMB < LowFreePhysicalMB)
                found.Add($"free RAM {freePhysicalMB} MB of {totalPhysicalMB} MB: Windows is likely paging");
            if (totalCommitMB > 0 && freeCommitMB < LowFreeCommitMB)
                found.Add($"free commit {freeCommitMB} MB of {totalCommitMB} MB: allocations can stall or fail");
            if (cpuSpeedPct > 0f && cpuSpeedPct < ThrottledSpeedPct)
                found.Add($"CPU at {cpuSpeedPct:F0}% of its rated speed ({cpuMhz} of {cpuMaxMhz} MHz): throttled");
            if (batterySaver) found.Add("battery saver is on");
            else if (onBattery) found.Add("running on battery");
            if (systemCpuPct >= SaturatedSystemPct)
                found.Add($"every core busy ({systemCpuPct:F0}% of the whole CPU)");
            if (otherCpuPct >= BusyOthersPct)
                found.Add($"other processes used {otherCpuPct:F0}% of a core{NamesOfBusiest()}");
            if (dynamicAssembliesLoaded > 0)
                found.Add($"{dynamicAssembliesLoaded} assembl{(dynamicAssembliesLoaded == 1 ? "y" : "ies")} compiled and " +
                          $"loaded into this process during the run (last: {lastDynamicAssembly}): something drove the editor");
            return found;
        }

        string NamesOfBusiest()
        {
            if (busiestOthers == null || busiestOthers.Count == 0) return "";
            var parts = new List<string>();
            for (int i = 0; i < busiestOthers.Count && i < 3; i++)
                parts.Add($"{busiestOthers[i].name} {busiestOthers[i].cpuPct:F0}%");
            return ": " + string.Join(", ", parts);
        }

        /// <summary>Two lines for the report's .txt twin.</summary>
        public string Describe()
        {
            if (!available) return "machine: not read (" + note + ")";
            var suspects = Suspects();
            return $"machine: CPU {systemCpuPct:F0}% of all cores · this process {processCpuPct:F0}% of a core, " +
                   $"{processRamMB} MB · others {otherCpuPct:F0}% of a core{NamesOfBusiest()} · free RAM {freePhysicalMB} of " +
                   $"{totalPhysicalMB} MB · free commit {freeCommitMB} MB · CPU speed {cpuSpeedPct:F0}% · " +
                   $"{(string.IsNullOrEmpty(powerPlan) ? "power plan unknown" : powerPlan)}" +
                   $"{(onBattery ? " · ON BATTERY" : "")} · {displayCount} display(s), {displayHz} Hz\n" +
                   (suspects.Count == 0
                       ? "machine verdict: nothing outside the game stands out"
                       : "machine verdict: " + string.Join("; ", suspects));
        }
    }

    /// <summary>
    /// Reads <see cref="MachineState"/>: <see cref="Begin"/> when a run starts, <see cref="End"/> after its last
    /// frame. Each call is one pass over the operating system's process table (about a millisecond), so call them
    /// outside the frames being measured. No Unity types: the same file is compiled and run by itself to check the
    /// numbers against Windows' own.
    /// </summary>
    public sealed class MachineStateSampler
    {
        struct ProcSnap
        {
            public string Name;
            public long CpuTicks, CreateTime, WorkingSet;
        }

        readonly long _startStamp;
        readonly bool _haveTimes;
        readonly ulong _idle0, _kernel0, _user0;
        readonly Dictionary<long, ProcSnap> _procs0;
        readonly int _dynamic0;
        string _note = "";

        static int s_dynamicLoaded;
        static string s_lastDynamic = "";
        static int s_hooked;

        MachineStateSampler()
        {
            HookAssemblyLoads();
            _dynamic0 = Volatile.Read(ref s_dynamicLoaded);
            _startStamp = System.Diagnostics.Stopwatch.GetTimestamp();
#if UNITY_EDITOR_WIN || UNITY_STANDALONE_WIN
            try
            {
                _haveTimes = Native.SystemTimes(out _idle0, out _kernel0, out _user0);
                _procs0 = Native.ReadProcesses(ref _note);
            }
            catch (Exception e)
            {
                _note = Join(_note, "start sample failed: " + e.GetType().Name);
            }
#endif
        }

        public static MachineStateSampler Begin() => new MachineStateSampler();

        public MachineState End()
        {
            var state = new MachineState();
            double seconds = (System.Diagnostics.Stopwatch.GetTimestamp() - _startStamp) /
                             (double)System.Diagnostics.Stopwatch.Frequency;
            state.windowSec = (float)seconds;
            state.dynamicAssembliesLoaded = Volatile.Read(ref s_dynamicLoaded) - _dynamic0;
            state.lastDynamicAssembly = state.dynamicAssembliesLoaded > 0 ? s_lastDynamic : "";
#if UNITY_EDITOR_WIN || UNITY_STANDALONE_WIN
            try
            {
                ReadWindows(state, seconds);
                state.available = true;
            }
            catch (Exception e)
            {
                _note = Join(_note, "end sample failed: " + e.GetType().Name);
            }
#else
            _note = Join(_note, "Windows only");
#endif
            state.note = _note;
            return state;
        }

        static string Join(string a, string b) => string.IsNullOrEmpty(a) ? b : a + "; " + b;

        // In-memory assemblies only: a normal assembly loads lazily from its file the first time its code runs, and
        // that is the game. One with no file was compiled a moment ago.
        static void HookAssemblyLoads()
        {
            if (Interlocked.Exchange(ref s_hooked, 1) != 0) return;
            AppDomain.CurrentDomain.AssemblyLoad += (_, args) =>
            {
                try
                {
                    var assembly = args.LoadedAssembly;
                    if (!assembly.IsDynamic && !string.IsNullOrEmpty(assembly.Location)) return;
                    s_lastDynamic = assembly.GetName().Name;
                    Interlocked.Increment(ref s_dynamicLoaded);
                }
                catch (Exception)
                {
                    // A diagnostic never breaks an assembly load.
                }
            };
        }

#if UNITY_EDITOR_WIN || UNITY_STANDALONE_WIN
        void ReadWindows(MachineState state, double seconds)
        {
            if (_haveTimes && Native.SystemTimes(out ulong idle, out ulong kernel, out ulong user))
            {
                // Kernel time includes idle time.
                double total = (kernel - _kernel0) + (user - _user0);
                double idleDelta = idle - _idle0;
                if (total > 0)
                    state.systemCpuPct = (float)Math.Max(0.0, Math.Min(100.0, 100.0 * (total - idleDelta) / total));
            }

            var memory = new Native.MemoryStatusEx { Length = (uint)Marshal.SizeOf(typeof(Native.MemoryStatusEx)) };
            if (Native.GlobalMemoryStatusEx(ref memory))
            {
                const double MB = 1024.0 * 1024.0;
                state.totalPhysicalMB = (int)(memory.TotalPhys / MB);
                state.freePhysicalMB = (int)(memory.AvailPhys / MB);
                state.totalCommitMB = (int)(memory.TotalPageFile / MB);
                state.freeCommitMB = (int)(memory.AvailPageFile / MB);
                state.memoryLoadPct = (int)memory.MemoryLoad;
            }

            var procs = Native.ReadProcesses(ref _note);
            if (procs != null && _procs0 != null && seconds > 0.05)
            {
                long self = Native.GetCurrentProcessId();
                var others = new List<MachineProcess>();
                double otherSum = 0;
                foreach (var pair in procs)
                {
                    if (pair.Key == 0) continue;   // the idle process
                    var now = pair.Value;
                    // A process started during the run has all of its time inside it.
                    long before = _procs0.TryGetValue(pair.Key, out var was) && was.CreateTime == now.CreateTime
                        ? was.CpuTicks : 0;
                    double pct = Math.Max(0.0, 100.0 * (now.CpuTicks - before) / (seconds * 1e7));
                    int ramMB = (int)(now.WorkingSet / (1024 * 1024));
                    if (pair.Key == self)
                    {
                        state.processCpuPct = (float)pct;
                        state.processRamMB = ramMB;
                        continue;
                    }
                    otherSum += pct;
                    if (pct >= 1.0) others.Add(new MachineProcess { name = now.Name, cpuPct = (float)pct, ramMB = ramMB });
                }
                others.Sort((a, b) => b.cpuPct.CompareTo(a.cpuPct));
                if (others.Count > 5) others.RemoveRange(5, others.Count - 5);
                state.busiestOthers = others;
                state.otherCpuPct = (float)otherSum;
            }

            Native.ReadCpuSpeed(state, ref _note);
            Native.ReadPower(state, ref _note);
        }

        static class Native
        {
            [StructLayout(LayoutKind.Sequential)]
            public struct MemoryStatusEx
            {
                public uint Length, MemoryLoad;
                public ulong TotalPhys, AvailPhys, TotalPageFile, AvailPageFile, TotalVirtual, AvailVirtual, AvailExtendedVirtual;
            }

            [StructLayout(LayoutKind.Sequential)]
            struct SystemPowerStatus
            {
                public byte ACLineStatus, BatteryFlag, BatteryLifePercent, SystemStatusFlag;
                public uint BatteryLifeTime, BatteryFullLifeTime;
            }

            [DllImport("kernel32.dll")] static extern bool GetSystemTimes(out long idle, out long kernel, out long user);
            [DllImport("kernel32.dll")] public static extern bool GlobalMemoryStatusEx(ref MemoryStatusEx buffer);
            [DllImport("kernel32.dll")] public static extern uint GetCurrentProcessId();
            [DllImport("kernel32.dll")] static extern bool GetSystemPowerStatus(out SystemPowerStatus status);
            [DllImport("kernel32.dll")] static extern IntPtr LocalFree(IntPtr memory);
            [DllImport("ntdll.dll")] static extern int NtQuerySystemInformation(int infoClass, IntPtr buffer, int length, out int returned);
            [DllImport("powrprof.dll")] static extern int CallNtPowerInformation(int level, IntPtr input, int inputLength, IntPtr output, int outputLength);
            [DllImport("powrprof.dll")] static extern uint PowerGetActiveScheme(IntPtr userRoot, out IntPtr schemeGuid);
            [DllImport("powrprof.dll")] static extern uint PowerReadFriendlyName(IntPtr root, IntPtr scheme, IntPtr subGroup, IntPtr setting, IntPtr buffer, ref uint size);

            public static bool SystemTimes(out ulong idle, out ulong kernel, out ulong user)
            {
                bool ok = GetSystemTimes(out long i, out long k, out long u);
                idle = (ulong)i;
                kernel = (ulong)k;
                user = (ulong)u;
                return ok;
            }

            const int SystemProcessInformation = 5;
            const int StatusInfoLengthMismatch = unchecked((int)0xC0000004);
            // SYSTEM_PROCESS_INFORMATION, 64-bit layout.
            const int OffNext = 0x00, OffCreateTime = 0x20, OffUserTime = 0x28, OffKernelTime = 0x30,
                      OffNameLength = 0x38, OffNameBuffer = 0x40, OffPid = 0x50, OffWorkingSet = 0x90;

            /// <summary>Every process by id: name, CPU time used so far, working set. Null when it cannot be read.</summary>
            public static Dictionary<long, ProcSnap> ReadProcesses(ref string note)
            {
                if (IntPtr.Size != 8)
                {
                    note = Join(note, "process table not read (32-bit process)");
                    return null;
                }
                int size = 1 << 20;
                for (int attempt = 0; attempt < 6; attempt++)
                {
                    IntPtr buffer = Marshal.AllocHGlobal(size);
                    try
                    {
                        int status = NtQuerySystemInformation(SystemProcessInformation, buffer, size, out int needed);
                        if (status == StatusInfoLengthMismatch)
                        {
                            size = Math.Max(size * 2, needed + (1 << 16));
                            continue;
                        }
                        if (status != 0)
                        {
                            note = Join(note, "process table not read (status 0x" + status.ToString("X8") + ")");
                            return null;
                        }
                        var table = new Dictionary<long, ProcSnap>(512);
                        long offset = 0;
                        while (true)
                        {
                            IntPtr entry = new IntPtr(buffer.ToInt64() + offset);
                            long pid = Marshal.ReadIntPtr(entry, OffPid).ToInt64();
                            int nameBytes = (ushort)Marshal.ReadInt16(entry, OffNameLength);
                            IntPtr namePtr = Marshal.ReadIntPtr(entry, OffNameBuffer);
                            string name = namePtr != IntPtr.Zero && nameBytes > 0
                                ? Marshal.PtrToStringUni(namePtr, nameBytes / 2)
                                : pid == 0 ? "Idle" : "System";
                            if (name.EndsWith(".exe", StringComparison.OrdinalIgnoreCase))
                                name = name.Substring(0, name.Length - 4);
                            table[pid] = new ProcSnap
                            {
                                Name = name,
                                CpuTicks = Marshal.ReadInt64(entry, OffUserTime) + Marshal.ReadInt64(entry, OffKernelTime),
                                CreateTime = Marshal.ReadInt64(entry, OffCreateTime),
                                WorkingSet = Marshal.ReadIntPtr(entry, OffWorkingSet).ToInt64(),
                            };
                            uint next = (uint)Marshal.ReadInt32(entry, OffNext);
                            if (next == 0) break;
                            offset += next;
                        }
                        return table;
                    }
                    finally
                    {
                        Marshal.FreeHGlobal(buffer);
                    }
                }
                note = Join(note, "process table not read (it kept growing)");
                return null;
            }

            const int ProcessorInformation = 11;

            public static void ReadCpuSpeed(MachineState state, ref string note)
            {
                // PROCESSOR_POWER_INFORMATION per logical core: Number, MaxMhz, CurrentMhz, MhzLimit, MaxIdleState,
                // CurrentIdleState (six 32-bit values).
                int count = Math.Min(Environment.ProcessorCount, 64);
                int size = count * 24;
                IntPtr buffer = Marshal.AllocHGlobal(size);
                try
                {
                    if (CallNtPowerInformation(ProcessorInformation, IntPtr.Zero, 0, buffer, size) != 0)
                    {
                        note = Join(note, "CPU speed not read");
                        return;
                    }
                    long max = 0, current = 0;
                    for (int i = 0; i < count; i++)
                    {
                        max += (uint)Marshal.ReadInt32(buffer, i * 24 + 4);
                        current += (uint)Marshal.ReadInt32(buffer, i * 24 + 8);
                    }
                    state.cpuMaxMhz = (int)(max / count);
                    state.cpuMhz = (int)(current / count);
                    state.cpuSpeedPct = max > 0 ? 100f * current / max : 0f;
                }
                finally
                {
                    Marshal.FreeHGlobal(buffer);
                }
            }

            public static void ReadPower(MachineState state, ref string note)
            {
                if (GetSystemPowerStatus(out var status))
                {
                    state.onBattery = status.ACLineStatus == 0;
                    state.batterySaver = (status.SystemStatusFlag & 1) != 0;
                }
                if (PowerGetActiveScheme(IntPtr.Zero, out IntPtr scheme) != 0 || scheme == IntPtr.Zero)
                {
                    note = Join(note, "power plan not read");
                    return;
                }
                try
                {
                    uint size = 512;
                    IntPtr name = Marshal.AllocHGlobal((int)size);
                    try
                    {
                        state.powerPlan =
                            PowerReadFriendlyName(IntPtr.Zero, scheme, IntPtr.Zero, IntPtr.Zero, name, ref size) == 0
                                ? Marshal.PtrToStringUni(name) ?? ""
                                : ((Guid)Marshal.PtrToStructure(scheme, typeof(Guid))).ToString();
                    }
                    finally
                    {
                        Marshal.FreeHGlobal(name);
                    }
                }
                finally
                {
                    LocalFree(scheme);
                }
            }
        }
#endif
    }
}
#endif
