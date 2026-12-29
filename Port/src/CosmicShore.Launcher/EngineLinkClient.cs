using System;
using System.IO;
using System.IO.MemoryMappedFiles;
using System.Numerics;
using System.Threading;
using ImGuiNET;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The host's end of an engine's link (the player's <c>--link BASE</c>, <c>Port/src/CosmicShore.Player/EngineLink.cs</c>
    /// holds the layout): frames in from <c>BASE.frame</c>, the person's keys, mouse and wheel out to <c>BASE.input</c>.
    /// Both are shared-memory files with a sequence lock, so neither side ever waits on the other.
    /// </summary>
    public sealed unsafe class EngineLinkClient : IDisposable
    {
        public const int FrameMagic = 0x52464D41, InputMagic = 0x4E494D41, HeaderBytes = 64, KeyCount = 128;
        public const int FrameCapacity = 2560 * 1600 * 4;

        public string Base { get; }
        readonly MemoryMappedFile _frameFile, _inputFile;
        readonly MemoryMappedViewAccessor _frameView, _inputView;
        readonly byte* _frame, _input;
        long _seen;

        /// <summary>The newest whole frame's facts (after <see cref="TryFrame"/> returned true).</summary>
        public int Width { get; private set; }
        public int Height { get; private set; }
        public long FrameIndex { get; private set; }
        public float FrameMs { get; private set; }
        public float SimMs { get; private set; }
        public DateTime LastFrameAt { get; private set; }

        public EngineLinkClient(string basePath)
        {
            Base = basePath;
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(basePath))!);
            _frameFile = Map(basePath + ".frame", HeaderBytes + FrameCapacity, out _frameView, out _frame, fresh: true);
            _inputFile = Map(basePath + ".input", 256, out _inputView, out _input, fresh: true);
            *(int*)(_input + 4) = 1;
            Volatile.Write(ref *(int*)_input, InputMagic);
        }

        static MemoryMappedFile Map(string path, long bytes, out MemoryMappedViewAccessor view, out byte* ptr, bool fresh)
        {
            var fs = new FileStream(path, fresh ? FileMode.Create : FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.ReadWrite | FileShare.Delete);
            fs.SetLength(bytes);
            var file = MemoryMappedFile.CreateFromFile(fs, null, 0, MemoryMappedFileAccess.ReadWrite, HandleInheritability.None, leaveOpen: false);
            view = file.CreateViewAccessor(0, bytes, MemoryMappedFileAccess.ReadWrite);
            byte* p = null;
            view.SafeMemoryMappedViewHandle.AcquirePointer(ref p);
            ptr = p + view.PointerOffset;
            return file;
        }

        /// <summary>
        /// Copies the newest whole frame into <paramref name="buffer"/> (grown as needed) when one arrived since the
        /// last call: RGBA, bottom row first. False when nothing new, or the copy raced a write (the next call gets it).
        /// </summary>
        public bool TryFrame(ref byte[]? buffer)
        {
            if (Volatile.Read(ref *(int*)_frame) != FrameMagic) return false;
            ref long seq = ref *(long*)(_frame + 8);
            long s0 = Volatile.Read(ref seq);
            if ((s0 & 1) != 0 || s0 == _seen) return false;
            Thread.MemoryBarrier();
            int w = *(int*)(_frame + 16), h = *(int*)(_frame + 20);
            long bytes = (long)w * h * 4;
            if (w <= 0 || h <= 0 || bytes > FrameCapacity) return false;
            if (buffer == null || buffer.Length != bytes) buffer = new byte[bytes];
            long frame = *(long*)(_frame + 24);
            float fms = *(float*)(_frame + 32), sms = *(float*)(_frame + 36);
            fixed (byte* dst = buffer) Buffer.MemoryCopy(_frame + HeaderBytes, dst, bytes, bytes);
            Thread.MemoryBarrier();
            if (Volatile.Read(ref seq) != s0) return false;
            _seen = s0;
            Width = w; Height = h; FrameIndex = frame; FrameMs = fms; SimMs = sms; LastFrameAt = DateTime.UtcNow;
            return true;
        }

        float _wheelX, _wheelY;
        readonly byte[] _keys = new byte[KeyCount];

        /// <summary>
        /// The person's input as it is now: <paramref name="focus"/> while they play this view (without it the
        /// engine lets go of every key), the pointer in frame pixels (top-left origin), buttons (1 left, 2 right,
        /// 4 middle), wheel notches this frame and the keys held, by the Input System's Key value.
        /// </summary>
        public void SendInput(bool focus, Vector2 mouse, int buttons, Vector2 wheel, ReadOnlySpan<bool> keysDown)
        {
            _wheelX += wheel.X; _wheelY += wheel.Y;
            for (int i = 0; i < KeyCount; i++) _keys[i] = (byte)(i < keysDown.Length && keysDown[i] ? 1 : 0);
            ref long seq = ref *(long*)(_input + 8);
            long s = Volatile.Read(ref seq);
            if ((s & 1) != 0) s++;
            Volatile.Write(ref seq, s + 1);
            Thread.MemoryBarrier();
            *(int*)(_input + 16) = focus ? 1 : 0;
            *(float*)(_input + 20) = mouse.X;
            *(float*)(_input + 24) = mouse.Y;
            *(int*)(_input + 28) = buttons;
            *(float*)(_input + 32) = _wheelX;
            *(float*)(_input + 36) = _wheelY;
            fixed (byte* k = _keys) Buffer.MemoryCopy(k, _input + HeaderBytes, KeyCount, KeyCount);
            Thread.MemoryBarrier();
            Volatile.Write(ref seq, s + 2);
        }

        public void Dispose()
        {
            _frameView.SafeMemoryMappedViewHandle.ReleasePointer();
            _inputView.SafeMemoryMappedViewHandle.ReleasePointer();
            _frameView.Dispose(); _inputView.Dispose();
            _frameFile.Dispose(); _inputFile.Dispose();
            try { File.Delete(Base + ".frame"); File.Delete(Base + ".input"); }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException) { /* the engine still has them open; the next window clears them */ }
        }

        /// <summary>ImGui's keys as the Input System's Key values (UnityEngine.InputSystem.Key, which the engine keeps).</summary>
        public static readonly (ImGuiKey key, int engine)[] Keys = BuildKeys();

        static (ImGuiKey, int)[] BuildKeys()
        {
            var list = new System.Collections.Generic.List<(ImGuiKey, int)>
            {
                (ImGuiKey.Space, 1), (ImGuiKey.Enter, 2), (ImGuiKey.Tab, 3), (ImGuiKey.GraveAccent, 4), (ImGuiKey.Apostrophe, 5),
                (ImGuiKey.Semicolon, 6), (ImGuiKey.Comma, 7), (ImGuiKey.Period, 8), (ImGuiKey.Slash, 9), (ImGuiKey.Backslash, 10),
                (ImGuiKey.LeftBracket, 11), (ImGuiKey.RightBracket, 12), (ImGuiKey.Minus, 13), (ImGuiKey.Equal, 14),
                (ImGuiKey.LeftShift, 51), (ImGuiKey.RightShift, 52), (ImGuiKey.LeftAlt, 53), (ImGuiKey.RightAlt, 54),
                (ImGuiKey.LeftCtrl, 55), (ImGuiKey.RightCtrl, 56), (ImGuiKey.LeftSuper, 57), (ImGuiKey.RightSuper, 58),
                (ImGuiKey.Menu, 59), (ImGuiKey.Escape, 60), (ImGuiKey.LeftArrow, 61), (ImGuiKey.RightArrow, 62),
                (ImGuiKey.UpArrow, 63), (ImGuiKey.DownArrow, 64), (ImGuiKey.Backspace, 65), (ImGuiKey.PageDown, 66),
                (ImGuiKey.PageUp, 67), (ImGuiKey.Home, 68), (ImGuiKey.End, 69), (ImGuiKey.Insert, 70), (ImGuiKey.Delete, 71),
                (ImGuiKey.KeypadEnter, 77),
            };
            for (int i = 0; i < 26; i++) list.Add((ImGuiKey.A + i, 15 + i));
            for (int i = 0; i < 9; i++) list.Add((ImGuiKey._1 + i, 41 + i));
            list.Add((ImGuiKey._0, 50));
            for (int i = 0; i < 10; i++) list.Add((ImGuiKey.Keypad0 + i, 84 + i));
            for (int i = 0; i < 12; i++) list.Add((ImGuiKey.F1 + i, 94 + i));
            return list.ToArray();
        }
    }
}
