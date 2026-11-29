param([ValidateSet('campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','v3Before','v3FHD','v3QHD','v3Film','v6B2','v6B1','v6Static','v6Polish','v6Rules','v6Crowd','v6Wide','v6Probe','v6Water','v6WaterFilm','v6QHD','v6Film','v5BeforeModal','v5Dense','v5Second','v5Checks','v5Geometry','v5ArchiveCheck','v5Dispatch','v5Details','v5Film','v5QHD','v5Perf','v5Load','v4SiegeFHD','v4SiegeQHD','v4UiProbe','v4WarmProbe','v4Probe','v4FHD','v4QHD','v4Film','v4Perf','v3Rules','v2Pointer','v2Motion','v2SiegeHD','v2SiegeFHD','v2SiegeQHD','v2Extra','v2HomeLoad','v2Test','v2HD','v2FHD','v2QHD','v2Film','endingReview','siegeBench','entrySmoke','worldChecks','journey','reload','paceTiming','paceFinal','routeHD','filmFinal','inputLive','checks','combatAudit','combatFilm','worldFilm','rulesAudit','entryAudit','cueAudit','reviewContactFHD','reviewContactQHD','reviewHD','reviewFHD','reviewQHD','reviewFilm','settingsAudit','pointerAudit','angleAudit','dayHD','dayFHD','dayQHD','typeHD','typeFHD','typeQHD','soundAudit','campaignTest','continueTest','chapterUITest')][string]$Mode='campaign',[switch]$InputCheck,[ValidateSet(1280,1600,1920,2560)][int]$Width=1600)
$ErrorActionPreference='Stop'
$active=@(Get-Process -Name Dora -ErrorAction SilentlyContinue)
if($active | Where-Object { $_.Path -like ("$PSScriptRoot\_runtime\*") }){throw 'This chapter candidate is already running.'}
if($active -and $Mode -in 'campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','play'){throw 'Close the current Dora game with F10 before opening the chapter.'}
$portable=Test-Path -LiteralPath (Join-Path $PSScriptRoot 'playdata/asset-manifest.csv')
if(!$portable){
$r1=Split-Path $PSScriptRoot -Parent
$r2=Join-Path $r1 'r2'
$parent=Split-Path $r1 -Parent
$prior=Join-Path (Split-Path $parent -Parent) 'YC-012A'
$audio=Join-Path (Split-Path $parent -Parent) 'YC-AUDIO-001A'
}
$base=$PSScriptRoot
$engine=if($env:DORA_SSR_HOME){$env:DORA_SSR_HOME}elseif(Test-Path (Join-Path $PSScriptRoot 'DoraSSR/Dora.exe')){Join-Path $PSScriptRoot 'DoraSSR'}else{'C:\Daily_Software\Dora SSR'}
$engineLua=$engine.Replace('\','/')
$runId=$Mode+'-'+[guid]::NewGuid().ToString('N').Substring(0,8)
$cache=Join-Path $base ('_runtime/'+$Mode)
$out=Join-Path $base ('evidence/'+$runId)
foreach($dir in $out,$cache,"$cache/Font","$cache/Script"){[IO.Directory]::CreateDirectory($dir)|Out-Null}
if($Mode -in 'v5Film','v5ArchiveCheck'){
 # Check free space before starting the lossless capture spool.
 if ((Get-PSDrive -Name C).Free -lt 2147483648){throw 'Native capture needs 2 GiB of working space.'}
}
foreach($file in 'Dora.exe','Font/sarasa-mono-sc-regular.ttf','gamecontrollerdb.txt'){
 if(!(Test-Path "$cache/$file")){
  try { New-Item -ItemType HardLink -Path "$cache/$file" -Target "$engine/$file" -ErrorAction Stop | Out-Null }
  catch { Copy-Item -LiteralPath "$engine/$file" -Destination "$cache/$file" -ErrorAction Stop }
 }
}
$drive=@('U:','V:','T:','Y:','X:')|Where-Object {!(Test-Path ($_+'\'))}|Select-Object -First 1
if(!$drive){throw 'No unused ASCII drive for native captures'}
subst $drive $base
if($LASTEXITCODE){throw 'subst failed'}
try{
 if($portable){$lookup="'$drive/','$drive/playdata/'"}else{
 $lookup=if($Mode -eq 'paceOld'){"[[$r1]],[[$parent]],[[$prior]],'$drive/'"}else{"'$drive/',[[$r1/full_campaign_v4]],[[$r1/full_campaign_v3]],[[$r1/full_campaign_v2]],[[$r1/full_campaign]],[[$r1/r8]],[[$r1/r7]],[[$r1/r6]],[[$r1/r5]],[[$r1/r4]],[[$r1/r3]],[[$r2]],[[$audio]],[[$r1]],[[$parent]],[[$prior]],[[$(Join-Path (Split-Path (Split-Path $prior -Parent) -Parent) 'assets/ui/portraits')]], [[$(Join-Path (Split-Path (Split-Path $prior -Parent) -Parent) 'assets/ui/icons')]], [[$(Join-Path (Split-Path (Split-Path $prior -Parent) -Parent) 'assets/ui/illustrations')]]"}
 $assetAudio=Join-Path (Split-Path (Split-Path $prior -Parent) -Parent) 'assets/audio'
 if(Test-Path -LiteralPath $assetAudio){$lookup+=", [[$assetAudio]]"}
 if($Mode -eq 'v3Before'){
  # Resolve every game module against the original stack; V3 supplies only the review driver.
  $lookup=$lookup.Substring(("'$drive/',").Length)+",'$drive/'"
 }
 function Get-CandidateDigest([string]$path){
  $stream=[IO.File]::OpenRead($path)
  $algorithm=[Security.Cryptography.SHA256]::Create()
  try {return [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-','')}
  finally {$algorithm.Dispose();$stream.Dispose()}
 }
 $rigFolder=Join-Path (Split-Path (Split-Path $prior -Parent) -Parent) 'assets/characters/gu_suchuan_rig_v2'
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
 $dm="return {width=$($screen.Bounds.Width),height=$($screen.Bounds.Height),workWidth=$($screen.WorkingArea.Width),workHeight=$($screen.WorkingArea.Height)}"
 [IO.File]::WriteAllText("$cache/Script/DesktopMetrics.lua",$dm)
 [IO.File]::WriteAllText("$cache/Script/LaunchOptions.lua",("return {width=$Width,input="+($InputCheck.IsPresent.ToString().ToLower())+"}"))
 $boot=@"
local D=require('Dora')
D.Content.searchPaths={[[$cache/Script]],$lookup,[[$engineLua/Script/Lib]],[[$engineLua]]}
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
 elseif mode=='v6B2' then require('WorldStepTwoReview')(path)
 elseif mode=='v6B1' then require('BattleStepOneReview')(path)
 elseif mode=='v6Static' then require('DenseReview')(path,true,false,true)
 elseif mode=='v6Polish' then require('PolishReview')(path)
 elseif mode=='v6Rules' then local rows={};require('V6Rules').check(function(s) rows[#rows+1]=s;D.Content:save(path..'/rules.txt',table.concat(rows,'\n')) end)
 elseif mode=='v6Crowd' then require('DenseReview')(path,true,true)
 elseif mode=='v6Wide' then require('DenseReview')(path,true)
 elseif mode:match('^v6') then require('V6Review')(mode,path)
 elseif mode:match('^v5') then require('V5Review')(mode,path,'$drive/')
 elseif mode:match('^v4') then require('V4Review')(mode,path)
 elseif mode:match('^v3') then require('V3Review')(mode,path,'$drive/')
 elseif mode:match('^v2Siege') then require('SiegeReview')(mode,path)
 elseif mode=='v2Motion' then require('V2Motion')(path)
 elseif mode=='v2Extra' then require('V2Extra')(path)
 elseif mode=='v2HomeLoad' then
  local c=require('CamCampaign').new(function()end,'$drive/home-acceptance.sav')
  assert(c.g:restore());local s=c.g.story;assert(s.optional.atHome and s.estate.cell1==1 and s.estate.rot1==1)
  D.Content:save(path..'/readback.log',('home furniture=%d rotation=%d coins=%d garden=%d'):format(s.estate.cell1,s.estate.rot1,s.estate.coins,s.estate.plot2))
  c:close()
 elseif mode:match('^v2') then require('V2Test')(mode,path,'$drive/')
 elseif mode=='endingReview' then require('EndingReview')(path,'$drive/')
 elseif mode=='siegeBench' then require('SiegeBenchmark')(path)
 elseif mode=='entrySmoke' then
  local results={}
  for _,entry in ipairs({'campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','battle'}) do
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
 [IO.File]::WriteAllText("$cache/dora-game-id","010011aa010011aa010011aa0100cc16")
 $style=if($Mode -in 'play','campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle','inputLive','pointerAudit','v2Pointer'){'Normal'}else{'Hidden'}
 $packer=$null
 if($Mode -in 'v5Film','v5ArchiveCheck'){
  $packer=Start-Process python -ArgumentList @('-B',('"'+$base+'/pack_capture.py"'),('"'+$out+'"'),'--watch') -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/archive.log" -RedirectStandardError "$out/archive-error.log"
 }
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
  for($i=0;$i -lt 120 -and -not $proc.HasExited;$i++){
   $proc.Refresh()
   $ownedWindow=[WindowFrameV5]::OwnedWindow($proc.Id)
   if((Test-Path "$out/window-ready.txt") -and $ownedWindow -ne [IntPtr]::Zero){[WindowFrameV5]::Lock($ownedWindow);break}
   Start-Sleep -Milliseconds 75
  }
 }
 if($Mode -in 'pointerAudit','v2Pointer'){
  $driver=Start-Process python -ArgumentList @(('"' + $r1 + '/r7/pointer_driver.py"'),$proc.Id,('"'+$out+'"')) -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/pointer-driver.log" -RedirectStandardError "$out/pointer-stderr.log"
 }
 $recorder=$null
 if($Mode -in 'combatFilm','filmFinal','worldFilm','reviewFilm','v2Film','v3Film','v4Film' -and (Test-Path "$r1/r3/ProcessAudio.exe")){
  $recorder=Start-Process "$r1/r3/ProcessAudio.exe" -ArgumentList @($proc.Id,('"'+$out+'/loopback.pcm"'),('"'+$out+'/loopback-clock.csv"')) -WindowStyle Hidden -PassThru -RedirectStandardError "$out/loopback-error.log"
 }
 if($Mode -in 'play','campaign','homestead','chapter1','chapter2','chapter3','chapter4','epilogue','chapter','battle'){
  while(!$proc.WaitForExit(750)){
   $proc.Refresh()
   $ownedWindow=[WindowFrameV5]::OwnedWindow($proc.Id)
   if($ownedWindow -ne [IntPtr]::Zero){[WindowFrameV5]::Lock($ownedWindow)}
  }
 }else{
  $sw=[Diagnostics.Stopwatch]::StartNew()
  $memory=[Collections.Generic.List[string]]::new()
  $memory.Add('seconds,working_bytes,private_bytes')
  while(!$proc.WaitForExit(500)){
   if($packer -and (($packer.HasExited -and $packer.ExitCode -ne 0) -or (Get-PSDrive -Name C).Free -lt 1073741824)){
    if(!$proc.HasExited){$proc.Kill()}
    [IO.File]::WriteAllText("$out/recording-stopped.flag","capture guard")
    throw 'Native capture stopped: archive worker or disk headroom.'
   }
   $proc.Refresh()
   if(!$proc.HasExited){$memory.Add(('{0},{1},{2}' -f $sw.Elapsed.TotalSeconds.ToString('F2',[cultureinfo]::InvariantCulture),$proc.WorkingSet64,$proc.PrivateMemorySize64))}
   if($sw.Elapsed.TotalSeconds -gt 1250){$proc.Kill();throw 'candidate test timed out'}
  }
  [IO.File]::WriteAllLines("$out/memory.csv",$memory)
 }
 if($packer){
  [IO.File]::WriteAllText("$out/recording-stopped.flag","engine exited")
  if(!$packer.WaitForExit(300000) -or $packer.ExitCode -ne 0){throw 'Capture archive incomplete'}
 }
 if($recorder){[void]$recorder.WaitForExit(5000)}
 $proc.Refresh()
 $ok=Get-Content "$out/result.log" -Raw
 "$runId $ok"
 if(!$ok.StartsWith('true')){throw 'native run failed'}
}finally{subst $drive /D}
