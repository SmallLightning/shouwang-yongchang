param([string]$HostRoot,[string]$Work,[string]$Base,[string]$Candidate,[string]$Ground)
$ErrorActionPreference='Stop'
$stage="$HostRoot/SmokeAssets/sol002-grounding-new-shoes-v05-fixed"
$boot="$HostRoot/Script/init.lua"
$default='98CAC1E1A5BBE5EFE116AF0424AC0DED33B976E0E45931BB5980522DAE3A0C83'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\'){throw 'D required'}
if((Test-Path $stage) -or (Get-Process -Name Dora -ErrorAction SilentlyContinue) -or (Get-FileHash -LiteralPath $boot).Hash -ne $default){throw 'Stage in use'}
$cache='D:\CodexData\cache\dora-yongchang-b-runtime-v01'
$j=Get-Item -LiteralPath 'C:/Users/Administrator/AppData/Roaming/IppClub/DoraGame-ee3cf73c06e4d1999fefbd2f33c85e19'
if($j.LinkType -ne 'Junction' -or $j.Target -ne $cache){throw 'Unexpected cache redirection'}
$env:APPDATA=$env:LOCALAPPDATA=$cache
$env:TEMP=$env:TMP='D:/CodexData/tmp'
$null=New-Item -ItemType Directory -Path $stage
$inputs=[ordered]@{'BASE.glb'=$Base;'POSE.glb'=$Candidate;'SYNC.glb'=$Candidate;'ground.glb'=$Ground;'profile.lua'="$Work/profile.lua"}
$hash=[ordered]@{}
foreach($name in $inputs.Keys) {
 $hash[$name]=(Get-FileHash -LiteralPath $inputs[$name]).Hash.ToLowerInvariant()
 Copy-Item -LiteralPath $inputs[$name] -Destination "$stage/$name"
 if((Get-FileHash -LiteralPath "$stage/$name").Hash.ToLowerInvariant() -ne $hash[$name]){throw "Input $name"}
}
[IO.File]::WriteAllText("$Work/DORA_INPUTS.json",($hash|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
$backup=[IO.File]::ReadAllBytes($boot)
$process=$null
try {
 Copy-Item -LiteralPath "$Work/scene.lua" -Destination $boot -Force
 $process=Start-Process "$HostRoot/Dora.exe" -WorkingDirectory $HostRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Work/DORA_STDOUT.txt" -RedirectStandardError "$Work/DORA_STDERR.txt"
 if(!$process.WaitForExit(65000)){throw 'Dora capture timed out'}
} finally {
 if($process -and !$process.HasExited){Stop-Process -Id $process.Id}
 [IO.File]::WriteAllBytes($boot,$backup)
}
if((Get-FileHash -LiteralPath $boot).Hash -ne $default){throw 'Dora entry not restored'}
if(!(Select-String -LiteralPath "$Work/DORA_STDOUT.txt" -Pattern '\[WALKFIT\] DONE \d+ 27' -Quiet)){
 Get-Content "$Work/DORA_STDOUT.txt" -Tail 12
 throw 'Incomplete capture'
}
$null=New-Item -ItemType Directory -Path "$Work/frames"
Get-ChildItem -LiteralPath $stage -Filter '*.png' | Copy-Item -Destination "$Work/frames"
