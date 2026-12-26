using System; using System.Linq; using System.Collections.Generic; using Mono.Cecil; using Mono.Cecil.Cil;
// Points a few functions of the game at PortShim, and opens up access so PortShim can use them.
public static class Hooks {
  static ModuleDefinition M; static AssemblyNameReference S; public static List<string> Log = new List<string>();
  static MethodReference Shim(string type, string name, TypeReference ret, params TypeReference[] ps) { var r = new MethodReference(name, ret, new TypeReference("", type, M, S)); foreach (var p in ps) r.Parameters.Add(new ParameterDefinition(p)); return r; }
  static void Body(string type, string name, int count, string shimType, string shim) {
    var m = M.GetType(type).Methods.Single(x => x.Name == name && x.Parameters.Count == count); var ps = new List<TypeReference>(); if (m.HasThis) ps.Add(m.DeclaringType); ps.AddRange(m.Parameters.Select(p => p.ParameterType));
    var b = m.Body = new MethodBody(m); var il = b.GetILProcessor(); for (int i = 0; i < ps.Count; i++) il.Append(il.Create(OpCodes.Ldarg, m.HasThis ? (i == 0 ? b.ThisParameter : m.Parameters[i - 1]) : m.Parameters[i]));
    il.Append(il.Create(OpCodes.Call, Shim(shimType, shim, m.ReturnType, ps.ToArray()))); il.Append(il.Create(OpCodes.Ret)); Log.Add(type + "." + name);
  }
  static MethodDefinition Get(string type, string name, int count) { return M.GetType(type).Methods.Single(x => x.Name == name && x.Parameters.Count == count); }
  // hands one argument to our code first and carries on with what comes back
  static void Pre(string type, string name, int count, int arg, string shimType, string shim) { var m = Get(type, name, count); var p = m.Parameters[arg]; var il = m.Body.GetILProcessor(); var f = m.Body.Instructions[0];
    il.InsertBefore(f, il.Create(OpCodes.Ldarg, p)); il.InsertBefore(f, il.Create(OpCodes.Call, Shim(shimType, shim, p.ParameterType, p.ParameterType))); il.InsertBefore(f, il.Create(OpCodes.Starg, p)); Log.Add("before " + type + "." + name); }
  static void Hud() {
    var h = M.GetType("RecRoom.Core.ScreenHUD"); var d = h.Fields.Single(x => x.Name == "toolActionDialogs");
    var m = h.Methods.Single(x => x.Name == "AddToolActionDialog" && x.Parameters.Count == 1); var il = m.Body.GetILProcessor(); var f = m.Body.Instructions[0];
    il.InsertBefore(f, il.Create(OpCodes.Ldarg_0)); il.InsertBefore(f, il.Create(OpCodes.Ldfld, d)); il.InsertBefore(f, il.Create(OpCodes.Ldarg_1)); il.InsertBefore(f, il.Create(OpCodes.Call, Shim("PortHud", "Shown", M.TypeSystem.Boolean, d.FieldType, m.Parameters[0].ParameterType)));
    il.InsertBefore(f, il.Create(OpCodes.Brfalse, f)); il.InsertBefore(f, il.Create(OpCodes.Ret));
    m = Get("RecRoom.ScreenPlayerController", "PNBDOAKLMGD", 4); il = m.Body.GetILProcessor(); f = m.Body.Instructions[0];
    foreach (var q in m.Parameters) il.InsertBefore(f, il.Create(OpCodes.Ldarg, q)); il.InsertBefore(f, il.Create(OpCodes.Call, Shim("PortHud", "Row", M.TypeSystem.Void, m.Parameters[0].ParameterType, m.Parameters[1].ParameterType, M.TypeSystem.Int32, m.Parameters[3].ParameterType)));
    Log.Add("action box");
  }
  // the ground check pushed a sitting player out of the couch and up on top of it (feet at 1.1 m), which looked like hovering
  // test runs only: the address of the test page can ask for a player who cannot be hurt
  static void God() { var m = Get("JIPHHHMEHNH", "KBMNLPMEJNN", 1); var il = m.Body.GetILProcessor(); var f = m.Body.Instructions[0]; il.InsertBefore(f, il.Create(OpCodes.Call, Shim("PortGod", "On", M.TypeSystem.Boolean))); il.InsertBefore(f, il.Create(OpCodes.Brfalse, f)); il.InsertBefore(f, il.Create(OpCodes.Ldc_I4_1)); il.InsertBefore(f, il.Create(OpCodes.Ret)); Log.Add("test god mode"); }
  static void Seat() {
    var m = Get("PlayerLocomotion", "JGOMJLGMLLP", 0); var il = m.Body.GetILProcessor(); var c = m.Body.Instructions.Where(x => { var r = x.Operand as MethodReference; return r != null && r.Name == "op_Addition"; }).First();
    var k = c.Previous.Operand as MethodReference; if (k == null || k.Name != "GPMHIDEJKMH") throw new Exception("ground check looks different");
    il.InsertAfter(c, il.Create(OpCodes.Call, Shim("PortView", "Stay", k.ReturnType, k.ReturnType))); Log.Add("sitting players stay in the seat");
  }
  // walking on the water of Disc Golf Lake
  static void Lake() {
    var m = Get("Player", "EECDGPPKDKC", 0); var il = m.Body.GetILProcessor(); var c = m.Body.Instructions.Where(x => { var r = x.Operand as MethodReference; return r != null && r.Name == "EECDGPPKDKC"; }).Count(); if (c != 0) throw new Exception("water check looks different");
    var u = M.GetType("Player").Methods.Single(x => x.Name == "POEPELAAPCK"); il = u.Body.GetILProcessor(); var call = u.Body.Instructions.Single(x => { var r = x.Operand as MethodReference; return r != null && r.Name == "EECDGPPKDKC"; });
    var a = il.Create(OpCodes.Ldarg_0); il.InsertAfter(call, a); il.InsertAfter(a, il.Create(OpCodes.Call, Shim("PortView", "Lake", m.ReturnType, m.ReturnType, m.DeclaringType))); Log.Add("the lake sends you back");
  }
  // standing up from a chair drew the streak that other players see when you teleport, as a white sheet right behind you
  static void Trail() {
    var m = Get("PlayerLocomotion", "DLOKKLONLEN", 2); var il = m.Body.GetILProcessor(); var f = m.Body.Instructions[0];
    il.InsertBefore(f, il.Create(OpCodes.Ldarg_0)); il.InsertBefore(f, il.Create(OpCodes.Call, Shim("PortView", "Mine", M.TypeSystem.Boolean, m.DeclaringType))); il.InsertBefore(f, il.Create(OpCodes.Brfalse, f)); il.InsertBefore(f, il.Create(OpCodes.Ret)); Log.Add("own teleport streak off");
  }
  // markers and erasers on a normal screen
  static void Draw() {
    var m = M.GetType("DrawingBase").Methods.Single(x => x.Name == "Update"); var il = m.Body.GetILProcessor(); var f = m.Body.Instructions[0]; var o = m.DeclaringType; var rets = m.Body.Instructions.Where(x => x.OpCode == OpCodes.Ret).ToList(); if (rets.Count != 1) throw new Exception("drawing update looks different");
    il.InsertBefore(f, il.Create(OpCodes.Ldarg_0)); il.InsertBefore(f, il.Create(OpCodes.Call, Shim("PortDraw", "Before", M.TypeSystem.Void, o)));
    rets[0].OpCode = OpCodes.Ldarg_0; rets[0].Operand = null; il.Append(il.Create(OpCodes.Call, Shim("PortDraw", "After", M.TypeSystem.Void, o))); il.Append(il.Create(OpCodes.Ret));
    foreach (var t in new[] { "ThrowToolScreenController" }) { var c = M.GetTypes().Single(x => x.Name == t);
      m = c.Methods.Single(x => x.Name == "LEPCKAIPEII"); il = m.Body.GetILProcessor(); var p = m.Parameters.Single(x => x.ParameterType.Name == "Tool"); foreach (var r in m.Body.Instructions.Where(x => x.OpCode == OpCodes.Ret).ToList()) { r.OpCode = OpCodes.Ldarg; r.Operand = p; var q = il.Create(OpCodes.Call, Shim("PortDraw", "Throw", M.TypeSystem.Boolean, M.TypeSystem.Boolean, p.ParameterType)); il.InsertAfter(r, q); il.InsertAfter(q, il.Create(OpCodes.Ret)); }
      m = c.Methods.Single(x => x.Name == "LIHPAELALKO"); il = m.Body.GetILProcessor(); p = m.Parameters.Single(x => x.ParameterType.Name == "Tool"); var w = m.Body.Instructions.Where(x => x.OpCode == OpCodes.Ldstr).ToList(); if (w.Count != 2) throw new Exception("throw words " + w.Count); foreach (var r in w) { var q = il.Create(OpCodes.Ldarg, p); il.InsertAfter(r, q); il.InsertAfter(q, il.Create(OpCodes.Call, Shim("PortDraw", "Word", M.TypeSystem.String, M.TypeSystem.String, p.ParameterType))); } }
    // the ink was painted by the headset's camera, which is off without a headset
    m = M.GetType("DrawingSurface").Methods.Single(x => x.Name == "Awake"); var cam = m.Body.Instructions.Where(x => x.Operand is MethodReference && ((MethodReference)x.Operand).DeclaringType.Name == "CameraRig" && ((MethodReference)x.Operand).ReturnType.Name == "Camera").ToList(); if (cam.Count != 1) throw new Exception("board camera " + cam.Count);
    var rig = M.GetType("RecRoom.Core.CameraRig"); var eye = rig.Properties.Single(x => x.Name == "KIBPNGNGNAP" || x.Name == "ScreenModeCamera").GetMethod; Log.Add("ink camera " + ((MethodReference)cam[0].Operand).Name + " -> " + eye.Name); cam[0].Operand = eye;
    Log.Add("markers draw where you look");
  }
  static void View() {
    M.GetType("RecRoom.Core.AFLNGGFDCPA").Fields.Single(x => x.Name == "EODLGHPKPGI").IsPublic = true;
    var m = Get("RecRoom.Core.AFLNGGFDCPA", "LEFGBKALNJK", 1); var il = m.Body.GetILProcessor(); var e = m.Body.Instructions.Last(); if (e.OpCode != OpCodes.Ret) throw new Exception("camera function looks different");
    il.InsertBefore(e, il.Create(OpCodes.Ldarg_0)); il.InsertBefore(e, il.Create(OpCodes.Ldarg_1)); il.InsertBefore(e, il.Create(OpCodes.Call, Shim("PortView", "Aim", M.TypeSystem.Void, m.DeclaringType, m.Parameters[0].ParameterType)));
    Body("RecRoom.Core.AFLNGGFDCPA", "JKEPCGEKAKH", 4, "PortView", "Wall");
    Pre("RecRoom.ScreenPlayerController", "NPAMMOOHECA", 2, 0, "PortView", "Pose"); Pre("TutorialManager", "set_NUXState", 1, 0, "PortView", "Step"); Pre("RecRoom.Tools.ToolMenuScreenController", "BGCNAIIIBMK", 6, 3, "PortCam", "MenuOn"); Pre("RecRoom.Tools.ToolMenuScreenController", "BLKLOGDCKBG", 5, 3, "PortCam", "MenuOff"); int n = 0;
    var gb = Get("RecRoom.ScreenPlayerController", "GANCBFGJJPM", 4).Body; var gl = gb.GetILProcessor(); foreach (var i in gb.Instructions.ToList()) { var r = i.Operand as MethodReference; if (r == null || r.DeclaringType.Name != "EIFDGNIKMPK") continue; string s = r.Name == "NOCHMCEJAEG" ? "Down" : r.Name == "JIODEAFFHCN" ? "Up" : r.Name == "BKGLDPNFJFJ" ? "Held" : null; if (s == null) continue; gl.InsertAfter(i, gl.Create(OpCodes.Call, Shim("PortView", s, M.TypeSystem.Boolean, M.TypeSystem.Boolean))); n++; }
    var ib = Get("RecRoom.ScreenPlayerController", "BIKGOLHPDBE", 3).Body; var ii = ib.Instructions.Where(x => x.OpCode == OpCodes.Ldfld && ((FieldReference)x.Operand).Name == "lastInputTime").ToList(); if (ii.Count != 1) throw new Exception("idle timer looks different " + ii.Count);
    ib.GetILProcessor().InsertAfter(ii[0], Instruction.Create(OpCodes.Call, Shim("PortView", "Awake", M.TypeSystem.Single, M.TypeSystem.Single)));
    if (n != 5) throw new Exception("expected 5 button checks, found " + n); Log.Add("first person, tutorial end, left click " + n);
  }
  // every sentence a player can read says BrowRec. Web addresses, folder names and code names keep the old name
  static void Name() { int n = 0; foreach (var t in M.GetTypes()) foreach (var q in t.Methods) if (q.HasBody) foreach (var i in q.Body.Instructions) { var s = i.Operand as string; if (i.OpCode != OpCodes.Ldstr || s == null || !s.Contains("Rec Room") || s.StartsWith("\\") || s.Trim() == "Rec Room" || s.Contains("://")) continue; i.Operand = s.Replace("Rec Room", "BrowRec"); n++; } Log.Add("texts renamed " + n); if (n < 25) throw new Exception("texts renamed: " + n); }
  public static void Run(ModuleDefinition m) {
    M = m; S = new AssemblyNameReference("PortShim", new Version(0, 0, 0, 0)); m.AssemblyReferences.Add(S);
    foreach (var t in m.GetTypes()) { if (t.IsNested) t.IsNestedPublic = true; else t.IsPublic = true; foreach (var q in t.Methods) if (!q.IsVirtual && !q.IsConstructor) q.IsPublic = true; else if (q.IsConstructor && !q.IsStatic) q.IsPublic = true; foreach (var f in t.Fields) if (f.IsStatic) f.IsPublic = true; }
    Body("BestHTTP.IGMACIPKKLJ", "LIADPGACMDN", 1, "PortShim", "Send"); Body("RecNet.EILONPGCMFP", "OOMMHKDLBMD", 1, "PortShim", "Inline");
    Body("RecNet.LFONMJIDMGM", "JCPAPPIALHN", 0, "PortBoot", "Notifications"); Body("PlatformManagerBootstrapper", "Awake", 0, "PortBoot", "Platform"); Body("PUNNetworkManager", "CheckCommandLineArgsFor", 1, "PortBoot", "Arg"); Body("PUNNetworkManager", "PingPhotonRegions", 0, "PortBoot", "Ping");
    Name(); View(); Draw(); Hud(); Trail(); Lake(); Seat(); God(); Body("RecRoom.Tools.MakerPen", M.GetType("RecRoom.Tools.MakerPen").Properties.Single(x => x.Name == "NMONDGJJBJD").GetMethod.Name, 0, "PortBoot", "Pen"); Body("RecRoom.Utils.JAMNKBJCNNA", "EOBHBILCOKM", 3, "PortHud", "Web");
    int n = 0, jobs = 0; foreach (var t in m.GetTypes()) foreach (var q in t.Methods) if (q.HasBody) foreach (var i in q.Body.Instructions) { var r = i.Operand as MethodReference; if (r != null && r.DeclaringType.FullName == "System.Threading.Thread" && r.Name == "Start") { var a = new List<TypeReference> { r.DeclaringType }; a.AddRange(r.Parameters.Select(p => p.ParameterType)); i.OpCode = OpCodes.Call; i.Operand = Shim("PortShim", "NoThread", m.TypeSystem.Void, a.ToArray()); n++; } else if (r != null && r.DeclaringType.FullName == "System.Threading.ThreadPool" && r.Name == "QueueUserWorkItem") { i.OpCode = OpCodes.Call; i.Operand = Shim("PortShim", "Queue", m.TypeSystem.Boolean, r.Parameters.Select(p => p.ParameterType).ToArray()); jobs++; } }
    int mic = 0; foreach (var t in m.GetTypes()) foreach (var q in t.Methods) if (q.HasBody) foreach (var i in q.Body.Instructions) { var r = i.Operand as MethodReference; if (r != null && r.DeclaringType.FullName == "UnityEngine.Microphone") { i.Operand = Shim("PortMic", r.Name, r.ReturnType, r.Parameters.Select(p => p.ParameterType).ToArray()); mic++; } } Log.Add("microphone calls replaced " + mic);
    int tex = 0; foreach (var t in m.GetTypes()) if (t.Namespace == "RecRoom.Avatar.Face") foreach (var q in t.Methods) if (q.HasBody) foreach (var i in q.Body.Instructions) { var r = i.Operand as MethodReference; if (r == null) continue; if (r.DeclaringType.FullName == "UnityEngine.Texture2D" && r.Name == "Compress") { i.OpCode = OpCodes.Call; i.Operand = Shim("PortTex", "Compress", m.TypeSystem.Void, new[] { r.DeclaringType, m.TypeSystem.Boolean }); tex++; } else if (r.DeclaringType.FullName == "UnityEngine.Graphics" && r.Name == "CopyTexture" && r.Parameters.Count == 4) { i.Operand = Shim("PortTex", "Copy", m.TypeSystem.Void, r.Parameters.Select(p => p.ParameterType).ToArray()); tex++; } } Log.Add("face picture calls replaced " + tex);
    var fs = m.GetType("RecRoom.Avatar.Face.HNPKOEMCCBH"); int one = 0; // all avatars with the same face share one set of pictures
    foreach (var t in new[] { "FaceStyleSet", "PlayerFacialAnimator" }) foreach (var q in m.GetType("RecRoom.Avatar.Face." + t).Methods) if (q.HasBody) foreach (var i in q.Body.Instructions) { var r = i.Operand as MethodReference; if (r == null || r.DeclaringType.FullName != fs.FullName) continue;
      if (i.OpCode == OpCodes.Newobj) { i.OpCode = OpCodes.Call; i.Operand = Shim("PortTex", "Style", fs, r.Parameters.Select(p => p.ParameterType).ToArray()); one++; } else if (r.Name == "Dispose") { i.OpCode = OpCodes.Call; i.Operand = Shim("PortTex", "Drop", m.TypeSystem.Void, fs); one++; } }
    Log.Add("shared faces " + one); if (one < 3) throw new Exception("shared faces: " + one);
    int ren = 0; var map = new System.Text.StringBuilder(); foreach (var t in m.GetTypes()) foreach (var p in t.Properties) { string a = p.GetMethod != null && p.GetMethod.Name.StartsWith("get_") ? p.GetMethod.Name.Substring(4) : p.SetMethod != null && p.SetMethod.Name.StartsWith("set_") ? p.SetMethod.Name.Substring(4) : null; if (a == null || a == p.Name || t.Properties.Any(x => x.Name == a) || t.Fields.Any(x => x.Name == a) || t.NestedTypes.Any(x => x.Name == a)) continue; map.AppendLine(t.FullName + " " + p.Name + " " + a); p.Name = a; ren++; }
    System.IO.File.WriteAllText("C:/RebornRec/port2018/tools/propnames.txt", map.ToString()); Log.Add("property names restored " + ren);
    Log.Add("thread starts replaced " + n + ", job queues " + jobs);
  }
}
