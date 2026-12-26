param([string]$Game,[string]$Unity,[string]$Project,[string]$Work)
$ErrorActionPreference='Stop'; $here=Split-Path -Parent $MyInvocation.MyCommand.Path; $src="$Game\Managed"
$cecil="$Unity\Editor\Data\il2cpp\build\Mono.Cecil.dll"; Add-Type -Path $cecil
foreach($n in 'Fix','Prune','Hooks','Reach'){ Add-Type -ReferencedAssemblies $cecil -TypeDefinition (Get-Content -LiteralPath "$here\$n.cs" -Raw) }
$res=New-Object Mono.Cecil.DefaultAssemblyResolver; $src,"$Unity\Editor\Data\Managed\UnityEngine","$Unity\Editor\Data\MonoBleedingEdge\lib\mono\unityjit" | ForEach-Object { $res.AddSearchDirectory($_) }
$rp=New-Object Mono.Cecil.ReaderParameters; $rp.AssemblyResolver=$res; $rp.InMemory=$true
$m=[Mono.Cecil.ModuleDefinition]::ReadModule("$src\Assembly-CSharp.dll",$rp)
[Fix]::Run($m); "settings repaired $([Fix]::Log.Count)"
$k=New-Object 'Collections.Generic.HashSet[string]'
foreach($d in Get-ChildItem -LiteralPath "$Project\Assets\Plugins" -Filter *.dll | Where-Object Name -ne 'RecRoomCode.dll'){ $q=[Mono.Cecil.ModuleDefinition]::ReadModule($d.FullName,$rp); foreach($n in [Prune]::Virtuals($q)){ [void]$k.Add($n) } }
[Prune]::Run($m,@($k)); [Hooks]::Run($m); [Hooks]::Log
$g=(Select-String -LiteralPath "$Project\Assets\Plugins\RecRoomCode.dll.meta" -Pattern 'guid: (\w+)').Matches[0].Groups[1].Value
$u=Get-Content -LiteralPath "$Work\used.txt" | Where-Object { $_.StartsWith($g) } | ForEach-Object { ($_ -split ' ')[1] }
[Reach]::Run($m,@($u),@(Get-Content -LiteralPath "$here\extra.txt"),"$Work\stubs.txt")
$m.Assembly.Name.Name='RecRoomCode'; $m.Name='RecRoomCode.dll'; $m.Write("$Project\Assets\Plugins\RecRoomCode.dll"); 'code written'
