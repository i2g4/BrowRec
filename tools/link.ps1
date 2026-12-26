param([int]$Cores=2)
# Runs only the last build stage (bitcode -> wasm) without Unity in memory. Inputs: link\Data\Native\build.bc, link\args.resp. Output: link\out
$r='C:\RebornRec\port2018'; $b="$r\Unity\Editor\Data\PlaybackEngines\WebGLSupport\BuildTools"; $t=[Diagnostics.Stopwatch]::StartNew()
$env:EM_CONFIG="$b\emscripten.config"; $env:LLVM="$b\Emscripten_FastComp_Win"; $env:NODE="$r\Unity\Editor\Data\Tools\nodejs\node.exe"; $env:EMSCRIPTEN="$b\Emscripten"
$env:EMSCRIPTEN_TMP="$r\link\tmp"; $env:EM_CACHE="$b\Emscripten_FastComp_Win\cache"; $env:EMSCRIPTEN_NATIVE_OPTIMIZER="$b\Emscripten_FastComp_Win\optimizer.exe"; $env:BINARYEN="$b\Emscripten_FastComp_Win\binaryen"
$env:EMCC_SKIP_SANITY_CHECK='1'; $env:EMCC_WASM_BACKEND='0'; $env:EM_EXCLUSIVE_CACHE_ACCESS='1'; $env:EMCC_CORES="$Cores"; $env:BINARYEN_CORES='4'; $env:EMCC_DEBUG=$null
$p=Start-Process "$b\Emscripten_Win\python\2.7.5.3_64bit\python.exe" -ArgumentList "-E","`"$b\Emscripten\emcc`"","@`"$r\link\args.resp`"" -WorkingDirectory "$r\link" -NoNewWindow -PassThru -RedirectStandardOutput "$r\link\out.txt" -RedirectStandardError "$r\link\err.txt"; $null=$p.Handle; $low=99
while(-not $p.HasExited){ Start-Sleep 1; $f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; if($f -lt $low){$low=$f}; if($f -lt 0.5){ taskkill /F /T /PID $p.Id | Out-Null; 'STOPPED: low memory'; break } }
"link exit $($p.ExitCode) after $([int]$t.Elapsed.TotalSeconds)s, lowest free RAM $([math]::Round($low,1)) GB"
