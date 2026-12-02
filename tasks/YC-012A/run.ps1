param([ValidateSet('play','HD','FHD','QHD','restart')][string]$Test='play')
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$engine='C:\Daily_Software\Dora SSR'
$cache=Join-Path $root '_runtime'
$run=$Test+'-'+[guid]::NewGuid().ToString('N').Substring(0,8)
$evidence=Join-Path $root ('runs/'+$run)
foreach($dir in $evidence,$cache,"$cache/Script","$cache/Font"){[IO.Directory]::CreateDirectory($dir)|Out-Null}
foreach($f in 'Dora.exe','gamecontrollerdb.txt','Font/sarasa-mono-sc-regular.ttf'){
 if(!(Test-Path -LiteralPath "$cache/$f")){Copy-Item -LiteralPath "$engine/$f" -Destination "$cache/$f"}
}
if(Test-Path 'W:\'){throw 'W: already in use'}
subst W: $root
if($LASTEXITCODE){throw 'map failed'}
try {
 $boot=@"
local D=require("Dora")
D.Content.searchPaths={"W:/","C:/Daily_Software/Dora SSR/Script/Lib","C:/Daily_Software/Dora SSR"}
D.thread(function()
 local dir="W:/runs/$run"
 local stop=require("telemetry")(dir)
 local ok,err=xpcall(function() require("entry")("$Test",dir) end,debug.traceback)
 stop();D.Mouse.relativeMode=false
 D.Content:save(dir.."/result.log",tostring(ok).." "..tostring(err))
 D.App:shutdown()
end)
"@
 [IO.File]::WriteAllText("$cache/Script/init.lua",$boot,[Text.UTF8Encoding]::new($false))
 [IO.File]::WriteAllText("$cache/dora-game-id","020b020b020b020b020b020b012ac001")
 $style=if($Test -eq 'play'){'Normal'}else{'Hidden'}
 $proc=Start-Process "$cache/Dora.exe" -WorkingDirectory $cache -WindowStyle $style -PassThru -RedirectStandardOutput "$evidence/engine.log" -RedirectStandardError "$evidence/stderr.log"
 Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class YC12Focus{[DllImport("user32.dll")]static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]static extern uint GetWindowThreadProcessId(IntPtr hwnd, out uint id); public static uint Pid(){uint id; GetWindowThreadProcessId(GetForegroundWindow(),out id);return id;}}' -ErrorAction SilentlyContinue
 $watch=[Diagnostics.Stopwatch]::StartNew()
 $out=[IO.StreamWriter]::new("$evidence/process.csv")
 try {
  $out.WriteLine("elapsed_s,utc_ms,working_set_bytes,foreground,condition")
  while(!$proc.WaitForExit(200)){
   $proc.Refresh()
   if(!$proc.HasExited){$tag=if(Test-Path "$evidence/condition.txt"){Get-Content -Raw "$evidence/condition.txt" -ErrorAction SilentlyContinue}else{""};$out.WriteLine(('{0:F3},{1},{2},{3},{4}' -f $watch.Elapsed.TotalSeconds,[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds(),$proc.WorkingSet64,([YC12Focus]::Pid() -eq $proc.Id),$tag))}
   if($Test -ne 'play' -and $watch.Elapsed.TotalSeconds -gt 180){$proc.Kill();throw 'run timeout'}
  }
 } finally {$out.Close()}
 $status=[IO.File]::ReadAllText("$evidence/result.log")
 "$run $status"
 if(!$status.StartsWith('true')){throw 'Dora test failed'}
} finally {subst W: /D}

