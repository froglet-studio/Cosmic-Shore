using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.Build;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Whether a build asks for an access code (Shombith, 2026-12-22: every release PC build from <c>development</c>).
    /// Docs/LAUNCH/ACCESS_CODES.md.
    /// </summary>
    public static class AccessCodeRule
    {
        /// <summary>
        /// <c>-accessCode</c> / <c>CS_ACCESS_CODE</c> (<c>on</c> or <c>off</c>) decides when given; anything else fails
        /// the build. Otherwise a release player asks when it was built from <c>development</c>, or from a
        /// <c>build/*</c> branch or <c>testbuild/*</c> tag (both are copies of it). A build that cannot tell where it
        /// came from asks too: a code asked for by mistake costs a moment, a build let out by mistake cannot be called
        /// back. Unity development builds, phones and the browser Toybox never ask, whatever the setting: phone testers come
        /// in through TestFlight or the Play test group, and the app stores restrict codes for things sold elsewhere.
        /// </summary>
        public static bool Asks(string explicitValue, bool developmentBuild, BuildTarget target, IReadOnlyCollection<string> sourceRefs)
        {
            bool? given = explicitValue?.Trim().ToLowerInvariant() switch
            {
                null or "" => null,
                "on" => true,
                "off" => false,
                _ => throw new BuildFailedException(
                    $"Access code setting '{explicitValue.Trim()}' is not 'on' or 'off' " +
                    $"({BuildStampInputs.AccessCodeArg} / {BuildStampInputs.AccessCodeEnv})."),
            };

            if (developmentBuild || target is BuildTarget.WebGL or BuildTarget.iOS or BuildTarget.Android) return false;
            if (given.HasValue) return given.Value;
            if (sourceRefs == null || sourceRefs.Count == 0) return true;
            foreach (string sourceRef in sourceRefs)
                if (IsFromDevelopment(sourceRef)) return true;
            return false;
        }

        static bool IsFromDevelopment(string sourceRef)
        {
            string name = sourceRef.Trim();
            foreach (string prefix in new[] { "refs/heads/", "refs/tags/", "refs/remotes/", "origin/" })
                if (name.StartsWith(prefix, StringComparison.Ordinal)) name = name.Substring(prefix.Length);
            return name == "development"
                || name.StartsWith("build/", StringComparison.Ordinal)
                || name.StartsWith("testbuild/", StringComparison.Ordinal);
        }
    }
}
