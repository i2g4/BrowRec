param([string]$Project,[string]$Method,[string]$Log,[string]$Target='WebGL')
# Run one Unity job without a window and report how it ended.
$r='C:\RebornRec\port2018'; $t=[Diagnostics.Stopwatch]::StartNew()
# close a leftover run of this same Unity copy
Get-CimInstance Win32_Process -Filter "Name='Unity.exe'" | Where-Object { $_.CommandLine -like "*$r\$Project*" } | ForEach-Object { taskkill /F /T /PID $_.ProcessId | Out-Null; Start-Sleep 2 }
$env:EMCC_CORES='3'   # the web compiler starts one helper per CPU thread otherwise and fills the memory
$p=Start-Process "$r\Unity\Editor\Unity.exe" -ArgumentList '-batchmode','-nographics','-quit','-buildTarget',$Target,'-projectPath',"$r\$Project",'-executeMethod',$Method,'-logFile',"$r\$Log" -PassThru; $null=$p.Handle; $low=99
while(-not $p.HasExited){ Start-Sleep 2; $f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; if($f -lt $low){$low=$f}; if($f -lt 0.7){ taskkill /F /T /PID $p.Id | Out-Null; 'STOPPED: low memory'; break } }
"exit $($p.ExitCode) after $([int]$t.Elapsed.TotalSeconds)s, lowest free RAM $([math]::Round($low,1)) GB"
Select-String "$r\$Log" -Pattern '^PORT |error CS|Error building|^Fatal|Multiple precompiled|will not be loaded|^Exception|Failed' | ForEach-Object { $l=$_.Line -replace '^.*/packages.unity.com/',''; $l.Substring(0,[math]::Min(420,$l.Length)) } | Select-Object -Unique | Select-Object -First 25
