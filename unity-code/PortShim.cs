using System; using System.Linq; using System.Collections; using System.Collections.Generic; using System.IO; using System.Text; using System.Threading;
using UnityEngine; using UnityEngine.Networking; using BestHTTP;
// Browser replacements for things the Windows build did with sockets and threads. The patched game code calls these.
public class PortRunner : MonoBehaviour {
  static PortRunner _i; public static PortRunner I { get { if (_i == null) { var g = new GameObject("[Port]"); DontDestroyOnLoad(g); _i = g.AddComponent<PortRunner>(); } return _i; } }
  void Update() { PortView.Tick(); PortCam.Tick(); PortSandbox.Tick(); }
}
public static class PortShim {
  static string Base { get { var u = Application.absoluteURL; if (string.IsNullOrEmpty(u) || !u.StartsWith("http")) return "http://localhost:8040"; var x = new Uri(u); return x.Scheme + "://" + x.Authority; } }
  // every old Rec Room address is answered by the small local server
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
  // Thread.Start: a browser has no background threads; say so once instead of crashing
  public static void NoThread(Thread t) { Debug.LogWarning("PORT background thread skipped"); }
  public static void NoThread(Thread t, object o) { Debug.LogWarning("PORT background thread skipped"); }
}
// Browsers cannot copy squashed pictures inside the graphics card, which the avatar faces need: keep them plain and copy them by hand.
public static class PortTex {
  static int copied, dark;
  // Every avatar in the waiting line for other players (23) made its own copy of the same faces, 20 MB each: hand out one set, count who uses it, and throw it away when nobody does and three newer ones are waiting.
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
// UnityEngine.Microphone does not exist on the web: behave like a computer without one.
public static class PortMic {
  public static string[] get_devices() { return new string[0]; }
  public static AudioClip Start(string d, bool loop, int s, int f) { return null; } public static void End(string d) { } public static bool IsRecording(string d) { return false; } public static int GetPosition(string d) { return 0; }
  public static void GetDeviceCaps(string d, out int a, out int b) { a = 0; b = 0; }
}
// Stands in for the Steam platform: plain desktop, no VR, a fixed local account id.
public class WebPlatformManager : PlatformManager {
  public override NPHMAIHBHEL CurrentPlatform { get { return NPHMAIHBHEL.STEAM; } }
  public override bool HasVRFocus { get { return true; } } // like Steam: false makes AudioManager fade every sound effect to silence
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
  // DEV: the Maker Pen works in every room. false = the original rule (Dorm Room only here, since there are no sandbox rooms)
  public static bool PenAnywhere = true;
  public static bool Pen() { return PenAnywhere || SessionManager.InDormRoom; }
  // the game can log in by itself when started with +profile:Name; a web page has no start options, so answer for it
  public static string Arg(string k) { return k == "+profile:" ? "Player" : null; }
  public static void Platform(PlatformManagerBootstrapper b) { Debug.Log("PORT creating web platform"); if (SingletonMonoBehaviour<PlatformManager>.Instance != null) { UnityEngine.Object.Destroy(b.gameObject); return; } var g = new GameObject("[WebPlatform]"); g.transform.parent = b.transform; g.AddComponent<WebPlatformManager>(); UnityEngine.Object.Destroy(b); }
  // no multiplayer servers here: hand the game an empty region list so it carries on
  public static IEnumerator Ping(PUNNetworkManager m) { DAHGDBPKKAJ.ICADPMIKDBH.EJGPDHMNPLF = new List<GDMIMKMKNLA>(); yield break; }
  // the notification websocket has nothing to say on a private server
  // except for one thing the real server pushed right after login: "you are online and in no room yet". Joining a room needs it.
  public static RecRoom.Async.PGOBKPNKFNI Notifications() {
    RecNet.FPDNMOJKNLL.DCDCKMGOMND(new Dictionary<string, object> { { "PlayerId", RecNet.EILONPGCMFP.FGJCMFMOIPE }, { "IsOnline", true }, { "PlayerType", 1L }, { "GameSession", null } });
    Debug.Log("PORT presence set: " + (RecNet.FPDNMOJKNLL.KKHIKPEFJOA(RecNet.EILONPGCMFP.FGJCMFMOIPE) != null)); return new RecRoom.Async.HIEMIOCHMNH(); }
}
// Called by functions that were emptied because only other rooms need them. The number is looked up in tools/stubs.txt.
public static class PortStub { static HashSet<int> seen = new HashSet<int>(); public static void Hit(int id) { if (seen.Add(id)) Debug.LogWarning("PORT STUB " + id); throw new NotSupportedException("PORT STUB " + id); } }
// The hand-held camera with a mouse: left click takes the photo (and goes back to the live picture), R flips it, P prints. The PC game only had the menu behind Tab for this.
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
    var m = t.MenuProjector; if (m != null && !m.IsMenuVisible) m.IsMenuVisible = true; // Tab leaves the little screen black when it closes
    var st = sc.CurrentState; bool live = st == ShareCamera.PALAFOKFHDA.ACTIVE, shot = st == ShareCamera.PALAFOKFHDA.PREVIEW; Hint(live ? "live" : shot ? "photo" : "none");
    if (Cursor.lockState != CursorLockMode.Locked || Time.unscaledTime < since + .4f || Time.unscaledTime < closed + .3f) return;
    if (Input.GetKeyDown(KeyCode.G)) { var f = p.Head.transform.forward; f.y = 0; Debug.Log("PORT camera put down " + sc.transform.position); p.RightHand.TryReleaseTool(f.normalized * .8f, Vector3.zero); return; }
    if (Input.GetMouseButtonDown(0)) { if (live) sc.TakePicture(); else if (shot) sc.Button_ActiveState(); }
    if (live && Input.GetKeyDown(KeyCode.R)) { var ui = t.Menu != null ? t.Menu.GetFlowByType<RecRoom.AGUI.ShareCameraUIs.ShareCameraUIFlow>() : null; if (ui != null) ui.Toggle_BackCamera(!sc.BackCameraIsActive); else sc.BackCameraIsActive = !sc.BackCameraIsActive; Debug.Log("PORT camera flipped, looks forward: " + sc.BackCameraIsActive); }
    if (shot && Input.GetKeyDown(KeyCode.P)) sc.Button_Print();
  }
  // The hand holds the camera at an angle, so it filmed the ceiling. The selfie lens now looks at your face and the other one looks where you look.
  public static void Lens(Camera view) {
    if (sc == null || view == null) return; var p = Player.LocalPlayer; if (p == null || p.Head == null) return; var c = sc.transform.position;
    if (back != null) { var f = view.transform.forward; back.position = c + f * .2f + Vector3.up * .08f; back.rotation = Quaternion.LookRotation(f, Vector3.up); }
    if (front != null) { var h = p.Head.transform.position; var d = c - h; d.y = 0; if (d.sqrMagnitude < .0025f) d = p.Head.transform.forward; d.y = 0; d = d.normalized * Mathf.Clamp(d.magnitude - .1f, .5f, .8f);
      front.position = h + d + Vector3.up * .05f; front.rotation = Quaternion.LookRotation(h - front.position, Vector3.up); }
  }
}
// Extras that were never in the PC version: first person view (V key), left click for wall buttons, and a tutorial that ends where it used to need online rooms.
// Drawing with a marker or eraser on a normal screen: the game only draws when the tip touches the board (made for VR).
// While the left button is held and the crosshair is on a board, the pen stands on that spot for the moment the game's own drawing code looks at it, then it goes back into the hand.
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
    // in VR touching the board is drawing; with a mouse only the held button draws, also when the tip happens to touch the board
    if (!busy || on == null) { muted = true; kept = d.CurrentSurface; d.CurrentSurface = null; return; }
    var t = d.transform; pos = t.position; rot = t.rotation; kept = d.CurrentSurface; moved = true; d.CurrentSurface = on; var e = d as Eraser;
    if (e != null) { var up = e.TL.position - e.BL.position; var side = Vector3.Cross(up, e.TR.position - e.TL.position); if (side.sqrMagnitude > 1e-9f) t.rotation = Quaternion.LookRotation(on.Normal, on.Up) * Quaternion.Inverse(Quaternion.LookRotation(side, up)) * t.rotation; }
    t.position += spot - d.BrushTip.position;
  }
  public static void After(DrawingBase d) { if (muted && d == Pen()) { muted = false; d.CurrentSurface = kept; return; } if (!moved || d != Pen()) return; moved = false; d.CurrentSurface = kept; d.transform.position = pos; d.transform.rotation = rot; }
  // a held item is thrown with the left button: not while it draws
  public static bool Throw(bool e, Tool t) { var d = Pen(); if (d == null || t == null || d.Tool != t) return e; Look(d); return e && !busy && on == null; }
  public static string Word(string s, Tool t) { var d = Pen(); if (d == null || t == null || d.Tool != t) return s; Look(d); return on == null ? s : d is Eraser ? "Erase" : "Draw"; }
}
public static class PortView {
  public static Camera Cam { get { return cam; } } public static bool First; static float k, headY = 1.6f, near = -1; static Camera cam; static bool hooked; static readonly List<Renderer> parts = new List<Renderer>(), off = new List<Renderer>(); static readonly List<int> was = new List<int>(); static int mask; static bool hid; static float nextLook;
  static float S { get { return Mathf.SmoothStep(0, 1, k); } }
  public static void Tick() {
    if (Input.GetKeyDown(KeyCode.V) && Cursor.lockState == CursorLockMode.Locked) { First = !First; Debug.Log("PORT first person " + First); }
    k = Mathf.MoveTowards(k, First ? 1 : 0, Time.deltaTime / .3f);
  }
  // runs right after the game has chosen its camera distance and zoom for this frame
  public static void Aim(RecRoom.Core.AFLNGGFDCPA c, Camera m) {
    if (m == null) return; cam = m; if (near < 0) near = m.nearClipPlane; if (!hooked) { hooked = true; Camera.onPreCull += Hide; Camera.onPreCull += x => { if (x != cam) PortCam.Lens(cam); }; Camera.onPostRender += Show; }
    var p = Player.LocalPlayer; if (p != null && p.Head != null && p.TrackingSpace != null) headY = Mathf.Lerp(headY, Mathf.Clamp(p.TrackingSpace.transform.InverseTransformPoint(p.Head.transform.position).y + .03f, .3f, 2.2f), 1 - Mathf.Exp(-8 * Time.deltaTime));
    PortCam.Lens(m); m.nearClipPlane = k > 0 ? Mathf.Min(near, .04f) : Mathf.Clamp(slim * .6f, .01f, near); if (k <= 0) return;
    var t = c.EODLGHPKPGI; t.TargetToPivotOffset = Vector3.Lerp(t.TargetToPivotOffset, new Vector3(0, headY, .12f), S); t.PivotToCameraOffset = Vector3.Lerp(t.PivotToCameraOffset, Vector3.zero, S); t.FOV = Mathf.Lerp(t.FOV, t.FOV * 1.2f, S); c.EODLGHPKPGI = t; m.fieldOfView = t.FOV;
  }
  // Keeps the camera out of walls. The game feels its way from your head to the camera with a ball of 20 cm, but Unity ignores every wall such a ball already touches at the start:
  // close to a wall the camera went straight through it. Now the ball first gets as small as the room around your head allows.
  static float slim = 1, over = 1; static bool tight; static readonly float[] Sides = { .5f, 0 }; const int Solid = 67128320;
  static bool Touch(Vector3 p, float r) { return RecRoom.Core.DDHHDPMOEDI.AMCDLNLJPBD(p, r, Solid, RecRoom.Core.DDHHDPMOEDI.NKBMIKELBAA, QueryTriggerInteraction.Ignore) != null; }
  // how much of the way (0-1) the ball gets
  static float Free01(Vector3 from, Vector3 way, float r) {
    float m = way.magnitude; if (m < .001f) return 1; RaycastHit hit;
    return RecRoom.Core.DDHHDPMOEDI.DFPCHCGOFHP(from, r, way / m, m, Solid, RecRoom.Core.DDHHDPMOEDI.NKBMIKELBAA, out hit) == RecRoom.Core.DDHHDPMOEDI.PCJKGCJNDAK.HIT ? Mathf.Clamp01(hit.distance / m) : 1;
  }
  public static Vector3 Wall(RecRoom.Core.AFLNGGFDCPA c, Vector3 from, Vector3 to, float min, float radius) {
    var way = to - from; float r = radius; if (way.magnitude < Mathf.Epsilon) { tight = false; slim = 1; return from; }
    if (Touch(from, r)) { float lo = .02f, hi = r; for (int i = 0; i < 6; i++) { float q = (lo + hi) * .5f; if (Touch(from, q)) hi = q; else lo = q; } r = lo * .95f; }
    // The camera hangs over your right shoulder. With a wall on that side it would end up against your head, so it moves behind you instead (only your own camera: the Maker Pen's uses a ball of 25 cm).
    if (cam != null && radius < .22f && k <= 0) {
      var side = cam.transform.right * Vector3.Dot(way, cam.transform.right); float want = 1, best = Free01(from, way, r);
      if (best < .95f) foreach (var q in Sides) { float g = Free01(from, way - side * (1 - q), r); if (g > best + .15f) { best = g; want = q; } }
      over = Mathf.MoveTowards(over, want, Time.deltaTime * 4); way -= side * (1 - over);
    }
    float part = Free01(from, way, r), far = way.magnitude * part; slim = r; tight = way.magnitude > .6f && far < .45f; return from + way * part;
  }
  // your own head is only left out of your own view: it goes to the game's own layer "Hidden In First Person" (8) while your camera draws. The mirror does draw that layer.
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
  // held things sit too low to be seen from the eyes, so raised hands come up and forward a little in first person
  public static Vector3 Stay(Vector3 move) { return TeleportationPortal.LocalPlayerSeat != null ? Vector3.zero : move; }
  // Disc Golf Lake: the feet stop 1 or 2 cm above the boxes that send a player back out of the water, so for the lake they reach a little further
  static readonly Collider[] wet = new Collider[8];
  public static Killzone Lake(Killzone k, Player p) {
    Vector3 foot; if (k != null || p == null || p.PlayerLocomotion == null || !p.PlayerLocomotion.TryGetLatestCapsuleFootPosition(out foot)) return k;
    int n = Physics.OverlapSphereNonAlloc(foot, .29f, wet, 1 << 19, QueryTriggerInteraction.Collide);
    for (int i = 0; i < n; i++) { var t = wet[i].transform.parent; if (t == null || t.name != "Lake") continue; var z = wet[i].GetComponent<Killzone>(); if (z != null && z.RespawnsPlayers) return z; }
    return k;
  }
  public static bool Mine(PlayerLocomotion l) { return l != null && l.isLocal; }
  static float sit; // how far the body is down on a chair
  public static RecRoom.PlayerAnimationFrame Pose(RecRoom.PlayerAnimationFrame f) {
    // In VR you really sat down, so the game only moves you to the chair. On a screen the body has to be lowered onto the seat.
    sit = Mathf.MoveTowards(sit, TeleportationPortal.LocalPlayerSeat != null ? 1 : 0, Time.deltaTime / .25f);
    if (sit > 0) { var d = Vector3.down * .4f * Mathf.SmoothStep(0, 1, sit); f.Head.Position += d; f.LeftHand.Position += d; f.RightHand.Position += d; f.Body.Position += d; }
    if (k > 0) { var p = Player.LocalPlayer; f.LeftHand.Position = Clear(p == null ? null : p.LeftHand, f.LeftHand.Position, f.Head.Position); f.RightHand.Position = Clear(p == null ? null : p.RightHand, f.RightHand.Position, f.Head.Position); } return f; }
  // Some of the game's animations bring a hand to the face. From the eyes that is a giant hand over the whole screen, so in first person an empty hand gets no lift there and stays below the view.
  static Vector3 Clear(PlayerHand h, Vector3 hand, Vector3 head) {
    if (h == null || h.HeldTool != null) return hand + Lift(hand.y) * Sip(h, hand, head);
    float close = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.45f, .7f, Vector3.Distance(hand, head))); hand += Lift(hand.y) * (1 - close);
    hand.y -= Mathf.Max(0, hand.y - (head.y - .42f)) * close * S; return hand;
  }
  // a bottle has to touch the mouth, or the game pours it out instead of letting you drink: no lift near the face
  static float Sip(PlayerHand h, Vector3 hand, Vector3 head) { if (h == null || h.HeldTool == null || h.HeldTool.GetComponentInChildren<RecRoom.Tools.DrinkableBottle>() == null) return 1; return Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.36f, .6f, Vector3.Distance(hand, head))); }
  static Vector3 Lift(float y) { return new Vector3(0, .17f, .2f) * S * Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.85f, 1.05f, y)); }
  // after 3 seconds without a key the game lets the arms hang, which takes held things out of the first person view
  public static float Awake(float last) { return k > .5f ? Time.time : last; }
  static bool Free { get { var p = Player.LocalPlayer; return Cursor.lockState == CursorLockMode.Locked && p != null && p.RightHand != null && p.RightHand.HeldTool == null; } }
  public static bool Down(bool e) { return e || Free && Input.GetMouseButtonDown(0); }
  public static bool Up(bool e) { return e || Free && Input.GetMouseButtonUp(0); }
  public static bool Held(bool e) { return e || Free && Input.GetMouseButton(0); }
  // steps 60-68 and 79 ask you to join an online Rec Room Original; there are none, so the tutorial finishes there
  public static TutorialManager.IPOLHMPMAEI Step(TutorialManager.IPOLHMPMAEI s) { int i = (int)s; if (i >= 60 && i <= 68 || i == 79) { Debug.Log("PORT tutorial: step " + s + " needs an online room, finishing"); return TutorialManager.IPOLHMPMAEI.Complete; } return s; }
}
// The box with the actions of the thing in your hand.
public static class PortHud {
  // buttons that open an old Rec Room website now open its copy in the Wayback Machine: the copy closest to 1 January 2019. Pages nobody saved go to the nearest page that was.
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
  // On the frame of a shot the game wrote "Fire" and "Aim" twice, which made the box twice as tall for a moment.
  public static bool Shown(RecRoom.Core.ScreenHUD.Dialog[] all, RecRoom.Core.ScreenHUD.HJAPIPOIPJA d) { foreach (var x in all) if (x.IsEnabled && x.Text.text == d.HLFOKFFABHP && x.Icon.sprite == d.PLNIPDKJHMA) return true; return false; }
  // Holding the pick-up key for half a second always put things down, but nothing on the screen said so.
  public static void Row(Player p, RecRoom.Core.ScreenHUD h, int state, RecRoom.Inputs.EIFDGNIKMPK keys) {
    if (p == null || state != 2 && state != 3 || p.RightHand == null) return; var t = p.RightHand.HeldTool; if (t == null || t.GetComponent<ShareCamera>() != null) return;
    h.AddToolActionDialog(keys.BLPNPEEBICN, "Put Down (Hold)"); var w = PortDraw.Word("", t); if (w != "") h.AddToolActionDialog(keys.LIPEGMELOJB, w);
  }
}
// Only on the test address (port 8043) with "god" in it: my test player cannot be hurt. The normal page is 8040.
public static class PortGod { static int s = -1; public static bool On() { if (s < 0) { string u = Application.absoluteURL ?? ""; s = u.Contains(":8043/") && u.Contains("god") ? 1 : 0; } return s == 1; } }
// The Sandbox Machine of the October 2018 game (removed in November 2018). The cabinet is the original, built into Resources by PortSandboxMake.cs; its old spawn manager is gone, so the toys come from CreationManager, like the Maker Pen's palette.
// One toy waits in the window; take it and the next one appears. Drop a toy in the hatch to recycle it.
public class PortSandbox : MonoBehaviour {
  const int Max = 30; static readonly Vector3 Place = new Vector3(-3.48f, 2.75f, 2.08f); static PortSandbox one; static bool bad; static float look;
  int cat, last = -1; readonly int[] at = new int[8]; readonly List<Tool> mine = new List<Tool>(); readonly HashSet<int> broken = new HashSet<int>(); Tool toy; Vector3 full; Tool.EDIBMPOGJJO pick; bool picked; float next; Transform point; UnityEngine.UI.Text title, message, count; RectTransform bar; readonly List<UnityEngine.UI.Image> tabs = new List<UnityEngine.UI.Image>(); AudioSource gulp;
  public static void Tick() {
    if (one != null || bad || Time.unscaledTime < look) return; look = Time.unscaledTime + 1; var s = UnityEngine.SceneManagement.SceneManager.GetSceneByName("dormroom2"); if (!s.isLoaded || Player.LocalPlayer == null) return;
    var p = Resources.Load<GameObject>("PortSandboxMachine"); if (p == null) { bad = true; Debug.LogWarning("PORT sandbox machine is not in this build"); return; }
    var g = Instantiate(p, Place, Quaternion.Euler(0, 180, 0)); g.name = "[Sandbox_Machine]"; // in the loft, in front of the orange wall: the moving box that stood there is gone, the help clipboard lies next to the machine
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
  // big things (a couch!) are shown small, in the middle of the window
  IEnumerator Fit(Tool t) {
    // at once, before the game's orange "appear" cubes start (they are as big as the toy); again next frame, when all its parts are there
    if (Small(t) > 1.2f) t.SuppressAnimateInOut = true; yield return null; if (t != null && t == toy) Small(t);
  }
  float Small(Tool t) { Bounds b; t.transform.localScale = full; if (!Box(t, out b)) return 0; float big = Mathf.Max(b.size.x, Mathf.Max(b.size.y, b.size.z)); t.transform.localScale = full * Mathf.Min(1, .62f / Mathf.Max(.01f, big)); if (Box(t, out b)) t.transform.position += point.position - b.center; return big; }
  static bool Box(Tool t, out Bounds b) { b = new Bounds(); bool any = false; foreach (var r in t.GetComponentsInChildren<Renderer>()) { if (r.name == "HelpGlowVisual" || !(r is MeshRenderer || r is SkinnedMeshRenderer) || !r.enabled || r.bounds.size == Vector3.zero) continue; if (any) b.Encapsulate(r.bounds); else { b = r.bounds; any = true; } } return any; }
  // some toys carry the game's green help light, much bigger than the window: off while they wait in there
  static void Glow(Tool t, bool on) { foreach (var r in t.GetComponentsInChildren<Renderer>(true)) if (r.name == "HelpGlowVisual") r.enabled = on; }
  void Taken() { var t = toy; toy = null; Debug.Log("PORT sandbox taken " + t.name); t.RigidbodyEx.RemoveKinematic(this); t.transform.localScale = full; t.SuppressAnimateInOut = false; Glow(t, true); if (picked) t.GravityPickupMode = pick; mine.Add(t); next = Time.time + 1; Show(); }
  // on a screen a throw flies in a high curve and never hits the low hatch: letting go while the dot is on the hatch counts too
  readonly HashSet<Tool> held = new HashSet<Tool>();
  bool OnHatch() { var c = PortView.Cam; if (c == null) return false; var o = transform.InverseTransformPoint(c.transform.position); var d = transform.InverseTransformDirection(c.transform.forward); if (d.z > -.05f) return false; float k = (.525f - o.z) / d.z; if (k < 0 || k > 3.5f) return false; var h = o + d * k; return Mathf.Abs(h.x - .391f) < .27f && Mathf.Abs(h.y - .523f) < .22f; }
  void Recycle() {
    for (int i = mine.Count - 1; i >= 0; i--) { var t = mine[i]; if (t == null) { mine.RemoveAt(i); continue; } if (t.HolderHand != null) { held.Add(t); continue; } bool aimed = held.Remove(t) && OnHatch(); var p = transform.InverseTransformPoint(t.transform.position) - new Vector3(.391f, .523f, -.061f); if (!aimed && (Mathf.Abs(p.x) > .3f || Mathf.Abs(p.y) > .25f || p.z < -.55f || p.z > .8f)) continue; Debug.Log("PORT sandbox recycled " + t.name); mine.RemoveAt(i); Kill(t); if (gulp != null) gulp.Play(); }
  }
}
