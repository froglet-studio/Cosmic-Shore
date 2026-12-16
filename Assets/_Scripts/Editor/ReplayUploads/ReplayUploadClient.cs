using System;
using System.IO;
using System.Net;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using UnityEngine;

namespace CosmicShore.Editor
{
    /// <summary>
    /// Talks to the replay Worker (Tools/ReplayUploads/worker) on background threads. Holds only the developer's
    /// personal Worker key; the bucket's own credentials exist only inside Cloudflare.
    /// </summary>
    public sealed class ReplayUploadClient
    {
        /// <summary>A failure the next try will not fix (a refused key, a file that changed): no retry.</summary>
        public sealed class PermanentException : Exception
        {
            public PermanentException(string message) : base(message) { }
        }

                [Serializable] sealed class CreateRequest { public string key; public string sha256; public string contentType; }
        [Serializable] sealed class CompleteRequest { public string key; public string uploadId; public PartWire[] parts; }
        [Serializable] sealed class PartWire { public int partNumber; public string etag; }
        [Serializable] sealed class Reply { public bool exists; public bool skipped; public string uploadId; public string etag; public int partNumber; public string error; public string id; public string role; }

        static readonly HttpClient Http = new() { Timeout = TimeSpan.FromMinutes(10) };

        readonly string _server;
        readonly string _key;

        public ReplayUploadClient(string server, string key)
        {
            _server = server.TrimEnd('/');
            _key = key;
        }

        /// <summary>The id the Worker knows this key by (it goes in the metadata as developerId).</summary>
        public async Task<string> WhoAmIAsync(CancellationToken ct)
        {
            var reply = await SendAsync(HttpMethod.Get, "/v1/whoami", null, ct);
            return reply.id ?? string.Empty;
        }

        /// <summary>
        /// Sends one file, resuming from <see cref="ReplayUploadFile.Parts"/> when it was cut off. <paramref name="saved"/>
        /// runs after each finished part so the queue can be written.
        /// </summary>
        public async Task UploadFileAsync(ReplayUploadFile file, long partBytes, Action<long> progress, Action saved, CancellationToken ct)
        {
            if (file.Done) return;
            var info = new FileInfo(file.LocalPath);
            if (!info.Exists) throw new PermanentException($"{file.LocalPath} is gone");
            if (info.Length != file.Size) throw new PermanentException($"{Path.GetFileName(file.LocalPath)} changed after it was queued");

            if (file.Size <= partBytes)
            {
                using var stream = File.OpenRead(file.LocalPath);
                var content = new StreamContent(stream);
                content.Headers.ContentType = new MediaTypeHeaderValue(file.ContentType);
                content.Headers.ContentLength = file.Size;
                await SendAsync(HttpMethod.Put, $"/v1/objects/{EscapeKey(file.Key)}?sha256={file.Sha256}", content, ct);
                progress(file.Size);
                file.Done = true;
                saved();
                return;
            }

            if (string.IsNullOrEmpty(file.UploadId))
            {
                var created = await SendJsonAsync(HttpMethod.Post, "/v1/multipart/create",
                    new CreateRequest { key = file.Key, sha256 = file.Sha256, contentType = file.ContentType }, ct);
                if (created.skipped || created.exists)
                {
                    progress(file.Size);
                    file.Done = true;
                    saved();
                    return;
                }
                file.UploadId = created.uploadId;
                file.Parts.Clear();
                saved();
            }

            int partCount = (int)((file.Size + partBytes - 1) / partBytes);
            var buffer = new byte[partBytes];
            long sent = file.Parts.Count * partBytes;
            progress(Math.Min(sent, file.Size));
            using (var stream = File.OpenRead(file.LocalPath))
            {
                for (int n = 1; n <= partCount; n++)
                {
                    if (file.Parts.Exists(p => p.PartNumber == n)) continue;
                    ct.ThrowIfCancellationRequested();
                    long offset = (n - 1) * partBytes;
                    int length = (int)Math.Min(partBytes, file.Size - offset);
                    stream.Seek(offset, SeekOrigin.Begin);
                    int read = 0;
                    while (read < length)
                    {
                        int got = await stream.ReadAsync(buffer, read, length - read, ct);
                        if (got <= 0) throw new PermanentException($"{Path.GetFileName(file.LocalPath)} ended early");
                        read += got;
                    }
                    var content = new ByteArrayContent(buffer, 0, length);
                    content.Headers.ContentType = new MediaTypeHeaderValue("application/octet-stream");
                    var part = await SendAsync(HttpMethod.Put,
                        $"/v1/multipart/part?key={Uri.EscapeDataString(file.Key)}&uploadId={Uri.EscapeDataString(file.UploadId)}&part={n}", content, ct);
                    file.Parts.Add(new ReplayUploadPart { PartNumber = n, Etag = part.etag });
                    sent += length;
                    progress(sent);
                    saved();
                }
            }

            try
            {
                await SendJsonAsync(HttpMethod.Post, "/v1/multipart/complete",
                    new CompleteRequest { key = file.Key, uploadId = file.UploadId, parts = file.Parts.ConvertAll(p => new PartWire { partNumber = p.PartNumber, etag = p.Etag }).ToArray() }, ct);
            }
            catch (PermanentException)
            {
                // An unfinished upload R2 no longer has (they expire): start this file over on the next try.
                file.UploadId = string.Empty;
                file.Parts.Clear();
                saved();
                throw new HttpRequestException("the unfinished upload expired; starting this file again");
            }
            file.Done = true;
            saved();
        }

        /// <summary>Writes the metadata JSON (rewritable on the Worker, so a re-send updates it).</summary>
        public async Task PutJsonAsync(string key, string json, CancellationToken ct)
        {
            byte[] bytes = Encoding.UTF8.GetBytes(json);
            var content = new ByteArrayContent(bytes);
            content.Headers.ContentType = new MediaTypeHeaderValue("application/json");
            await SendAsync(HttpMethod.Put, $"/v1/objects/{EscapeKey(key)}?sha256={Sha256Hex(bytes)}", content, ct);
        }

        public static async Task<string> Sha256FileAsync(string path, CancellationToken ct)
        {
            using var sha = SHA256.Create();
            using var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20, useAsync: true);
            var buffer = new byte[1 << 20];
            int read;
            while ((read = await stream.ReadAsync(buffer, 0, buffer.Length, ct)) > 0)
                sha.TransformBlock(buffer, 0, read, null, 0);
            sha.TransformFinalBlock(Array.Empty<byte>(), 0, 0);
            return ToHex(sha.Hash);
        }

        static string Sha256Hex(byte[] bytes)
        {
            using var sha = SHA256.Create();
            return ToHex(sha.ComputeHash(bytes));
        }

        static string ToHex(byte[] hash)
        {
            var sb = new StringBuilder(hash.Length * 2);
            foreach (byte b in hash) sb.Append(b.ToString("x2"));
            return sb.ToString();
        }

        static string EscapeKey(string key)
        {
            var parts = key.Split('/');
            for (int i = 0; i < parts.Length; i++) parts[i] = Uri.EscapeDataString(parts[i]);
            return string.Join("/", parts);
        }

        Task<Reply> SendJsonAsync(HttpMethod method, string path, object body, CancellationToken ct)
        {
            var content = new StringContent(JsonUtility.ToJson(body), Encoding.UTF8, "application/json");
            return SendAsync(method, path, content, ct);
        }

        async Task<Reply> SendAsync(HttpMethod method, string path, HttpContent content, CancellationToken ct)
        {
            using var request = new HttpRequestMessage(method, _server + path) { Content = content };
            request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", _key);
            using var response = await Http.SendAsync(request, ct);
            string text = response.Content != null ? await response.Content.ReadAsStringAsync() : string.Empty;
            Reply reply = null;
            try { reply = string.IsNullOrEmpty(text) ? new Reply() : JsonUtility.FromJson<Reply>(text); }
            catch (ArgumentException) { reply = new Reply { error = text }; }
            if (response.IsSuccessStatusCode) return reply ?? new Reply();

            int code = (int)response.StatusCode;
            string why = $"{code} {reply?.error ?? response.ReasonPhrase}";
            // 4xx means this request will never work as sent; 408 and 429 are worth another try.
            if (code >= 400 && code < 500 && response.StatusCode != HttpStatusCode.RequestTimeout && code != 429)
                throw new PermanentException(why);
            throw new HttpRequestException(why);
        }
    }
}
