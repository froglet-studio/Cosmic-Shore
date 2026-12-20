using System;
using System.Numerics;
using ImGuiNET;

namespace CosmicShore.Launcher
{
    /// <summary>
    /// The new Amoebius window's look, "Membrane" (Shombith's concept canvas, 2026-12-20): near-black, one living
    /// colour (plasma mint), amber while Claude works. The shell stays quiet and the game brings the colour.
    /// Also the four candidate marks, drawn as vectors (Nucleus, Mitosis, Pseudopod A, Hex membrane).
    /// </summary>
    static class Membrane
    {
        public static readonly Vector4 Ink = Hex(0x07080B), Cell = Hex(0x0F1116), Panel = Hex(0x161922);
        public static readonly Vector4 Line = Hex(0x232733), Line2 = Hex(0x1A1D26);
        public static readonly Vector4 Text = Hex(0xECEEF2), Sub = Hex(0xC3C8D2), Mute = Hex(0x9AA1AE), DimC = Hex(0x6B7282);
        public static readonly Vector4 Plasma = Hex(0x5EF0B8), Amber = Hex(0xFFB547), On = Hex(0x04140D), Bad = Hex(0xFF7A7A);

        public static readonly string[] Marks = { "Nucleus", "Mitosis", "Pseudopod A", "Hex membrane" };

        static Vector4 Hex(uint rgb) => new(((rgb >> 16) & 0xFF) / 255f, ((rgb >> 8) & 0xFF) / 255f, (rgb & 0xFF) / 255f, 1f);

        public static uint U(Vector4 c, float alpha = 1f) => ImGui.ColorConvertFloat4ToU32(new Vector4(c.X, c.Y, c.Z, c.W * alpha));

        /// <summary>A pill (rounded) button drawn in the Membrane look; returns true when clicked.</summary>
        public static bool Pill(string id, string label, Vector2 at, float w, float h = 32, bool on = false, bool primary = false,
            bool enabled = true, Vector4? live = null)
        {
            var dl = ImGui.GetWindowDrawList();
            ImGui.SetCursorScreenPos(at);
            bool hit = ImGui.InvisibleButton(id, new Vector2(w, h)) && enabled;
            bool hover = ImGui.IsItemHovered() && enabled;
            var b = at + new Vector2(w, h);
            var accent = live ?? Plasma;
            if (primary)
            {
                dl.AddRectFilled(at, b, U(accent, enabled ? (hover ? 1f : 0.92f) : 0.35f), h * 0.5f);
                Centered(dl, Neon.Strong, 14, at, b, U(On, enabled ? 1f : 0.6f), label);
            }
            else
            {
                dl.AddRectFilled(at, b, U(on ? Panel : Cell, hover ? 1f : 0.92f), h * 0.5f);
                dl.AddRect(at, b, U(on ? accent : Line, on ? 0.9f : 1f), h * 0.5f, ImDrawFlags.None, 1f);
                Centered(dl, Neon.Small, 14, at, b, U(on ? accent : hover ? Text : Sub, enabled ? 1f : 0.45f), label);
            }
            return hit;
        }

        public static void Centered(ImDrawListPtr dl, ImFontPtr font, float size, Vector2 a, Vector2 b, uint col, string text)
        {
            ImGui.PushFont(font);
            var ts = ImGui.CalcTextSize(text) * (size / ImGui.GetFontSize());
            ImGui.PopFont();
            dl.AddText(font, size, (a + b) * 0.5f - ts * 0.5f, col, text);
        }

        public static float TextW(ImFontPtr font, float size, string text)
        {
            ImGui.PushFont(font);
            float w = ImGui.CalcTextSize(text).X * (size / ImGui.GetFontSize());
            ImGui.PopFont();
            return w;
        }

        /// <summary>A pill showing a value that opens a popup list; returns the picked index or -1.</summary>
        public static int Select(string id, string label, Vector2 at, float w, string[] items, int current, float h = 32)
        {
            var dl = ImGui.GetWindowDrawList();
            ImGui.SetCursorScreenPos(at);
            if (ImGui.InvisibleButton(id, new Vector2(w, h))) ImGui.OpenPopup(id + "pop");
            bool hover = ImGui.IsItemHovered();
            var b = at + new Vector2(w, h);
            dl.AddRectFilled(at, b, U(Panel), h * 0.5f);
            dl.AddRect(at, b, U(hover ? Mute : Line), h * 0.5f);
            dl.PushClipRect(at, new Vector2(b.X - 24, b.Y), true);
            dl.AddText(Neon.Small, 14, at + new Vector2(13, (h - 15) * 0.5f), U(Text), label);
            dl.PopClipRect();
            var c = new Vector2(b.X - 14, at.Y + h * 0.5f);
            dl.AddLine(c + new Vector2(-4, -2), c + new Vector2(0, 2), U(Mute), 1.5f);
            dl.AddLine(c + new Vector2(0, 2), c + new Vector2(4, -2), U(Mute), 1.5f);
            int picked = -1;
            ImGui.SetNextWindowPos(new Vector2(at.X, b.Y + 4));
            ImGui.SetNextWindowSizeConstraints(new Vector2(Math.Max(w, 140), 0), new Vector2(Math.Max(w, 340), 440));
            ImGui.PushStyleColor(ImGuiCol.PopupBg, Cell);
            ImGui.PushStyleColor(ImGuiCol.Border, Line);
            ImGui.PushStyleColor(ImGuiCol.HeaderHovered, Panel);
            ImGui.PushStyleVar(ImGuiStyleVar.PopupRounding, 10f);
            if (ImGui.BeginPopup(id + "pop"))
            {
                ImGui.PushFont(Neon.Small);
                for (int i = 0; i < items.Length; i++)
                {
                    ImGui.PushStyleColor(ImGuiCol.Text, i == current ? Plasma : Text);
                    if (ImGui.Selectable(items[i] + "##" + id + i, i == current, ImGuiSelectableFlags.None, new Vector2(Math.Max(w, 140), 24))) picked = i;
                    ImGui.PopStyleColor();
                }
                ImGui.PopFont();
                ImGui.EndPopup();
            }
            ImGui.PopStyleVar();
            ImGui.PopStyleColor(3);
            return picked;
        }

        /// <summary>One of the four marks, centred on <paramref name="c"/>, about <paramref name="size"/> across.</summary>
        public static void Mark(ImDrawListPtr dl, int which, Vector2 c, float size, Vector4 live)
        {
            float r = size * 0.5f;
            uint fg = U(live), bg = U(Ink);
            switch (which)
            {
                case 1: // Mitosis: one cell dividing, a ring and a disc touching
                    dl.AddCircle(c + new Vector2(-r * 0.36f, 0), r * 0.52f, fg, 32, r * 0.16f);
                    dl.AddCircleFilled(c + new Vector2(r * 0.40f, 0), r * 0.52f, fg, 32);
                    break;
                case 2: // Pseudopod A: an A reaching out like a pseudopod, with a nucleus in its arch
                {
                    var top = c + new Vector2(0, -r * 0.92f);
                    var l = c + new Vector2(-r * 0.78f, r * 0.9f);
                    var rt = c + new Vector2(r * 0.78f, r * 0.9f);
                    dl.AddTriangleFilled(top, rt, l, fg);
                    dl.AddTriangleFilled(c + new Vector2(0, -r * 0.18f), c + new Vector2(r * 0.34f, r * 0.9f), c + new Vector2(-r * 0.34f, r * 0.9f), bg);
                    dl.AddCircleFilled(c + new Vector2(0, r * 0.34f), r * 0.17f, fg, 20);
                    break;
                }
                case 3: // Hex membrane: a hexagonal cell wall around a nucleus
                {
                    Span<Vector2> pts = stackalloc Vector2[6];
                    for (int i = 0; i < 6; i++)
                    {
                        float a = MathF.PI / 3f * i - MathF.PI / 2f;
                        pts[i] = c + new Vector2(MathF.Cos(a), MathF.Sin(a)) * r * 0.92f;
                    }
                    for (int i = 0; i < 6; i++) dl.AddLine(pts[i], pts[(i + 1) % 6], fg, r * 0.2f);
                    dl.AddCircleFilled(c, r * 0.28f, fg, 24);
                    break;
                }
                default: // Nucleus: a soft cell (a blob) with its nucleus off-centre
                {
                    int n = 40;
                    for (int i = 0; i < n; i++)
                    {
                        float a = MathF.Tau * i / n;
                        float k = 1f + 0.07f * MathF.Sin(3 * a + 0.6f) + 0.05f * MathF.Cos(2 * a);
                        dl.PathLineTo(c + new Vector2(MathF.Cos(a), MathF.Sin(a)) * r * 0.9f * k);
                    }
                    dl.PathFillConvex(fg);
                    dl.AddCircleFilled(c + new Vector2(r * 0.18f, -r * 0.16f), r * 0.27f, bg, 24);
                    break;
                }
            }
        }
    }
}
