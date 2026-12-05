param([string]$HostRoot,[string]$Work,[string]$Manifest,[string]$Py,[string]$Name='sol005-reserve-yc012a-v01')
$ErrorActionPreference='Stop'
if($Name -notmatch '^sol005-[a-zA-Z0-9-]+$' -or [IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\'){throw 'Invalid staging paths'}
$stage="$HostRoot/SmokeAssets/$Name"
$boot="$HostRoot/Script/init.lua"
$expected='98CAC1E1A5BBE5EFE116AF0424AC0DED33B976E0E45931BB5980522DAE3A0C83'
if((Get-Process Dora -ErrorAction SilentlyContinue) -or (Get-FileHash -LiteralPath $boot).Hash -ne $expected){throw 'Dora host in use'}
$cache='D:\CodexData\cache\dora-yongchang-b-runtime-v01'
$j=Get-Item -LiteralPath 'C:/Users/Administrator/AppData/Roaming/IppClub/DoraGame-ee3cf73c06e4d1999fefbd2f33c85e19'
if($j.LinkType -ne 'Junction' -or $j.Target -ne $cache){throw 'Unexpected Dora cache redirect'}
$env:APPDATA=$env:LOCALAPPDATA=$cache
$env:TEMP=$env:TMP='D:/CodexData/tmp'
& $Py "$Work/prepare.py" "$HostRoot/SmokeAssets/yc012a-panel-v01" $stage $Work $Manifest
if($LASTEXITCODE){throw 'Input validation failed'}
$source='local RESERVE_STAGE=[['+[IO.Path]::GetFullPath($stage).Replace('\','/')+']]'+"`n"+[IO.File]::ReadAllText("$Work/reserve-probe.lua")
$backup=[IO.File]::ReadAllBytes($boot)
$process=$null
try {
 [IO.File]::WriteAllText($boot,$source,[Text.UTF8Encoding]::new($false))
 $process=Start-Process "$HostRoot/Dora.exe" -WorkingDirectory $HostRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Work/DORA_STDOUT.txt" -RedirectStandardError "$Work/DORA_STDERR.txt"
 if(!$process.WaitForExit(110000)){throw 'Capture timed out'}
} finally {
 if($process -and !$process.HasExited){Stop-Process -Id $process.Id}
 [IO.File]::WriteAllBytes($boot,$backup)
}
if((Get-FileHash -LiteralPath $boot).Hash -ne $expected){throw 'Host entry restoration failed'}
if(!(Select-String -LiteralPath "$Work/DORA_STDOUT.txt" -Pattern '\[RESERVE\] DONE 16' -Quiet)){
 Get-Content "$Work/DORA_STDOUT.txt" -Tail 20
 Get-Content "$Work/DORA_STDERR.txt" -Tail 10
 throw 'Incomplete game capture'
}
Copy-Item -LiteralPath "$stage/capture" -Destination "$Work/frames" -Recurse
