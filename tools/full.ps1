param([switch]$NoPatch,[switch]$DataOnly)
# -DataOnly: only pictures/shaders/scenes changed. Stops Unity as soon as the game data is written and keeps the code of the last build (about 3 min).
# Full rebuild that fits in 16 GB: patch the game code, let Unity work until its last stage, close Unity, then run that stage alone (link.ps1).
$r='C:\RebornRec\port2018'; $p="$r\ripped\ExportedProject"; $t=[Diagnostics.Stopwatch]::StartNew(); $env:EMCC_CORES='3'
foreach($x in $p,"$r\probe"){ Copy-Item "$r\port_src\PortShim.cs" "$x\Assets\PortShim\PortShim.cs" }
if(-not $NoPatch -and -not $DataOnly){ & "$r\..\web\tools\py\python.exe" -W ignore -I "$r\tools\used.py" | Select-Object -Last 3; & "$r\tools\patch.ps1" -Prune -Hook -Reach -Write -To ripped/ExportedProject | Select-Object -Last 6 }
$resp="$p\Temp\emcc_arguments.resp"; Remove-Item $resp -ErrorAction SilentlyContinue
$u=Start-Process "$r\Unity\Editor\Unity.exe" -ArgumentList '-batchmode','-nographics','-quit','-buildTarget','WebGL','-projectPath',$p,'-executeMethod','Port.Build','-logFile',"$r\build.log" -PassThru; $null=$u.Handle; $low=99
while(-not $u.HasExited){ Start-Sleep 1; $f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; if($f -lt $low){$low=$f}
  if($DataOnly -and (Get-Process il2cpp -ErrorAction SilentlyContinue)){ taskkill /F /T /PID $u.Id | Out-Null; Start-Sleep 1; $S="$p\Temp\StagingArea\Data"; if((Get-Item "$S\data.unity3d").Length -lt 50MB){ 'data file too small'; exit 1 }
    Remove-Item "$r\link\data.orig3d" -ErrorAction SilentlyContinue; Get-ChildItem $S -File | Copy-Item -Destination "$r\link\Data" -Force; & "$r\..\web\tools\py\python.exe" -W ignore -I "$r\tools\light.py"; "data only: $([int]$t.Elapsed.TotalSeconds)s, lowest free $([math]::Round($low,1)) GB"; exit 0 }
  if((Test-Path $resp) -and (Get-Item $resp).Length -gt 500){ Start-Sleep 1; taskkill /F /T /PID $u.Id | Out-Null; Start-Sleep 1; break }
  if($f -lt 0.6){ taskkill /F /T /PID $u.Id | Out-Null; 'STOPPED: low memory in Unity'; exit 1 } }
"unity part $([int]$t.Elapsed.TotalSeconds)s, lowest free $([math]::Round($low,1)) GB"
if(-not (Test-Path $resp)){ Select-String "$r\build.log" -Pattern 'error CS|^Exception|BuilderFailed|Permission denied|does not contain|Error building' | Select-Object -First 12 | ForEach-Object { $_.Line.Substring(0,[math]::Min(300,$_.Line.Length)) }; exit 1 }
Remove-Item "$r\link\Data","$r\link\tmp","$r\link\out" -Recurse -Force; New-Item -ItemType Directory "$r\link\tmp","$r\link\out" | Out-Null
Move-Item "$p\Temp\StagingArea\Data" "$r\link\Data"; Remove-Item "$r\link\data.orig3d" -ErrorAction SilentlyContinue; & "$r\..\web\tools\py\python.exe" -W ignore -I "$r\tools\light.py"
(Get-Content $resp -Raw).Replace('\ripped\ExportedProject\Temp\StagingArea\Data\linkresult_wasm\','\link\out\').Replace('\ripped\ExportedProject\Temp\StagingArea\Data\','\link\Data\') | Set-Content "$r\link\args.resp" -Encoding ascii
New-Item -ItemType Directory -Force "$r\link\Data\Il2CppData\Resources" | Out-Null; Copy-Item "$r\link\Data\Native\Data\Resources\*.dat" "$r\link\Data\Il2CppData\Resources"
"bitcode $([int]((Get-Item "$r\link\Data\Native\build.bc").Length/1MB)) MB"; & "$r\tools\link.ps1"; if(-not (Test-Path "$r\link\out\build.wasm")){ & "$r\tools\wasm.ps1" }; Get-ChildItem "$r\link\out" | ForEach-Object { "$($_.Name) $([int]($_.Length/1MB)) MB" }; "all $([int]$t.Elapsed.TotalSeconds)s"
