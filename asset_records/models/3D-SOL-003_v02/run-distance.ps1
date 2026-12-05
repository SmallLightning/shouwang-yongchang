param([string]$Repo,[string]$Work,[string]$HostRoot,[string]$Py,[string]$StageName='sol003-sleeve-v02-distance-a')
$ErrorActionPreference='Stop'
if($StageName -notmatch '^[A-Za-z0-9-]+$'){throw 'Invalid stage'}
$boot="$HostRoot/Script/init.lua";$expected='98CAC1E1A5BBE5EFE116AF0424AC0DED33B976E0E45931BB5980522DAE3A0C83'
if((Get-Process -Name Dora -ErrorAction SilentlyContinue) -or (Get-FileHash $boot).Hash -ne $expected){throw 'Host in use'}
$stage="$HostRoot/SmokeAssets/$StageName";if(Test-Path $stage){throw 'stage exists'}
$junction=Get-Item -LiteralPath 'C:/Users/Administrator/AppData/Roaming/IppClub/DoraGame-ee3cf73c06e4d1999fefbd2f33c85e19'
$target='D:\CodexData\cache\dora-yongchang-b-runtime-v01'
if($junction.LinkType -ne 'Junction' -or $junction.Target -ne $target){throw 'Invalid Dora route'}
$env:APPDATA=$target;$env:LOCALAPPDATA=$target;$env:TMP='D:/CodexData/tmp';$env:TEMP=$env:TMP
New-Item -ItemType Directory -Force "$Work/distance/frames"|Out-Null
& $Py "$Work/prepare-distance.py" $Repo $Work $HostRoot $StageName
if($LASTEXITCODE){throw 'stage preparation failed'}
$bak=[IO.File]::ReadAllBytes($boot);$proc=$null
try{
Copy-Item "$Work/distance/equipped-sleeve.lua" $boot -Force
$proc=Start-Process "$HostRoot/Dora.exe" -WorkingDirectory $HostRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Work/distance/DORA_STDOUT.txt" -RedirectStandardError "$Work/distance/DORA_STDERR.txt"
if(!$proc.WaitForExit(35000)){throw 'Dora timeout'}
}finally{if($proc -and !$proc.HasExited){Stop-Process -Id $proc.Id}; [IO.File]::WriteAllBytes($boot,$bak)}
if(!(Select-String -LiteralPath "$Work/distance/DORA_STDOUT.txt" -Pattern 'DONE 16' -Quiet)){ Get-Content "$Work/distance/DORA_STDOUT.txt" -Tail 16;throw 'incomplete capture'}
Get-ChildItem "$stage/*.png" |Copy-Item -Destination "$Work/distance/frames";if((Get-ChildItem "$Work/distance/frames/*.png").Count -ne 16){throw 'frame count'}

