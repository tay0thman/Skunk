using System;
using System.Linq;
using System.Text.RegularExpressions;

namespace Skunk.Core
{
    /// <summary>Rhino's "run these commands every time Rhino starts" list (Options > General > Command Lists).</summary>
    public interface IStartupStore
    {
        string Get();
        void Set(string commands);
    }

    /// <summary>
    /// The list in Rhino's own settings (Options / General / StartupCommands). Rhino's application settings, not the
    /// model's: tests use <see cref="MemoryStartupStore"/> and must never touch this one (headless Rhino runs on the
    /// user's own settings).
    /// </summary>
    public sealed class RhinoStartupStore : IStartupStore
    {
        const string Key = "StartupCommands";

        static Rhino.PersistentSettings General(bool create)
        {
            var root = Rhino.PersistentSettings.RhinoAppSettings;
            if (root == null)
                return null;
            if (!root.TryGetChild("Options", out var options))
            {
                if (!create)
                    return null;
                options = root.AddChild("Options");
            }
            if (!options.TryGetChild("General", out var general))
            {
                if (!create)
                    return null;
                general = options.AddChild("General");
            }
            return general;
        }

        public string Get() => General(false) is Rhino.PersistentSettings g && g.TryGetString(Key, out var s) ? s ?? "" : "";

        public void Set(string commands) => General(true)?.SetString(Key, commands ?? "");
    }

    public sealed class MemoryStartupStore : IStartupStore
    {
        public string Value = "";

        public string Get() => Value;

        public void Set(string commands) => Value = commands ?? "";
    }

    /// <summary>
    /// The Skunk command in Rhino's startup command list. Up to 1.6.7 Skunk was a Script Editor plug-in that loaded with
    /// its first command, and SkSettings put the command there to load it with Rhino. The compiled plug-in loads with Rhino
    /// by itself, so SkSettings only offers to take the command out again where it is still in the list. Other startup
    /// commands stay exactly as they are.
    /// </summary>
    public static class StartWithRhino
    {
        const string Command = "_Skunk";

        static readonly Regex Token = new Regex(@"(?<=^|\s)[!_\-]*Skunk(?=\s|$)", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);

        public static bool IsOn(IStartupStore store) => Token.IsMatch(store.Get() ?? "");

        /// <summary>Add or remove Skunk; the rest of the list stays as it was. True when the list changed.</summary>
        public static bool Set(IStartupStore store, bool on)
        {
            string current = store.Get() ?? "";
            if (IsOn(store) == on)
                return false;
            string next;
            if (on)
                next = current.Trim().Length == 0 ? Command : current.TrimEnd() + "\n" + Command;
            else
            {
                var lines = Token.Replace(current, "").Replace("\r\n", "\n").Split('\n')
                    .Select(l => Regex.Replace(l, @"[ \t]{2,}", " ").Trim()).Where(l => l.Length > 0);
                next = string.Join("\n", lines);
            }
            store.Set(next);
            return true;
        }
    }
}
