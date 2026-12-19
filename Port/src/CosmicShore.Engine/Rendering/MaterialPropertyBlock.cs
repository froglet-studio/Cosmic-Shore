using System.Collections.Generic;

namespace CosmicShore.Engine
{
    /// <summary>
    /// Per-renderer material property overrides (colors/floats/vectors keyed by shader
    /// property ID), preserving the original engine's copy semantics:
    /// <see cref="Renderer.SetPropertyBlock"/> snapshots the block's contents onto the
    /// renderer and <see cref="Renderer.GetPropertyBlock"/> overwrites the destination
    /// with the renderer's current snapshot. Pure data until the presentation phase
    /// interprets it (same contract as <see cref="Material"/>).
    /// </summary>
    public sealed class MaterialPropertyBlock
    {
        readonly Dictionary<int, Color> _colors = new();
        readonly Dictionary<int, float> _floats = new();
        readonly Dictionary<int, Vector4> _vectors = new();

        readonly Dictionary<int, Texture> _textures = new();
        readonly Dictionary<int, Matrix4x4> _matrices = new();
        readonly Dictionary<int, float[]> _floatArrays = new();
        readonly Dictionary<int, Vector4[]> _vectorArrays = new();
        readonly Dictionary<int, Matrix4x4[]> _matrixArrays = new();
        readonly Dictionary<int, object> _buffers = new();   // ComputeBuffer / GraphicsBuffer: kept, nothing samples them

        public bool isEmpty => _colors.Count == 0 && _floats.Count == 0 && _vectors.Count == 0
                               && _textures.Count == 0 && _matrices.Count == 0 && _floatArrays.Count == 0 && _vectorArrays.Count == 0
                               && _matrixArrays.Count == 0;

        public void Clear()
        {
            _colors.Clear();
            _floats.Clear();
            _vectors.Clear();
            _textures.Clear();
            _matrices.Clear();
            _floatArrays.Clear();
            _vectorArrays.Clear();
            _matrixArrays.Clear();
            _buffers.Clear();
        }

        public void Clear(bool includeTextures) => Clear();

        public void SetBuffer(int nameID, ComputeBuffer value) => _buffers[nameID] = value;
        public void SetBuffer(string name, ComputeBuffer value) => SetBuffer(Shader.PropertyToID(name), value);
        public void SetBuffer(int nameID, GraphicsBuffer value) => _buffers[nameID] = value;
        public void SetBuffer(string name, GraphicsBuffer value) => SetBuffer(Shader.PropertyToID(name), value);

        public void SetInt(string name, int value) => SetFloat(name, value);
        public void SetInt(int nameID, int value) => SetFloat(nameID, value);
        public void SetInteger(string name, int value) => SetFloat(name, value);
        public void SetInteger(int nameID, int value) => SetFloat(nameID, value);
        public int GetInt(string name) => (int)GetFloat(name);
        public int GetInt(int nameID) => (int)GetFloat(nameID);
        public int GetInteger(int nameID) => (int)GetFloat(nameID);

        public void SetTexture(string name, Texture value) => _textures[Shader.PropertyToID(name)] = value;
        public void SetTexture(int nameID, Texture value) => _textures[nameID] = value;
        public Texture GetTexture(string name) => GetTexture(Shader.PropertyToID(name));
        public Texture GetTexture(int nameID) => _textures.TryGetValue(nameID, out var t) ? t : null;

        public void SetMatrix(string name, Matrix4x4 value) => _matrices[Shader.PropertyToID(name)] = value;
        public void SetMatrix(int nameID, Matrix4x4 value) => _matrices[nameID] = value;
        public Matrix4x4 GetMatrix(int nameID) => _matrices.TryGetValue(nameID, out var m) ? m : Matrix4x4.identity;

        public void SetFloatArray(string name, float[] values) => _floatArrays[Shader.PropertyToID(name)] = (float[])values.Clone();
        public void SetFloatArray(int nameID, float[] values) => _floatArrays[nameID] = (float[])values.Clone();
        public void SetFloatArray(int nameID, List<float> values) => _floatArrays[nameID] = values.ToArray();
        public void SetVectorArray(string name, Vector4[] values) => _vectorArrays[Shader.PropertyToID(name)] = (Vector4[])values.Clone();
        public void SetVectorArray(int nameID, Vector4[] values) => _vectorArrays[nameID] = (Vector4[])values.Clone();
        public void SetVectorArray(int nameID, List<Vector4> values) => _vectorArrays[nameID] = values.ToArray();
        public void SetMatrixArray(string name, Matrix4x4[] values) => _matrixArrays[Shader.PropertyToID(name)] = (Matrix4x4[])values.Clone();
        public void SetMatrixArray(int nameID, Matrix4x4[] values) => _matrixArrays[nameID] = (Matrix4x4[])values.Clone();
        public void SetMatrixArray(string name, List<Matrix4x4> values) => _matrixArrays[Shader.PropertyToID(name)] = values.ToArray();
        public void SetMatrixArray(int nameID, List<Matrix4x4> values) => _matrixArrays[nameID] = values.ToArray();
        public Matrix4x4[] GetMatrixArray(int nameID) => _matrixArrays.TryGetValue(nameID, out var a) ? a : null;
        public float[] GetFloatArray(int nameID) => _floatArrays.TryGetValue(nameID, out var a) ? a : null;
        public Vector4[] GetVectorArray(int nameID) => _vectorArrays.TryGetValue(nameID, out var a) ? a : null;

        public bool HasFloat(int nameID) => _floats.ContainsKey(nameID);
        public bool HasMatrix(int nameID) => _matrices.ContainsKey(nameID);
        public bool HasColor(int nameID) => _colors.ContainsKey(nameID);
        public bool HasVector(int nameID) => _vectors.ContainsKey(nameID);
        public bool HasTexture(int nameID) => _textures.ContainsKey(nameID);
        public bool HasProperty(int nameID) => HasFloat(nameID) || HasColor(nameID) || HasVector(nameID) || HasTexture(nameID) || _matrices.ContainsKey(nameID);
        public bool HasProperty(string name) => HasProperty(Shader.PropertyToID(name));

        /// <summary>Every override, for the renderer: (id, value) with value a float, Color, Vector4, Texture, Matrix4x4 or array.</summary>
        public IEnumerable<KeyValuePair<int, object>> Enumerate()
        {
            foreach (var kv in _floats) yield return new(kv.Key, kv.Value);
            foreach (var kv in _colors) yield return new(kv.Key, kv.Value);
            foreach (var kv in _vectors) yield return new(kv.Key, kv.Value);
            foreach (var kv in _textures) yield return new(kv.Key, kv.Value);
            foreach (var kv in _matrices) yield return new(kv.Key, kv.Value);
            foreach (var kv in _floatArrays) yield return new(kv.Key, kv.Value);
            foreach (var kv in _vectorArrays) yield return new(kv.Key, kv.Value);
        }

        // One slot per name, as in the original: a colour is sRGB and the GPU receives it converted
        // to linear (the renderer converts; GetColor hands back what was set), a vector goes up raw,
        // and SetVector on a slot SetColor made keeps treating it as a colour.
        public void SetColor(string name, Color value) => SetColor(Shader.PropertyToID(name), value);
        public void SetColor(int nameID, Color value) { _colors[nameID] = value; _vectors.Remove(nameID); }
        public Color GetColor(string name) => GetColor(Shader.PropertyToID(name));
        public Color GetColor(int nameID)
            => _colors.TryGetValue(nameID, out var v) ? v
             : _vectors.TryGetValue(nameID, out var w) ? new Color(w.x, w.y, w.z, w.w) : Color.clear;

        public void SetFloat(string name, float value) => _floats[Shader.PropertyToID(name)] = value;
        public void SetFloat(int nameID, float value) => _floats[nameID] = value;
        public float GetFloat(string name) => GetFloat(Shader.PropertyToID(name));
        public float GetFloat(int nameID) => _floats.TryGetValue(nameID, out var v) ? v : 0f;

        public void SetVector(string name, Vector4 value) => SetVector(Shader.PropertyToID(name), value);
        public void SetVector(int nameID, Vector4 value)
        {
            if (_colors.ContainsKey(nameID)) _colors[nameID] = new Color(value.x, value.y, value.z, value.w);
            else _vectors[nameID] = value;
        }
        public Vector4 GetVector(string name) => GetVector(Shader.PropertyToID(name));
        public Vector4 GetVector(int nameID)
            => _vectors.TryGetValue(nameID, out var v) ? v
             : _colors.TryGetValue(nameID, out var c) ? ColorSpaceRules.Linear(new Vector4(c.r, c.g, c.b, c.a)) : Vector4.zero;

        /// <summary>Port helper: the value the GPU receives — a colour converted to linear, a vector raw. False when unset.</summary>
        public bool TryGetShaderVector(int nameID, out Vector4 value)
        {
            if (_colors.TryGetValue(nameID, out var c)) { value = ColorSpaceRules.Linear(new Vector4(c.r, c.g, c.b, c.a)); return true; }
            return _vectors.TryGetValue(nameID, out value);
        }

        /// <summary>
        /// Amoebius: this block becomes <paramref name="source"/> as instance <paramref name="instance"/> of an instanced
        /// draw sees it. Every float or vector array also sets the scalar of its name to the instance's element, which is
        /// what a shader's per-instance property (UNITY_DEFINE_INSTANCED_PROP) reads in Unity.
        /// </summary>
        public void CopyInstance(MaterialPropertyBlock source, int instance)
        {
            CopyFrom(source);
            if (source == null) return;
            foreach (var kv in source._floatArrays)
                if ((uint)instance < (uint)kv.Value.Length) _floats[kv.Key] = kv.Value[instance];
            foreach (var kv in source._vectorArrays)
                if ((uint)instance < (uint)kv.Value.Length) { _colors.Remove(kv.Key); _vectors[kv.Key] = kv.Value[instance]; }
        }

        /// <summary>True when the block holds a float or vector array (its values differ per instance).</summary>
        public bool HasInstanceArrays => _floatArrays.Count > 0 || _vectorArrays.Count > 0;

        /// <summary>Overwrite this block's contents with <paramref name="source"/>'s (cleared if null).</summary>
        internal void CopyFrom(MaterialPropertyBlock source)
        {
            Clear();
            if (source == null) return;
            foreach (var kv in source._colors) _colors[kv.Key] = kv.Value;
            foreach (var kv in source._floats) _floats[kv.Key] = kv.Value;
            foreach (var kv in source._vectors) _vectors[kv.Key] = kv.Value;
            foreach (var kv in source._textures) _textures[kv.Key] = kv.Value;
            foreach (var kv in source._matrices) _matrices[kv.Key] = kv.Value;
            foreach (var kv in source._floatArrays) _floatArrays[kv.Key] = kv.Value;
            foreach (var kv in source._vectorArrays) _vectorArrays[kv.Key] = kv.Value;
        }
    }
}
