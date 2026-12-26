using System; using System.Linq; using System.Collections.Generic; using Mono.Cecil; using Mono.Collections.Generic;
public static class Fix {
  public static List<string> Log = new List<string>(); public static int Seen;
  static bool Has(TypeDefinition t, string n, bool prop) { while (t != null) { if (prop ? t.Properties.Any(p => p.Name == n && p.SetMethod != null) : t.Fields.Any(f => f.Name == n)) return true; t = t.BaseType == null ? null : t.BaseType.Resolve(); } return false; }
  static void Do(ICustomAttributeProvider o, string where) {
    if (!o.HasCustomAttributes) return;
    foreach (var a in o.CustomAttributes) { Seen++; 
      if (!a.HasFields && !a.HasProperties) continue; var t = a.AttributeType.Resolve(); if (t == null) { Log.Add("unresolved " + a.AttributeType.FullName); continue; }
      foreach (var p in a.Properties.Where(p => !Has(t, p.Name, true)).ToList()) { a.Properties.Remove(p); Log.Add(a.AttributeType.Name + "." + p.Name + " @ " + where); }
      foreach (var p in a.Fields.Where(p => !Has(t, p.Name, false)).ToList()) { a.Fields.Remove(p); Log.Add(a.AttributeType.Name + "." + p.Name + " @ " + where); }
    }
  }
  public static void Run(ModuleDefinition m) {
    Do(m.Assembly, "assembly"); Do(m, "module");
    foreach (var t in m.GetTypes()) { Do(t, t.FullName); foreach (var g in t.GenericParameters) Do(g, t.FullName);
      foreach (var f in t.Fields) Do(f, f.FullName); foreach (var p in t.Properties) Do(p, p.FullName); foreach (var e in t.Events) Do(e, e.FullName);
      foreach (var q in t.Methods) { Do(q, q.FullName); Do(q.MethodReturnType, q.FullName); foreach (var p in q.Parameters) Do(p, q.FullName); } }
  }
}
