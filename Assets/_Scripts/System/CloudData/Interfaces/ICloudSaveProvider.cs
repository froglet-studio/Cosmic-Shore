using System.Threading;
using System.Threading.Tasks;

namespace CosmicShore.Core
{
    /// <summary>How a cloud load ended. The three outcomes need three different reactions.</summary>
    public enum CloudLoadStatus
    {
        /// <summary>The cloud answered and the key was there.</summary>
        Loaded = 0,
        /// <summary>The cloud answered and the key does not exist: a genuinely new player.</summary>
        Missing = 1,
        /// <summary>
        /// The cloud did NOT give a usable answer (offline, not signed in, network or auth error,
        /// or a stored value that could not be read). The player's record may well exist, so the
        /// caller must not treat this as "new player" or write defaults over it.
        /// </summary>
        Failed = 2
    }

    /// <summary>Result of <see cref="ICloudSaveProvider.TryLoadAsync{T}"/>.</summary>
    public readonly struct CloudLoadResult<T> where T : class
    {
        public readonly CloudLoadStatus Status;
        /// <summary>Non-null only when <see cref="Status"/> is <see cref="CloudLoadStatus.Loaded"/>.</summary>
        public readonly T Data;

        public CloudLoadResult(CloudLoadStatus status, T data = null)
        {
            Status = status;
            Data = data;
        }
    }

    /// <summary>How a cloud save ended. A conflict needs a different reaction from a failure.</summary>
    public enum CloudSaveOutcome
    {
        /// <summary>The cloud stored the value.</summary>
        Saved = 0,
        /// <summary>Offline or not signed in. Expected; the caller stays dirty and retries later.</summary>
        Unavailable = 1,
        /// <summary>The cloud answered with an error on every attempt.</summary>
        Failed = 2,
        /// <summary>
        /// Another device (or another session on this one) wrote the key after this build last
        /// read it, so the stored write lock no longer matches. Nothing was written. The caller
        /// reloads, merges and saves again instead of overwriting the newer record.
        /// </summary>
        Conflict = 3
    }

    /// <summary>
    /// Abstraction over the cloud save backend (UGS, or any future provider).
    /// Dependency Inversion: services depend on this interface, not on concrete UGS calls.
    /// </summary>
    public interface ICloudSaveProvider
    {
        /// <summary>Whether the provider is initialized and the player is authenticated.</summary>
        bool IsAvailable { get; }

        /// <summary>
        /// Loads a single key and reports HOW it ended, so a failed load can be told apart from a
        /// missing key. Repositories use this; a plain <see cref="LoadAsync{T}"/> collapses both to
        /// null, which made a flaky connection look like a brand-new player.
        /// </summary>
        Task<CloudLoadResult<T>> TryLoadAsync<T>(string key, CancellationToken ct = default) where T : class, new();

        /// <summary>
        /// Loads a single key from cloud save, deserializing to T.
        /// Returns null if the key doesn't exist OR the load failed - use
        /// <see cref="TryLoadAsync{T}"/> when the difference matters.
        /// </summary>
        Task<T> LoadAsync<T>(string key, CancellationToken ct = default) where T : class, new();

        /// <summary>
        /// Saves a single key/value pair to cloud save, retrying with backoff on
        /// transient failure. Returns true on success, false if unavailable
        /// (offline / not signed in) or all attempts failed.
        /// </summary>
        Task<bool> SaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class;

        /// <summary>
        /// Saves like <see cref="SaveAsync{T}"/>, but guarded by the write lock the last load or save
        /// of this key returned, and reports HOW it ended. A key this provider has never read is
        /// saved without a lock (the cloud then accepts it either way, as before).
        /// </summary>
        Task<CloudSaveOutcome> TrySaveAsync<T>(string key, T data, CancellationToken ct = default) where T : class;

        /// <summary>
        /// Deletes one key outright. Returns true when the key is gone AFTERWARDS - which includes
        /// the case where it was never there, because "delete this" and "this does not exist" are
        /// the same outcome to a caller and treating the second as a failure makes a wipe report
        /// errors for every key a player happened not to have.
        /// </summary>
        Task<bool> DeleteAsync(string key, CancellationToken ct = default);
    }
}
