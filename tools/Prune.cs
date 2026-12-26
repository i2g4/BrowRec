using System; using System.Linq; using System.Collections.Generic; using Mono.Cecil; using Mono.Cecil.Cil;
// Drops methods the scrambler added as decoys: scrambled name AND not reachable from any real entry point.
public static class Prune {
  static HashSet<MethodDefinition> live = new HashSet<MethodDefinition>(); static Queue<MethodDefinition> todo = new Queue<MethodDefinition>();
  static HashSet<TypeDefinition> gen = new HashSet<TypeDefinition>(); static Dictionary<string, List<MethodDefinition>> virt = new Dictionary<string, List<MethodDefinition>>(); static HashSet<string> fam = new HashSet<string>();
  static ModuleDefinition M; static HashSet<string> keep;
  static bool Scr(string n) { if (n.Length != 11) return false; foreach (char c in n) if (c < 'A' || c > 'Z') return false; return true; }
  static bool Scrambled(MethodDefinition m) { string n = m.Name; if (n.StartsWith("get_") || n.StartsWith("set_")) n = n.Substring(4); else if (n.StartsWith("add_")) n = n.Substring(4); else if (n.StartsWith("remove_")) n = n.Substring(7); return Scr(n) && !keep.Contains(n) && !keep.Contains(m.Name); }
  static Dictionary<TypeDefinition,bool> gc = new Dictionary<TypeDefinition,bool>();
  static bool Gen(TypeDefinition t) { bool b; if (gc.TryGetValue(t, out b)) return b; b = t.Name.StartsWith("<") || (t.IsNested && !t.IsEnum && t.CustomAttributes.Any(a => a.AttributeType.Name == "CompilerGeneratedAttribute")); return gc[t] = b; }
  static string Key(MethodReference m) { return m.Name + "/" + m.Parameters.Count; }
  static void Mark(MethodDefinition m) { if (m == null || m.Module != M || !live.Add(m)) return; todo.Enqueue(m); Type(m.DeclaringType); if (m.IsVirtual) Family(Key(m)); }
  static void Family(string k) { if (!fam.Add(k)) return; List<MethodDefinition> l; if (virt.TryGetValue(k, out l)) foreach (var m in l) if (!Gen(m.DeclaringType) || gen.Contains(m.DeclaringType)) Mark(m); }
  static void Type(TypeDefinition t) { if (t == null || !Gen(t) || !gen.Add(t)) return; foreach (var m in t.Methods) if (!Scrambled(m) || (m.IsVirtual && fam.Contains(Key(m)))) Mark(m); }
  static void TRef(TypeReference t) { if (t == null) return; var g = t as GenericInstanceType; if (g != null) foreach (var a in g.GenericArguments) TRef(a); var e = t as TypeSpecification; if (e != null) { TRef(e.ElementType); return; } if (t is GenericParameter) return; if (t.IsNested) Type(t.Resolve()); }
  static void MRef(MethodReference r) { if (r == null) return; TRef(r.DeclaringType); var g = r as GenericInstanceMethod; if (g != null) foreach (var a in g.GenericArguments) TRef(a);
    if (r.DeclaringType is ArrayType) return; var s = r.DeclaringType.GetElementType(); if (s.Scope != M && !(s.Scope is ModuleDefinition)) return; MethodDefinition d = null; try { d = r.Resolve(); } catch { } if (d == null) throw new Exception("cannot resolve " + r.FullName); Mark(d); }
  public static string[] Virtuals(ModuleDefinition m) { return m.GetTypes().SelectMany(t => t.Methods).Where(q => q.IsVirtual && Scr(q.Name)).Select(q => q.Name).Distinct().ToArray(); }
  public static string Run(ModuleDefinition m, string[] names) {
    M = m; keep = new HashSet<string>(names); var types = m.GetTypes().ToList(); int total = 0;
    foreach (var t in types) foreach (var q in t.Methods) { total++; if (q.HasBody) foreach (var i in q.Body.Instructions) if (i.OpCode.Code == Code.Ldstr && Scr((string)i.Operand)) keep.Add((string)i.Operand); }
    foreach (var t in types) foreach (var q in t.Methods) if (q.IsVirtual) { List<MethodDefinition> l; if (!virt.TryGetValue(Key(q), out l)) virt[Key(q)] = l = new List<MethodDefinition>(); l.Add(q); }
    foreach (var t in types) foreach (var q in t.Methods) foreach (var o in q.Overrides) { MethodDefinition d = null; try { d = o.Resolve(); } catch { } if (d == null || d.Module != M) { if (!Gen(t)) Mark(q); continue; } List<MethodDefinition> l; if (!virt.TryGetValue(Key(o), out l)) virt[Key(o)] = l = new List<MethodDefinition>(); l.Add(q); }
    foreach (var t in types) if (!Gen(t)) foreach (var q in t.Methods) if (!Scrambled(q) || q.CustomAttributes.Any(a => a.AttributeType.Name.Contains("RPC") || a.AttributeType.Name.Contains("RuntimeInitialize"))) Mark(q);
    foreach (var t in types) { foreach (var a in t.CustomAttributes) MRef(a.Constructor); foreach (var f in t.Fields) if (!Gen(t)) TRef(f.FieldType); }
    while (todo.Count > 0) { var q = todo.Dequeue(); foreach (var o in q.Overrides) MRef(o); foreach (var a in q.CustomAttributes) MRef(a.Constructor); TRef(q.ReturnType); foreach (var p in q.Parameters) TRef(p.ParameterType);
      if (!q.HasBody) continue; foreach (var v in q.Body.Variables) TRef(v.VariableType);
      foreach (var i in q.Body.Instructions) { var r = i.Operand as MethodReference; if (r != null) { MRef(r); continue; } var f = i.Operand as FieldReference; if (f != null) { TRef(f.DeclaringType); TRef(f.FieldType); continue; } var y = i.Operand as TypeReference; if (y != null) TRef(y); } }
    int gone = 0, gt = 0;
    foreach (var t in types) { if (Gen(t) && !gen.Contains(t) && t.DeclaringType != null && !t.Name.StartsWith("<PrivateImpl")) { t.DeclaringType.NestedTypes.Remove(t); gt++; continue; }
      foreach (var p in t.Properties.ToList()) { if (p.GetMethod != null && !live.Contains(p.GetMethod)) p.GetMethod = null; if (p.SetMethod != null && !live.Contains(p.SetMethod)) p.SetMethod = null; if (p.GetMethod == null && p.SetMethod == null) t.Properties.Remove(p); }
      foreach (var e in t.Events.ToList()) if ((e.AddMethod != null && !live.Contains(e.AddMethod)) || (e.RemoveMethod != null && !live.Contains(e.RemoveMethod))) { t.Events.Remove(e); }
      for (int i = t.Methods.Count - 1; i >= 0; i--) if (!live.Contains(t.Methods[i])) { t.Methods.RemoveAt(i); gone++; } }
    return "methods " + total + ", kept " + live.Count + ", decoys removed " + gone + ", unused helper types " + gt;
  }
}
