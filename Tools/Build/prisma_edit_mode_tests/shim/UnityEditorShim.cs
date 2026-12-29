// Scratch stand-ins for the two UnityEditor APIs the multiplayer tests use, backed by the port's
// real asset reader (ContentRuntime) and by reflection on serialized fields - so a test that reads a
// shipped .asset reads the shipped YAML, not a fixture.
using System;
using System.IO;
using System.Reflection;
using CosmicShore.Content;
using NUnit.Framework;

namespace UnityEditor
{
    public static class AssetDatabase
    {
        public static T LoadAssetAtPath<T>(string assetPath) where T : CosmicShore.Engine.Object
        {
            var rt = ContentRuntime.Current;
            if (rt == null) return null;
            var guid = rt.Db.GuidOf(assetPath);
            if (guid == null) return null;
            var f = rt.Db.Load(guid);
            if (f == null) return null;
            long fileId = 0;
            foreach (var d in f.Documents) if (d.FileId == 11400000 || d.FileId == 2100000) { fileId = d.FileId; break; }
            if (fileId == 0) foreach (var d in f.Documents) if (!d.Stripped) { fileId = d.FileId; break; }
            return fileId == 0 ? null : rt.Assets.Load(new ObjRef(fileId, guid, 2), typeof(T)) as T;
        }

        // ---- FindAssets("<name words> t:<Type>", folders): the guids of matching assets --------------------------
        // t:Prefab / t:GameObject, t:Scene, t:Material and t:MonoScript go by extension. Any other t:<Type> is a
        // ScriptableObject type: an .asset matches when the script its m_Script names (the .cs file, whose name is
        // its class in Unity) is that type or derives from it. Name words must all occur in the file name.
        static System.Collections.Generic.Dictionary<string, string> _assetScript;   // .asset path -> script class
        static readonly System.Collections.Generic.Dictionary<string, Type> _typeByName = new();

        static Type TypeNamed(string name)
        {
            lock (_typeByName)
            {
                if (_typeByName.TryGetValue(name, out var t)) return t;
                foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
                {
                    Type[] types;
                    try { types = asm.GetTypes(); } catch (ReflectionTypeLoadException e) { types = e.Types; }
                    foreach (var c in types) if (c != null && c.Name == name) { t = c; break; }
                    if (t != null) break;
                }
                return _typeByName[name] = t;
            }
        }

        static string ScriptClassOf(CosmicShore.Content.AssetDatabase db, string assetFullPath)
        {
            lock (_typeByName)
            {
                _assetScript ??= new System.Collections.Generic.Dictionary<string, string>(StringComparer.Ordinal);
                if (_assetScript.TryGetValue(assetFullPath, out var known)) return known;
                string cls = null;
                try
                {
                    using var r = new StreamReader(assetFullPath);
                    string line; int n = 0;
                    while ((line = r.ReadLine()) != null && n++ < 60)
                    {
                        int i = line.IndexOf("m_Script:", StringComparison.Ordinal);
                        if (i < 0) continue;
                        int g = line.IndexOf("guid:", i, StringComparison.Ordinal);
                        if (g < 0) break;
                        var guid = line.Substring(g + 5).Trim().TrimEnd('}').Split(',')[0].Trim();
                        var script = db.PathOf(guid);
                        if (script != null) cls = Path.GetFileNameWithoutExtension(script);
                        break;
                    }
                }
                catch (IOException) { }
                return _assetScript[assetFullPath] = cls;
            }
        }

        public static string[] FindAssets(string filter) => FindAssets(filter, null);

        public static string[] FindAssets(string filter, string[] searchInFolders)
        {
            var db = ContentRuntime.Current?.Db;
            if (db == null) return Array.Empty<string>();
            string wanted = null;
            var words = new System.Collections.Generic.List<string>();
            foreach (var w in (filter ?? "").Split(' ', StringSplitOptions.RemoveEmptyEntries))
                if (w.StartsWith("t:", StringComparison.OrdinalIgnoreCase)) wanted = w.Substring(2); else words.Add(w);
            var roots = new System.Collections.Generic.List<string>();
            foreach (var f in searchInFolders ?? new[] { "Assets" })
                roots.Add(Path.GetFullPath(Path.Combine(db.ProjectRoot, f)).TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar);
            string ext = wanted switch
            {
                null => null,
                "Prefab" or "GameObject" => ".prefab",
                "Scene" or "SceneAsset" => ".unity",
                "Material" => ".mat",
                "MonoScript" or "Script" => ".cs",
                _ => ".asset",
            };
            Type wantedType = ext == ".asset" ? TypeNamed(wanted) : null;
            var found = new System.Collections.Generic.List<string>();
            foreach (var path in db.AllAssetPaths)
            {
                bool inRoot = false;
                foreach (var r in roots) if (path.StartsWith(r, StringComparison.Ordinal)) { inRoot = true; break; }
                if (!inRoot) continue;
                if (ext != null && !path.EndsWith(ext, StringComparison.OrdinalIgnoreCase)) continue;
                var name = Path.GetFileNameWithoutExtension(path);
                bool named = true;
                foreach (var w in words) if (name.IndexOf(w, StringComparison.OrdinalIgnoreCase) < 0) { named = false; break; }
                if (!named) continue;
                if (ext == ".asset")
                {
                    var cls = ScriptClassOf(db, path);
                    if (cls == null) continue;
                    if (cls != wanted)
                    {
                        var actual = TypeNamed(cls);
                        if (wantedType == null || actual == null || !wantedType.IsAssignableFrom(actual)) continue;
                    }
                }
                var guid = db.GuidOf(path);
                if (guid != null) found.Add(guid);
            }
            found.Sort(StringComparer.Ordinal);
            return found.ToArray();
        }

        // Unity's contract for both: an empty string, never null, when the asset is not in the project.
        public static string AssetPathToGUID(string assetPath)
            => ContentRuntime.Current?.Db.GuidOf(assetPath) ?? string.Empty;

        public static string GUIDToAssetPath(string guid)
        {
            var db = ContentRuntime.Current?.Db;
            var full = db?.PathOf(guid);
            if (full == null) return string.Empty;
            return Path.GetRelativePath(db.ProjectRoot, full).Replace('\\', '/');
        }
    }

    public class SerializedObject
    {
        readonly object _target;
        public SerializedObject(CosmicShore.Engine.Object target) { _target = target; }
        public CosmicShore.Engine.Object targetObject => _target as CosmicShore.Engine.Object;
        public SerializedProperty FindProperty(string name) => SerializedProperty.OfField(() => _target, null, name);
        public bool ApplyModifiedPropertiesWithoutUndo() => true; // writes are immediate
        public bool ApplyModifiedProperties() => true;
        public void Update() { }
    }

    // A property is a way to read and write one serialized value: a field of the target, a field of a nested
    // [Serializable] value (FindPropertyRelative), or one element of an array / List (GetArrayElementAtIndex).
    // Writes go straight through to the object, and a nested struct is written back into its owner.
    public class SerializedProperty
    {
        readonly Func<object> _get; readonly Action<object> _set; readonly Type _type;
        SerializedProperty(Func<object> get, Action<object> set, Type type) { _get = get; _set = set; _type = type; }

        internal static SerializedProperty OfField(Func<object> owner, Action<object> writeOwnerBack, string name)
        {
            var o = owner();
            if (o == null) return null;
            for (var t = o.GetType(); t != null; t = t.BaseType)
            {
                var f = t.GetField(name, BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
                if (f == null) continue;
                return new SerializedProperty(
                    () => f.GetValue(owner()),
                    v => { var cur = owner(); f.SetValue(cur, v); writeOwnerBack?.Invoke(cur); },   // cur is boxed when a struct
                    f.FieldType);
            }
            return null;
        }

        public SerializedProperty FindPropertyRelative(string name) => OfField(_get, _type.IsValueType ? _set : null, name);

        System.Collections.IList List => _get() as System.Collections.IList;
        public bool isArray => typeof(System.Collections.IList).IsAssignableFrom(_type) && _type != typeof(string);
        public int arraySize => List?.Count ?? 0;
        public SerializedProperty GetArrayElementAtIndex(int index)
        {
            var elem = _type.IsArray ? _type.GetElementType() : _type.IsGenericType ? _type.GetGenericArguments()[0] : typeof(object);
            return new SerializedProperty(() => List[index], v => List[index] = v, elem);
        }

        object Cast(object value) => _type.IsEnum ? Enum.ToObject(_type, value) : Convert.ChangeType(value, _type);
        public int intValue { get => Convert.ToInt32(_get()); set => _set(Cast(value)); }
        public long longValue { get => Convert.ToInt64(_get()); set => _set(Cast(value)); }
        public float floatValue { get => Convert.ToSingle(_get()); set => _set(Cast(value)); }
        public double doubleValue { get => Convert.ToDouble(_get()); set => _set(Cast(value)); }
        public bool boolValue { get => (bool)_get(); set => _set(value); }
        public string stringValue { get => (string)_get(); set => _set(value); }
        public CosmicShore.Engine.Object objectReferenceValue { get => _get() as CosmicShore.Engine.Object; set => _set(value); }
        public int enumValueIndex { get => Convert.ToInt32(_get()); set => _set(Enum.ToObject(_type, value)); }
        public CosmicShore.Engine.Vector2 vector2Value { get => (CosmicShore.Engine.Vector2)_get(); set => _set(value); }
        public CosmicShore.Engine.Vector3 vector3Value { get => (CosmicShore.Engine.Vector3)_get(); set => _set(value); }
        public CosmicShore.Engine.Vector2Int vector2IntValue { get => (CosmicShore.Engine.Vector2Int)_get(); set => _set(value); }
        public CosmicShore.Engine.Color colorValue { get => (CosmicShore.Engine.Color)_get(); set => _set(value); }
    }
}

// Global namespace: NUnit applies a SetUpFixture only to tests in its own namespace.
    /// <summary>Installs the port's content runtime once, as Unity's editor has its asset database.</summary>
    [SetUpFixture]
    public sealed class ContentBoot
    {
        [OneTimeSetUp]
        public void Boot()
        {
            var root = System.Environment.GetEnvironmentVariable("PORTTESTS_PROJECT_ROOT") ?? CosmicShore.Content.AssetDatabase.FindProjectRoot();
            Assert.IsNotNull(root, "Unity project root not found");
            // Unity's editor: Application.dataPath is the project's Assets folder.
            CosmicShore.Engine.Application.dataPath = System.IO.Path.Combine(root, "Assets");
            // ...and the working directory is the project root (tests read "Assets/..." relative to it).
            System.IO.Directory.SetCurrentDirectory(root);
            new ContentRuntime(root, new[] { typeof(CosmicShore.Engine.GameObject).Assembly,
                typeof(CosmicShore.Utility.UgsRequestPolicy).Assembly }).Install();
            // An edit-mode run has a live editor loop: objects can be created at any time.
            _loop = new CosmicShore.Engine.GameLoop("PortTests");
        }

        CosmicShore.Engine.GameLoop _loop;

        [OneTimeTearDown]
        public void Shutdown() => _loop?.Dispose();
    }

