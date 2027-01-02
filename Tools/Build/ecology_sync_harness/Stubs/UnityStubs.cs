// Stand-ins for the slice of UnityEngine the ecology sync's real sources touch. NOT Unity: just enough surface, with
// the same semantics where a test depends on them (the fake-null bool of a destroyed Object, coroutines that advance
// one step a frame, Mathf's float maths). Everything here is harness code; nothing is copied from Unity.
using System;
using System.Collections;
using System.Collections.Generic;

namespace UnityEngine
{
    public class SerializeField : Attribute { }
    public class TooltipAttribute : Attribute { public TooltipAttribute(string s) { } }
    public class HeaderAttribute : Attribute { public HeaderAttribute(string s) { } }
    public class RangeAttribute : Attribute { public RangeAttribute(float a, float b) { } }
    public class MinAttribute : Attribute { public MinAttribute(float a) { } }
    public class DefaultExecutionOrder : Attribute { public DefaultExecutionOrder(int o) { } }
    public class RequireComponent : Attribute { public RequireComponent(Type t) { } }
    public enum RuntimeInitializeLoadType { SubsystemRegistration }
    public class RuntimeInitializeOnLoadMethodAttribute : Attribute { public RuntimeInitializeOnLoadMethodAttribute(RuntimeInitializeLoadType t) { } }
    public class CreateAssetMenuAttribute : Attribute { public string fileName, menuName; }

    public static class Time
    {
        public static float unscaledTime, time, deltaTime = 1f / 60f, unscaledDeltaTime = 1f / 60f;
        public static int frameCount;
    }

    public static class Mathf
    {
        public const float PI = MathF.PI, Deg2Rad = MathF.PI / 180f, Rad2Deg = 180f / MathF.PI;
        public static float Abs(float v) => MathF.Abs(v);
        public static float Sqrt(float v) => MathF.Sqrt(v);
        public static float Floor(float v) => MathF.Floor(v);
        public static int FloorToInt(float v) => (int)MathF.Floor(v);
        public static int RoundToInt(float v) => (int)MathF.Round(v, MidpointRounding.ToEven);
        public static float Clamp01(float v) => v < 0f ? 0f : v > 1f ? 1f : v;
        public static float Clamp(float v, float a, float b) => v < a ? a : v > b ? b : v;
        public static int Clamp(int v, int a, int b) => v < a ? a : v > b ? b : v;
        public static float Max(float a, float b) => a > b ? a : b;
        public static float Min(float a, float b) => a < b ? a : b;
        public static int Max(int a, int b) => a > b ? a : b;
        public static int Min(int a, int b) => a < b ? a : b;
        public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp01(t);
        public static float Sin(float v) => MathF.Sin(v);
        public static float Cos(float v) => MathF.Cos(v);
        public static float Exp(float v) => MathF.Exp(v);
        public static float Acos(float v) => MathF.Acos(v);
        public static int NextPowerOfTwo(int v) { int p = 1; while (p < v) p <<= 1; return p; }
        public static float DeltaAngle(float a, float b) { float d = (b - a) % 360f; if (d > 180f) d -= 360f; if (d < -180f) d += 360f; return d; }
    }

    public struct Vector3 : IEquatable<Vector3>
    {
        public float x, y, z;
        public Vector3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; }
        public static Vector3 zero => new(0, 0, 0);
        public static Vector3 one => new(1, 1, 1);
        public static Vector3 up => new(0, 1, 0);
        public static Vector3 forward => new(0, 0, 1);
        public static Vector3 right => new(1, 0, 0);
        public float sqrMagnitude => x * x + y * y + z * z;
        public float magnitude => MathF.Sqrt(sqrMagnitude);
        public void Normalize() { this = normalized; }
        public Vector3 normalized { get { float m = magnitude; return m > 1e-9f ? this / m : zero; } }
        public static Vector3 operator +(Vector3 a, Vector3 b) => new(a.x + b.x, a.y + b.y, a.z + b.z);
        public static Vector3 operator -(Vector3 a, Vector3 b) => new(a.x - b.x, a.y - b.y, a.z - b.z);
        public static Vector3 operator -(Vector3 a) => new(-a.x, -a.y, -a.z);
        public static Vector3 operator *(Vector3 a, float k) => new(a.x * k, a.y * k, a.z * k);
        public static Vector3 operator *(float k, Vector3 a) => a * k;
        public static Vector3 operator /(Vector3 a, float k) => new(a.x / k, a.y / k, a.z / k);
        public static bool operator ==(Vector3 a, Vector3 b) => (a - b).sqrMagnitude < 9.99999944E-11f;
        public static bool operator !=(Vector3 a, Vector3 b) => !(a == b);
        public static float Dot(Vector3 a, Vector3 b) => a.x * b.x + a.y * b.y + a.z * b.z;
        public static float Distance(Vector3 a, Vector3 b) => (a - b).magnitude;
        public static float Angle(Vector3 a, Vector3 b)
        {
            float d = MathF.Sqrt(a.sqrMagnitude * b.sqrMagnitude);
            if (d < 1e-15f) return 0f;
            return MathF.Acos(Mathf.Clamp(Dot(a, b) / d, -1f, 1f)) * Mathf.Rad2Deg;
        }
        public static Vector3 LerpUnclamped(Vector3 a, Vector3 b, float t) => a + (b - a) * t;
        public static Vector3 Lerp(Vector3 a, Vector3 b, float t) => a + (b - a) * Mathf.Clamp01(t);
        public bool Equals(Vector3 o) => x == o.x && y == o.y && z == o.z;
        public override bool Equals(object o) => o is Vector3 v && Equals(v);
        public override int GetHashCode() => HashCode.Combine(x, y, z);
        public override string ToString() => $"({x:F3}, {y:F3}, {z:F3})";
    }

    public struct Quaternion : IEquatable<Quaternion>
    {
        public float x, y, z, w;
        public Quaternion(float x, float y, float z, float w) { this.x = x; this.y = y; this.z = z; this.w = w; }
        public static Quaternion identity => new(0, 0, 0, 1);
        public float this[int i]
        {
            get => i switch { 0 => x, 1 => y, 2 => z, 3 => w, _ => throw new IndexOutOfRangeException() };
            set { switch (i) { case 0: x = value; break; case 1: y = value; break; case 2: z = value; break; case 3: w = value; break; default: throw new IndexOutOfRangeException(); } }
        }
        public static float Dot(Quaternion a, Quaternion b) => a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w;
        public static Quaternion Normalize(Quaternion q)
        {
            float m = MathF.Sqrt(Dot(q, q));
            return m < 1e-9f ? identity : new Quaternion(q.x / m, q.y / m, q.z / m, q.w / m);
        }
        public Quaternion normalized => Normalize(this);
        public static float Angle(Quaternion a, Quaternion b)
        {
            float d = MathF.Min(MathF.Abs(Dot(a, b)), 1f);
            return d > 1f - 0.000001f ? 0f : MathF.Acos(d) * 2f * Mathf.Rad2Deg;
        }
        public static Quaternion Slerp(Quaternion a, Quaternion b, float t)
        {
            t = Mathf.Clamp01(t);
            float d = Dot(a, b);
            if (d < 0f) { b = new Quaternion(-b.x, -b.y, -b.z, -b.w); d = -d; }
            if (d > 0.9995f) return Normalize(new Quaternion(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t, a.w + (b.w - a.w) * t));
            float th = MathF.Acos(d), s = MathF.Sin(th);
            float ka = MathF.Sin((1 - t) * th) / s, kb = MathF.Sin(t * th) / s;
            return new Quaternion(a.x * ka + b.x * kb, a.y * ka + b.y * kb, a.z * ka + b.z * kb, a.w * ka + b.w * kb);
        }
        public static Quaternion Euler(float xDeg, float yDeg, float zDeg)
        {
            float hx = xDeg * Mathf.Deg2Rad * 0.5f, hy = yDeg * Mathf.Deg2Rad * 0.5f, hz = zDeg * Mathf.Deg2Rad * 0.5f;
            var qx = new Quaternion(MathF.Sin(hx), 0, 0, MathF.Cos(hx));
            var qy = new Quaternion(0, MathF.Sin(hy), 0, MathF.Cos(hy));
            var qz = new Quaternion(0, 0, MathF.Sin(hz), MathF.Cos(hz));
            return qy * qx * qz;
        }
        public static Quaternion AngleAxis(float deg, Vector3 axis)
        {
            axis = axis.normalized; float h = deg * Mathf.Deg2Rad * 0.5f, s = MathF.Sin(h);
            return new Quaternion(axis.x * s, axis.y * s, axis.z * s, MathF.Cos(h));
        }
        public static Quaternion operator *(Quaternion a, Quaternion b) => new(
            a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
            a.w * b.y + a.y * b.w + a.z * b.x - a.x * b.z,
            a.w * b.z + a.z * b.w + a.x * b.y - a.y * b.x,
            a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z);
        public static Vector3 operator *(Quaternion q, Vector3 v)
        {
            var u = new Vector3(q.x, q.y, q.z);
            var c1 = Cross(u, v); var c2 = Cross(u, c1);
            return v + (c1 * q.w + c2) * 2f;
        }
        static Vector3 Cross(Vector3 a, Vector3 b) => new(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
        public bool Equals(Quaternion o) => x == o.x && y == o.y && z == o.z && w == o.w;
        public override bool Equals(object o) => o is Quaternion q && Equals(q);
        public override int GetHashCode() => HashCode.Combine(x, y, z, w);
        public override string ToString() => $"({x:F4}, {y:F4}, {z:F4}, {w:F4})";
    }

    public static class Random
    {
        public static System.Random Rng = new(12345);
        public static float value => (float)Rng.NextDouble();
        public static float Range(float a, float b) => a + (b - a) * (float)Rng.NextDouble();
        public static int Range(int a, int b) => b <= a ? a : Rng.Next(a, b);
        public static Quaternion rotation => Quaternion.Normalize(new Quaternion(Range(-1f, 1f), Range(-1f, 1f), Range(-1f, 1f), Range(-1f, 1f)));
    }

    /// <summary>The fake-null base: a destroyed Object is false and == null, exactly what the real sources rely on.</summary>
    public class Object
    {
        public string name = "";
        internal bool _destroyed;
        public static implicit operator bool(Object o) => !ReferenceEquals(o, null) && !o._destroyed;
        public static bool operator ==(Object a, Object b)
        {
            bool an = ReferenceEquals(a, null) || a._destroyed, bn = ReferenceEquals(b, null) || b._destroyed;
            return an || bn ? an && bn : ReferenceEquals(a, b);
        }
        public static bool operator !=(Object a, Object b) => !(a == b);
        public override bool Equals(object o) => ReferenceEquals(this, o);
        public override int GetHashCode() => System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(this);

        public static void Destroy(Object o)
        {
            if (ReferenceEquals(o, null) || o._destroyed) return;
            if (o is GameObject go) go.DestroyNow();
            else if (o is Component c) c.gameObject.DestroyNow();
            else o._destroyed = true;
        }
        public static void DestroyImmediate(Object o) => Destroy(o);

        public static T Instantiate<T>(T original) where T : ScriptableObject
        {
            var copy = (T)Activator.CreateInstance(original.GetType());
            foreach (var f in original.GetType().GetFields(System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic))
                f.SetValue(copy, f.GetValue(original));
            copy._destroyed = false;
            return copy;
        }

        public static T Instantiate<T>(T prefab, Vector3 position, Quaternion rotation) where T : Component
        {
            var go = new GameObject(prefab.name);
            go.transform.position = position;
            go.transform.rotation = rotation;
            var made = (T)go.AddComponent(prefab.GetType());
            if (made is IPrefabCopy copy) copy.CopyFromPrefab(prefab);
            return made;
        }
    }

    /// <summary>What a stand-in component copies from the "prefab" it was instantiated from (serialized fields).</summary>
    public interface IPrefabCopy { void CopyFromPrefab(Object prefab); }

    public class ScriptableObject : Object
    {
        public static T CreateInstance<T>() where T : ScriptableObject, new() => new T();
        public static new void DestroyImmediate(Object o) => Destroy(o);
    }

    public class GameObject : Object
    {
        public static readonly List<GameObject> All = new();
        readonly List<Component> _components = new();
        public Transform transform { get; }
        public GameObject gameObject => this;
        public bool activeInHierarchy = true;
        public void SetActive(bool on) => activeInHierarchy = on;
        public GameObject(string n = "") { name = n; transform = new Transform { gameObject = this }; All.Add(this); }

        public T AddComponent<T>() where T : Component => (T)AddComponent(typeof(T));
        public Component AddComponent(Type t)
        {
            var c = (Component)Activator.CreateInstance(t);
            c.gameObject = this;
            c.name = name;
            _components.Add(c);
            if (c is MonoBehaviour mb) mb.RunAwake();
            return c;
        }
        public T GetComponent<T>() where T : class
        {
            foreach (var c in _components) if (c is T t && c) return t;
            return null;
        }
        public bool TryGetComponent<T>(out T found) where T : class { found = GetComponent<T>(); return found != null; }
        public IEnumerable<Component> Components => _components;

        internal void DestroyNow()
        {
            if (_destroyed) return;
            foreach (var c in _components.ToArray())
            {
                if (c is MonoBehaviour mb) mb.RunOnDestroy();
                c._destroyed = true;
            }
            _destroyed = true;
            All.Remove(this);
        }
    }

    public class Component : Object
    {
        public GameObject gameObject { get; internal set; }
        public Transform transform => gameObject.transform;
        public T GetComponent<T>() where T : class => gameObject.GetComponent<T>();
        public bool TryGetComponent<T>(out T found) where T : class => gameObject.TryGetComponent(out found);
    }

    public class Transform : Component
    {
        public Vector3 position;
        public Quaternion rotation = Quaternion.identity;
        public Vector3 forward => rotation * Vector3.forward;
        public void SetPositionAndRotation(Vector3 p, Quaternion r) { position = p; rotation = r; }
    }

    public class Behaviour : Component
    {
        public bool enabled = true;
        public bool isActiveAndEnabled => this && enabled && gameObject.activeInHierarchy;
    }

    public class Coroutine { internal IEnumerator Routine; internal bool Stopped; }

    public class MonoBehaviour : Behaviour
    {
        readonly List<Coroutine> _coroutines = new();

        public Coroutine StartCoroutine(IEnumerator routine)
        {
            var c = new Coroutine { Routine = routine };
            _coroutines.Add(c);
            if (!routine.MoveNext()) { c.Stopped = true; _coroutines.Remove(c); }   // Unity runs to the first yield at once
            return c;
        }
        public void StopCoroutine(Coroutine c) { if (c != null) { c.Stopped = true; _coroutines.Remove(c); } }

        /// <summary>One frame: every coroutine takes one step (a "yield return null" or a nested IEnumerator's step).</summary>
        public void StepCoroutines()
        {
            foreach (var c in _coroutines.ToArray())
            {
                if (c.Stopped) continue;
                if (c.Routine.Current is IEnumerator nested && nested.MoveNext()) continue;
                if (!c.Routine.MoveNext()) { c.Stopped = true; _coroutines.Remove(c); }
            }
        }

        internal void RunAwake() => Invoke("Awake");
        internal void RunOnDestroy() => Invoke("OnDestroy");
        public void RunUpdate() => Invoke("Update");
        public void RunLateUpdate() => Invoke("LateUpdate");

        void Invoke(string method)
        {
            for (var t = GetType(); t != null && t != typeof(MonoBehaviour); t = t.BaseType)
            {
                var m = t.GetMethod(method, System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Public |
                                            System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.DeclaredOnly,
                    null, Type.EmptyTypes, null);
                if (m == null) continue;
                try { m.Invoke(this, null); }
                catch (System.Reflection.TargetInvocationException e) { System.Runtime.ExceptionServices.ExceptionDispatchInfo.Capture(e.InnerException).Throw(); }
                return;
            }
        }
    }
}

namespace UnityEngine
{
    /// <summary>Nothing sits in a Resources folder here: every load misses, as a key with no handle does.</summary>
    public static class Resources { public static T Load<T>(string path) where T : Object => null; }
}

namespace UnityEngine.SceneManagement
{
    public struct Scene { }
    public static class SceneManager { public static event Action<Scene> sceneUnloaded; }
}

namespace UnityEditor
{
    /// <summary>No asset database here: every load answers null, and the runner lists the tests that need one as "could not run".</summary>
    public static class AssetDatabase
    {
        public static T LoadAssetAtPath<T>(string path) where T : class => null;
        public static string[] FindAssets(string filter) => Array.Empty<string>();
        public static string[] FindAssets(string filter, string[] folders) => Array.Empty<string>();
        public static string GUIDToAssetPath(string guid) => "";
    }
}

namespace Unity.Profiling
{
    /// <summary>FaunaPopulationSync times its LateUpdate for the freeze record; here the marker does nothing.</summary>
    public readonly struct ProfilerMarker
    {
        public ProfilerMarker(string name) { }
        public AutoScope Auto() => default;
        public readonly struct AutoScope : System.IDisposable { public void Dispose() { } }
    }
}
