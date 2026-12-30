using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace CosmicShore.Core
{
    /// <summary>The words of the two pages the browser shows when Google hands the player back to the game.</summary>
    public readonly struct GoogleBrowserPages
    {
        public readonly string DoneTitle;
        public readonly string DoneBody;
        public readonly string FailedTitle;
        public readonly string FailedBody;

        public GoogleBrowserPages(string doneTitle, string doneBody, string failedTitle, string failedBody)
        {
            DoneTitle = doneTitle;
            DoneBody = doneBody;
            FailedTitle = failedTitle;
            FailedBody = failedBody;
        }
    }

    /// <summary>What Google sent back: an ID token, or the reason there is none (<c>access_denied</c> when the player
    /// closed Google's page).</summary>
    public readonly struct GoogleCallback
    {
        public readonly string IdToken;
        public readonly string Error;

        public GoogleCallback(string idToken, string error)
        {
            IdToken = idToken;
            Error = error;
        }
    }

    /// <summary>One answer to the browser, and the sign-in's result when this request carried it.</summary>
    public readonly struct GoogleLoopbackReply
    {
        public readonly int Status;
        public readonly string Html;
        public readonly GoogleCallback? Callback;

        public GoogleLoopbackReply(int status, string html, GoogleCallback? callback = null)
        {
            Status = status;
            Html = html;
            Callback = callback;
        }
    }

    /// <summary>
    /// Receives Google's answer on this computer (<see cref="GoogleIdToken"/>, <see cref="GoogleBrowserSignIn"/>): a
    /// listener on 127.0.0.1 that lives for one sign-in. Google's page posts <c>id_token</c> and <c>state</c> to it;
    /// an answer whose <c>state</c> is not this sign-in's is refused and the wait goes on, so another page or
    /// program on the computer cannot end or forge it. Plain sockets, no engine: Unity's player has them on Windows,
    /// macOS and Linux, and a browser build has none (the provider is not offered there).
    /// </summary>
    public sealed class GoogleLoopbackListener : IDisposable
    {
        const int MaxRequestBytes = 64 * 1024;
        static readonly TimeSpan ConnectionTimeout = TimeSpan.FromSeconds(15);

        readonly TcpListener _listener;
        int _stopped;

        public int Port { get; }

        GoogleLoopbackListener(TcpListener listener)
        {
            _listener = listener;
            Port = ((IPEndPoint)listener.LocalEndpoint).Port;
        }

        /// <summary>Listens on the first of <paramref name="ports"/> that is free (0 asks the system for any port).
        /// Null when none is.</summary>
        public static GoogleLoopbackListener TryStart(IReadOnlyList<int> ports)
        {
            if (ports == null) return null;
            foreach (int port in ports)
            {
                if (port < 0 || port > IPEndPoint.MaxPort) continue;
                var listener = new TcpListener(IPAddress.Loopback, port);
                try
                {
                    listener.Start();
                    return new GoogleLoopbackListener(listener);
                }
                catch (SocketException)
                {
                    listener.Stop();   // in use: the next one
                }
            }
            return null;
        }

        /// <summary>Waits for Google's answer to the sign-in that carries <paramref name="state"/>. Cancelling stops
        /// the listener and frees its port before this returns to the canceller.</summary>
        public async Task<GoogleCallback> WaitAsync(string state, GoogleBrowserPages pages, CancellationToken ct)
        {
            var result = new TaskCompletionSource<GoogleCallback>(TaskCreationOptions.RunContinuationsAsynchronously);
            using (ct.Register(() =>
                   {
                       result.TrySetCanceled();
                       Stop();
                   }))
            {
                _ = AcceptLoopAsync(state, pages, result);
                return await result.Task.ConfigureAwait(false);
            }
        }

        async Task AcceptLoopAsync(string state, GoogleBrowserPages pages, TaskCompletionSource<GoogleCallback> result)
        {
            try
            {
                while (!result.Task.IsCompleted)
                {
                    var client = await _listener.AcceptTcpClientAsync().ConfigureAwait(false);
                    _ = ServeAsync(client, state, pages, result);
                }
            }
            catch (Exception e) when (e is ObjectDisposedException || e is SocketException || e is InvalidOperationException)
            {
                // Stopped. A cancel has already answered; anything else ends the wait without a token.
                result.TrySetResult(new GoogleCallback(null, "listener_stopped"));
            }
        }

        static async Task ServeAsync(TcpClient client, string state, GoogleBrowserPages pages,
                                     TaskCompletionSource<GoogleCallback> result)
        {
            using (client)
            {
                try
                {
                    client.NoDelay = true;
                    var stream = client.GetStream();
                    // A browser opens connections it never uses; one that stays silent is dropped, not waited on.
                    var read = ReadRequestAsync(stream);
                    if (await Task.WhenAny(read, Task.Delay(ConnectionTimeout)).ConfigureAwait(false) != read)
                    {
                        _ = read.ContinueWith(t => _ = t.Exception, TaskContinuationOptions.OnlyOnFaulted);
                        return;
                    }
                    var request = await read.ConfigureAwait(false);
                    if (request == null) return;

                    var reply = Answer(request.Method, request.Target, request.Body, state, pages);
                    await WriteAsync(stream, reply).ConfigureAwait(false);
                    if (reply.Callback.HasValue) result.TrySetResult(reply.Callback.Value);
                }
                catch (Exception e) when (e is System.IO.IOException || e is SocketException || e is ObjectDisposedException)
                {
                    // A broken connection is not the sign-in's answer: the wait goes on.
                }
            }
        }

        /// <summary>
        /// What one browser request gets back. Google posts the token (<c>response_mode=form_post</c>); a bare GET of
        /// "/" is a browser that came back with the token after the "#" instead, which only the page can read, so it
        /// gets a page that posts it here.
        /// </summary>
        public static GoogleLoopbackReply Answer(string method, string target, string body, string state, GoogleBrowserPages pages)
        {
            target = target ?? string.Empty;
            int q = target.IndexOf('?');
            string path = q < 0 ? target : target.Substring(0, q);
            if (path != "/") return new GoogleLoopbackReply(404, string.Empty);

            bool post = string.Equals(method, "POST", StringComparison.OrdinalIgnoreCase);
            var form = GoogleIdToken.ParseForm(post ? body : q < 0 ? string.Empty : target.Substring(q + 1));
            form.TryGetValue("error", out string error);
            form.TryGetValue("id_token", out string idToken);
            form.TryGetValue("state", out string theirState);

            if (string.IsNullOrEmpty(error) && string.IsNullOrEmpty(idToken))
            {
                return post
                    ? new GoogleLoopbackReply(400, Page(pages.FailedTitle, pages.FailedBody))
                    : new GoogleLoopbackReply(200, RelayPage(pages));
            }

            if (!GoogleIdToken.SameSecret(state, theirState))
                return new GoogleLoopbackReply(400, Page(pages.FailedTitle, pages.FailedBody));

            return string.IsNullOrEmpty(error)
                ? new GoogleLoopbackReply(200, Page(pages.DoneTitle, pages.DoneBody), new GoogleCallback(idToken, null))
                : new GoogleLoopbackReply(200, Page(pages.FailedTitle, pages.FailedBody), new GoogleCallback(null, error));
        }

        // No colours of its own: the browser's light or dark page colours.
        const string PageStyle = "<meta name=\"color-scheme\" content=\"light dark\"><style>body{font:16px/1.5 system-ui,sans-serif;" +
                                 "display:flex;min-height:100vh;margin:0;align-items:center;justify-content:center;" +
                                 "text-align:center}h1{font-size:22px;margin:0 0 8px}p{margin:0}</style>";

        static string Page(string title, string body) =>
            "<!doctype html><html><head><meta charset=\"utf-8\"><title>" + WebUtility.HtmlEncode(title ?? string.Empty) +
            "</title>" + PageStyle + "</head><body><div><h1>" + WebUtility.HtmlEncode(title ?? string.Empty) + "</h1><p>" +
            WebUtility.HtmlEncode(body ?? string.Empty) + "</p></div></body></html>";

        /// <summary>Posts what follows the "#" back to "/", and takes it out of the address first. With nothing
        /// there, it shows the "did not finish" words.</summary>
        static string RelayPage(GoogleBrowserPages pages) =>
            "<!doctype html><html><head><meta charset=\"utf-8\"><title>" + WebUtility.HtmlEncode(pages.FailedTitle ?? string.Empty) +
            "</title>" + PageStyle + "</head><body><div id=\"m\" hidden><h1>" + WebUtility.HtmlEncode(pages.FailedTitle ?? string.Empty) +
            "</h1><p>" + WebUtility.HtmlEncode(pages.FailedBody ?? string.Empty) + "</p></div><script>" +
            "var h=location.hash.slice(1);if(h){history.replaceState(null,'','/');var f=document.createElement('form');" +
            "f.method='post';f.action='/';new URLSearchParams(h).forEach(function(v,k){var i=document.createElement('input');" +
            "i.type='hidden';i.name=k;i.value=v;f.appendChild(i);});document.body.appendChild(f);f.submit();}" +
            "else{document.getElementById('m').hidden=false;}</script></body></html>";

        sealed class Request
        {
            public string Method;
            public string Target;
            public string Body;
        }

        static async Task<Request> ReadRequestAsync(NetworkStream stream)
        {
            var buffer = new byte[MaxRequestBytes];
            int length = 0, headerEnd = -1;
            while (headerEnd < 0)
            {
                if (length == buffer.Length) return null;
                int n = await stream.ReadAsync(buffer, length, buffer.Length - length).ConfigureAwait(false);
                if (n <= 0) return null;
                length += n;
                headerEnd = HeaderEnd(buffer, length);
            }

            var lines = Encoding.ASCII.GetString(buffer, 0, headerEnd).Split(new[] { "\r\n" }, StringSplitOptions.None);
            var first = lines[0].Split(' ');
            if (first.Length < 2) return null;

            int contentLength = 0;
            for (int i = 1; i < lines.Length; i++)
            {
                const string name = "Content-Length:";
                if (lines[i].StartsWith(name, StringComparison.OrdinalIgnoreCase) &&
                    !int.TryParse(lines[i].Substring(name.Length).Trim(), out contentLength))
                    return null;
            }

            int bodyStart = headerEnd + 4;
            if (contentLength < 0 || contentLength > buffer.Length - bodyStart) return null;
            while (length < bodyStart + contentLength)
            {
                int n = await stream.ReadAsync(buffer, length, bodyStart + contentLength - length).ConfigureAwait(false);
                if (n <= 0) return null;
                length += n;
            }
            return new Request
            {
                Method = first[0],
                Target = first[1],
                Body = Encoding.UTF8.GetString(buffer, bodyStart, contentLength),
            };
        }

        /// <summary>The index of the blank line that ends the headers, or -1.</summary>
        static int HeaderEnd(byte[] buffer, int length)
        {
            for (int i = 0; i + 3 < length; i++)
                if (buffer[i] == '\r' && buffer[i + 1] == '\n' && buffer[i + 2] == '\r' && buffer[i + 3] == '\n')
                    return i;
            return -1;
        }

        static async Task WriteAsync(NetworkStream stream, GoogleLoopbackReply reply)
        {
            var html = Encoding.UTF8.GetBytes(reply.Html ?? string.Empty);
            string reason = reply.Status == 200 ? "OK" : reply.Status == 404 ? "Not Found" : "Bad Request";
            var head = Encoding.ASCII.GetBytes(
                $"HTTP/1.1 {reply.Status} {reason}\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {html.Length}\r\n" +
                "Cache-Control: no-store\r\nReferrer-Policy: no-referrer\r\nConnection: close\r\n\r\n");
            await stream.WriteAsync(head, 0, head.Length).ConfigureAwait(false);
            await stream.WriteAsync(html, 0, html.Length).ConfigureAwait(false);
            await stream.FlushAsync().ConfigureAwait(false);
        }

        void Stop()
        {
            if (Interlocked.Exchange(ref _stopped, 1) != 0) return;
            try { _listener.Stop(); }
            catch (SocketException) { }
        }

        public void Dispose() => Stop();
    }
}
