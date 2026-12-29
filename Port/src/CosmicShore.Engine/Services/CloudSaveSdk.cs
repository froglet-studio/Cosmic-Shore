// ─────────────────────────────────────────────────────────────────────────────
// CloudSaveSdk.cs — engine placeholder surface for the UGS Cloud Save SDK
// (original contract: Unity.Services.CloudSave — CloudSaveService.Instance.
// Data.Player.LoadAsync / SaveAsync, Models.Item with an IDeserializable
// Value). Grown per the MultiplayerSdk / Friends-SDK precedent so
// UGSCloudSaveProvider and the CloudData repository family port FULLY LIVE.
//
// The default <see cref="CloudSaveService.Instance"/> is a
// <see cref="LocalCloudSaveService"/>: honest single-process semantics — an
// in-memory per-key store that serializes on save and deserializes on load
// (a REAL JSON round-trip, so non-serializable payloads and dictionary
// round-tripping behave like the wire, not like a reference cache). Nothing
// pre-exists on a fresh process; saves persist for the process lifetime.
// Tests swap fakes into the settable Instance; the real SDK binding replaces
// the local service at the services phase.
// ─────────────────────────────────────────────────────────────────────────────

using System;
using System.IO;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.Serialization;
using System.Text.Json;
using System.Text.Json.Serialization.Metadata;
using System.Threading.Tasks;

namespace CosmicShore.Engine.Services
{
    /// <summary>
    /// Shared JSON options for cloud-save payloads. <c>IncludeFields</c> is
    /// load-bearing: the cloud data models are Unity-style [Serializable]
    /// classes with public FIELDS, which System.Text.Json ignores by default.
    ///
    /// <para>The real SDK writes with Newtonsoft.Json, so the game says what stays off
    /// the wire in Newtonsoft's terms, and System.Text.Json honours none of them. The
    /// options therefore leave out, on save and on load, every member Newtonsoft's
    /// default contract ignores: <c>[Newtonsoft.Json.JsonIgnore]</c>,
    /// <c>[NonSerialized]</c> and <c>[IgnoreDataMember]</c>. Without this a model
    /// that keeps a <c>Vector3</c> off the wire (<c>ReplaySummary.ArenaOrigin</c>:
    /// its <c>normalized</c> is another Vector3, which no JSON writer can finish)
    /// failed every save with "A possible object cycle was detected".</para>
    ///
    /// <para>Only the ignore rules are matched. Newtonsoft's opt-in contracts
    /// (<c>[JsonObject(MemberSerialization.OptIn)]</c>, <c>[DataContract]</c>) are not:
    /// no Cloud Save model in the game uses one (2026-12-19). Neither are its
    /// <c>[JsonProperty]</c> names, which never show here: a save and its load run
    /// through the same options.</para>
    /// </summary>
    public static class CloudSaveJson
    {
        public static readonly JsonSerializerOptions Options = new()
        {
            IncludeFields = true,
            TypeInfoResolver = new DefaultJsonTypeInfoResolver { Modifiers = { LeaveOutWhatNewtonsoftIgnores } },
        };

        /// <summary>The engine does not reference Newtonsoft.Json, so its attribute is known by name.</summary>
        const string NewtonsoftJsonIgnore = "Newtonsoft.Json.JsonIgnoreAttribute";

        static void LeaveOutWhatNewtonsoftIgnores(JsonTypeInfo typeInfo)
        {
            if (typeInfo.Kind != JsonTypeInfoKind.Object) return;
            for (int i = typeInfo.Properties.Count - 1; i >= 0; i--)
                if (IsIgnoredByNewtonsoft(typeInfo.Properties[i].AttributeProvider))
                    typeInfo.Properties.RemoveAt(i);
        }

        /// <summary>
        /// Whether Newtonsoft's default contract ignores the member (a field or a property), which it
        /// does both ways: never written, never read back.
        /// </summary>
        static bool IsIgnoredByNewtonsoft(ICustomAttributeProvider provider)
        {
            if (provider == null) return false;

            // As Newtonsoft reads them: inherited, so an override keeps the ignore its base member declared.
            object[] attributes = provider is MemberInfo member
                ? Attribute.GetCustomAttributes(member, inherit: true)
                : provider.GetCustomAttributes(inherit: true);

            foreach (var attribute in attributes)
            {
                if (attribute is NonSerializedAttribute or IgnoreDataMemberAttribute) return true;
                if (attribute.GetType().FullName == NewtonsoftJsonIgnore) return true;
            }
            return false;
        }
    }

    /// <summary>A stored value that deserializes on demand (original contract: Unity.Services.CloudSave.Internal.IDeserializable).</summary>
    public interface IDeserializable
    {
        T GetAs<T>();
    }

    /// <summary>An <see cref="IDeserializable"/> over a serialized JSON payload.</summary>
    public sealed class JsonDeserializable : IDeserializable
    {
        readonly string _json;
        public JsonDeserializable(string json) => _json = json;
        public T GetAs<T>() => JsonSerializer.Deserialize<T>(_json, CloudSaveJson.Options);
    }

    /// <summary>One loaded key's payload (original contract: Unity.Services.CloudSave.Models.Item).</summary>
    public class Item
    {
        public string Key { get; set; }
        public IDeserializable Value { get; }
        public string WriteLock { get; set; } = string.Empty;
        public System.DateTime? Modified { get; set; }
        public Item(IDeserializable value) => Value = value;
    }

    /// <summary>Per-player key/value data operations (original contract: Unity.Services.CloudSave.Internal.IPlayerDataService).</summary>
    public interface IPlayerDataApi
    {
        Task<Dictionary<string, Item>> LoadAsync(HashSet<string> keys);
        Task SaveAsync(Dictionary<string, object> data);

        // Default members keep hand-written fakes compiling; the local service overrides them.
        Task<Dictionary<string, Item>> LoadAsync(HashSet<string> keys, Models.Data.Player.LoadOptions options) => LoadAsync(keys);
        Task<Dictionary<string, string>> SaveAsync(IDictionary<string, object> data, Models.Data.Player.SaveOptions options)
        {
            var copy = new Dictionary<string, object>(data);
            return SaveAsync(copy).ContinueWith(_ => new Dictionary<string, string>());
        }
        /// <summary>The write-locked save (SaveItem values): the value is stored, the lock is not checked locally.</summary>
        Task<Dictionary<string, string>> SaveAsync(IDictionary<string, Models.SaveItem> data, Models.Data.Player.SaveOptions options)
        {
            var copy = new Dictionary<string, object>();
            foreach (var kv in data) copy[kv.Key] = kv.Value?.Value;
            return SaveAsync(copy, options);
        }
        Task DeleteAsync(string key, Models.Data.Player.DeleteOptions options = null) => Task.CompletedTask;
        Task DeleteAllAsync(Models.Data.Player.DeleteAllOptions options = null) => Task.CompletedTask;
        Task<List<Models.ItemKey>> ListAllKeysAsync(Models.Data.Player.ListAllKeysOptions options = null)
            => Task.FromResult(new List<Models.ItemKey>());
        Task<List<Models.EntityData>> QueryAsync(Models.Query query, Models.Data.Player.QueryOptions options = null)
            => Task.FromResult(new List<Models.EntityData>());
    }

    /// <summary>Original contract: Unity.Services.CloudSave.Internal.IDataService (the <c>Data.Player</c> hop).</summary>
    public interface ICloudSaveDataApi
    {
        IPlayerDataApi Player { get; }
    }

    /// <summary>The service surface the game consumes (original contract: Unity.Services.CloudSave.ICloudSaveService).</summary>
    public interface ICloudSaveService
    {
        ICloudSaveDataApi Data { get; }
    }

    /// <summary>
    /// Static access point (original contract: Unity.Services.CloudSave.CloudSaveService).
    /// Defaults to the in-process <see cref="LocalCloudSaveService"/>; tests swap fakes in
    /// and call <see cref="Reset"/> in teardown.
    /// </summary>
    public static class CloudSaveService
    {
        public static ICloudSaveService Instance { get; set; } = new LocalCloudSaveService();

        /// <summary>Restore the local default with an empty store (test isolation helper).</summary>
        public static void Reset() => Instance = new LocalCloudSaveService();
    }

    /// <summary>
    /// The single-process cloud store: saves serialize immediately (like the wire),
    /// loads return only keys that were actually saved this process, and a fresh
    /// service starts empty — honest local semantics for the CloudData repositories.
    /// </summary>
    public sealed class LocalCloudSaveService : ICloudSaveService, ICloudSaveDataApi, IPlayerDataApi
    {
        readonly Dictionary<string, string> _store = new();
        readonly string _path;
        readonly object _gate = new();

        /// <summary>An empty in-memory store (tests, harnesses).</summary>
        public LocalCloudSaveService() { }

        /// <summary>
        /// A store that persists to <paramref name="path"/> — the player's stand-in for the
        /// Cloud Save backend, so a second launch finds what the first one saved exactly as
        /// it would on UGS.
        /// </summary>
        public LocalCloudSaveService(string path)
        {
            _path = path;
            try
            {
                if (File.Exists(path))
                {
                    var saved = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(path));
                    if (saved != null) foreach (var kv in saved) _store[kv.Key] = kv.Value;
                }
            }
            catch (Exception e) { Debug.LogWarning($"[CloudSave] Local store at '{path}' unreadable ({e.Message}) - starting empty."); }
        }

        void Persist()
        {
            if (_path == null) return;
            lock (_gate)
            {
                try
                {
                    Directory.CreateDirectory(Path.GetDirectoryName(_path));
                    string tmp = _path + ".tmp";
                    File.WriteAllText(tmp, JsonSerializer.Serialize(_store));
                    File.Move(tmp, _path, overwrite: true);
                }
                catch (Exception e) { Debug.LogWarning($"[CloudSave] Could not persist local store: {e.Message}"); }
            }
        }

        public ICloudSaveDataApi Data => this;
        public IPlayerDataApi Player => this;

        public Task<Dictionary<string, Item>> LoadAsync(HashSet<string> keys)
        {
            var result = new Dictionary<string, Item>();
            foreach (var key in keys)
                if (_store.TryGetValue(key, out var json))
                    result[key] = new Item(new JsonDeserializable(json));
            return Task.FromResult(result);
        }

        public Task SaveAsync(Dictionary<string, object> data)
        {
            foreach (var kv in data)
                _store[kv.Key] = JsonSerializer.Serialize(kv.Value, CloudSaveJson.Options);
            Persist();
            return Task.CompletedTask;
        }

        public Task<Dictionary<string, string>> SaveAsync(IDictionary<string, object> data, Models.Data.Player.SaveOptions options)
        {
            var writeLocks = new Dictionary<string, string>();
            foreach (var kv in data)
            {
                _store[kv.Key] = JsonSerializer.Serialize(kv.Value, CloudSaveJson.Options);
                writeLocks[kv.Key] = System.Guid.NewGuid().ToString("N");
            }
            Persist();
            return Task.FromResult(writeLocks);
        }

        public Task DeleteAsync(string key, Models.Data.Player.DeleteOptions options = null)
        {
            _store.Remove(key);
            Persist();
            return Task.CompletedTask;
        }

        public Task DeleteAllAsync(Models.Data.Player.DeleteAllOptions options = null)
        {
            _store.Clear();
            Persist();
            return Task.CompletedTask;
        }

        public Task<List<Models.ItemKey>> ListAllKeysAsync(Models.Data.Player.ListAllKeysOptions options = null)
        {
            var keys = new List<Models.ItemKey>();
            foreach (var k in _store.Keys) keys.Add(new Models.ItemKey(k, string.Empty, System.DateTime.UtcNow));
            return Task.FromResult(keys);
        }

        /// <summary>Only the local player exists offline: a query can match only this player's own data.</summary>
        public Task<List<Models.EntityData>> QueryAsync(Models.Query query, Models.Data.Player.QueryOptions options = null)
        {
            var results = new List<Models.EntityData>();
            if (query?.Fields == null) return Task.FromResult(results);
            foreach (var f in query.Fields)
            {
                if (!_store.TryGetValue(f.Key, out var json)) return Task.FromResult(results);
                var stored = JsonSerializer.Deserialize<object>(json, CloudSaveJson.Options)?.ToString();
                bool eq = string.Equals(stored, f.Value?.ToString(), System.StringComparison.Ordinal);
                if ((f.Op == Models.FieldFilter.OpOptions.EQ) != eq) return Task.FromResult(results);
            }
            var data = new List<Item>();
            foreach (var k in query.ReturnKeys ?? new HashSet<string>())
                if (_store.TryGetValue(k, out var j)) data.Add(new Item(new JsonDeserializable(j)) { Key = k });
            results.Add(new Models.EntityData(AuthenticationService.Instance?.PlayerId ?? "local", data));
            return Task.FromResult(results);
        }
    }
}
