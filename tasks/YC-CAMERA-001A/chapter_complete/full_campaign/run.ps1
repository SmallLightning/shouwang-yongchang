param([ValidateSet('campaign','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','endingReview','siegeBench','entrySmoke','worldChecks','journey','reload','paceTiming','paceFinal','routeHD','filmFinal','inputLive','checks','combatAudit','combatFilm','worldFilm','rulesAudit','entryAudit','cueAudit','reviewContactFHD','reviewContactQHD','reviewHD','reviewFHD','reviewQHD','reviewFilm','settingsAudit','pointerAudit','angleAudit','dayHD','dayFHD','dayQHD','typeHD','typeFHD','typeQHD','soundAudit','campaignTest','continueTest','chapterUITest')][string]$Mode='campaign')
$ErrorActionPreference='Stop'
$active=@(Get-Process -Name Dora -ErrorAction SilentlyContinue)
if($active | Where-Object { $_.Path -like ("$PSScriptRoot\_runtime\*") }){throw 'This chapter candidate is already running.'}
if($active -and $Mode -in 'campaign','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','play'){throw 'Close the current Dora game with F10 before opening the chapter.'}
$r1=Split-Path $PSScriptRoot -Parent
$r2=Join-Path $r1 'r2'
$parent=Split-Path $r1 -Parent
$prior=Join-Path (Split-Path $parent -Parent) 'YC-012A'
$audio=Join-Path (Split-Path $parent -Parent) 'YC-AUDIO-001A'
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
 $lookup=if($Mode -eq 'paceOld'){"[[$r1]],[[$parent]],[[$prior]],'$drive/'"}else{"'$drive/',[[$r1/r8]],[[$r1/r7]],[[$r1/r6]],[[$r1/r5]],[[$r1/r4]],[[$r1/r3]],[[$r2]],[[$audio]],[[$r1]],[[$parent]],[[$prior]],[[$(Join-Path (Split-Path (Split-Path $prior -Parent) -Parent) 'assets/ui/portraits')]], [[$(Join-Path (Split-Path (Split-Path $prior -Parent) -Parent) 'assets/ui/icons')]]"}
 Add-Type -AssemblyName System.Windows.Forms
 $screen=[Windows.Forms.Screen]::FromPoint([Windows.Forms.Cursor]::Position)
 $dm="return {width=$($screen.Bounds.Width),height=$($screen.Bounds.Height),workWidth=$($screen.WorkingArea.Width),workHeight=$($screen.WorkingArea.Height)}"
 [IO.File]::WriteAllText("$cache/Script/DesktopMetrics.lua",$dm)
 $boot=@"
local D=require('Dora')
D.Content.searchPaths={[[$cache/Script]],$lookup,'C:/Daily_Software/Dora SSR/Script/Lib','C:/Daily_Software/Dora SSR'}
D.thread(function()
 local path='$drive/evidence/$runId'
 D.Content:save(path..'/engine-version.txt',tostring(D.App.version))
 local ok,err=xpcall(function()
 local mode='$Mode'
 if mode:match('^day') then require('DayReview')(mode,path)
 elseif mode:match('^type') then require('InteractionAudit')(mode,path)
 elseif mode=='angleAudit' then require('AngleAudit')(path)
 elseif mode=='pointerAudit' then require('PointerAudit')(path)
 elseif mode=='settingsAudit' then require('SettingsAudit')(path)
 elseif mode:match('^review') then require('FullReview')(mode,path,'$drive/')
 elseif mode=='endingReview' then require('EndingReview')(path,'$drive/')
 elseif mode=='siegeBench' then require('SiegeBenchmark')(path)
 elseif mode=='entrySmoke' then
  local results={}
  for _,entry in ipairs({'campaign','chapter1','chapter2','chapter3','chapter4','epilogue','battle'}) do
   local probe={frames=0};require('CamCampaignRun')(entry,path,path,probe);assert(probe.frames==45)
   results[#results+1]=entry..' input loop 45 frames and exit'
   D.Content:save(path..'/entry-smoke.log',table.concat(results,'\n'))
  end
 elseif mode=='worldChecks' then require('WorldChecks')(path)
 elseif mode=='journey' or mode=='reload' then require('JourneyTest')(mode,path,'$drive/')
 elseif mode=='cueAudit' then require('CueAudit')(path,'$drive/')
 elseif mode=='entryAudit' then require('CamCampaignRun')('battle',path,path,{frames=0})
 elseif mode=='rulesAudit' then require('RulesAudit')(path,'$drive/')
 elseif mode=='worldFilm' then require('WorldReel')(path,'$drive/')
 elseif mode=='combatAudit' or mode=='combatFilm' or mode=='soundAudit' then require('CombatAudit')(mode,path,'$drive/')
 elseif mode=='paceTiming' or mode=='paceFinal' or mode=='routeHD' or mode=='filmFinal' or mode=='inputLive' or mode=='checks' then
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
 [IO.File]::WriteAllText("$cache/dora-game-id","010011aa010011aa010011aa0100cc0a")
 $style=if($Mode -in 'play','campaign','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','inputLive','pointerAudit'){'Normal'}else{'Hidden'}
 $proc=Start-Process "$cache/Dora.exe" -WorkingDirectory $cache -WindowStyle $style -PassThru -RedirectStandardOutput "$out/engine.log" -RedirectStandardError "$out/stderr.log"
 if($Mode -eq 'pointerAudit'){
  $driver=Start-Process python -ArgumentList @(('"' + $r1 + '/r7/pointer_driver.py"'),$proc.Id,('"'+$out+'"')) -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/pointer-driver.log" -RedirectStandardError "$out/pointer-stderr.log"
 }
 $recorder=$null
 if($Mode -in 'combatFilm','filmFinal','worldFilm','reviewFilm' -and (Test-Path "$r1/r3/ProcessAudio.exe")){
  $recorder=Start-Process "$r1/r3/ProcessAudio.exe" -ArgumentList @($proc.Id,('"'+$out+'/loopback.pcm"'),('"'+$out+'/loopback-clock.csv"')) -WindowStyle Hidden -PassThru -RedirectStandardError "$out/loopback-error.log"
 }
 if($Mode -in 'play','campaign','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle'){$proc.WaitForExit()}else{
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
 if($recorder){[void]$recorder.WaitForExit(5000)}
 $proc.Refresh()
 $ok=Get-Content "$out/result.log" -Raw
 "$runId $ok"
 if(!$ok.StartsWith('true')){throw 'native run failed'}
}finally{subst $drive /D}
