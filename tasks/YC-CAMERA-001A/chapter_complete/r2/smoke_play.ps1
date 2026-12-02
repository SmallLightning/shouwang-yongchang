$ErrorActionPreference='Stop'
$cache=Join-Path $PSScriptRoot '_runtime/chapter/Dora.exe'
if(Get-Process Dora -ErrorAction SilentlyContinue){throw 'Another Dora session is open'}
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class ChapterSmokeWindow {
 [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h,int m,IntPtr w,IntPtr l);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
}
"@
$before=@(Get-ChildItem "$PSScriptRoot/evidence" -Directory -Filter 'chapter-*').Name
$job=Start-Job -ArgumentList $PSScriptRoot -ScriptBlock {param($base);powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$base/run.ps1" chapter}
try{
 $clock=[diagnostics.stopwatch]::StartNew()
 do{
  Start-Sleep -Milliseconds 250
  $game=Get-Process Dora -ErrorAction SilentlyContinue|Where-Object {$_.Path -eq $cache -and $_.MainWindowHandle -ne [IntPtr]::Zero}|Select-Object -First 1
 }until($game -or $clock.Elapsed.TotalSeconds -gt 20)
 if(!$game){throw 'No isolated game window'}
 $folder=Get-ChildItem "$PSScriptRoot/evidence" -Directory -Filter 'chapter-*'|Where-Object {$_.Name -notin $before}|Select-Object -Last 1
 while($clock.Elapsed.TotalSeconds -lt 28 -and (!(Test-Path "$folder/chapter.log") -or !(Select-String -LiteralPath "$folder/chapter.log" -Pattern 'ACT-R2 registered' -Quiet))){Start-Sleep -Milliseconds 200}
 $game.Refresh()
 [ChapterSmokeWindow]::PostMessage($game.MainWindowHandle,256,[IntPtr]121,[IntPtr]4456449)|Out-Null
 Start-Sleep -Milliseconds 220
 [ChapterSmokeWindow]::PostMessage($game.MainWindowHandle,257,[IntPtr]121,[IntPtr](-1069285375))|Out-Null
 if(!$game.WaitForExit(3000)){
  $game.Refresh()
  [ChapterSmokeWindow]::PostMessage($game.MainWindowHandle,16,[IntPtr]::Zero,[IntPtr]::Zero)|Out-Null
 }
 Wait-Job $job -Timeout 10|Out-Null
 Receive-Job $job
}finally{
 if($game -and !$game.HasExited){$game.Refresh();if($game.Path -eq $cache){$game.CloseMainWindow()|Out-Null}}
 Remove-Job $job -Force
}