param([string]$Repo,[string]$Work,[string]$HostRoot,[string]$Py,[string]$StageName,[string]$Base,[string]$Pose,[string]$Cloth,[string]$Both,[string]$BaseClip='Idle',[string]$PoseClip='ModerateIdleDraft',[string]$Pants)
$ErrorActionPreference='Stop'
if($StageName -notmatch '^sol003-[a-zA-Z0-9-]+$' -or [IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\'){throw 'Bad paths'}
$boot="$HostRoot/Script/init.lua";$expected='98CAC1E1A5BBE5EFE116AF0424AC0DED33B976E0E45931BB5980522DAE3A0C83'
if((Get-Process -Name Dora -ErrorAction SilentlyContinue) -or (Get-FileHash -LiteralPath $boot).Hash -ne $expected){throw 'Dora host in use'}
$stage="$HostRoot/SmokeAssets/$StageName";if(Test-Path -LiteralPath $stage){throw 'Use a fresh stage'}
$j=Get-Item -LiteralPath 'C:/Users/Administrator/AppData/Roaming/IppClub/DoraGame-ee3cf73c06e4d1999fefbd2f33c85e19'
$target='D:\CodexData\cache\dora-yongchang-b-runtime-v01';if($j.LinkType -ne 'Junction' -or $j.Target -ne $target){throw 'Unexpected cache path'}
$env:APPDATA=$target;$env:LOCALAPPDATA=$target;$env:TEMP='D:/CodexData/tmp';$env:TMP=$env:TEMP
& $Py "$Work/prepare-scene.py" $Repo $Work $HostRoot $StageName $Base $Pose $Cloth $Both $BaseClip $PoseClip $Pants
if($LASTEXITCODE){throw 'Stage prepare'}
$bak=[IO.File]::ReadAllBytes($boot);$p=$null
try{
 Copy-Item -LiteralPath "$Work/scene.lua" -Destination $boot -Force
 $p=Start-Process "$HostRoot/Dora.exe" -WorkingDirectory $HostRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Work/DORA_STDOUT.txt" -RedirectStandardError "$Work/DORA_STDERR.txt"
 if(!$p.WaitForExit(68000)){throw 'Dora capture timeout'}
}finally{if($p -and !$p.HasExited){Stop-Process -Id $p.Id};[IO.File]::WriteAllBytes($boot,$bak)}
if(!(Select-String -LiteralPath "$Work/DORA_STDOUT.txt" -Pattern '\[STANCE\] DONE 14' -Quiet)){Get-Content -LiteralPath "$Work/DORA_STDOUT.txt" -Tail 16;throw 'Incomplete capture'}
$null=New-Item -ItemType Directory -Path "$Work/frames" -Force
Get-ChildItem -LiteralPath $stage -Filter '*.png' |Copy-Item -Destination "$Work/frames"
if((Get-ChildItem -LiteralPath "$Work/frames" -Filter '*.png').Count -ne 14){throw 'Frame count'}

