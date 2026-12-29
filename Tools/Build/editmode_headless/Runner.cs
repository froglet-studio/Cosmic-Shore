// The in-process NUnit driver for editmode_headless (run.py compiles this into the test assembly and starts it once
// per shard). It exists because `dotnet test` gives one verdict per PROCESS: one test that hangs (or overflows the
// stack) ends the whole run and every test after it is lost. Here each shard writes one line per test as it goes, so
// the parent (run.py) can see which test a dead shard was in, record that test as a hang or a crash, and start the
// shard again without it.
//
//   Assembly-CSharp-Editor <shard> <shards> <out.tsv> [skip.txt]
//   Assembly-CSharp-Editor list <out.txt>          every test: <full name> <class> <key>, running none
//
// out.tsv, appended and flushed line by line:   S <full name> <key>              a test started
//                                               K <full name> <key>              skipped ([Ignore], [Explicit])
//                                               R <key> <outcome> <message> <where>   a test finished
// <key> is `<Class>.<TestName>`, the same key on the base and on the branch. skip.txt holds one full test name per
// line: tests already finished in an earlier attempt of this shard, plus the ones that killed it.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using NUnit.Framework.Api;
using NUnit.Framework.Interfaces;
using NUnit.Framework.Internal;

public static class EditModeHeadlessRunner
{
    sealed class ShardFilter : TestFilter
    {
        readonly int _shard, _shards;
        readonly HashSet<string> _skip;
        public ShardFilter(int shard, int shards, HashSet<string> skip) { _shard = shard; _shards = shards; _skip = skip; }

        // A stable hash (string.GetHashCode is salted per process): the base and the branch shard alike.
        static int Hash(string s)
        {
            unchecked
            {
                uint h = 2166136261;
                foreach (char c in s) { h ^= c; h *= 16777619; }
                return (int)(h & 0x7fffffff);
            }
        }

        bool Mine(ITest t) => t.ClassName != null && Hash(t.ClassName) % _shards == _shard && !_skip.Contains(t.FullName);

        public override bool Pass(ITest test)
        {
            if (!test.IsSuite) return Mine(test);
            foreach (var child in test.Tests) if (Pass(child)) return true;
            return false;
        }

        public override bool Match(ITest test) => Pass(test);
        public override bool IsExplicitMatch(ITest test) => false;
        public override TNode AddToXml(TNode parentNode, bool recursive) => parentNode.AddElement("filter");
    }

    sealed class Listener : ITestListener
    {
        readonly StreamWriter _out;
        public int Ran;
        public Listener(StreamWriter o) { _out = o; }

        internal static string Key(ITest t) => Clean((t.ClassName ?? "?").Split('.').Last() + "." + t.Name);
        internal static string Clean(string s) => (s ?? "").Replace('\t', ' ').Replace('\r', ' ').Replace('\n', ' ');
        static string FirstLine(string s) => (s ?? "").Trim().Split('\n').FirstOrDefault()?.Trim() ?? "";

        public void TestStarted(ITest test)
        {
            if (test.IsSuite) return;
            _out.WriteLine("S\t" + Clean(test.FullName) + "\t" + Key(test));
            _out.Flush();
        }

        public void TestFinished(ITestResult result)
        {
            if (result.Test.IsSuite) return;
            var status = result.ResultState.Status;
            // [Ignore] / [Explicit] / Assert.Ignore: not run in the editor either, so not a result.
            if (status == TestStatus.Skipped) { _out.WriteLine("K\t" + Clean(result.Test.FullName) + "\t" + Key(result.Test)); _out.Flush(); return; }
            string outcome = status == TestStatus.Passed ? "pass" : "fail";
            string where = FirstLine(result.StackTrace);
            _out.WriteLine("R\t" + Key(result.Test) + "\t" + outcome + "\t" +
                           Clean(FirstLine(result.Message)) + "\t" + Clean(where) + "\t" + Clean(result.Test.FullName));
            _out.Flush();
            Ran++;
        }

        public void TestOutput(TestOutput output) { }
        public void SendMessage(TestMessage message) { }
    }

    static void List(ITest test, StreamWriter o)
    {
        if (!test.IsSuite) { o.WriteLine(Listener.Clean(test.FullName) + "\t" + test.ClassName + "\t" + Listener.Key(test)); return; }
        foreach (var child in test.Tests) List(child, o);
    }

    public static int Main(string[] args)
    {
        if (args[0] == "list")   // every test the assembly holds, one `<full name>\t<class>` per line, running none
        {
            var lister = new NUnitTestAssemblyRunner(new DefaultTestAssemblyBuilder());
            using var lo = new StreamWriter(args[1], append: false);
            List(lister.Load(Assembly.GetExecutingAssembly(), new Dictionary<string, object>()), lo);
            return 0;
        }
        int shard = int.Parse(args[0]), shards = int.Parse(args[1]);
        var skip = new HashSet<string>(args.Length > 3 && File.Exists(args[3]) ? File.ReadAllLines(args[3]) : new string[0]);
        using var o = new StreamWriter(args[2], append: true);
        var runner = new NUnitTestAssemblyRunner(new DefaultTestAssemblyBuilder());
        runner.Load(Assembly.GetExecutingAssembly(), new Dictionary<string, object>());
        var listener = new Listener(o);
        runner.Run(listener, new ShardFilter(shard, shards, skip));
        o.WriteLine("E\t" + listener.Ran);   // the shard reached its end: without this line it died
        o.Flush();
        return 0;
    }
}
