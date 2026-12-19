using System;
using System.Collections.Generic;

namespace CosmicShore.Engine.Events
{
    public delegate void UnityAction();
    public delegate void UnityAction<T0>(T0 arg0);
    public delegate void UnityAction<T0, T1>(T0 arg0, T1 arg1);
    public delegate void UnityAction<T0, T1, T2>(T0 arg0, T1 arg1, T2 arg2);
    public delegate void UnityAction<T0, T1, T2, T3>(T0 arg0, T1 arg1, T2 arg2, T3 arg3);

    /// <summary>Whether a persistent call fires (original numeric values).</summary>
    public enum UnityEventCallState { Off = 0, EditorAndRuntime = 1, RuntimeOnly = 2 }

    /// <summary>Persistent-call argument modes (original numeric values).</summary>
    public enum PersistentListenerMode { EventDefined = 0, Void = 1, Object = 2, Int = 3, Float = 4, String = 5, Bool = 6 }

    /// <summary>
    /// Shared event machinery with the original's two listener tiers: PERSISTENT calls
    /// (authored in the inspector, wired by the content loader) run first and survive
    /// <see cref="RemoveAllListeners"/>; RUNTIME listeners (AddListener) follow.
    /// Port deviation, kept on purpose: a throwing listener is logged and the remaining
    /// listeners still run (the original aborts the invoke on the first exception).
    /// </summary>
    [Serializable]
    public abstract class UnityEventBase
    {
        /// <summary>
        /// One inspector-authored call, kept as DATA: the object it calls, the argument it was
        /// authored with, and the recipe that turns the two into a listener. The original
        /// serializes exactly these references (m_Target, m_Arguments.m_ObjectArgument), so
        /// Instantiate points the ones inside the cloned tree at the clone. A finished closure
        /// could not be re-aimed: every clone of a prefab then called the prefab TEMPLATE's
        /// component (a launched missile's round-end listener returned the template to a pool
        /// it was never in, and the game destroyed it).
        /// </summary>
        sealed class PersistentCall
        {
            readonly Func<Object, object, Delegate> m_Bind; // null: a finished listener with nothing to re-aim
            Delegate m_Listener;

            public readonly Object Target;
            public readonly string MethodName;
            public readonly object Argument;

            public PersistentCall(Object target, string methodName, object argument, Func<Object, object, Delegate> bind, Delegate listener)
            {
                Target = target;
                MethodName = methodName ?? string.Empty;
                Argument = argument;
                m_Bind = bind;
                m_Listener = listener;
            }

            /// <summary>The listener for this target and argument, bound on first use (a clone that never fires binds nothing).</summary>
            public Delegate Listener => m_Listener ??= m_Bind(Target, Argument);

            /// <summary>
            /// This call as a clone of its owner carries it: a target or an Object argument that has a
            /// counterpart in the clone is aimed at that counterpart; one outside the cloned tree
            /// (another scene object, an asset) stays shared, as every other cloned reference does.
            /// </summary>
            public PersistentCall ForClone(IReadOnlyDictionary<object, object> counterparts)
            {
                if (m_Bind == null) return this;
                var target = Target is not null && counterparts.TryGetValue(Target, out var t) ? (Object)t : Target;
                var argument = Argument is Object && counterparts.TryGetValue(Argument, out var a) ? a : Argument;
                if (ReferenceEquals(target, Target) && ReferenceEquals(argument, Argument)) return this;
                return new PersistentCall(target, MethodName, argument, m_Bind, listener: null);
            }
        }

        // Never part of the event's serialized shape: the content loader fills the calls in
        // (SceneInstantiator), and a clone takes them through CloneForInstance.
        [NonSerialized] List<PersistentCall> m_Persistent = new();
        [NonSerialized] List<Delegate> m_Runtime = new();

        /// <summary>
        /// Content-loader entry point for an inspector-authored call, as data. <paramref name="bind"/>
        /// builds the listener for a (target, argument) pair: it runs once here, and once more for
        /// each clone whose own <paramref name="target"/> or Object <paramref name="argument"/> the
        /// call is re-aimed at (see <see cref="CloneForInstance"/>). It must not capture either.
        /// </summary>
        public void AddPersistentListener(Object target, string methodName, object argument, Func<Object, object, Delegate> bind)
        {
            if (bind is null) throw new ArgumentNullException(nameof(bind));
            var listener = bind(target, argument);
            if (listener != null) m_Persistent.Add(new PersistentCall(target, methodName, argument, bind, listener));
        }

        /// <summary>
        /// A finished delegate as a persistent call (hand-built rigs). A method of an engine Object
        /// is re-aimed like an authored call when its owner is cloned; any other delegate (a closure,
        /// a static method) names no object to re-aim, and every clone shares it.
        /// </summary>
        public void AddPersistentListener(Delegate call)
        {
            if (call == null) return;
            if (call.Target is Object target && call.GetInvocationList().Length == 1)
            {
                // The recipe holds the delegate's type and method only, never this target.
                var type = call.GetType();
                var method = call.Method;
                m_Persistent.Add(new PersistentCall(target, method.Name, null, (t, _) => Delegate.CreateDelegate(type, t, method), call));
            }
            else m_Persistent.Add(new PersistentCall(null, call.Method.Name, null, bind: null, call));
        }

        public int GetPersistentEventCount() => m_Persistent.Count;
        public string GetPersistentMethodName(int index) => index >= 0 && index < m_Persistent.Count ? m_Persistent[index].MethodName : string.Empty;
        public Object GetPersistentTarget(int index) => index >= 0 && index < m_Persistent.Count ? m_Persistent[index].Target : null;
        public void SetPersistentListenerState(int index, UnityEventCallState state) { }

        public void RemoveAllListeners() => m_Runtime.Clear();

        /// <summary>Total listener count (persistent + runtime) — port diagnostic.</summary>
        public int GetListenerCount() => m_Persistent.Count + m_Runtime.Count;

        /// <summary>
        /// The event a clone of this event's owner carries (the original serializes a UnityEvent
        /// inline, so Instantiate hands every clone its own). Each persistent call is re-aimed
        /// through <paramref name="counterparts"/>, the clone's source-object-to-clone-object map.
        /// Runtime listeners travel as they always have in the port (the same delegates in a list
        /// of the clone's own); the original drops them, as it drops all runtime wiring.
        /// </summary>
        internal UnityEventBase CloneForInstance(IReadOnlyDictionary<object, object> counterparts)
        {
            var clone = (UnityEventBase)MemberwiseClone();
            clone.m_Persistent = new List<PersistentCall>(m_Persistent.Count);
            foreach (var call in m_Persistent) clone.m_Persistent.Add(call.ForClone(counterparts));
            clone.m_Runtime = new List<Delegate>(m_Runtime);
            return clone;
        }

        protected void AddRuntime(Delegate call)
        {
            if (call is null) throw new ArgumentNullException(nameof(call));
            m_Runtime.Add(call);
        }

        protected void RemoveRuntime(Delegate call)
        {
            for (int i = m_Runtime.Count - 1; i >= 0; i--)
                if (m_Runtime[i].Equals(call)) { m_Runtime.RemoveAt(i); return; }
        }

        protected Delegate[] Snapshot()
        {
            var all = new Delegate[m_Persistent.Count + m_Runtime.Count];
            for (int i = 0; i < m_Persistent.Count; i++) all[i] = m_Persistent[i].Listener;
            m_Runtime.CopyTo(all, m_Persistent.Count);
            return all;
        }

        protected static void Guard(Action call)
        {
            try { call(); }
            catch (Exception e) { Debug.LogException(e); }
        }
    }

    [Serializable]
    public class UnityEvent : UnityEventBase
    {
        public void AddListener(UnityAction call) => AddRuntime(call);
        public void RemoveListener(UnityAction call) => RemoveRuntime(call);

        public void Invoke()
        {
            foreach (var d in Snapshot())
                if (d is UnityAction a) Guard(() => a()); else Guard(() => d.DynamicInvoke());
        }
    }

    [Serializable]
    public class UnityEvent<T0> : UnityEventBase
    {
        public void AddListener(UnityAction<T0> call) => AddRuntime(call);
        public void RemoveListener(UnityAction<T0> call) => RemoveRuntime(call);

        public void Invoke(T0 arg0)
        {
            foreach (var d in Snapshot())
                if (d is UnityAction<T0> a) Guard(() => a(arg0)); else Guard(() => d.DynamicInvoke(arg0));
        }
    }

    [Serializable]
    public class UnityEvent<T0, T1> : UnityEventBase
    {
        public void AddListener(UnityAction<T0, T1> call) => AddRuntime(call);
        public void RemoveListener(UnityAction<T0, T1> call) => RemoveRuntime(call);

        public void Invoke(T0 arg0, T1 arg1)
        {
            foreach (var d in Snapshot())
                if (d is UnityAction<T0, T1> a) Guard(() => a(arg0, arg1)); else Guard(() => d.DynamicInvoke(arg0, arg1));
        }
    }

    [Serializable]
    public class UnityEvent<T0, T1, T2> : UnityEventBase
    {
        public void AddListener(UnityAction<T0, T1, T2> call) => AddRuntime(call);
        public void RemoveListener(UnityAction<T0, T1, T2> call) => RemoveRuntime(call);

        public void Invoke(T0 arg0, T1 arg1, T2 arg2)
        {
            foreach (var d in Snapshot())
                if (d is UnityAction<T0, T1, T2> a) Guard(() => a(arg0, arg1, arg2)); else Guard(() => d.DynamicInvoke(arg0, arg1, arg2));
        }
    }

    [Serializable]
    public class UnityEvent<T0, T1, T2, T3> : UnityEventBase
    {
        public void AddListener(UnityAction<T0, T1, T2, T3> call) => AddRuntime(call);
        public void RemoveListener(UnityAction<T0, T1, T2, T3> call) => RemoveRuntime(call);

        public void Invoke(T0 arg0, T1 arg1, T2 arg2, T3 arg3)
        {
            foreach (var d in Snapshot())
                if (d is UnityAction<T0, T1, T2, T3> a) Guard(() => a(arg0, arg1, arg2, arg3)); else Guard(() => d.DynamicInvoke(arg0, arg1, arg2, arg3));
        }
    }
}
