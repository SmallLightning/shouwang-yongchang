param([switch]$Probe,[switch]$BoatDialogue,[switch]$ChapterBridge)
$ErrorActionPreference='Stop'
if (Get-Process -Name Dora -ErrorAction SilentlyContinue) { throw 'Close the current Dora window before running the scene dressing audit.' }
$game=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$repo=(Resolve-Path -LiteralPath (Join-Path $game '../../../..')).Path
$engine=if ($env:DORA_SSR_HOME) { $env:DORA_SSR_HOME } else { 'C:/Daily_Software/Dora SSR' }
$tag=[guid]::NewGuid().ToString('N').Substring(0,12)
$runtime=Join-Path $env:TEMP "yc-dressing-$tag"
$out=Join-Path $env:PUBLIC "Documents/yc-scene-dressing-$tag"
foreach ($dir in $out,"$runtime/Script","$runtime/Font") { [IO.Directory]::CreateDirectory($dir) | Out-Null }
foreach ($name in 'Dora.exe','gamecontrollerdb.txt','Font/sarasa-mono-sc-regular.ttf') {
 try { New-Item -ItemType HardLink -Path "$runtime/$name" -Target "$engine/$name" -ErrorAction Stop | Out-Null }
 catch { Copy-Item -LiteralPath "$engine/$name" -Destination "$runtime/$name" -ErrorAction Stop }
}
$paths=@(
 if ($BoatDialogue -and $env:YC_BOAT_DIALOGUE_BASELINE) {
  (Resolve-Path -LiteralPath $env:YC_BOAT_DIALOGUE_BASELINE).Path
 }
 $game
 foreach ($path in (Get-Content -Raw -Encoding UTF8 -LiteralPath "$game/RuntimePaths.json" | ConvertFrom-Json)) {
    [IO.Path]::GetFullPath((Join-Path $game $path))
 }
 (Join-Path $repo 'assets/characters/gu_suchuan_rig_v2')
 $repo
 "$engine/Script/Lib"
 $engine
)
$luaPaths=($paths | ForEach-Object { '[=['+$_.Replace('\','/')+']=]' }) -join ','
$luaOut=$out.Replace('\','/')
$probeFlag=$Probe.IsPresent.ToString().ToLower()
$audit=if ($ChapterBridge) { "ChapterBridgeReview" } elseif ($BoatDialogue) { "BoatDialogueReview" } else { "SceneDressingReview" }
$code=@"
local D=require('Dora')
D.Content.searchPaths={$luaPaths}
D.thread(function()
 local ok,why=xpcall(function() require('$audit')([=[$luaOut]=],$probeFlag) end,debug.traceback)
 D.Content:save([=[$luaOut/result.txt]=],ok and 'PASS' or tostring(why))
 D.App:shutdown()
end)
"@
[IO.File]::WriteAllText("$runtime/Script/init.lua",$code,[Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText("$runtime/dora-game-id",'010011aa010011aa0100dc0100ed01')
$child=Start-Process -FilePath "$runtime/Dora.exe" -WorkingDirectory $runtime -WindowStyle Hidden -PassThru -RedirectStandardOutput "$out/engine.txt" -RedirectStandardError "$out/stderr.txt"
Write-Output $out
if (!$child.WaitForExit(240000)) { $child.Kill(); throw 'Dora scene dressing audit timed out.' }
$result=Get-Content -LiteralPath "$out/result.txt" -Raw
if ($result -ne 'PASS') { throw $result }
Get-Content -LiteralPath "$out/checks.txt"
