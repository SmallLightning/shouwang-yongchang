param([string]$Repository,[string]$Work,[string]$HostRoot)
$ErrorActionPreference='Stop'
if ([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\') { throw 'Work must be on D:' }
$stage="$HostRoot/SmokeAssets/sol004-formation-validation-v01"
$inputRoot="$HostRoot/SmokeAssets/b-flag-formation-v01-r2"
$asset="$Repository/asset_records/models/3D-SOL-004_v02"
$marks=Get-Content -LiteralPath "$asset/checks/LOCK_STRUCTURE.json" -Raw | ConvertFrom-Json
$flags=Get-Content -LiteralPath "$Repository/asset_records/models/3D-BAT-003_v01/formation-readability-v01/INPUTS.json" -Raw | ConvertFrom-Json
$boot="$HostRoot/Script/init.lua"
$bootHash='98CAC1E1A5BBE5EFE116AF0424AC0DED33B976E0E45931BB5980522DAE3A0C83'
if ((Get-Process Dora -ErrorAction SilentlyContinue) -or (Get-FileHash -LiteralPath $boot).Hash -ne $bootHash -or (Test-Path -LiteralPath $stage)) { throw 'Dora host or stage in use' }
$cache='D:\CodexData\cache\dora-yongchang-b-runtime-v01'
$j=Get-Item -LiteralPath 'C:/Users/Administrator/AppData/Roaming/IppClub/DoraGame-ee3cf73c06e4d1999fefbd2f33c85e19'
if ($j.LinkType -ne 'Junction' -or $j.Target -ne $cache) { throw 'Unexpected cache path' }
$env:APPDATA=$env:LOCALAPPDATA=$cache
$env:TEMP=$env:TMP='D:/CodexData/tmp'

$files=[ordered]@{
  'ground'=@("$inputRoot/ground.glb",$flags.ground_sha256)
  'squad'=@("$inputRoot/squad.glb",$flags.flags.squad.sha256)
  'other-blue'=@("$inputRoot/3D-SOL-001.glb",$flags.actors.'3D-SOL-001'.sha256)
  'other-brown'=@("$inputRoot/3D-ENM-001.glb",$flags.actors.'3D-ENM-001'.sha256)
  'blue-tab'=@("$asset/002-R-tab/assembly/character.glb",$marks.'002-R-tab'.runtime)
  'blue-attached'=@("$asset/002-R-attached/assembly/character.glb",$marks.'002-R-attached'.runtime)
  'brown-tab'=@("$asset/003-R-tab/assembly/character.glb",$marks.'003-R-tab'.runtime)
  'brown-attached'=@("$asset/003-R-attached/assembly/character.glb",$marks.'003-R-attached'.runtime)
}
foreach ($inputFile in $files.Values) {
 if ((Get-FileHash -LiteralPath $inputFile[0]).Hash -ne $inputFile[1]) { throw "Input does not match recorded digest $($inputFile[0])" }
}
$null=New-Item -ItemType Directory -Path $stage
foreach ($name in $files.Keys) { Copy-Item -LiteralPath $files[$name][0] -Destination "$stage/$name.glb" }
$metadata=[ordered]@{dora_sha256=(Get-FileHash -LiteralPath "$HostRoot/Dora.exe").Hash.ToLowerInvariant();source_flag_commit=$flags.published_head;inputs=$files}
[IO.File]::WriteAllText("$Work/INPUTS.json",($metadata | ConvertTo-Json -Depth 4),[Text.UTF8Encoding]::new($false))
$backup=[IO.File]::ReadAllBytes($boot)
$process=$null
try {
 Copy-Item -LiteralPath "$Work/scene.lua" -Destination $boot -Force
 $process=Start-Process "$HostRoot/Dora.exe" -WorkingDirectory $HostRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Work/DORA_STDOUT.txt" -RedirectStandardError "$Work/DORA_STDERR.txt"
 if (!$process.WaitForExit(150000)) { throw 'Dora capture timeout' }
} finally {
 if ($process -and !$process.HasExited) { Stop-Process -Id $process.Id }
 [IO.File]::WriteAllBytes($boot,$backup)
}
if ((Get-FileHash -LiteralPath $boot).Hash -ne $bootHash) { throw 'Host entry restore failed' }
if (!(Select-String -LiteralPath "$Work/DORA_STDOUT.txt" -Pattern '\[CAPTAIN\] DONE 120' -Quiet)) { Get-Content "$Work/DORA_STDOUT.txt" -Tail 24; Get-Content "$Work/DORA_STDERR.txt" -Tail 12; throw 'Incomplete capture' }
$null=New-Item -ItemType Directory -Path "$Work/frames"
Get-ChildItem -LiteralPath $stage -Filter '*.png' | Copy-Item -Destination "$Work/frames"
if ((Get-ChildItem "$Work/frames" -Filter '*.png').Count -ne 120) { throw 'Incorrect frame count' }
