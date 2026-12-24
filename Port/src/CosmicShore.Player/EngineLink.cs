using System;
using System.IO;
using System.IO.MemoryMappedFiles;
using System.Threading;

namespace CosmicShore.Player
{
    /// <summary>
    /// The engine as an input-output box (<c>--link BASE</c>): every presented frame goes out to <c>BASE.frame</c>,
    /// and the person's keys, mouse and wheel come in from <c>BASE.input</c>, both shared-memory files the host
    /// window maps too. A host (the Amoebius window) draws the frame wherever its layout puts the game, over or
    /// beside anything of its own, and plays it at the engine's own frame rate; the engine's window stays hidden.
    /// Nothing else is needed: commands still go through the control port.
    ///
    /// <para><b>BASE.frame</b> (the engine writes): a 64-byte header, then the pixels, RGBA, bottom row first.
    /// Header: 0 int "AMFR", 4 int version, 8 long seq, 16 int width, 20 int height, 24 long frame,
    /// 32 float frame ms, 36 float sim ms, 40 int pixel capacity, 44 int writer pid, 48 long UTC ms of the write.
    /// <c>seq</c> is a sequence lock: odd while a frame is being written, even when it is whole; a reader copies
    /// the pixels and keeps them only if <c>seq</c> was even and unchanged across the copy.</para>
    ///
    /// <para><b>BASE.input</b> (the host writes, the same lock): 0 int "AMIN", 4 int version, 8 long seq,
    /// 16 int focus (1 while the person plays this view), 20 float mouse x, 24 float mouse y (frame pixels,
    /// top-left origin), 28 int buttons (1 left, 2 right, 4 middle), 32 float wheel x, 36 float wheel y (notches
    /// since the link opened), 64 byte[128] keys down, indexed by the Input System's <c>Key</c> value.</para>
    ///
    /// The player window reads each frame back asynchronously (two pixel-pack buffers, <c>PlayerWindow.LinkReadBack</c>),
    /// so a frame goes out one frame after it was drawn.
    /// </summary>
    static unsafe class EngineLink
    {
        public const int Version = 1;
        public const int FrameMagic = 0x52464D41;   // "AMFR"
        public const int InputMagic = 0x4E494D41;   // "AMIN"
        public const int HeaderBytes = 64;
        public const int KeyCount = 128;
        public const int InputBytes = HeaderBytes + KeyCount;

        /// <summary>The pixels BASE.frame holds: 2560 x 1600 RGBA. A bigger frame is not sent (said once).</summary>
        public const int FrameCapacity = 2560 * 1600 * 4;

        /// <summary>--link BASE (null = no link).</summary>
        public static string Base;

        static MemoryMappedFile s_frameFile, s_inputFile;
        static MemoryMappedViewAccessor s_frameView, s_inputView;
        static byte* s_frame, s_input;
        static bool s_failed, s_tooBig;

        // The input as last applied, so only changes reach the devices.
        static readonly bool[] s_keys = new bool[KeyCount];
        static int s_buttons;
        static float s_wheelX, s_wheelY, s_mouseX = -1, s_mouseY = -1;
        static bool s_focus;
        static long s_inputSeq;

        public static bool Active => Base != null && !s_failed;

        static bool Open()
        {
            if (s_frame != null) return true;
            if (s_failed || Base == null) return false;
            try
            {
                s_frameFile = Map(Base + ".frame", HeaderBytes + FrameCapacity, out s_frameView, out s_frame);
                s_inputFile = Map(Base + ".input", 256, out s_inputView, out s_input);
                *(int*)(s_frame + 4) = Version;
                *(int*)(s_frame + 40) = FrameCapacity;
                *(int*)(s_frame + 44) = Environment.ProcessId;
                Volatile.Write(ref *(int*)s_frame, FrameMagic);
                Console.WriteLine($"[link] frames out to {Base}.frame, input in from {Base}.input");
                return true;
            }
            catch (Exception e)
            {
                s_failed = true;
                Console.Error.WriteLine($"[link] could not open {Base}.*: {e.Message}. The game runs without its host link.");
                return false;
            }
        }

        static MemoryMappedFile Map(string path, long bytes, out MemoryMappedViewAccessor view, out byte* ptr)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(path))!);
            var fs = new FileStream(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.ReadWrite | FileShare.Delete);
            if (fs.Length < bytes) fs.SetLength(bytes);
            var file = MemoryMappedFile.CreateFromFile(fs, null, 0, MemoryMappedFileAccess.ReadWrite, HandleInheritability.None, leaveOpen: false);
            view = file.CreateViewAccessor(0, bytes, MemoryMappedFileAccess.ReadWrite);
            byte* p = null;
            view.SafeMemoryMappedViewHandle.AcquirePointer(ref p);
            ptr = p + view.PointerOffset;
            return file;
        }

        // ---------------------------------------------------------------- frames out

        /// <summary>True when a frame of this size fits the link; a bigger one is not sent (said once).</summary>
        public static bool Fits(int w, int h)
        {
            if (!Open()) return false;
            if ((long)w * h * 4 <= FrameCapacity) return true;
            if (!s_tooBig) Console.Error.WriteLine($"[link] a {w}x{h} frame is bigger than the link holds (2560x1600): not sent");
            s_tooBig = true;
            return false;
        }

        /// <summary>One whole frame out (the player window's read-back hands it over, RGBA, bottom row first).</summary>
        public static void Publish(void* src, int w, int h, long frame, double frameMs, double simMs)
        {
            if (!Fits(w, h)) return;
            long bytes = (long)w * h * 4;
            ref long seq = ref *(long*)(s_frame + 8);
            long s = Volatile.Read(ref seq);
            if ((s & 1) != 0) s++;                       // a write cut short (the engine stopped mid-copy) is closed
            Volatile.Write(ref seq, s + 1);
            Thread.MemoryBarrier();
            *(int*)(s_frame + 16) = w;
            *(int*)(s_frame + 20) = h;
            *(long*)(s_frame + 24) = frame;
            *(float*)(s_frame + 32) = (float)frameMs;
            *(float*)(s_frame + 36) = (float)simMs;
            *(long*)(s_frame + 48) = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds();
            Buffer.MemoryCopy(src, s_frame + HeaderBytes, FrameCapacity, bytes);
            Thread.MemoryBarrier();
            Volatile.Write(ref seq, s + 2);
        }

        // ---------------------------------------------------------------- input in

        /// <summary>
        /// Before the engine ticks: what the host's person did since the last frame, as presses, releases,
        /// mouse moves and wheel notches on the same devices the window's own input writes.
        /// </summary>
        public static void ApplyInput(SilkInputBridge bridge)
        {
            if (!Open() || Volatile.Read(ref *(int*)s_input) != InputMagic) return;
            ref long seq = ref *(long*)(s_input + 8);
            long s0 = Volatile.Read(ref seq);
            if ((s0 & 1) != 0 || s0 == s_inputSeq) return;
            Thread.MemoryBarrier();
            bool focus = *(int*)(s_input + 16) != 0;
            float mx = *(float*)(s_input + 20), my = *(float*)(s_input + 24);
            int buttons = *(int*)(s_input + 28);
            float wx = *(float*)(s_input + 32), wy = *(float*)(s_input + 36);
            Span<bool> keys = stackalloc bool[KeyCount];
            for (int i = 0; i < KeyCount; i++) keys[i] = s_input[HeaderBytes + i] != 0;
            Thread.MemoryBarrier();
            if (Volatile.Read(ref seq) != s0) return;    // torn: the next frame reads it whole
            s_inputSeq = s0;

            if (!focus)
            {
                // The person left the view: nothing stays held.
                if (s_focus) ReleaseAll(bridge);
                s_focus = false;
                s_wheelX = wx; s_wheelY = wy;
                return;
            }
            if (!s_focus) { s_wheelX = wx; s_wheelY = wy; s_mouseX = s_mouseY = -1; }
            s_focus = true;
            for (int k = 1; k < KeyCount; k++)
                if (keys[k] != s_keys[k]) { s_keys[k] = keys[k]; bridge.LinkKey(k, keys[k]); }
            if (mx != s_mouseX || my != s_mouseY) { bridge.LinkMouseAt(mx, my, first: s_mouseX < 0); s_mouseX = mx; s_mouseY = my; }
            for (int b = 0; b < 3; b++)
            {
                bool now = (buttons & (1 << b)) != 0, was = (s_buttons & (1 << b)) != 0;
                if (now != was) bridge.LinkMouseButton(b, now);
            }
            s_buttons = buttons;
            if (wx != s_wheelX || wy != s_wheelY) { bridge.LinkScroll(wx - s_wheelX, wy - s_wheelY); s_wheelX = wx; s_wheelY = wy; }
        }

        static void ReleaseAll(SilkInputBridge bridge)
        {
            for (int k = 1; k < KeyCount; k++)
                if (s_keys[k]) { s_keys[k] = false; bridge.LinkKey(k, false); }
            for (int b = 0; b < 3; b++)
                if ((s_buttons & (1 << b)) != 0) bridge.LinkMouseButton(b, false);
            s_buttons = 0;
        }

        public static void Dispose()
        {
            s_frameView?.SafeMemoryMappedViewHandle.ReleasePointer();
            s_inputView?.SafeMemoryMappedViewHandle.ReleasePointer();
            s_frameView?.Dispose(); s_inputView?.Dispose();
            s_frameFile?.Dispose(); s_inputFile?.Dispose();
            s_frame = s_input = null;
        }
    }
}
