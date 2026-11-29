param([ValidateSet('play','HD','FHD','QHD','film','bridge','chapter','campaignTest','continueTest','chapterFilm','villageTest','api','entryTest','battle','battleTest','battleBrowserTest','battleFilm','auditHD','auditFHD','auditQHD','branchTest','chapterUITest','introLive','interiors','qualityHD','qualityFHD','qualityQHD','qualityReel','qualityUiHD','qualityUiFHD','qualityUiQHD','qualityRepeatFHD')][string]$Mode='chapter')
$ErrorActionPreference='Stop'
$active=@(Get-Process -Name Dora -ErrorAction SilentlyContinue)
if($active | Where-Object { $_.Path -like ("$PSScriptRoot\_runtime\*") }){throw 'This chapter candidate is already running.'}
if($active -and $Mode -in 'chapter','battle','play'){throw 'Close the current Dora game with F10 before opening the chapter.'}
$parent=Split-Path $PSScriptRoot -Parent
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
 $boot=@"
local D=require('Dora')
D.Content.searchPaths={'$drive/',[[$parent]],[[$prior]],'C:/Daily_Software/Dora SSR/Script/Lib','C:/Daily_Software/Dora SSR'}
D.thread(function()
 local path='$drive/evidence/$runId'
 local ok,err=xpcall(function()
 local mode='$Mode'
 if mode=='chapter' or mode=='campaignTest' or mode=='continueTest' or mode=='chapterFilm' or mode=='villageTest' or mode=='battle' or mode=='battleTest' or mode=='battleBrowserTest' or mode=='battleFilm' or mode:find('^audit') or mode=='branchTest' or mode=='chapterUITest' or mode=='introLive' or mode=='interiors' or mode:find('^quality') then

  require('CamCampaignRun')(mode,path,'$drive/')
 elseif mode=='entryTest' then
  D.Content:insertSearchPath(1,[[$base/../..]])
  local probe={};require('tasks.YC-CAMERA-001A.chapter')({cameraEntryProbe=probe})
  local limit=D.App.runningTime+10
  repeat D.sleep() until probe.done or D.App.runningTime>limit
  assert(probe.done and not probe.error,tostring(probe.error));assert(probe.frames==45)
  D.Content:save(path..'/entry.log','actual chapter.lua mount, 45 title frames and clean exit')
 elseif mode=='api' then require('CamProbe')(path) else require('CamRun')(mode,path,'$drive/') end
end,debug.traceback)
 D.Content:save(path..'/result.log',tostring(ok)..' '..tostring(err))
 D.App:shutdown()
end)
"@
 [IO.File]::WriteAllText("$cache/Script/init.lua",$boot,[Text.UTF8Encoding]::new($false))
 [IO.File]::WriteAllText("$cache/dora-game-id","010011aa010011aa010011aa0100cc02")
 $style=if($Mode -in 'play','chapter','battle'){'Normal'}else{'Hidden'}
 $proc=Start-Process "$cache/Dora.exe" -WorkingDirectory $cache -WindowStyle $style -PassThru -RedirectStandardOutput "$out/engine.log" -RedirectStandardError "$out/stderr.log"
 if($Mode -in 'play','chapter','battle'){$proc.WaitForExit()}else{
  $sw=[Diagnostics.Stopwatch]::StartNew()
  $memory=[Collections.Generic.List[string]]::new()
  $memory.Add('seconds,working_bytes,private_bytes')
  while(!$proc.WaitForExit(500)){
   $proc.Refresh()
   if(!$proc.HasExited){$memory.Add(('{0},{1},{2}' -f $sw.Elapsed.TotalSeconds.ToString('F2',[cultureinfo]::InvariantCulture),$proc.WorkingSet64,$proc.PrivateMemorySize64))}
   if($sw.Elapsed.TotalSeconds -gt 420){$proc.Kill();throw 'candidate test timed out'}
  }
  [IO.File]::WriteAllLines("$out/memory.csv",$memory)
 }
 $proc.Refresh()
 $ok=Get-Content "$out/result.log" -Raw
 "$runId $ok"
 if(!$ok.StartsWith('true')){throw 'native run failed'}
}finally{subst $drive /D}
