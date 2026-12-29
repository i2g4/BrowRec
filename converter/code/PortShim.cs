using System; using System.Linq; using System.Collections; using System.Collections.Generic; using System.IO; using System.Text; using System.Threading; using System.Runtime.InteropServices;
using UnityEngine; using UnityEngine.Networking; using BestHTTP;
public class PortRunner : MonoBehaviour {
  static PortRunner _i; public static PortRunner I { get { if (_i == null) { var g = new GameObject("[Port]"); DontDestroyOnLoad(g); _i = g.AddComponent<PortRunner>(); } return _i; } }
  void Update() { PortSocket.Tick(); PortLive.Tick(); PortView.Tick(); PortCam.Tick(); PortSandbox.Tick(); PortOwner.Tick(); PortQuiet.Tick(); PortFall.Tick(); }
}
public static class PortShim {
  static string Base { get { var u = Application.absoluteURL; if (string.IsNullOrEmpty(u) || !u.StartsWith("http")) return "http://localhost:8040"; var x = new Uri(u); return x.Scheme + "://" + x.Authority; } }
  static string Local(Uri u) { if (u.Host == "localhost" || u.Host == "127.0.0.1") return u.AbsoluteUri; return Base + "/ext/" + u.Host + u.PathAndQuery; }
  public static CLFJEGPBDII Send(CLFJEGPBDII r) { r.KEAGCKBFMCE = HFIGPGICJPG.Processing; PortRunner.I.StartCoroutine(Run(r)); return r; }
  static IEnumerator Run(CLFJEGPBDII r) {
    string url = Local(r.BEGPFOFBMBA); byte[] body = null; string method = r.EOBGJPPPKOO.ToString().ToUpperInvariant();
    try { body = r.FPIGONJHGNL(); } catch (Exception e) { Debug.LogException(e); }
    var q = new UnityWebRequest(url, method); q.downloadHandler = new DownloadHandlerBuffer(); if (body != null && body.Length > 0) q.uploadHandler = new UploadHandlerRaw(body);
    if (r.EPKBJFPCPIE != null) foreach (var h in r.EPKBJFPCPIE) { var k = h.Key.ToLowerInvariant(); if (k == "host" || k == "connection" || k == "user-agent" || k == "content-length" || k == "accept-encoding" || h.Value == null || h.Value.Count == 0) continue; q.SetRequestHeader(h.Key, h.Value[0]); }
    yield return q.SendWebRequest();
    try {
      if (q.isNetworkError) { r.ICEIFJNADCD = new Exception(q.error); r.KEAGCKBFMCE = HFIGPGICJPG.Error; Debug.LogWarning("PORT net error " + method + " " + url + " " + q.error); }
      else {
        var data = q.downloadHandler.data ?? new byte[0]; var s = new StringBuilder("HTTP/1.1 " + q.responseCode + " X\r\n"); var hs = q.GetResponseHeaders();
        if (hs != null) foreach (var h in hs) { var k = h.Key.ToLowerInvariant(); if (k == "content-length" || k == "content-encoding" || k == "transfer-encoding" || k == "connection") continue; s.Append(h.Key + ": " + h.Value + "\r\n"); }
        s.Append("Content-Length: " + data.Length + "\r\n\r\n"); var m = new MemoryStream(); var hd = Encoding.UTF8.GetBytes(s.ToString()); m.Write(hd, 0, hd.Length); m.Write(data, 0, data.Length); m.Position = 0;
        var resp = new EBHJBEKOILM(r, m, false, false); resp.AJBEEAGKAMG(-1, true); r.FPFEEKEJKPL = resp; r.KEAGCKBFMCE = HFIGPGICJPG.Finished; Debug.Log("PORT " + method + " " + url + " -> " + q.responseCode);
      }
    } catch (Exception e) { r.ICEIFJNADCD = e; r.KEAGCKBFMCE = HFIGPGICJPG.Error; Debug.LogException(e); }
    q.Dispose(); r.CLNLLOIIKNG();
  }
  public static IEnumerator Inline(Action a) { try { a(); } catch (Exception e) { Debug.LogException(e); } yield break; }
  public static bool Queue(WaitCallback f) { return Queue(f, null); }
  public static bool Queue(WaitCallback f, object o) { PortRunner.I.StartCoroutine(Later(f, o)); return true; }
  static IEnumerator Later(WaitCallback f, object o) { yield return null; try { f(o); } catch (Exception e) { Debug.LogException(e); } }
  public static void NoThread(Thread t) { Debug.LogWarning("PORT background thread skipped"); }
  public static void NoThread(Thread t, object o) { Debug.LogWarning("PORT background thread skipped"); }
}
public static class PortTex {
  static int copied, dark;
  class Set { public string key; public RecRoom.Avatar.Face.HNPKOEMCCBH face; public int users; }
  static readonly List<Set> sets = new List<Set>();
  public static RecRoom.Avatar.Face.HNPKOEMCCBH Style(RecRoom.Avatar.Face.SymmetricalFaceFeature a, RecRoom.Avatar.Face.SymmetricalFaceFeature b, RecRoom.Avatar.Face.FaceFeature c, RecRoom.Avatar.Face.FaceFeature d) {
    string k = a.GetInstanceID() + " " + b.GetInstanceID() + " " + c.GetInstanceID() + " " + d.GetInstanceID(); var s = sets.Find(x => x.key == k); if (s != null && s.face.FJMHCDMBAEH == null) { sets.Remove(s); s = null; }
    if (s == null) { s = new Set { key = k, face = new RecRoom.Avatar.Face.HNPKOEMCCBH(a, b, c, d) }; if (s.face.FJMHCDMBAEH == null) return s.face; sets.Add(s); } s.users++; return s.face;
  }
  public static void Drop(RecRoom.Avatar.Face.HNPKOEMCCBH f) {
    var s = sets.Find(x => x.face == f); if (s == null) { f.Dispose(); return; } s.users--; sets.Remove(s); sets.Add(s);
    for (int i = 0; i < sets.Count && sets.Count(x => x.users <= 0) > 3; i++) if (sets[i].users <= 0) { sets[i].face.Dispose(); sets.RemoveAt(i--); }
  }
  public static void Compress(Texture2D t, bool high) { }
  public static void Copy(Texture src, int se, Texture dst, int de) {
    var a = src as Texture2D; var b = dst as Texture2DArray; if (a == null || b == null) { Graphics.CopyTexture(src, se, dst, de); return; }
    for (int m = 0, w = Mathf.Min(a.width, a.height); w > 0; m++, w >>= 1) { var p = a.GetPixels32(m); if (m == 0) foreach (var c in p) if (c.r < 128) { dark++; break; } b.SetPixels32(p, de, m); } copied++;
    if (de == b.depth - 1) { b.Apply(false, true); Debug.Log("PORT face sheet " + b.width + "x" + b.height + " x" + b.depth + " " + b.format + ", copied " + copied + ", with drawing " + dark); }
  }
}
public static class PortMic {
  public static string[] get_devices() { return new string[0]; }
  public static AudioClip Start(string d, bool loop, int s, int f) { return null; } public static void End(string d) { } public static bool IsRecording(string d) { return false; } public static int GetPosition(string d) { return 0; }
  public static void GetDeviceCaps(string d, out int a, out int b) { a = 0; b = 0; }
}
public class WebPlatformManager : PlatformManager {
  public override NPHMAIHBHEL CurrentPlatform { get { return NPHMAIHBHEL.STEAM; } }
  public override bool HasVRFocus { get { return true; } }
  public override IEnumerator PreInitialize() { yield break; }
  public override IEnumerator Initialize(HIILJGKPFIA done) { PlatformProfileId = 1; PlatformProfileName = "Player"; Player.SetPlatformPlayerId(CurrentPlatform, PlatformProfileId); done(null); yield break; }
  public override IEnumerator PostLoginInitialize(HIILJGKPFIA done) { done(null); yield break; }
  public override void SetRichPresenceStatus(string s) { }
  public override IEnumerator GetAuthParams(HPPOLOPDIKA done) { done("{}"); yield break; }
  public override IEnumerator GetPlatformFriendIds(List<ulong> ids) { yield break; }
  public override IEnumerator GetPlatformFriendName(ulong id, Action<string> done) { if (done != null) done(""); yield break; }
  public override IEnumerator GetPlatformFriendPicture(ulong id, Action<Texture> done) { if (done != null) done(null); yield break; }
  protected override IILMJHFNICG ACCFCBDJOCF() { return IILMJHFNICG.DESKTOP_NO_VR; }
}
public static class PortBoot {
  public static bool PenAnywhere = true;
  public static bool Pen() { return PenAnywhere || SessionManager.InDormRoom; }
  public static string Arg(string k) { return k == "+profile:" ? "Player" : null; }
  public static void Platform(PlatformManagerBootstrapper b) { Debug.Log("PORT creating web platform"); if (SingletonMonoBehaviour<PlatformManager>.Instance != null) { UnityEngine.Object.Destroy(b.gameObject); return; } var g = new GameObject("[WebPlatform]"); g.transform.parent = b.transform; g.AddComponent<WebPlatformManager>(); UnityEngine.Object.Destroy(b); }
  public static IEnumerator Ping(PUNNetworkManager m) { PortNet.Setup(); DAHGDBPKKAJ.ICADPMIKDBH.EJGPDHMNPLF = new List<GDMIMKMKNLA>(); yield break; }
  public static RecRoom.Async.PGOBKPNKFNI Notifications() {
    RecNet.FPDNMOJKNLL.DCDCKMGOMND(new Dictionary<string, object> { { "PlayerId", RecNet.EILONPGCMFP.FGJCMFMOIPE }, { "IsOnline", true }, { "PlayerType", 1L }, { "GameSession", null } });
    Debug.Log("PORT presence set: " + (RecNet.FPDNMOJKNLL.KKHIKPEFJOA(RecNet.EILONPGCMFP.FGJCMFMOIPE) != null)); PortLive.Start(); return new RecRoom.Async.HIEMIOCHMNH(); }
}
public static class PortStub { static HashSet<int> seen = new HashSet<int>(); public static void Hit(int id) { if (seen.Add(id)) Debug.LogWarning("PORT STUB " + id); throw new NotSupportedException("PORT STUB " + id); } }
public static class PortCam {
  static ShareCamera sc; static Transform back, front; static bool menu; static float since, closed; static string hint = "";
  public static Tool MenuOn(Tool t) { menu = true; return t; }
  public static Tool MenuOff(Tool t) { menu = false; closed = Time.unscaledTime; return t; }
  static void Hint(string h) { if (h == hint) return; hint = h; Debug.Log("PORT hint " + h); }
  public static void Tick() {
    var p = Player.LocalPlayer; var t = p != null && p.RightHand != null ? p.RightHand.HeldTool : null; var s = t != null ? t.GetComponent<ShareCamera>() : null;
    if (s != sc) { sc = s; since = Time.unscaledTime; menu = false; back = front = null; if (s != null) { back = s.transform.Find("Cameras/BackCamera"); front = s.transform.Find("Cameras/FrontCamera"); if (front != null) front.GetComponent<Camera>().fieldOfView = 75; } }
    if (sc == null) { Hint("none"); return; }
    if (menu) { Hint("none"); return; }
    var m = t.MenuProjector; if (m != null && !m.IsMenuVisible) m.IsMenuVisible = true;
    var st = sc.CurrentState; bool live = st == ShareCamera.PALAFOKFHDA.ACTIVE, shot = st == ShareCamera.PALAFOKFHDA.PREVIEW; Hint(live ? "live" : shot ? "photo" : "none");
    if (Cursor.lockState != CursorLockMode.Locked || Time.unscaledTime < since + .4f || Time.unscaledTime < closed + .3f) return;
    if (PortType.Key(KeyCode.G)) { var f = p.Head.transform.forward; f.y = 0; Debug.Log("PORT camera put down " + sc.transform.position); p.RightHand.TryReleaseTool(f.normalized * .8f, Vector3.zero); return; }
    if (Input.GetMouseButtonDown(0)) { if (live) sc.TakePicture(); else if (shot) sc.Button_ActiveState(); }
    if (live && PortType.Key(KeyCode.R)) { var ui = t.Menu != null ? t.Menu.GetFlowByType<RecRoom.AGUI.ShareCameraUIs.ShareCameraUIFlow>() : null; if (ui != null) ui.Toggle_BackCamera(!sc.BackCameraIsActive); else sc.BackCameraIsActive = !sc.BackCameraIsActive; Debug.Log("PORT camera flipped, looks forward: " + sc.BackCameraIsActive); }
    if (shot && PortType.Key(KeyCode.P)) sc.Button_Print();
  }
  public static void Lens(Camera view) {
    if (sc == null || view == null) return; var p = Player.LocalPlayer; if (p == null || p.Head == null) return; var c = sc.transform.position;
    if (back != null) { var f = view.transform.forward; back.position = c + f * .2f + Vector3.up * .08f; back.rotation = Quaternion.LookRotation(f, Vector3.up); }
    if (front != null) { var h = p.Head.transform.position; var d = c - h; d.y = 0; if (d.sqrMagnitude < .0025f) d = p.Head.transform.forward; d.y = 0; d = d.normalized * Mathf.Clamp(d.magnitude - .1f, .5f, .8f);
      front.position = h + d + Vector3.up * .05f; front.rotation = Quaternion.LookRotation(h - front.position, Vector3.up); }
  }
}
public static class PortDraw {
  static DrawingSurface[] all; static bool busy, moved, muted; static DrawingSurface kept, on; static Vector3 spot, pos; static Quaternion rot; static int looked = -1;
  static DrawingBase Pen() { var p = Player.LocalPlayer; var t = p != null && p.RightHand != null ? p.RightHand.HeldTool : null; return t != null ? t.GetComponentInChildren<DrawingBase>() : null; }
  static void Look(DrawingBase d) {
    if (looked == Time.frameCount) return; looked = Time.frameCount; on = null; var c = PortView.Cam; var p = Player.LocalPlayer; if (c == null || p == null || p.Head == null || Cursor.lockState != CursorLockMode.Locked) return;
    if (all == null || Time.frameCount % 120 == 0) all = UnityEngine.Object.FindObjectsOfType<DrawingSurface>(); var r = c.ViewportPointToRay(new Vector3(.5f, .5f, 0)); float best = 99;
    foreach (var s in all) { if (s == null || !s.isActiveAndEnabled) continue; float t; var n = s.Normal.normalized; if (!new Plane(n, s.transform.position).Raycast(r, out t) || t > best) continue; Vector2 v; float off; var q = r.GetPoint(t); if (!s.IsOverPlane(q, out v, out off)) continue; q -= n * off; if ((q - p.Head.transform.position).magnitude > 2.5f) continue; best = t; on = s; spot = q; }
  }
  public static void Before(DrawingBase d) {
    moved = muted = false; if (d != Pen()) return; Look(d); if (Input.GetMouseButtonDown(0) && on != null) { busy = true; Debug.Log("PORT draw on " + on.name); } if (!Input.GetMouseButton(0)) busy = false;
    if (!busy || on == null) { muted = true; kept = d.CurrentSurface; d.CurrentSurface = null; return; }
    var t = d.transform; pos = t.position; rot = t.rotation; kept = d.CurrentSurface; moved = true; d.CurrentSurface = on; var e = d as Eraser;
    if (e != null) { var up = e.TL.position - e.BL.position; var side = Vector3.Cross(up, e.TR.position - e.TL.position); if (side.sqrMagnitude > 1e-9f) t.rotation = Quaternion.LookRotation(on.Normal, on.Up) * Quaternion.Inverse(Quaternion.LookRotation(side, up)) * t.rotation; }
    t.position += spot - d.BrushTip.position;
  }
  public static void After(DrawingBase d) { if (muted && d == Pen()) { muted = false; d.CurrentSurface = kept; return; } if (!moved || d != Pen()) return; moved = false; d.CurrentSurface = kept; d.transform.position = pos; d.transform.rotation = rot; }
  public static bool Throw(bool e, Tool t) { var d = Pen(); if (d == null || t == null || d.Tool != t) return e; Look(d); return e && !busy && on == null; }
  public static string Word(string s, Tool t) { var d = Pen(); if (d == null || t == null || d.Tool != t) return s; Look(d); return on == null ? s : d is Eraser ? "Erase" : "Draw"; }
}
public static class PortView {
  public static Camera Cam { get { return cam; } } public static bool First; static float k, headY = 1.6f, near = -1; static Camera cam; static bool hooked; static readonly List<Renderer> parts = new List<Renderer>(), off = new List<Renderer>(); static readonly List<int> was = new List<int>(); static int mask; static bool hid; static float nextLook;
  static float S { get { return Mathf.SmoothStep(0, 1, k); } }
  public static void Tick() {
    if (PortType.Key(KeyCode.V) && Cursor.lockState == CursorLockMode.Locked) { First = !First; Debug.Log("PORT first person " + First); }
    k = Mathf.MoveTowards(k, First ? 1 : 0, Time.deltaTime / .3f);
  }
  public static void Aim(RecRoom.Core.AFLNGGFDCPA c, Camera m) {
    if (m == null) return; cam = m; if (near < 0) near = m.nearClipPlane; if (!hooked) { hooked = true; Camera.onPreCull += Hide; Camera.onPreCull += x => { if (x != cam) PortCam.Lens(cam); }; Camera.onPostRender += Show; }
    var p = Player.LocalPlayer; if (p != null && p.Head != null && p.TrackingSpace != null) headY = Mathf.Lerp(headY, Mathf.Clamp(p.TrackingSpace.transform.InverseTransformPoint(p.Head.transform.position).y + .03f, .3f, 2.2f), 1 - Mathf.Exp(-8 * Time.deltaTime));
    PortCam.Lens(m); m.nearClipPlane = k > 0 ? Mathf.Min(near, .04f) : Mathf.Clamp(slim * .6f, .01f, near); if (k <= 0) return;
    var t = c.EODLGHPKPGI; t.TargetToPivotOffset = Vector3.Lerp(t.TargetToPivotOffset, new Vector3(0, headY, .12f), S); t.PivotToCameraOffset = Vector3.Lerp(t.PivotToCameraOffset, Vector3.zero, S); t.FOV = Mathf.Lerp(t.FOV, t.FOV * 1.2f, S); c.EODLGHPKPGI = t; m.fieldOfView = t.FOV;
  }
  static float slim = 1, over = 1; static bool tight; static readonly float[] Sides = { .5f, 0 }; const int Solid = 67128320;
  static bool Touch(Vector3 p, float r) { return RecRoom.Core.DDHHDPMOEDI.AMCDLNLJPBD(p, r, Solid, RecRoom.Core.DDHHDPMOEDI.NKBMIKELBAA, QueryTriggerInteraction.Ignore) != null; }
  static float Free01(Vector3 from, Vector3 way, float r) {
    float m = way.magnitude; if (m < .001f) return 1; RaycastHit hit;
    return RecRoom.Core.DDHHDPMOEDI.DFPCHCGOFHP(from, r, way / m, m, Solid, RecRoom.Core.DDHHDPMOEDI.NKBMIKELBAA, out hit) == RecRoom.Core.DDHHDPMOEDI.PCJKGCJNDAK.HIT ? Mathf.Clamp01(hit.distance / m) : 1;
  }
  public static Vector3 Wall(RecRoom.Core.AFLNGGFDCPA c, Vector3 from, Vector3 to, float min, float radius) {
    var way = to - from; float r = radius; if (way.magnitude < Mathf.Epsilon) { tight = false; slim = 1; return from; }
    if (Touch(from, r)) { float lo = .02f, hi = r; for (int i = 0; i < 6; i++) { float q = (lo + hi) * .5f; if (Touch(from, q)) hi = q; else lo = q; } r = lo * .95f; }
    if (cam != null && radius < .22f && k <= 0) {
      var side = cam.transform.right * Vector3.Dot(way, cam.transform.right); float want = 1, best = Free01(from, way, r);
      if (best < .95f) foreach (var q in Sides) { float g = Free01(from, way - side * (1 - q), r); if (g > best + .15f) { best = g; want = q; } }
      over = Mathf.MoveTowards(over, want, Time.deltaTime * 4); way -= side * (1 - over);
    }
    float part = Free01(from, way, r), far = way.magnitude * part; slim = r; tight = way.magnitude > .6f && far < .45f; return from + way * part;
  }
  static void Hide(Camera c) {
    if (c != cam) return; Show(c); if (k < .6f && !tight) return; var p = Player.LocalPlayer; if (p == null || p.Head == null) return;
    if (Time.unscaledTime > nextLook) { nextLook = Time.unscaledTime + 1; parts.Clear(); p.Head.GetComponentsInChildren(true, parts); }
    foreach (var r in parts) if (r != null && r.gameObject.layer != 8) { was.Add(r.gameObject.layer); off.Add(r); r.gameObject.layer = 8; }
    mask = c.cullingMask; c.cullingMask = mask & ~(1 << 8); hid = true;
  }
  static void Show(Camera c) {
    if (c != cam || !hid) return; hid = false; c.cullingMask = mask;
    for (int i = 0; i < off.Count; i++) if (off[i] != null) off[i].gameObject.layer = was[i]; off.Clear(); was.Clear();
  }
  public static Vector3 Stay(Vector3 move) { return TeleportationPortal.LocalPlayerSeat != null ? Vector3.zero : move; }
  static readonly Collider[] wet = new Collider[8];
  public static Killzone Lake(Killzone k, Player p) {
    Vector3 foot; if (k != null || p == null || p.PlayerLocomotion == null || !p.PlayerLocomotion.TryGetLatestCapsuleFootPosition(out foot)) return k;
    int n = Physics.OverlapSphereNonAlloc(foot, .29f, wet, 1 << 19, QueryTriggerInteraction.Collide);
    for (int i = 0; i < n; i++) { var t = wet[i].transform.parent; if (t == null || t.name != "Lake") continue; var z = wet[i].GetComponent<Killzone>(); if (z != null && z.RespawnsPlayers) return z; }
    return k;
  }
  public static bool Mine(PlayerLocomotion l) { return l != null && l.isLocal; }
  static float sit;
  public static RecRoom.PlayerAnimationFrame Pose(RecRoom.PlayerAnimationFrame f) {
    sit = Mathf.MoveTowards(sit, TeleportationPortal.LocalPlayerSeat != null ? 1 : 0, Time.deltaTime / .25f);
    if (sit > 0) { var d = Vector3.down * .4f * Mathf.SmoothStep(0, 1, sit); f.Head.Position += d; f.LeftHand.Position += d; f.RightHand.Position += d; f.Body.Position += d; }
    if (k > 0) { var p = Player.LocalPlayer; f.LeftHand.Position = Clear(p == null ? null : p.LeftHand, f.LeftHand.Position, f.Head.Position); f.RightHand.Position = Clear(p == null ? null : p.RightHand, f.RightHand.Position, f.Head.Position); } return f; }
  static Vector3 Clear(PlayerHand h, Vector3 hand, Vector3 head) {
    if (h == null || h.HeldTool != null) return hand + Lift(hand.y) * Sip(h, hand, head);
    float close = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.45f, .7f, Vector3.Distance(hand, head))); hand += Lift(hand.y) * (1 - close);
    hand.y -= Mathf.Max(0, hand.y - (head.y - .42f)) * close * S; return hand;
  }
  static float Sip(PlayerHand h, Vector3 hand, Vector3 head) { if (h == null || h.HeldTool == null || h.HeldTool.GetComponentInChildren<RecRoom.Tools.DrinkableBottle>() == null) return 1; return Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.36f, .6f, Vector3.Distance(hand, head))); }
  static Vector3 Lift(float y) { return new Vector3(0, .17f, .2f) * S * Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.85f, 1.05f, y)); }
  public static float Awake(float last) { return k > .5f ? Time.time : last; }
  static bool Free { get { var p = Player.LocalPlayer; return Cursor.lockState == CursorLockMode.Locked && p != null && p.RightHand != null && p.RightHand.HeldTool == null; } }
  public static bool Down(bool e) { return e || Free && Input.GetMouseButtonDown(0); }
  public static bool Up(bool e) { return e || Free && Input.GetMouseButtonUp(0); }
  public static bool Held(bool e) { return e || Free && Input.GetMouseButton(0); }
  public static TutorialManager.IPOLHMPMAEI Step(TutorialManager.IPOLHMPMAEI s) { int i = (int)s; if (i >= 60 && i <= 68 || i == 79) { Debug.Log("PORT tutorial: step " + s + " needs an online room, finishing"); return TutorialManager.IPOLHMPMAEI.Complete; } return s; }
}
public static class PortHud {
  static string Old(string url) {
    if (string.IsNullOrEmpty(url)) return null; const string W = "https://web.archive.org/web/"; string u = url.ToLowerInvariant();
    if (u.Contains("instagram.com/")) return W + "20181130125227/https://www.againstgrav.com/community/";
    if (u.Contains("rec.net/screens")) return W + "20181117011320/https://rec.net/";
    if (u.Contains("againstgrav.com/") || u.Contains("happyfox.com/") || u.Contains("rec.net")) return W + "20190101000000/" + url;
    return null;
  }
  public static void Web(string url, string name, bool room) {
    string o = Old(url); Debug.Log("PORT old web button " + name + " -> " + o); if (o != null) Application.OpenURL(o); var n = SingletonMonoBehaviour<ScreenSpaceNotificationManager>.Instance; if (n == null) return;
    if (o == null) n.Play(ScreenSpaceNotificationManager.AMLKMKALLEB.Major, "That dont work anymore bud", "", 5f); else n.Play(ScreenSpaceNotificationManager.AMLKMKALLEB.Major, "Check your browser", (room ? "The Rec Room " : "") + name + "\nfrom back then should be shown in a new tab", 5f);
  }
  public static bool Shown(RecRoom.Core.ScreenHUD.Dialog[] all, RecRoom.Core.ScreenHUD.HJAPIPOIPJA d) { foreach (var x in all) if (x.IsEnabled && x.Text.text == d.HLFOKFFABHP && x.Icon.sprite == d.PLNIPDKJHMA) return true; return false; }
  public static void Row(Player p, RecRoom.Core.ScreenHUD h, int state, RecRoom.Inputs.EIFDGNIKMPK keys) {
    if (p == null || state != 2 && state != 3 || p.RightHand == null) return; var t = p.RightHand.HeldTool; if (t == null || t.GetComponent<ShareCamera>() != null) return;
    h.AddToolActionDialog(keys.BLPNPEEBICN, "Put Down (Hold)"); var w = PortDraw.Word("", t); if (w != "") h.AddToolActionDialog(keys.LIPEGMELOJB, w);
  }
}
public static class PortGod { static int s = -1; public static bool On() { if (s < 0) { string u = Application.absoluteURL ?? ""; s = u.Contains(":8043/") && u.Contains("god") ? 1 : 0; } return s == 1; } }
public class PortSandbox : MonoBehaviour {
  const int Max = 30; static readonly Vector3 Place = new Vector3(-3.48f, 2.75f, 2.08f); static PortSandbox one; static bool bad; static float look;
  int cat, last = -1; readonly int[] at = new int[8]; readonly List<Tool> mine = new List<Tool>(); readonly HashSet<int> broken = new HashSet<int>(); Tool toy; Vector3 full; Tool.EDIBMPOGJJO pick; bool picked; float next; Transform point; UnityEngine.UI.Text title, message, count; RectTransform bar; readonly List<UnityEngine.UI.Image> tabs = new List<UnityEngine.UI.Image>(); AudioSource gulp;
  public static void Tick() {
    if (one != null || bad || Time.unscaledTime < look) return; look = Time.unscaledTime + 1; var s = UnityEngine.SceneManagement.SceneManager.GetSceneByName("dormroom2"); if (!s.isLoaded || Player.LocalPlayer == null) return;
    var p = Resources.Load<GameObject>("PortSandboxMachine"); if (p == null) { bad = true; Debug.LogWarning("PORT sandbox machine is not in this build"); return; }
    var g = Instantiate(p, Place, Quaternion.Euler(0, 180, 0)); g.name = "[Sandbox_Machine]";
    var box = GameObject.Find("[Cardboard_MovingBox] (8)"); if (box != null) box.SetActive(false); var clip = GameObject.Find("[HelpClipboard] (2)"); if (clip != null) clip.transform.position = new Vector3(-4.5f, clip.transform.position.y, 1.2f); Debug.Log("PORT sandbox box " + (box != null) + " clipboard " + (clip != null));
    UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(g, s); one = g.AddComponent<PortSandbox>(); Debug.Log("PORT sandbox machine placed");
  }
  void Awake() {
    point = transform.Find("SpawningPoint"); foreach (var t in GetComponentsInChildren<UnityEngine.UI.Text>(true)) { if (t.name == "ItemName") title = t; else if (t.name == "Message") message = t; else if (t.name == "BarText") count = t; } foreach (var t in GetComponentsInChildren<UnityEngine.UI.Image>(true)) if (t.name == "BarFill") bar = t.rectTransform;
    foreach (var b in GetComponentsInChildren<UnityEngine.UI.Button>(true)) { var n = b.name; if (n.StartsWith("cat")) tabs.Add(b.GetComponent<UnityEngine.UI.Image>()); b.onClick.AddListener(() => Press(n)); } gulp = GetComponent<AudioSource>(); Show();
  }
  static List<BLLFBPHNCGA> Toys(int c) { return GMADPLFPAIO.INOLJIOHHCA((SpawnableToolConfig.KNHICOCDCCE)c); }
  public void Press(string n) {
    Debug.Log("PORT sandbox button " + n); var l = Toys(cat); if (n == "next") at[cat] = (at[cat] + 1) % Mathf.Max(1, l.Count); else if (n == "back") at[cat] = (at[cat] + l.Count - 1) % Mathf.Max(1, l.Count); else cat = n[3] - '0';
    if (toy != null) { Kill(toy); toy = null; } next = Time.time + .15f; Show();
  }
  static void Kill(Tool t) { try { DAHGDBPKKAJ.KEDAOALEAEJ(t.gameObject); } catch (Exception e) { Debug.LogException(e); } }
  void Show() {
    var l = Toys(cat); var c = l.Count > 0 ? GMADPLFPAIO.LOIBJHNHCHP(l[at[cat]]) : null; title.text = c == null ? "" : c.FriendlyName; bool isFull = mine.Count >= Max; message.text = isFull ? "RECYCLE\nSOME ITEMS" : c != null && broken.Contains((int)l[at[cat]]) ? "SOLD OUT" : "";
    count.text = mine.Count + " / " + Max; bar.sizeDelta = new Vector2(Mathf.Max(50, 840f * mine.Count / Max), 50); bar.gameObject.SetActive(mine.Count > 0); foreach (var t in tabs) t.color = t.name == "cat" + cat ? new Color(.75f, .35f, .95f) : new Color(.38f, .16f, .52f); last = mine.Count;
  }
  void Update() {
    if (toy != null && toy.HolderHand != null) Taken(); else if (toy == null && Time.time > next && mine.Count < Max) Make();
    Recycle(); if (mine.Count != last) Show();
  }
  void Make() {
    next = Time.time + 1; var m = NetworkedSingletonMonoBehaviour<RecRoom.Core.Creation.CreationManager>.Instance; if (m == null || !DAHGDBPKKAJ.BOFPAFCGDCI) return; var l = Toys(cat); if (l.Count == 0) return; var k = l[at[cat]]; if (broken.Contains((int)k)) return; Tool t = null;
    try { t = m.MasterSpawnTool(k, point.position, point.rotation * Quaternion.Euler(GMADPLFPAIO.LOIBJHNHCHP(k).SpawnRotation), 1); } catch (Exception e) { Debug.LogException(e); }
    if (t == null) { Debug.LogWarning("PORT sandbox could not make " + k); broken.Add((int)k); Show(); return; }
    toy = t; full = t.transform.localScale; picked = false; t.RigidbodyEx.AddKinematic(this); if (t.GravityPickupMode == Tool.EDIBMPOGJJO.DISABLED) { pick = t.GravityPickupMode; picked = true; t.GravityPickupMode = Tool.EDIBMPOGJJO.SNAP_POSITION_SNAP_ORIENTATION; } Glow(t, false); StartCoroutine(Fit(t)); Debug.Log("PORT sandbox shows " + k);
  }
  IEnumerator Fit(Tool t) {
    if (Small(t) > 1.2f) t.SuppressAnimateInOut = true; yield return null; if (t != null && t == toy) Small(t);
  }
  float Small(Tool t) { Bounds b; t.transform.localScale = full; if (!Box(t, out b)) return 0; float big = Mathf.Max(b.size.x, Mathf.Max(b.size.y, b.size.z)); t.transform.localScale = full * Mathf.Min(1, .62f / Mathf.Max(.01f, big)); if (Box(t, out b)) t.transform.position += point.position - b.center; return big; }
  static bool Box(Tool t, out Bounds b) { b = new Bounds(); bool any = false; foreach (var r in t.GetComponentsInChildren<Renderer>()) { if (r.name == "HelpGlowVisual" || !(r is MeshRenderer || r is SkinnedMeshRenderer) || !r.enabled || r.bounds.size == Vector3.zero) continue; if (any) b.Encapsulate(r.bounds); else { b = r.bounds; any = true; } } return any; }
  static void Glow(Tool t, bool on) { foreach (var r in t.GetComponentsInChildren<Renderer>(true)) if (r.name == "HelpGlowVisual") r.enabled = on; }
  void Taken() { var t = toy; toy = null; Debug.Log("PORT sandbox taken " + t.name); t.RigidbodyEx.RemoveKinematic(this); t.transform.localScale = full; t.SuppressAnimateInOut = false; Glow(t, true); if (picked) t.GravityPickupMode = pick; mine.Add(t); next = Time.time + 1; Show(); }
  readonly HashSet<Tool> held = new HashSet<Tool>();
  bool OnHatch() { var c = PortView.Cam; if (c == null) return false; var o = transform.InverseTransformPoint(c.transform.position); var d = transform.InverseTransformDirection(c.transform.forward); if (d.z > -.05f) return false; float k = (.525f - o.z) / d.z; if (k < 0 || k > 3.5f) return false; var h = o + d * k; return Mathf.Abs(h.x - .391f) < .27f && Mathf.Abs(h.y - .523f) < .22f; }
  void Recycle() {
    for (int i = mine.Count - 1; i >= 0; i--) { var t = mine[i]; if (t == null) { mine.RemoveAt(i); continue; } if (t.HolderHand != null) { held.Add(t); continue; } bool aimed = held.Remove(t) && OnHatch(); var p = transform.InverseTransformPoint(t.transform.position) - new Vector3(.391f, .523f, -.061f); if (!aimed && (Mathf.Abs(p.x) > .3f || Mathf.Abs(p.y) > .25f || p.z < -.55f || p.z > .8f)) continue; Debug.Log("PORT sandbox recycled " + t.name); mine.RemoveAt(i); Kill(t); if (gulp != null) gulp.Play(); }
  }
}
[UnityEngine.Scripting.Preserve]
public class PortSocket : ExitGames.Client.Photon.IPhotonSocket {
  [DllImport("__Internal")] static extern int BrowNetOpen(string path);
  [DllImport("__Internal")] static extern int BrowNetState(int id);
  [DllImport("__Internal")] static extern int BrowNetSize(int id);
  [DllImport("__Internal")] static extern void BrowNetRead(int id, byte[] into, int length);
  [DllImport("__Internal")] static extern void BrowNetSend(int id, byte[] data, int length);
  [DllImport("__Internal")] static extern void BrowNetClose(int id);
  static readonly List<PortSocket> open = new List<PortSocket>(); int id; bool greeted;
  public PortSocket(ExitGames.Client.Photon.PeerBase p) : base(p) { PollReceive = false; }
  public override bool Connect() {
    if (!base.Connect()) return false; string part = ConnectAddress.Contains("/room") ? "room" : ConnectAddress.Contains("/lobby") ? "lobby" : "names";
    State = ExitGames.Client.Photon.PhotonSocketState.Connecting; greeted = false; id = BrowNetOpen("/photon/" + part); open.Add(this); Debug.Log("PORT net open " + part); return true;
  }
  public override bool Disconnect() { if (id != 0) Debug.Log("PORT net closed by the game"); State = ExitGames.Client.Photon.PhotonSocketState.Disconnecting; open.Remove(this); if (id != 0) BrowNetClose(id); id = 0; State = ExitGames.Client.Photon.PhotonSocketState.Disconnected; return true; }
  public override ExitGames.Client.Photon.PhotonSocketError Send(byte[] data, int length) { if (id == 0 || BrowNetState(id) != 1) return ExitGames.Client.Photon.PhotonSocketError.Skipped; BrowNetSend(id, data, length); return ExitGames.Client.Photon.PhotonSocketError.Success; }
  public override ExitGames.Client.Photon.PhotonSocketError Receive(out byte[] data) { data = null; return ExitGames.Client.Photon.PhotonSocketError.NoData; }
  void Pump() {
    int s = BrowNetState(id); if (s == 1 && !greeted) { greeted = true; State = ExitGames.Client.Photon.PhotonSocketState.Connected; peerBase.OnConnect(); }
    for (int n; id != 0 && greeted && (n = BrowNetSize(id)) >= 0;) { var b = new byte[n]; BrowNetRead(id, b, n); HandleReceivedDatagram(b, n, false); }
    if (id != 0 && s == 2) { Debug.LogWarning("PORT net connection lost"); open.Remove(this); BrowNetClose(id); id = 0; HandleException(greeted ? ExitGames.Client.Photon.StatusCode.DisconnectByServer : ExitGames.Client.Photon.StatusCode.ExceptionOnConnect); }
  }
  public static int LineOpen(string path) { return BrowNetOpen(path); }
  public static int LineState(int id) { return BrowNetState(id); }
  public static void LineClose(int id) { BrowNetClose(id); }
  public static byte[] LineRead(int id) { int n = BrowNetSize(id); if (n < 0) return null; var b = new byte[n]; BrowNetRead(id, b, n); return b; }
  public static void Tick() { for (int i = open.Count - 1; i >= 0; i--) if (i < open.Count) try { open[i].Pump(); } catch (Exception e) { Debug.LogException(e); } }
}
public static class PortNet {
  public static Type Socket(string name, bool strict) { if (name == null) new PortSocket(null); return typeof(PortSocket); }
  public static void NoThread() { }
  public static void Setup() { var s = DAHGDBPKKAJ.FJHKNHIIABD; if (s == null) { Debug.LogWarning("PORT net: no settings"); return; } s.Protocol = ExitGames.Client.Photon.ConnectionProtocol.WebSocketSecure; s.AppID = "browrec"; s.VoiceAppID = ""; s.ChatAppID = ""; }
  public static bool NoVoice() { return false; }
}
public static class PortType {
  public static bool Typing { get { var e = UnityEngine.EventSystems.EventSystem.current; var g = e != null ? e.currentSelectedGameObject : null; var f = g != null ? g.GetComponent<UnityEngine.UI.InputField>() : null; return f != null && f.isFocused; } }
  public static bool Key(KeyCode k) { return Input.GetKeyDown(k) && !Typing; }
}
public static class PortLive {
  static int id; static bool on; static float again; static int tries;
  public static void Start() { Stop(); tries = 0; id = PortSocket.LineOpen("/live"); }
  static void Stop() { if (id != 0) PortSocket.LineClose(id); id = 0; on = false; again = 0; }
  public static void Tick() {
    if (id == 0) { if (again > 0 && Time.realtimeSinceStartup > again) { again = 0; id = PortSocket.LineOpen("/live"); } return; }
    int s = PortSocket.LineState(id); if (s == 1 && !on) { on = true; tries = 0; Debug.Log("PORT live line on"); var c = RecNet.LFONMJIDMGM.CNFONGDIJEN; if (c != null) c(); }
    for (byte[] b; id != 0 && (b = PortSocket.LineRead(id)) != null;) try { Got(Encoding.UTF8.GetString(b)); } catch (Exception e) { Debug.LogException(e); }
    if (s == 2) { bool was = on; Stop(); if (was || tries > 0) { if (tries++ < 20) again = Time.realtimeSinceStartup + 5; } }
  }
  static void Got(string text) {
    var d = AmplitudeMiniJSON.LICOIPFEBMF.IFPEIDKOPAM(text) as Dictionary<string, object>; if (d == null) return; var kind = (RecNet.LFONMJIDMGM.DEKMNNAOAAG)Convert.ToInt32(d["Id"]); Debug.Log("PORT live " + kind);
    RecNet.LFONMJIDMGM.ANGCAJIKLFC f; if (RecNet.LFONMJIDMGM.IKCAEJIDNIN.TryGetValue(kind, out f)) f((Dictionary<string, object>)d["Msg"]);
  }
}
public static class PortRooms {
  public static void Home(HomeScreenFlow h) { h.LockButton<AGUI.StackedUI.EventsScreen>(true); }
  public static void DevPage(TestCaseManagementWatchUIFlow f) {
    var head = f.GetComponentInChildren<ScreenHeader>(); if (head != null) head.Title = "Very important developer page"; if (f.transform.Find("PortDevPage") != null) return;
    var t = Resources.Load<Texture2D>("PortDevPage"); if (t == null) { Debug.LogWarning("PORT developer page picture is not in this build"); return; }
    var body = f.transform.Find("Body"); if (body != null) body.gameObject.SetActive(false);
    var o = new GameObject("PortDevPage", typeof(RectTransform)); o.layer = f.gameObject.layer; var r = (RectTransform)o.transform; r.SetParent(f.transform, false); r.anchorMin = r.anchorMax = new Vector2(.5f, 0); r.pivot = new Vector2(.5f, 0); r.anchoredPosition = new Vector2(0, 40); r.sizeDelta = new Vector2(1180, 1180);
    o.AddComponent<UnityEngine.UI.LayoutElement>().ignoreLayout = true;
    var i = o.AddComponent<UnityEngine.UI.RawImage>(); i.texture = t; i.raycastTarget = false;
  }
  public static void Header(ScreenHeader h) { h.reportBugButton.gameObject.SetActive(false); }
}
public static class PortOwner {
  const string Black = "QnJvd1JlY0NvYWNoQmxhYw"; static bool tagged, handle; static float since, look; static ProfileWatchUIFlow flow;
  static bool Is { get { return SessionManager.IsDeveloper; } }
  public static void Colors(ColorVault v) { if (v.Label == "Skin Colors" && !v.EEGGKPBFPBJ.ContainsKey(Black)) v.EEGGKPBFPBJ.Add(Black, new ColorVault.ColorToGuid { guidString = Black, color = new Color(.012f, .012f, .014f, 1) }); }
  public static void Profile(ProfileWatchUIFlow f) {
    flow = f; handle = false; if (!Is) return;
    foreach (var t in f.GetComponentsInChildren<UnityEngine.UI.Text>(true)) {
      if (t.name != "NameText" || t.transform.parent == null || t.transform.parent.name != "Username" || t.GetComponent<UnityEngine.UI.Button>() != null) continue;
      t.raycastTarget = true; var b = t.gameObject.AddComponent<UnityEngine.UI.Button>(); b.targetGraphic = t; b.onClick.AddListener(Edit); Debug.Log("PORT @ name can be clicked");
    }
  }
  static string User { get { return CodeStage.AntiCheat.ObscuredTypes.ObscuredString.IDFBDBHJFMG(RecNet.HJGNCIGKCBG.NPKLAOFGJMM.ADDAMAKDGHO); } }
  static string Shown { get { return CodeStage.AntiCheat.ObscuredTypes.ObscuredString.IDFBDBHJFMG(RecNet.HJGNCIGKCBG.NPKLAOFGJMM.LEAEFHLICEI); } }
  static void Edit() {
    if (flow == null) return; handle = true; since = Time.unscaledTime; var box = flow.displayNameInputField; box.Text = User; box.InputField3D.SelectInputField(); Debug.Log("PORT editing the @ name");
    SingletonMonoBehaviour<ScreenSpaceNotificationManager>.Instance.Play(ScreenSpaceNotificationManager.AMLKMKALLEB.Major, "Type your new @ name, then press Enter!", 4f);
  }
  public static bool Fine(ProfileWatchUIFlow f, string name) { name = name.Trim(); return name.Length >= 2 && name != (handle ? User : Shown); }
  public static string Sent(string name) { if (!handle) return name; handle = false; return "@" + name; }
  public static void Tick() {
    if (handle && flow != null) { if (flow.displayNameInputField.InputField.isFocused) since = Time.unscaledTime; else if (Time.unscaledTime > since + 1.5f) { handle = false; flow.displayNameInputField.Text = Shown; } }
    if (Time.unscaledTime < look) return; look = Time.unscaledTime + .5f; if (Player.LocalPlayer == null || !Is) return;
    if (!tagged) { tagged = true; var d = SingletonMonoBehaviour<DebugGuiManager>.Instance; if (d != null) d.GUIEnabled = false; Canvas.willRenderCanvases += Straight; SingletonMonoBehaviour<SettingsManager>.Instance.DeveloperDisplayMode = SettingsManager.BJINDMJJKJL.Developer; Debug.Log("PORT owner tag on"); }
    AvatarColor one = null; foreach (var a in AvatarColor.All) { if (a == null || a.Type != AvatarColor.MJDKJECOEND.Skin) continue; var g = Grid(a.transform); if (g != null && g.Find(Black) == null) { one = a; break; } }
    if (one == null) return; var grid = Grid(one.transform); var b = one.transform; while (b.parent != grid) b = b.parent;
    var n = UnityEngine.Object.Instantiate(b.gameObject, grid, false); n.name = Black; n.transform.SetAsLastSibling(); n.GetComponentInChildren<AvatarColor>(true).GuidString = Black; Debug.Log("PORT black skin button added");
  }
  public static void Numbers(DebugGuiManager d) { if (PortType.Key(KeyCode.Slash)) d.GUIEnabled = !d.GUIEnabled; }
  static Vector3 size;
  static void Straight() {
    var c = PortView.Cam; if (c == null) return;
    foreach (var p in Player.All) {
      if (p == null || p.PlayerUI == null) continue; var t = p.PlayerUI.developerDisplay; if (t == null || !t.gameObject.activeInHierarchy) continue;
      if (size == Vector3.zero) size = t.localScale; bool off = p.isLocal && (PortView.First || p.PlayerUI.IsWatchMenuOpen); t.localScale = off ? Vector3.zero : size;
      if (p.isLocal) Look(t);
      var q = c.transform; t.rotation = Vector3.Dot(t.forward, q.forward) >= 0 ? q.rotation : Quaternion.LookRotation(-q.forward, q.up);
    }
  }
  static string drawn = "";
  static void Look(Transform t) {
    var g = t.GetComponentInChildren<UnityEngine.UI.Graphic>(); if (g == null) return; var m = g.materialForRendering; var x = g.mainTexture; if (m == null) return;
    string n = m.name + " / " + m.shader.name + " / sharp " + (m.HasProperty("_GradientScale") ? m.GetFloat("_GradientScale") : -1) + " ratio " + (m.HasProperty("_ScaleRatioA") ? m.GetFloat("_ScaleRatioA") : -1) + " / " + (x == null ? "no picture" : x.name + " " + x.width + "x" + x.height);
    if (n != drawn) { drawn = n; Debug.Log("PORT own tag drawn with " + n); }
  }
  static Transform Grid(Transform t) { for (; t != null; t = t.parent) if (t.name == "SkinColorPicker") return t; return null; }
}
public static class PortQuiet {
  public static int Waiting() { return 0; }
  static Player who; static float quiet; static int frame;
  static bool Fresh(bool nobody) { var p = Player.LocalPlayer; if (p == null) return nobody; if (p != who) { who = p; quiet = 2; }
    if (frame != Time.frameCount) { frame = Time.frameCount; quiet -= Mathf.Min(Time.unscaledDeltaTime, .1f); } return quiet > 0; }
  public static SFXAudioSource Watch(RecRoomAudioClip c, Transform t, AudioRolloff r, Action<SFXAudioSource> a) { return Fresh(true) ? null : AudioManager.Play3DSFX(c, t, r, a); }
  public static SFXAudioSource Key(RecRoomAudioClip c, Vector3 v, AudioRolloff r, Action<SFXAudioSource> a) { return Fresh(false) ? null : AudioManager.Play3DSFX(c, v, r, a); }
  public static bool Near(int kind, AudioClip clip) { return kind != 0 && clip != null && clip.length < 2.5f && Fresh(true); }
  public static void Tick() { Fresh(false); }
}
public static class PortFall {
  static float top, time, last, again = -99; static Player who; static readonly RaycastHit[] hits = new RaycastHit[40];
  public static void Tick() {
    var p = Player.LocalPlayer; if (p == null || p.PlayerLocomotion == null || !Buildable()) { who = null; return; }
    Vector3 f = p.CurrentFloorPosition; float dt = Mathf.Min(Time.deltaTime, .1f), dy = last - f.y; last = f.y;
    if (p != who || p.RespawnCoroutine != null || p.PlayerLocomotion.IsGrounded || TeleportationPortal.LocalPlayerSeat != null || dt <= 0 || dy < 3 * dt || dy > 20) { who = p; top = f.y; time = 0; return; }
    time += dt; if (time < 1 || top - f.y < 6 || Ground(f)) return;
    bool twice = Time.time - again < 12; again = Time.time; time = 0; top = f.y; Debug.Log("PORT fell out of the map at " + f + (twice ? ", back to the start" : ", back to the last place"));
    if (twice) p.Respawn(p.LastSpawnPosition, p.TrackingSpace.RigidbodyEx.targetRotation, null, false); else p.RespawnAtLastValidGroundPosition(false);
  }
  public static string Going(string room) { var m = SingletonMonoBehaviour<SessionManager>.Instance; Debug.Log("PORT going to " + room + (m == null ? "" : ", message: " + m.AlertTitle + " / " + m.AlertMessage)); return room; }
  static bool Buildable() { return RecRoomSceneManager.Instance != null && GameManager.IsSandboxActive; }
  static bool Ground(Vector3 f) {
    int n = Physics.RaycastNonAlloc(f + Vector3.down * .3f, Vector3.down, hits, 3000, ~0, QueryTriggerInteraction.Ignore); if (n == hits.Length) return true;
    for (int i = 0; i < n; i++) if (hits[i].rigidbody == null || hits[i].rigidbody.isKinematic) return true; return false;
  }
}
public static class PortPush {
  static readonly Collider[] found = new Collider[64]; static readonly RaycastHit[] hits = new RaycastHit[40]; static float said = -99;
  public static bool Out(Vector3 a, Vector3 b, float r, int mask, RecRoom.Core.DDHHDPMOEDI.NHNPDKLBEJE ok, out Vector3 push) {
    push = Vector3.zero; int n = RecRoom.Core.DDHHDPMOEDI.MKBHOIMMJBA(a, b, r, mask, ok, found); if (n <= 0) return false;
    float h = 0; var q = Quaternion.identity; Vector3 c = a, v = b - a;
    if (v.sqrMagnitude > .001f) { h = v.magnitude; v /= h; q = Quaternion.LookRotation(Vector3.forward, v); c = a + v * (h / 2); }
    if (!RecRoom.Core.DDHHDPMOEDI.HAEHAMOHNGN(c, q, r, h + 2 * r, n, found, out push)) return false;
    if (push.magnitude < .1f || Clear(a, b, c, push, mask, ok, n)) return true;
    Vector3 was = push, side = Vector3.ProjectOnPlane(push, Vector3.up); side = side.sqrMagnitude < .0001f ? Vector3.forward : side.normalized; push = Vector3.zero;
    for (float m = .25f; m <= 4 && push == Vector3.zero; m += .25f) for (int i = 0; i < 9; i++) {
      Vector3 t = (i == 8 ? Vector3.up : Quaternion.Euler(0, 45 * i, 0) * side) * m;
      if (Clear(a, b, c, t, mask, ok, n) && !RecRoom.Core.DDHHDPMOEDI.NFLJFIFJPJO(a + t, b + t, r, mask, ok)) { push = t; break; }
    }
    if (Time.time - said > 2) { said = Time.time; Debug.Log("PORT kept behind the wall: push was " + was + ", now " + push); }
    return true;
  }
  static bool Clear(Vector3 a, Vector3 b, Vector3 c, Vector3 push, int mask, RecRoom.Core.DDHHDPMOEDI.NHNPDKLBEJE ok, int n) { return Free(a, push, mask, ok, n) && Free(b, push, mask, ok, n) && Free(c, push, mask, ok, n); }
  static bool Free(Vector3 from, Vector3 push, int mask, RecRoom.Core.DDHHDPMOEDI.NHNPDKLBEJE ok, int n) {
    int k = Physics.RaycastNonAlloc(from, push.normalized, hits, push.magnitude, mask, QueryTriggerInteraction.Ignore);
    for (int i = 0; i < k; i++) { var x = hits[i].collider; if (ok != null && !ok(x)) continue; var rb = x.attachedRigidbody; if (rb == null) return false; if (rb.isKinematic && Array.IndexOf(found, x, 0, n) < 0) return false; }
    return true;
  }
}
public class PortSelfie : MonoBehaviour {
  readonly List<Renderer> off = new List<Renderer>();
  public static void Open(AGUI.StackedUI.Dialog.UISelfieDialog d) { if (d.selfieCamera.GetComponent<PortSelfie>() == null) d.selfieCamera.gameObject.AddComponent<PortSelfie>(); }
  public static void Close(AGUI.StackedUI.Dialog.UISelfieDialog d) { d.StopAllCoroutines(); d.countdownText.gameObject.SetActive(false); d.takeSelfieButton.Interactable = true; }
  void OnPreCull() {
    var p = Player.LocalPlayer; if (p == null) return; Show(); Vector3 l = p.LeftHand.transform.position, r = p.RightHand.transform.position;
    foreach (var x in p.GetComponentsInChildren<Renderer>()) if (x.enabled && (x.transform.IsChildOf(p.LeftHand.transform) || x.transform.IsChildOf(p.RightHand.transform) || x == p.PlayerOutfit.leftHand || x == p.PlayerOutfit.rightHand || (x.bounds.center - l).sqrMagnitude < .0225f || (x.bounds.center - r).sqrMagnitude < .0225f)) { x.enabled = false; off.Add(x); }
  }
  void OnPostRender() { Show(); }
  void OnDisable() { Show(); }
  void Show() { foreach (var x in off) if (x != null) x.enabled = true; off.Clear(); }
}
