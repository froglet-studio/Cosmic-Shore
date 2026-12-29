#if UNITY_EDITOR
using System;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using NUnit.Framework;
using CosmicShore.Core;
using CosmicShore.ScriptableObjects;
using UnityEngine;

namespace CosmicShore.Tests
{
    /// <summary>
    /// Sign in with Google (GooglePlatformSignIn): it ships switched off, so a build made today shows the Google button
    /// locked exactly as before; and the parts that need no Google account - the address the browser opens, reading
    /// Google's answer, refusing an answer that is not this sign-in's - are checked here, the last over a real socket.
    /// </summary>
    public class GoogleSignInTests
    {
        const string State = "state-of-this-sign-in";
        static readonly GoogleBrowserPages Pages = new("Done", "Close this tab.", "Did not finish", "Try again.");

        [Test]
        public void Config_Ships_SwitchedOff()
        {
            var config = Resources.Load<GoogleSignInConfigSO>(GoogleSignInConfigSO.ResourcePath);
            Assert.IsNotNull(config, "Resources/GoogleSignInConfig.asset is missing");
            Assert.IsFalse(config.Enabled);
            Assert.IsFalse(config.OnAndroid, "Android needs its own client at Google first (Tools/UGS/README.md)");
            Assert.Greater(config.LoopbackPorts.Count, 0);
            Assert.AreEqual("openid", config.Scope, "anything more is personal data the privacy policy must name first");
        }

        [Test]
        public void SwitchedOff_GoogleIsNotAvailable_AndTheInnerProviderAnswers()
        {
            var signIn = new GooglePlatformSignIn(new NoPlatformSignIn(), ScriptableObject.CreateInstance<GoogleSignInConfigSO>(), null);
            Assert.IsFalse(signIn.IsAvailable(SignInProvider.Google));
            Assert.IsFalse(signIn.IsLinked(SignInProvider.Google));
            Assert.IsFalse(signIn.CanSignOut);
            Assert.AreEqual(string.Empty, signIn.LinkedName(SignInProvider.Google));
            Assert.IsFalse(signIn.IsAvailable(SignInProvider.Steam));
        }

        [Test]
        public void ClientId_MustLookLikeAGoogleClientId()
        {
            Assert.IsTrue(GoogleSignInConfigSO.IsWebClientId("1234-abc.apps.googleusercontent.com"));
            Assert.IsTrue(GoogleSignInConfigSO.IsWebClientId("  1234-abc.apps.googleusercontent.com "));
            Assert.IsFalse(GoogleSignInConfigSO.IsWebClientId(""));
            Assert.IsFalse(GoogleSignInConfigSO.IsWebClientId(null));
            Assert.IsFalse(GoogleSignInConfigSO.IsWebClientId(".apps.googleusercontent.com"));
            Assert.IsFalse(GoogleSignInConfigSO.IsWebClientId("GOCSPX-a-pasted-secret"));
            Assert.IsFalse(GoogleSignInConfigSO.IsWebClientId("12 34.apps.googleusercontent.com"));
        }

        [Test]
        public void AuthorizationUrl_AsksForAnIdToken_PostedBackToThisComputer()
        {
            string url = GoogleIdToken.AuthorizationUrl("id.apps.googleusercontent.com", GoogleIdToken.RedirectUri(51731),
                                                        "openid profile", "s t", "n&n");
            StringAssert.StartsWith(GoogleIdToken.AuthorizationEndpoint + "?", url);
            var query = GoogleIdToken.ParseForm(url.Substring(url.IndexOf('?') + 1));
            Assert.AreEqual("id.apps.googleusercontent.com", query["client_id"]);
            Assert.AreEqual("http://127.0.0.1:51731", query["redirect_uri"]);
            Assert.AreEqual("id_token", query["response_type"]);
            Assert.AreEqual("form_post", query["response_mode"]);
            Assert.AreEqual("openid profile", query["scope"]);
            Assert.AreEqual("s t", query["state"]);
            Assert.AreEqual("n&n", query["nonce"]);
        }

        [Test]
        public void Secrets_AreFresh_AndSafeInAnAddress()
        {
            string a = GoogleIdToken.NewSecret(), b = GoogleIdToken.NewSecret();
            Assert.AreNotEqual(a, b);
            Assert.GreaterOrEqual(a.Length, 43);
            Assert.AreEqual(a, Uri.EscapeDataString(a));
            Assert.IsTrue(GoogleIdToken.SameSecret(a, a));
            Assert.IsFalse(GoogleIdToken.SameSecret(a, b));
            Assert.IsFalse(GoogleIdToken.SameSecret(a, null));
            Assert.IsFalse(GoogleIdToken.SameSecret("", ""));
        }

        [Test]
        public void Payload_IsReadFromTheMiddleOfTheToken()
        {
            Assert.IsTrue(GoogleIdToken.TryReadPayloadJson(Token("{\"nonce\":\"n1\",\"name\":\"Zoë\"}"), out string json));
            StringAssert.Contains("\"nonce\":\"n1\"", json);
            StringAssert.Contains("Zoë", json);
            Assert.IsFalse(GoogleIdToken.TryReadPayloadJson("not-a-token", out _));
            Assert.IsFalse(GoogleIdToken.TryReadPayloadJson("a.!!!.c", out _));
            Assert.IsFalse(GoogleIdToken.TryReadPayloadJson(null, out _));
        }

        [Test]
        public void Answer_TakesTheToken_OnlyWithThisSignInsState()
        {
            var good = GoogleLoopbackListener.Answer("POST", "/", "state=" + State + "&id_token=a.b.c", State, Pages);
            Assert.AreEqual(200, good.Status);
            Assert.AreEqual("a.b.c", good.Callback?.IdToken);
            StringAssert.Contains("Close this tab.", good.Html);

            var forged = GoogleLoopbackListener.Answer("POST", "/", "state=another&id_token=a.b.c", State, Pages);
            Assert.AreEqual(400, forged.Status);
            Assert.IsNull(forged.Callback, "an answer to another sign-in must not end this one");

            var noState = GoogleLoopbackListener.Answer("POST", "/", "id_token=a.b.c", State, Pages);
            Assert.IsNull(noState.Callback);
        }

        [Test]
        public void Answer_ReportsGooglesRefusal_AndRelaysATokenLeftAfterTheHash()
        {
            var denied = GoogleLoopbackListener.Answer("GET", "/?error=access_denied&state=" + State, null, State, Pages);
            Assert.AreEqual("access_denied", denied.Callback?.Error);
            Assert.IsNull(denied.Callback?.IdToken);
            StringAssert.Contains("Try again.", denied.Html);

            var bare = GoogleLoopbackListener.Answer("GET", "/", null, State, Pages);
            Assert.AreEqual(200, bare.Status);
            Assert.IsNull(bare.Callback);
            StringAssert.Contains("location.hash", bare.Html);

            Assert.AreEqual(404, GoogleLoopbackListener.Answer("GET", "/favicon.ico", null, State, Pages).Status);
            Assert.IsNull(GoogleLoopbackListener.Answer("POST", "/", "", State, Pages).Callback);
        }

        [Test]
        public void Pages_EscapeTheirWords()
        {
            var pages = new GoogleBrowserPages("<b>Done</b>", "a & b", "f", "g");
            var reply = GoogleLoopbackListener.Answer("POST", "/", "state=" + State + "&id_token=a.b.c", State, pages);
            StringAssert.DoesNotContain("<b>Done</b>", reply.Html);
            StringAssert.Contains("&lt;b&gt;Done&lt;/b&gt;", reply.Html);
            StringAssert.Contains("a &amp; b", reply.Html);
        }

        [Test]
        public void Listener_HandsOverThePostedToken_AndIgnoresAForgedOneFirst()
        {
            using var listener = GoogleLoopbackListener.TryStart(new[] { 0 });
            Assert.IsNotNull(listener);
            using var cts = new CancellationTokenSource(TimeSpan.FromSeconds(20));
            var waiting = listener.WaitAsync(State, Pages, cts.Token);

            StringAssert.StartsWith("HTTP/1.1 400", Post(listener.Port, "state=forged&id_token=x.y.z"));
            Assert.IsFalse(waiting.IsCompleted);

            string token = Token("{\"nonce\":\"n\"}");
            StringAssert.StartsWith("HTTP/1.1 200", Post(listener.Port, "state=" + State + "&id_token=" + token));
            Assert.IsTrue(waiting.Wait(TimeSpan.FromSeconds(10)));
            Assert.AreEqual(token, waiting.Result.IdToken);
        }

        [Test]
        public void Listener_Cancelled_FreesItsPortAtOnce()
        {
            using var listener = GoogleLoopbackListener.TryStart(new[] { 0 });
            Assert.IsNotNull(listener);
            int port = listener.Port;
            using var cts = new CancellationTokenSource();
            var waiting = listener.WaitAsync(State, Pages, cts.Token);
            cts.Cancel();
            Assert.Throws<AggregateException>(() => waiting.Wait(TimeSpan.FromSeconds(10)));
            Assert.IsTrue(waiting.IsCanceled);

            // Open again: the next attempt gets the same port.
            using var again = GoogleLoopbackListener.TryStart(new[] { port });
            Assert.IsNotNull(again);
            Assert.AreEqual(port, again.Port);
        }

        [Test]
        public void Listener_SkipsAPortInUse()
        {
            var taken = new TcpListener(IPAddress.Loopback, 0);
            taken.Start();
            try
            {
                int busy = ((IPEndPoint)taken.LocalEndpoint).Port;
                Assert.IsNull(GoogleLoopbackListener.TryStart(new[] { busy }));
                using var next = GoogleLoopbackListener.TryStart(new[] { busy, 0 });
                Assert.IsNotNull(next);
                Assert.AreNotEqual(busy, next.Port);
            }
            finally
            {
                taken.Stop();
            }
        }

        [Test]
        public void Android_IsNotThisBuild_SoItAnswersUnavailable()
        {
            Assert.IsFalse(GoogleAndroidSignIn.IsSupported, "the editor asks through the browser");
            var result = GoogleAndroidSignIn.RequestIdTokenAsync(ScriptableObject.CreateInstance<GoogleSignInConfigSO>(),
                                                                CancellationToken.None).GetAwaiter().GetResult();
            Assert.AreEqual(SignInStatus.Unavailable, result.Status);
        }

        [Test]
        public void Android_Answer_PassesOnOnlyThisSignInsToken()
        {
            string token = Token("{\"nonce\":\"n1\",\"name\":\"Zoë\"}");

            var ok = GoogleAndroidSignIn.Read(token, "", "n1");
            Assert.IsTrue(ok.Succeeded);
            Assert.AreEqual(token, ok.IdToken);
            Assert.AreEqual("Zoë", ok.AccountName);

            var otherRequest = GoogleAndroidSignIn.Read(token, "", "n2");
            Assert.AreEqual(SignInStatus.Failed, otherRequest.Status, "a token made for another request is refused");
            Assert.IsNull(otherRequest.IdToken);

            Assert.AreEqual(SignInStatus.Failed, GoogleAndroidSignIn.Read("not-a-token", "", "n1").Status);
            Assert.AreEqual(SignInStatus.Failed, GoogleAndroidSignIn.Read("", "", "n1").Status);
        }

        [Test]
        public void Android_Answer_ClosingTheSheetIsCancelled_AnythingElseFailed()
        {
            Assert.AreEqual(SignInStatus.Cancelled, GoogleAndroidSignIn.Read("", GoogleAndroidSignIn.CancelledReason, "n1").Status);
            Assert.AreEqual(SignInStatus.Failed, GoogleAndroidSignIn.Read("", "init_failed", "n1").Status);
            // A reason beside a token is still a refusal: the bridge sends one or the other.
            var both = GoogleAndroidSignIn.Read(Token("{\"nonce\":\"n1\"}"), "init_failed", "n1");
            Assert.AreEqual(SignInStatus.Failed, both.Status);
            Assert.IsNull(both.IdToken);
        }

        static string Token(string payloadJson)
        {
            string payload = Convert.ToBase64String(Encoding.UTF8.GetBytes(payloadJson)).TrimEnd('=').Replace('+', '-').Replace('/', '_');
            return "eyJhbGciOiJSUzI1NiJ9." + payload + ".c2lnbmF0dXJl";
        }

        /// <summary>Posts a form to the listener as a browser would and returns the whole reply.</summary>
        static string Post(int port, string form)
        {
            using var client = new TcpClient();
            client.Connect(IPAddress.Loopback, port);
            client.ReceiveTimeout = 10000;
            var stream = client.GetStream();
            var body = Encoding.UTF8.GetBytes(form);
            var head = Encoding.ASCII.GetBytes(
                "POST / HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/x-www-form-urlencoded\r\n" +
                $"Content-Length: {body.Length}\r\n\r\n");
            stream.Write(head, 0, head.Length);
            stream.Write(body, 0, body.Length);

            var reply = new StringBuilder();
            var buffer = new byte[4096];
            int n;
            while ((n = stream.Read(buffer, 0, buffer.Length)) > 0)
                reply.Append(Encoding.UTF8.GetString(buffer, 0, n));
            return reply.ToString();
        }
    }
}
#endif
