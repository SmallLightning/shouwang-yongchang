param([ValidateSet('fixture','comparison','probe')][string]$Suite='fixture')
$ErrorActionPreference='Stop'
$p=(Resolve-Path "$PSScriptRoot/..").Path
$runtime="$PSScriptRoot/_runtime";$run=$Suite+'-'+[DateTime]::Now.ToString('yyyyMMdd-HHmmss')
$dir="$PSScriptRoot/$run";$engine='C:/Daily_Software/Dora SSR'
foreach($sub in $dir,$runtime,"$runtime/Script","$runtime/Font"){[IO.Directory]::CreateDirectory($sub)|Out-Null}
foreach($file in 'Dora.exe','gamecontrollerdb.txt','Font/sarasa-mono-sc-regular.ttf'){if(!(Test-Path "$runtime/$file")){Copy-Item "$engine/$file" "$runtime/$file"}}
if(Test-Path 'W:/'){throw 'W: occupied'}
subst W: $p
if($LASTEXITCODE){throw 'subst failed'}
try{
$boot=@"
local D=require("Dora")
D.Content.searchPaths={"W:/","W:/dora_test","C:/Daily_Software/Dora SSR/Script/Lib","C:/Daily_Software/Dora SSR"}
D.thread(function()
 local dir="W:/dora_test/$run";local stop=require("telemetry")(dir)
 local ok,err=xpcall(function()require("$Suite")(dir)end,debug.traceback)
 stop();D.Content:save(dir.."/result.log",tostring(ok).." "..tostring(err));D.App:shutdown()
end)
"@
[IO.File]::WriteAllText("$runtime/Script/init.lua",$boot,[Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText("$runtime/dora-game-id","bb335566aa119933aa11889987654321")
Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion | ConvertTo-Json | Set-Content "$dir/gpu.json"
Get-CimInstance Win32_Processor | Select-Object Name | ConvertTo-Json | Set-Content "$dir/cpu.json"
$proc=Start-Process "$runtime/Dora.exe" -WorkingDirectory $runtime -WindowStyle Hidden -PassThru -RedirectStandardOutput "$dir/engine.log" -RedirectStandardError "$dir/stderr.log"
$sw=[Diagnostics.Stopwatch]::StartNew()
$writer=[IO.StreamWriter]::new("$dir/process.csv");$writer.WriteLine("seconds,working_set,condition")
try{while(!$proc.WaitForExit(250)){$proc.Refresh();$tag=if(Test-Path "$dir/condition.txt"){Get-Content "$dir/condition.txt" -Raw};$writer.WriteLine(('{0:F3},{1},{2}' -f $sw.Elapsed.TotalSeconds,$proc.WorkingSet64,$tag));if($sw.Elapsed.TotalSeconds -gt 600){$proc.Kill();throw 'private runner timeout'}}}finally{$writer.Close()}
Get-Content "$dir/result.log"
}finally{subst W: /D}

