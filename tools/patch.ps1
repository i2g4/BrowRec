param([switch]$Write,[switch]$Prune,[switch]$Hook,[switch]$Reach,[string]$To='probe')
# Make a web-safe copy of the ORIGINAL game code: drop attribute settings whose name no longer exists (the scrambler renamed them).
$r='C:\RebornRec\port2018'; $src="$r\game\Recroom_Release_Data\Managed"
Add-Type -Path 'C:\RebornRec\builds\BepInEx\core\Mono.Cecil.dll'
Add-Type -ReferencedAssemblies 'C:\RebornRec\builds\BepInEx\core\Mono.Cecil.dll','netstandard' -TypeDefinition @'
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
'@
Add-Type -ReferencedAssemblies 'C:\RebornRec\builds\BepInEx\core\Mono.Cecil.dll','netstandard' -TypeDefinition (Get-Content "$r\tools\Prune.cs" -Raw)
Add-Type -ReferencedAssemblies 'C:\RebornRec\builds\BepInEx\core\Mono.Cecil.dll','netstandard' -TypeDefinition (Get-Content "$r\tools\Hooks.cs" -Raw)
Add-Type -ReferencedAssemblies 'C:\RebornRec\builds\BepInEx\core\Mono.Cecil.dll','netstandard' -TypeDefinition (Get-Content "$r\tools\Reach.cs" -Raw)
$res=New-Object Mono.Cecil.DefaultAssemblyResolver; $src,"$r\Unity\Editor\Data\Managed\UnityEngine","$r\Unity\Editor\Data\MonoBleedingEdge\lib\mono\unityjit" | ForEach-Object { $res.AddSearchDirectory($_) }
$rp=New-Object Mono.Cecil.ReaderParameters; $rp.AssemblyResolver=$res; $rp.InMemory=$true
$m=[Mono.Cecil.ModuleDefinition]::ReadModule("$src\Assembly-CSharp.dll",$rp)
[Fix]::Run($m); "attributes checked $([Fix]::Seen), broken settings $([Fix]::Log.Count)"
[Fix]::Log | ForEach-Object { ($_ -split ' @ ')[0] } | Group-Object | Sort-Object Count -Descending | Select-Object -First 15 | ForEach-Object { "  $($_.Count) $($_.Name)" }
if($Prune){ $k=New-Object 'Collections.Generic.HashSet[string]'; Get-Content "$r\tools\keep.txt" | ForEach-Object { [void]$k.Add($_) }
  foreach($d in Get-ChildItem "$r\probe\Assets\Plugins\*.dll" | Where-Object Name -notin 'Assembly-CSharp.dll','RecRoomCode.dll'){ $q=[Mono.Cecil.ModuleDefinition]::ReadModule($d.FullName,$rp); foreach($n in [Prune]::Virtuals($q)){ [void]$k.Add($n) } }
  [Prune]::Run($m,@($k))  }
if($Hook){ [Hooks]::Run($m); [Hooks]::Log }
if($Reach){ $g=(Select-String "$r\ripped\ExportedProject\Assets\Plugins\RecRoomCode.dll.meta" -Pattern 'guid: (\w+)').Matches[0].Groups[1].Value
  $u=Get-Content "$r\tools\used_all.txt" | Where-Object { $_.StartsWith($g) } | ForEach-Object { ($_ -split ' ')[1] }; [Reach]::Run($m,@($u),@(Get-Content "$r\tools\extra.txt"),"$r\tools\stubs.txt") }
if($Write){ $m.Assembly.Name.Name='RecRoomCode'; $m.Name='RecRoomCode.dll'; $o="$r\$To\Assets\Plugins\RecRoomCode.dll"; # Unity reserves the name Assembly-CSharp and would not link its scripts
  $m.Write($o); "written $To $((Get-Item $o).Length)" }
