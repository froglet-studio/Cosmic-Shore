// A stand-in for the slice of NUnit the slices' EditMode test files use, so those files compile and RUN unmodified.
using System;
using System.Collections;
using System.Collections.Generic;

namespace NUnit.Framework
{
    [AttributeUsage(AttributeTargets.Method)] public class TestAttribute : Attribute { }
    [AttributeUsage(AttributeTargets.Method)] public class SetUpAttribute : Attribute { }
    [AttributeUsage(AttributeTargets.Method)] public class TearDownAttribute : Attribute { }
    public class AssertionException : Exception { public AssertionException(string m) : base(m) { } }
    public delegate void TestDelegate();

    public interface IConstraint { bool Matches(object actual, out string why); }
    sealed class Compare : IConstraint
    {
        readonly double _bound; readonly int _mode;   // -2 <, -1 <=, 0 ==, 1 >=, 2 >
        public Compare(double bound, int mode) { _bound = bound; _mode = mode; }
        public bool Matches(object actual, out string why)
        {
            double a = Convert.ToDouble(actual);
            bool ok = _mode switch { -2 => a < _bound, -1 => a <= _bound, 1 => a >= _bound, 2 => a > _bound, _ => a == _bound };
            why = $"expected {(new[] { "<", "<=", "==", ">=", ">" })[_mode + 2]} {_bound} but was {a}";
            return ok;
        }
    }
    public static class Is
    {
        public static IConstraint LessThan(double v) => new Compare(v, -2);
        public static IConstraint LessThanOrEqualTo(double v) => new Compare(v, -1);
        public static IConstraint GreaterThan(double v) => new Compare(v, 2);
        public static IConstraint GreaterThanOrEqualTo(double v) => new Compare(v, 1);
    }

    public static class Assert
    {
        static void Fail_(string what, string message) => throw new AssertionException(string.IsNullOrEmpty(message) ? what : $"{message} ({what})");
        public static void Fail(string message = "") => throw new AssertionException(message);
        public static void IsTrue(bool c, string message = "") { if (!c) Fail_("expected true", message); }
        public static void IsFalse(bool c, string message = "") { if (c) Fail_("expected false", message); }
        public static void IsNull(object o, string message = "") { if (!IsNullish(o)) Fail_($"expected null but was {o}", message); }
        public static void IsNotNull(object o, string message = "") { if (IsNullish(o)) Fail_("expected not null", message); }
        public static void NotNull(object o, string message = "") => IsNotNull(o, message);
        public static void IsNotEmpty(ICollection c, string message = "") { if (c == null || c.Count == 0) Fail_("expected a non-empty collection", message); }
        static bool IsNullish(object o) => o == null || (o is UnityEngine.Object u && !u);
        public static void AreEqual(object expected, object actual, string message = "")
        {
            if (!Same(expected, actual)) Fail_($"expected {expected} but was {actual}", message);
        }
        public static void AreEqual(float expected, float actual, float delta, string message = "")
        {
            if (Math.Abs(expected - actual) > delta) Fail_($"expected {expected} +/- {delta} but was {actual}", message);
        }
        public static void AreEqual(double expected, double actual, double delta, string message = "")
        {
            if (Math.Abs(expected - actual) > delta) Fail_($"expected {expected} +/- {delta} but was {actual}", message);
        }
        public static void AreNotEqual(object expected, object actual, string message = "")
        {
            if (Same(expected, actual)) Fail_($"expected a value other than {expected}", message);
        }
        public static void AreSame(object expected, object actual, string message = "") { if (!ReferenceEquals(expected, actual)) Fail_("expected the same object", message); }
        static bool Same(object a, object b)
        {
            if (a == null || b == null) return a == null && b == null;
            if (a.Equals(b)) return true;
            if (IsNumber(a) && IsNumber(b)) return Convert.ToDecimal(a) == Convert.ToDecimal(b);
            return false;
        }
        static bool IsNumber(object o) => o is byte or sbyte or short or ushort or int or uint or long or ulong;
        public static void Less(double a, double b, string message = "") { if (!(a < b)) Fail_($"expected {a} < {b}", message); }
        public static void LessOrEqual(double a, double b, string message = "") { if (!(a <= b)) Fail_($"expected {a} <= {b}", message); }
        public static void Greater(double a, double b, string message = "") { if (!(a > b)) Fail_($"expected {a} > {b}", message); }
        public static void GreaterOrEqual(double a, double b, string message = "") { if (!(a >= b)) Fail_($"expected {a} >= {b}", message); }
        public static void That(object actual, IConstraint constraint, string message = "")
        {
            if (!constraint.Matches(actual, out var why)) Fail_(why, message);
        }
        public static void That(bool condition, string message = "") => IsTrue(condition, message);
        public static T Throws<T>(TestDelegate code, string message = "") where T : Exception
        {
            try { code(); }
            catch (T e) { return e; }
            catch (Exception e) { Fail_($"expected {typeof(T).Name} but {e.GetType().Name} was thrown", message); }
            Fail_($"expected {typeof(T).Name} but nothing was thrown", message);
            return null;
        }
        public static void DoesNotThrow(TestDelegate code, string message = "")
        {
            try { code(); } catch (Exception e) { Fail_($"threw {e.GetType().Name}: {e.Message}", message); }
        }
    }

    public static class CollectionAssert
    {
        public static void AreEqual(IEnumerable expected, IEnumerable actual, string message = "")
        {
            var a = new List<object>(); foreach (var x in expected) a.Add(x);
            var b = new List<object>(); foreach (var x in actual) b.Add(x);
            if (a.Count != b.Count) throw new AssertionException($"{message} (lengths {a.Count} and {b.Count})");
            for (int i = 0; i < a.Count; i++) if (!Equals(a[i], b[i])) throw new AssertionException($"{message} (index {i}: {a[i]} vs {b[i]})");
        }
    }
}
