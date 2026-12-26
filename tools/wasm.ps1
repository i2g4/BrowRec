# asm.js -> wasm only (last part of link.ps1), with a copy of asm2wasm whose stack is 512 MB instead of 1-8 MB: null checks make some functions very deep
$r='C:\RebornRec\port2018'; $o="$r\link\out"; $d="$r\Unity\Editor\Data\PlaybackEngines\WebGLSupport\BuildTools\Emscripten_FastComp_Win\binaryen\bin"; $x="$d\asm2wasm_bigstack.exe"
if(-not (Test-Path $x)){ $b=[IO.File]::ReadAllBytes("$d\asm2wasm.exe"); $e=[BitConverter]::ToInt32($b,0x3c); if([BitConverter]::ToUInt16($b,$e+24) -ne 0x20b){'not 64-bit'; exit 1}
  "old stack $([BitConverter]::ToInt64($b,$e+24+72)/1MB) MB"; [BitConverter]::GetBytes([long]536870912).CopyTo($b,$e+24+72); [IO.File]::WriteAllBytes($x,$b) }
$env:BINARYEN_CORES='4'; $t=[Diagnostics.Stopwatch]::StartNew(); $low=99
$p=Start-Process $x -ArgumentList "$o\build.asm.js",'--total-memory=1073741824','-O3',"--mem-init=$o\build.js.mem",'--mem-base=1024','--wasm-only',"--symbolmap=$o\build.js.symbols",'-o',"$o\build.wasm" -NoNewWindow -PassThru -RedirectStandardError "$r\link\wasm.err.txt"; $null=$p.Handle
while(-not $p.HasExited){ Start-Sleep 1; $f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; if($f -lt $low){$low=$f}; if($f -lt 0.5){ Stop-Process -Id $p.Id -Force; 'STOPPED: low memory'; break } }
"asm2wasm exit $($p.ExitCode) after $([int]$t.Elapsed.TotalSeconds)s, lowest free $([math]::Round($low,1)) GB"; Get-ChildItem $o | ForEach-Object { "$($_.Name) $([int]($_.Length/1MB)) MB" }
