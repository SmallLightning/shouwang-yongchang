param([string]$HostRoot,[string]$Stage,[string]$Evidence,[string]$Source,[int]$Width,[int]$Height)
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
$scene=[IO.File]::ReadAllText("$Source/full-command.lua").Replace('__STAGE__',$Stage.Replace('\','/')).Replace('__WIDTH__', [string]$Width).Replace('__HEIGHT__', [string]$Height)
[IO.File]::WriteAllText("$Stage/scene.lua",$scene,[Text.UTF8Encoding]::new($false))
$null=New-Item -ItemType Directory -Path "$Stage/capture"
$bak=[IO.File]::ReadAllBytes($boot)
$p=$null
try {
 Copy-Item -LiteralPath "$Stage/scene.lua" -Destination $boot -Force
 $p=Start-Process "$HostRoot/Dora.exe" -WorkingDirectory $HostRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$Evidence/DORA_FULL.txt" -RedirectStandardError "$Evidence/DORA_STDERR.txt"
 if(!$p.WaitForExit(36000)){
  Get-Content "$Evidence/DORA_FULL.txt" -Tail 12
  throw 'Dora capture timeout'
 }
} finally {
 if($p -and !$p.HasExited){Stop-Process -Id $p.Id}
 [IO.File]::WriteAllBytes($boot,$bak)
}
if(!(Select-String -LiteralPath "$Evidence/DORA_FULL.txt" -Pattern '\[YCFULL\] DONE 8' -Quiet)){
 Get-Content "$Evidence/DORA_FULL.txt" -Tail 12
 throw 'Incomplete capture'
}
$null=New-Item -ItemType Directory -Path @("$Evidence/full","$Evidence/world")
Get-ChildItem -LiteralPath "$Stage/capture" -Filter '*.png' | Copy-Item -Destination "$Evidence/world"
Get-ChildItem -LiteralPath "$Stage/capture" -Filter '*.tga' | Copy-Item -Destination "$Evidence/full"
if((Get-ChildItem -LiteralPath "$Evidence/world" -Filter '*.png').Count -ne 8){throw 'Frame count'}
