using System; using System.IO; using UnityEngine; using UnityEditor;
public static class ReflDecode {
  public static void Run() { const string D = "Port/refl/"; int ok = 0;
    foreach (var f in Directory.GetFiles(D, "*.bc6")) { var b = File.ReadAllBytes(f); int at = 0; using (var w = new FileStream(Path.ChangeExtension(f, ".f32"), FileMode.Create))
      for (int face = 0; face < 6; face++) for (int s = 128; s > 0; s /= 2) { int q = Math.Max(4, s), len = q * q; var c = new byte[len]; Buffer.BlockCopy(b, at, c, 0, len); at += len;
        var t = new Texture2D(q, q, TextureFormat.BC6H, false, true) { filterMode = FilterMode.Point }; t.LoadRawTextureData(c); t.Apply(false);
        var rt = RenderTexture.GetTemporary(q, q, 0, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear); Graphics.Blit(t, rt); RenderTexture.active = rt;
        var o = new Texture2D(q, q, TextureFormat.RGBAFloat, false, true); o.ReadPixels(new Rect(0, 0, q, q), 0, 0); var p = o.GetPixels(); RenderTexture.active = null; RenderTexture.ReleaseTemporary(rt);
        var r = new float[s * s * 4]; for (int y = 0; y < s; y++) for (int x = 0; x < s; x++) { var k = p[y * q + x]; int i = (y * s + x) * 4; r[i] = k.r; r[i + 1] = k.g; r[i + 2] = k.b; r[i + 3] = 1; }
        var z = new byte[r.Length * 4]; Buffer.BlockCopy(r, 0, z, 0, z.Length); w.Write(z, 0, z.Length); }
      Debug.Log("PORT refl " + Path.GetFileName(f) + " used " + at + " of " + b.Length); ok++; }
    Debug.Log("PORT refl done " + ok); } }

public static class PortDorm { public static void Light() { Port.Import(); ReflDecode.Run(); PortBake.Bake(); PortBake.RecCenter(); PortCeil.Run(); } }
