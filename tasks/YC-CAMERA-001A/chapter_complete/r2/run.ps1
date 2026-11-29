param([ValidateSet('chapter','battle','paceOld','paceFinal','routeHD','filmFinal','inputLive','checks','campaignTest','continueTest','chapterUITest')][string]$Mode='chapter')
$ErrorActionPreference='Stop'
$active=@(Get-Process -Name Dora -ErrorAction SilentlyContinue)
if($active | Where-Object { $_.Path -like ("$PSScriptRoot\_runtime\*") }){throw 'This chapter candidate is already running.'}
if($active -and $Mode -in 'chapter','battle','play'){throw 'Close the current Dora game with F10 before opening the chapter.'}
$r1=Split-Path $PSScriptRoot -Parent
$parent=Split-Path $r1 -Parent
$prior=Join-Path (Split-Path $parent -Parent) 'YC-012A'
$base=$PSScriptRoot
$engine='C:\Daily_Software\Dora SSR'
$runId=$Mode+'-'+[guid]::NewGuid().ToString('N').Substring(0,8)
$cache=Join-Path $base ('_runtime/'+$Mode)
$out=Join-Path $base ('evidence/'+$runId)
foreach($dir in $out,$cache,"$cache/Font","$cache/Script"){[IO.Directory]::CreateDirectory($dir)|Out-Null}
foreach($file in 'Dora.exe','Font/sarasa-mono-sc-regular.ttf','gamecontrollerdb.txt'){
 if(!(Test-Path "$cache/$file")){New-Item -ItemType HardLink -Path "$cache/$file" -Target "$engine/$file" | Out-Null}
}
$drive=@('U:','V:','T:','Y:','X:')|Where-Object {!(Test-Path ($_+'\'))}|Select-Object -First 1
if(!$drive){throw 'No unused ASCII drive for native captures'}
subst $drive $base
if($LASTEXITCODE){throw 'subst failed'}
try{
 $lookup=if($Mode -eq 'paceOld'){"[[$r1]],[[$parent]],[[$prior]],'$drive/'"}else{"'$drive/',[[$r1]],[[$parent]],[[$prior]]"}
 $boot=@"
local D=require('Dora')
D.Content.searchPaths={$lookup,'C:/Daily_Software/Dora SSR/Script/Lib','C:/Daily_Software/Dora SSR'}
D.thread(function()
 local path='$drive/evidence/$runId'
 local ok,err=xpcall(function()
 local mode='$Mode'
 if mode=='paceOld' or mode=='paceFinal' or mode=='routeHD' or mode=='filmFinal' or mode=='inputLive' or mode=='checks' then
  require('PaceExercise')(mode,path,'$drive/')
 else
  require('CamCampaignRun')(mode,path,'$drive/')
 end
end,debug.traceback)
 D.Content:save(path..'/result.log',tostring(ok)..' '..tostring(err))
 D.App:shutdown()
end)
"@
 [IO.File]::WriteAllText("$cache/Script/init.lua",$boot,[Text.UTF8Encoding]::new($false))
 [IO.File]::WriteAllText("$cache/dora-game-id","010011aa010011aa010011aa0100cc03")
 $style=if($Mode -in 'play','chapter','battle','inputLive'){'Normal'}else{'Hidden'}
 $proc=Start-Process "$cache/Dora.exe" -WorkingDirectory $cache -WindowStyle $style -PassThru -RedirectStandardOutput "$out/engine.log" -RedirectStandardError "$out/stderr.log"
 if($Mode -in 'play','chapter','battle'){$proc.WaitForExit()}else{
  $sw=[Diagnostics.Stopwatch]::StartNew()
  $memory=[Collections.Generic.List[string]]::new()
  $memory.Add('seconds,working_bytes,private_bytes')
  while(!$proc.WaitForExit(500)){
   $proc.Refresh()
   if(!$proc.HasExited){$memory.Add(('{0},{1},{2}' -f $sw.Elapsed.TotalSeconds.ToString('F2',[cultureinfo]::InvariantCulture),$proc.WorkingSet64,$proc.PrivateMemorySize64))}
   if($sw.Elapsed.TotalSeconds -gt 1250){$proc.Kill();throw 'candidate test timed out'}
  }
  [IO.File]::WriteAllLines("$out/memory.csv",$memory)
 }
 $proc.Refresh()
 $ok=Get-Content "$out/result.log" -Raw
 "$runId $ok"
 if(!$ok.StartsWith('true')){throw 'native run failed'}
}finally{subst $drive /D}
