param([ValidateSet('campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','v6B2','v6B1','v6Static','v6Polish','v6Rules','v6Crowd','v6Wide','v6Probe','v6Water','v6WaterFilm','v6QHD','v6Film','endingReview','siegeBench','entrySmoke','finalPolish004','finalPolishFollowup','worldChecks','journey','reload','paceTiming','paceFinal','routeHD','filmFinal','inputLive','checks','combatAudit','combatFilm','worldFilm','rulesAudit','entryAudit','cueAudit','reviewContactFHD','reviewContactQHD','reviewHD','reviewFHD','reviewQHD','reviewFilm','settingsAudit','pointerAudit','angleAudit','dayHD','dayFHD','dayQHD','typeHD','typeFHD','typeQHD','soundAudit','campaignTest','continueTest','chapterUITest')][string]$Mode='campaign',[switch]$InputCheck,[ValidateSet('walk','step')][string]$AudioReview='walk',[ValidateSet(1280,1600,1920,2560)][int]$Width=1600)
$ErrorActionPreference='Stop'
$active=@(Get-Process -Name Dora -ErrorAction SilentlyContinue)
if($active | Where-Object { $_.Path -like ("$PSScriptRoot\_runtime\*") }){throw 'This chapter candidate is already running.'}
if($active -and $Mode -in 'campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','play'){throw 'Close the current Dora game with F10 before opening the chapter.'}
$portable=Test-Path -LiteralPath (Join-Path $PSScriptRoot 'playdata/asset-manifest.csv')
$base=$PSScriptRoot
$engine=if($env:DORA_SSR_HOME){$env:DORA_SSR_HOME}elseif(Test-Path (Join-Path $PSScriptRoot 'DoraSSR/Dora.exe')){Join-Path $PSScriptRoot 'DoraSSR'}else{'C:\Daily_Software\Dora SSR'}
$engineLua=$engine.Replace('\','/')
$runId=$Mode+'-'+[guid]::NewGuid().ToString('N').Substring(0,8)
$cache=Join-Path $base ('_runtime/'+$Mode)
$out=Join-Path $base ('evidence/'+$runId)
foreach($dir in $out,$cache,"$cache/Font","$cache/Script"){[IO.Directory]::CreateDirectory($dir)|Out-Null}
foreach($file in 'Dora.exe','Font/sarasa-mono-sc-regular.ttf','gamecontrollerdb.txt'){
 if(!(Test-Path "$cache/$file")){
  try { New-Item -ItemType HardLink -Path "$cache/$file" -Target "$engine/$file" -ErrorAction Stop | Out-Null }
  catch { Copy-Item -LiteralPath "$engine/$file" -Destination "$cache/$file" -ErrorAction Stop }
 }
}
$baseLua=$base.Replace('\','/')
$luaOut=$out
$playModes='play','campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle'
if($Mode -in $playModes){
 $titleFile=if($portable){'playdata/GameTitle.txt'}else{'GameTitle.txt'}
 $gameTitle=(Get-Content -LiteralPath (Join-Path $base $titleFile) -Raw -Encoding UTF8).Trim()
}
if(($InputCheck -or ($Mode -notin $playModes -and $Mode -ne 'entrySmoke')) -and $out -cmatch '[^\x00-\x7f]'){
 # Dora's native screenshot writer needs an ASCII path on Windows. Reuse
 # a junction to the evidence directory so screenshots stay in the project.
 $aliases=Join-Path $env:LOCALAPPDATA 'YongChangV6'
 $evidence=Join-Path $base 'evidence'
 $sha=[Security.Cryptography.SHA256]::Create()
 try{$key=[BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($evidence.ToLowerInvariant()))).Replace('-','')}
 finally{$sha.Dispose()}
 $alias=Join-Path $aliases ('evidence-'+$key.Substring(0,16))
 if($alias -cmatch '[^\x00-\x7f]'){throw 'Dora screenshot path must be ASCII.'}
 [IO.Directory]::CreateDirectory($aliases)|Out-Null
 if(!(Test-Path -LiteralPath $alias)){
  try{New-Item -ItemType Junction -Path $alias -Target $evidence -ErrorAction Stop|Out-Null}
  catch{if(!(Test-Path -LiteralPath $alias)){throw}}
 }
 $link=Get-Item -LiteralPath $alias -Force
 if($link.LinkType -ne 'Junction' -or $link.Target -ne $evidence){throw "Unexpected Dora screenshot junction: $alias"}
 $luaOut=Join-Path $alias $runId
}
$luaOut=$luaOut.Replace('\','/')
if($portable){$lookup="[[$baseLua/]], [[$baseLua/playdata/]]"}else{
$search=Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $base 'RuntimePaths.json') | ConvertFrom-Json
$dirs=@($baseLua)
foreach($entry in $search){
 $path=[IO.Path]::GetFullPath((Join-Path $base $entry))
 if(Test-Path -LiteralPath $path -PathType Container){$dirs+=$path.Replace('\','/')}
}
$projectRoot=[IO.Path]::GetFullPath((Join-Path $base '../../../..'))
$dirs+=$projectRoot.Replace('\','/')
$lookup=($dirs | ForEach-Object { '[=[' + $_ + ']=]' }) -join ','
function Get-CandidateDigest([string]$path){
 $stream=[IO.File]::OpenRead($path)
 $algorithm=[Security.Cryptography.SHA256]::Create()
 try {return [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-','')}
 finally {$algorithm.Dispose();$stream.Dispose()}
}
$rigFolder=Join-Path $projectRoot 'assets/characters/gu_suchuan_rig_v2'
$rigSpec=Join-Path $rigFolder 'manifest.json'
if(Test-Path -LiteralPath $rigSpec){
 $spec=Get-Content -LiteralPath $rigSpec -Encoding UTF8 -Raw | ConvertFrom-Json
 $mesh=Join-Path $rigFolder $spec.model
 $blade=Join-Path $rigFolder $spec.template
 if((Test-Path -LiteralPath $mesh) -and (Test-Path -LiteralPath $blade) -and
   (Get-CandidateDigest $mesh) -eq $spec.sha256 -and (Get-CandidateDigest $blade) -eq $spec.template_sha256){$lookup+=", [[$rigFolder]]"}
}
}
Add-Type -AssemblyName System.Windows.Forms
$screen=[Windows.Forms.Screen]::FromPoint([Windows.Forms.Cursor]::Position)
if(-not $PSBoundParameters.ContainsKey('Width')){
 $ww=$screen.WorkingArea.Width;$wh=$screen.WorkingArea.Height
 if($ww -ge 2576 -and $wh -ge 1482){$Width=2560}
 elseif($ww -ge 1936 -and $wh -ge 1122){$Width=1920}
 elseif($ww -ge 1616 -and $wh -ge 942){$Width=1600}
 else{$Width=1280}
}
$dm="return {width=$($screen.Bounds.Width),height=$($screen.Bounds.Height),workWidth=$($screen.WorkingArea.Width),workHeight=$($screen.WorkingArea.Height),workX=$($screen.WorkingArea.X),workY=$($screen.WorkingArea.Y)}"
[IO.File]::WriteAllText("$cache/Script/DesktopMetrics.lua",$dm)
[IO.File]::WriteAllText("$cache/Script/LaunchOptions.lua",("return {width=$Width,input="+($InputCheck.IsPresent.ToString().ToLower())+",audioReview='"+$AudioReview+"'}"))
$boot=@"
local D=require('Dora')
D.Content.searchPaths={[[$cache/Script]],$lookup,[[$engineLua/Script/Lib]],[[$engineLua]]}
D.thread(function()
 local path=[[$luaOut]]
 D.Content:save(path..'/engine-version.txt',tostring(D.App.version))
 local ok,err=xpcall(function()
 local mode='$Mode'

 if mode:match('^day') then require('DayReview')(mode,path)
 elseif mode:match('^type') then require('InteractionAudit')(mode,path)
 elseif mode=='angleAudit' then require('AngleAudit')(path)
 elseif mode=='pointerAudit' then require('PointerAudit')(path)
 elseif mode=='settingsAudit' then require('SettingsAudit')(path)
 elseif mode:match('^review') then require('FullReview')(mode,path,[[$baseLua/]])
 elseif mode=='v6B2' then require('WorldStepTwoReview')(path)
 elseif mode=='v6B1' then require('BattleStepOneReview')(path)
 elseif mode=='v6Static' then require('DenseReview')(path,true,false,true)
 elseif mode=='v6Polish' then require('PolishReview')(path)
 elseif mode=='v6Rules' then local rows={};require('V6Rules').check(function(s) rows[#rows+1]=s;D.Content:save(path..'/rules.txt',table.concat(rows,'\n')) end)
 elseif mode=='v6Crowd' then require('DenseReview')(path,true,true)
 elseif mode=='v6Wide' then require('DenseReview')(path,true)
 elseif mode:match('^v6') then require('V6Review')(mode,path)
 elseif mode=='endingReview' then require('EndingReview')(path,[[$baseLua/]])
 elseif mode=='finalPolishFollowup' then require('BattleEntryFollowupReview')(path,$($InputCheck.IsPresent.ToString().ToLowerInvariant()))
 elseif mode=='finalPolish004' then require('FinalPolish004Review')(path)
 elseif mode=='siegeBench' then require('SiegeBenchmark')(path)
 elseif mode=='entrySmoke' then
  local results={}
  for _,entry in ipairs({'campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','battle'}) do
   local probe={frames=0};require('CamCampaignRun')(entry,path,path,probe);assert(probe.frames==45)
   results[#results+1]=entry..' input loop 45 frames and exit'
   D.Content:save(path..'/entry-smoke.log',table.concat(results,'\n'))
  end
 elseif mode=='worldChecks' then require('WorldChecks')(path)
 elseif mode=='journey' or mode=='reload' then require('JourneyTest')(mode,path,[[$baseLua/]])
 elseif mode=='cueAudit' then require('CueAudit')(path,[[$baseLua/]])
 elseif mode=='entryAudit' then require('CamCampaignRun')('battle',path,path,{frames=0})
 elseif mode=='rulesAudit' then require('RulesAudit')(path,[[$baseLua/]])
 elseif mode=='worldFilm' then require('WorldReel')(path,[[$baseLua/]])
 elseif mode=='combatAudit' or mode=='combatFilm' or mode=='soundAudit' then require('CombatAudit')(mode,path,[[$baseLua/]])
 elseif mode=='paceTiming' or mode=='paceFinal' or mode=='routeHD' or mode=='filmFinal' or mode=='inputLive' or mode=='checks' then
  require('PaceExercise')(mode,path,[[$baseLua/]])
 else
  require('CamCampaignRun')(mode,path,[[$baseLua/]])
 end
end,debug.traceback)
 D.Content:save(path..'/result.log',tostring(ok)..' '..tostring(err))
 D.App:shutdown()
end)
"@
[IO.File]::WriteAllText("$cache/Script/init.lua",$boot,[Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText("$cache/dora-game-id","010011aa010011aa010011aa0100cc16")
$style=if($Mode -in 'play','campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','inputLive','pointerAudit'){'Normal'}else{'Hidden'}
$proc=Start-Process "$cache/Dora.exe" -WorkingDirectory $cache -WindowStyle $style -PassThru -RedirectStandardOutput "$out/engine.log" -RedirectStandardError "$out/stderr.log"
if($Mode -in 'campaign','chapter','chapter1','chapter2','chapter3','chapter4','epilogue','homestead','battle'){
 Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class WindowFrameV5 {
 [StructLayout(LayoutKind.Sequential)] struct Rect { public int l,t,r,b; }
 [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h,out Rect r);
 [DllImport("user32.dll")] static extern bool AdjustWindowRectEx(ref Rect r,int style,bool menu,int ex);
 [DllImport("user32.dll")] static extern int GetWindowLong(IntPtr h,int key);
 [DllImport("user32.dll")] static extern int SetWindowLong(IntPtr h,int key,int style);
 [DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr h,IntPtr after,int x,int y,int w,int z,uint flags);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] public static extern bool SetWindowText(IntPtr h,string text);
 delegate bool EnumCallback(IntPtr h,IntPtr data);
 [DllImport("user32.dll")] static extern bool EnumWindows(EnumCallback callback,IntPtr data);
 [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h,System.Text.StringBuilder name,int size);
 public static IntPtr OwnedWindow(int process) {
  IntPtr result=IntPtr.Zero;
  EnumWindows(delegate(IntPtr h,IntPtr data) {
   uint id;GetWindowThreadProcessId(h,out id);
   if(id!=(uint)process)return true;
   var name=new System.Text.StringBuilder(64);GetClassName(h,name,64);
   if(!name.ToString().StartsWith("SDL",StringComparison.Ordinal))return true;
   result=h;return false;
  },IntPtr.Zero);
  return result;
 }
 public static void Lock(IntPtr h) {
  int style=GetWindowLong(h,-16);
  int fixedStyle=style & ~(0x40000|0x10000);
  if(fixedStyle==style) return;
  Rect r; if(!GetClientRect(h,out r)) return;
  AdjustWindowRectEx(ref r,fixedStyle,false,GetWindowLong(h,-20));
  SetWindowLong(h,-16,fixedStyle);
  SetWindowPos(h,IntPtr.Zero,0,0,r.r-r.l,r.b-r.t,0x36);
 }
}
"@
 $namedWindow=[IntPtr]::Zero
 for($i=0;$i -lt 120 -and -not $proc.HasExited;$i++){
  $proc.Refresh()
  $ownedWindow=[WindowFrameV5]::OwnedWindow($proc.Id)
  if((Test-Path "$out/window-ready.txt") -and $ownedWindow -ne [IntPtr]::Zero){
   [WindowFrameV5]::Lock($ownedWindow)
   if([WindowFrameV5]::SetWindowText($ownedWindow,$gameTitle)){$namedWindow=$ownedWindow}
   break
  }
  Start-Sleep -Milliseconds 75
 }
}
if($Mode -eq 'pointerAudit' -and (Test-Path -LiteralPath "$base/tools/pointer_driver.py")){
 $driver=Start-Process python -ArgumentList @(('"' + $base + '/tools/pointer_driver.py"'),$proc.Id,('"'+$out+'"')) -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/pointer-driver.log" -RedirectStandardError "$out/pointer-stderr.log"
}
$recorder=$null
if($Mode -in 'combatFilm','filmFinal','worldFilm','reviewFilm' -and (Test-Path "$base/tools/ProcessAudio.exe")){
 $recorder=Start-Process "$base/tools/ProcessAudio.exe" -ArgumentList @($proc.Id,('"'+$out+'/loopback.pcm"'),('"'+$out+'/loopback-clock.csv"')) -WindowStyle Hidden -PassThru -RedirectStandardError "$out/loopback-error.log"
}
if($Mode -in $playModes){
 while(!$proc.WaitForExit(750)){
  $proc.Refresh()
  $ownedWindow=[WindowFrameV5]::OwnedWindow($proc.Id)
  if($ownedWindow -ne [IntPtr]::Zero){
   [WindowFrameV5]::Lock($ownedWindow)
   if($ownedWindow -ne $namedWindow -and [WindowFrameV5]::SetWindowText($ownedWindow,$gameTitle)){$namedWindow=$ownedWindow}
  }
 }
}else{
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
