param([string]$HostRoot,[string]$Stage,[string]$Evidence)
$ErrorActionPreference='Stop'
foreach($path in @($HostRoot,$Stage,$Evidence)){
 if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($path)) -ne 'D:\'){throw 'Use D paths'}
}
$boot="$HostRoot/Script/init.lua"
$expected='98CAC1E1A5BBE5EFE116AF0424AC0DED33B976E0E45931BB5980522DAE3A0C83'
if((Get-Process -Name Dora -ErrorAction SilentlyContinue) -or (Get-FileHash -LiteralPath $boot).Hash -ne $expected){throw 'Dora host in use'}
$j=Get-Item -LiteralPath 'C:/Users/Administrator/AppData/Roaming/IppClub/DoraGame-ee3cf73c06e4d1999fefbd2f33c85e19'
$target='D:\CodexData\cache\dora-yongchang-b-runtime-v01'
if($j.LinkType -ne 'Junction' -or $j.Target -ne $target){throw 'Unexpected cache'}
$env:APPDATA=$target
$env:LOCALAPPDATA=$target
$env:TEMP='D:/CodexData/tmp'
$env:TMP=$env:TEMP
$scene=[IO.File]::ReadAllText("$Evidence/command-probe.lua").Replace('__STAGE__',$Stage.Replace('\','/'))
[IO.File]::WriteAllText("$Stage/scene.lua",$scene,[Text.UTF8Encoding]::new($false))
$bak=[IO.File]::ReadAllBytes($boot)
$p=$null
try {
 Copy-Item -LiteralPath "$Stage/scene.lua" -Destination $boot -Force
 $p=Start-Process "$HostRoot/Dora.exe" -WorkingDirectory $HostRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Evidence/DORA_COMMAND.txt" -RedirectStandardError "$Evidence/DORA_STDERR.txt"
 if(!$p.WaitForExit(55000)){throw 'Dora capture timeout'}
} finally {
 if($p -and !$p.HasExited){Stop-Process -Id $p.Id}
 [IO.File]::WriteAllBytes($boot,$bak)
}
if(!(Select-String -LiteralPath "$Evidence/DORA_COMMAND.txt" -Pattern '\[YCS10\] DONE 16' -Quiet)){
 Get-Content "$Evidence/DORA_COMMAND.txt" -Tail 10
 throw 'Incomplete capture'
}
$null=New-Item -ItemType Directory -Path "$Evidence/frames"
Get-ChildItem -LiteralPath $Stage -Filter '*.png' | Copy-Item -Destination "$Evidence/frames"
if((Get-ChildItem -LiteralPath "$Evidence/frames" -Filter '*.png').Count -ne 16){throw 'Frame count'}
