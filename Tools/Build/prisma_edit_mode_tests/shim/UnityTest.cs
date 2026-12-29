// Scratch stand-ins for two pieces of Unity's test surface the edit-mode tests use and Prisma's engine lacks.
//
// [UnityTest] (Unity Test Framework): a test method that returns IEnumerator and is run as a coroutine. Built the way
// Unity builds it (a test case with a non-void return accepted), then run here by draining the enumerator: every
// `yield return` is one frame of the engine's loop (GameLoop.Current.Tick), a yielded IEnumerator is run to its end
// first, as Unity nests coroutines. With no loop running, a yield only gives the thread back; a test that waits on a
// frame then ends on its own deadline instead of hanging the run.
//
// Unity.Services.Lobbies.LobbyServiceException (the source rewrite maps that namespace to CosmicShore.Engine.Networking):
// the SDK's shape, a RequestFailedException carrying a LobbyExceptionReason, for the tests that build one by hand. Only
// the members the tests name are listed. Added 2026-12-19: OfflineSessionTests ([UnityTest]) and UgsRequestPolicyTests
// (LobbyExceptionReason) kept the default suite list from building.
using System;
using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using NUnit.Framework.Interfaces;
using NUnit.Framework.Internal;
using NUnit.Framework.Internal.Builders;
using NUnit.Framework.Internal.Commands;

namespace CosmicShore.Engine.TestTools
{
    [AttributeUsage(AttributeTargets.Method, AllowMultiple = false, Inherited = false)]
    public sealed class UnityTestAttribute : NUnitAttribute, ISimpleTestBuilder, IImplyFixture, IWrapTestMethod
    {
        readonly NUnitTestCaseBuilder _builder = new();

        public TestMethod BuildFrom(IMethodInfo method, NUnit.Framework.Internal.Test suite)
        {
            // An IEnumerator return is accepted as an expected result that is never compared (Unity's own build).
            var parameters = new TestCaseParameters { ExpectedResult = new object(), HasExpectedResult = true };
            var test = _builder.BuildTestMethod(method, suite, parameters);
            parameters.HasExpectedResult = false;   // the test keeps this object: nothing compares the result
            test.Name = method.Name;                // as Unity names it: no "()" from the parameter set
            test.FullName = suite.FullName + "." + method.Name;
            return test;
        }

        public TestCommand Wrap(TestCommand command) => new CoroutineCommand(command.Test);

        sealed class CoroutineCommand : TestCommand
        {
            const int FrameCap = 100_000;

            public CoroutineCommand(NUnit.Framework.Internal.Test test) : base(test) { }

            public override TestResult Execute(TestExecutionContext context)
            {
                var method = (TestMethod)Test;
                var routine = method.Method.Invoke(context.TestObject, method.Arguments ?? Array.Empty<object>()) as IEnumerator;
                if (routine != null) Drain(routine);
                context.CurrentResult.SetResult(ResultState.Success);
                return context.CurrentResult;
            }

            static void Drain(IEnumerator root)
            {
                var stack = new Stack<IEnumerator>();
                stack.Push(root);
                for (int frame = 0; stack.Count > 0; frame++)
                {
                    if (frame > FrameCap) throw new InvalidOperationException($"[UnityTest] still running after {FrameCap} yields");
                    var top = stack.Peek();
                    if (!top.MoveNext()) { stack.Pop(); continue; }
                    if (top.Current is IEnumerator nested) { stack.Push(nested); continue; }
                    var loop = CosmicShore.Engine.GameLoop.Current;
                    if (loop != null) loop.Tick(1f / 60f);
                    else System.Threading.Thread.Sleep(1);
                }
            }
        }
    }
}

namespace CosmicShore.Engine.Networking
{
    /// <summary>The reasons a lobby request fails (original contract: Unity.Services.Lobbies.LobbyExceptionReason).
    /// The names are the SDK's; the numbers are NOT (the game reads a reason by name), only kept clear of the HTTP
    /// statuses UgsRequestPolicy reads from ErrorCode.</summary>
    public enum LobbyExceptionReason
    {
        Unknown = 16000,
        ValidationError = 16001,
        LobbyFull = 16003,
        Unauthorized = 16011,
        Forbidden = 16012,
        LobbyNotFound = 16013,
        RateLimited = 16014,
        SubscriptionToLobbyLostWhileBusy = 16700,
        LobbyEventServiceConnectionError = 16701,
    }

    /// <summary>A failed lobby request (original contract: Unity.Services.Lobbies.LobbyServiceException).</summary>
    public class LobbyServiceException : CosmicShore.Engine.Services.RequestFailedException
    {
        public LobbyExceptionReason Reason { get; }

        public LobbyServiceException(LobbyExceptionReason reason, string message, Exception innerException = null)
            : base((int)reason, message, innerException) => Reason = reason;
    }
}
