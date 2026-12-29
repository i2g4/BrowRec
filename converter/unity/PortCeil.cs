using System; using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEditor.SceneManagement; using UnityEngine;
public static class PortCeil {
  class T { public Vector2[] p; public float[] y; public bool flat; }
  public static void Run() {
    EditorSceneManager.OpenScene("Assets/Activities/LockerRoom/Scenes/reccenter.unity"); var maps = LightmapSettings.lightmaps; var all = new List<T>(); int map = -1;
    foreach (var r in UnityEngine.Object.FindObjectsOfType<MeshRenderer>()) {
      var f = r.GetComponent<MeshFilter>(); if (r.lightmapIndex < 0 || r.lightmapIndex >= maps.Length || f == null || f.sharedMesh == null || !r.name.StartsWith("Environment")) continue;
      var m = f.sharedMesh; var v = m.vertices.Select(q => r.transform.TransformPoint(q)).ToArray(); var u = m.uv2; if (u.Length != v.Length) continue; var t = m.triangles; var st = r.lightmapScaleOffset; var pic = maps[r.lightmapIndex].lightmapColor; float side = r.transform.localToWorldMatrix.determinant < 0 ? -1 : 1;
      for (int i = 0; i < t.Length; i += 3) {
        var k = new[] { t[i], t[i + 1], t[i + 2] }; if (k.Any(j => v[j].x < -7.7f || v[j].x > 2.1f || v[j].z < 11.3f || v[j].z > 18.7f || v[j].y < 4.5f || v[j].y > 5.25f)) continue;
        var n = Vector3.Cross(v[k[1]] - v[k[0]], v[k[2]] - v[k[0]]) * side; if (n.magnitude < .5f) continue; n.Normalize(); bool flat = n.y < -.9f && v[k[0]].y > 5.1f, slant = n.y < -.2f && n.y > -.6f; if (!flat && !slant) continue;
        map = r.lightmapIndex; all.Add(new T { flat = flat, y = k.Select(j => v[j].y).ToArray(), p = k.Select(j => new Vector2((u[j].x * st.x + st.z) * pic.width, (u[j].y * st.y + st.w) * pic.height)).ToArray() });
      }
    }
    var a = all.Where(q => q.flat).ToArray(); var b = all.Where(q => !q.flat).ToArray(); if (a.Length == 0) { Debug.LogWarning("PORT bake ceiling: not found"); return; }
    string path = AssetDatabase.GetAssetPath(maps[map].lightmapColor), meta = File.ReadAllText(path + ".meta"); var im = (TextureImporter)AssetImporter.GetAtPath(path);
    im.textureType = TextureImporterType.Default; im.sRGBTexture = false; im.isReadable = true; im.mipmapEnabled = false; im.maxTextureSize = 8192; var ps = im.GetPlatformTextureSettings("WebGL"); ps.overridden = true; ps.maxTextureSize = 8192; ps.format = TextureImporterFormat.RGBAHalf; im.SetPlatformTextureSettings(ps); im.SaveAndReimport();
    var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(path); int W = tex.width, H = tex.height; var c = tex.GetPixels(); var was = tex.format;
    int x0 = (int)a.Min(q => q.p.Min(z => z.x)) - 1, x1 = (int)a.Max(q => q.p.Max(z => z.x)) + 3, y0 = (int)a.Min(q => q.p.Min(z => z.y)) - 1, y1 = (int)a.Max(q => q.p.Max(z => z.y)) + 2, w = x1 - x0, h = y1 - y0;
    var s = new Color[w * h]; var ok = new bool[w * h]; for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) s[y * w + x] = c[(y + y0) * W + x + x0];
    var sorted = s.Select(q => q.maxColorComponent).OrderBy(q => q).ToArray(); float med = sorted[sorted.Length / 2]; for (int i = 0; i < s.Length; i++) { float l = s[i].maxColorComponent; ok[i] = l > med * .35f && l < med * 2.2f; }
    var e = Enumerable.Range(0, Math.Max(w, h)).Select(d => d > 60 ? 0 : Mathf.Exp(-d * d / (2 * 18f * 18f))).ToArray(); var o = Blur(s.Select((q, i) => ok[i] ? new Vector4(q.r, q.g, q.b, 1) : Vector4.zero).ToArray(), w, h, e); Vector3 mean = Vector3.zero; int cnt = 0;
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { var q = o[y * w + x] / o[y * w + x].w; c[(y + y0) * W + x + x0] = new Color(q.x, q.y, q.z, s[y * w + x].a); if (x >= 20 && x < w - 20 && y >= 20 && y < h - 20) { mean += (Vector3)q; cnt++; } }
    if (cnt == 0) { Debug.LogWarning("PORT bake ceiling: too small"); File.WriteAllText(path + ".meta", meta); AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate); return; } mean /= cnt;
    foreach (var q in b) {
      var p = q.p; float d = (p[1].x - p[0].x) * (p[2].y - p[0].y) - (p[2].x - p[0].x) * (p[1].y - p[0].y); if (Mathf.Abs(d) < 1e-4f) continue;
      for (int y = (int)p.Min(z => z.y) - 1; y <= (int)p.Max(z => z.y) + 1; y++) for (int x = (int)p.Min(z => z.x) - 1; x <= (int)p.Max(z => z.x) + 1; x++) {
        float px = x + .5f - p[0].x, py = y + .5f - p[0].y, i = (px * (p[2].y - p[0].y) - (p[2].x - p[0].x) * py) / d, j = ((p[1].x - p[0].x) * py - px * (p[1].y - p[0].y)) / d;
        float up = Mathf.Clamp01((q.y[0] + i * (q.y[1] - q.y[0]) + j * (q.y[2] - q.y[0]) - 4.59f) / .56f); var z = mean * (.32f + .4f * up); c[y * W + x] = new Color(z.x, z.y, z.z, c[y * W + x].a); }
    }
    var n2 = new Texture2D(W, H, TextureFormat.RGBAHalf, false, true); n2.SetPixels(c); n2.Apply(); File.WriteAllBytes(path, n2.EncodeToEXR(Texture2D.EXRFlags.CompressZIP)); File.WriteAllText(path + ".meta", meta); AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
    Debug.Log("PORT bake ceiling in place: " + a.Length + " flat, " + b.Length + " slanted, " + was + " " + W + "x" + H + ", spot " + x0 + "-" + x1 + " " + y0 + "-" + y1 + ", used " + ok.Count(q => q) * 100 / ok.Length + "%, light " + mean.ToString("0.0000"));
  }
  static Vector4[] Blur(Vector4[] s, int w, int h, float[] e) {
    var t = new Vector4[s.Length]; var o = new Vector4[s.Length];
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { var q = Vector4.zero; for (int k = 0; k < w; k++) q += s[y * w + k] * e[Math.Abs(k - x)]; t[y * w + x] = q; }
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { var q = Vector4.zero; for (int k = 0; k < h; k++) q += t[k * w + x] * e[Math.Abs(k - y)]; o[y * w + x] = q; }
    return o;
  }
}
