
param(
 [Parameter(Mandatory)][string]$App,
 [Parameter(Mandatory)][string]$WorkingDirectory,
 [Parameter(Mandatory)][string]$Profile,
 [Parameter(Mandatory)][int]$Port
)
$ErrorActionPreference='Stop'
if(Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue){throw "Isolated Blockbench port $Port is busy"}
$env:APPDATA="$Profile/roaming"
$env:LOCALAPPDATA="$Profile/local"
$userData="$Profile/user-data"
$null=New-Item -ItemType Directory -Path $env:APPDATA,$env:LOCALAPPDATA,$userData -Force
$instance=Start-Process -FilePath $App -ArgumentList @("--user-data-dir=$userData","--remote-debugging-address=127.0.0.1","--remote-debugging-port=$Port","--disable-background-timer-throttling","--disable-renderer-backgrounding") -WorkingDirectory $WorkingDirectory -WindowStyle Hidden -RedirectStandardOutput "$WorkingDirectory/stdout.log" -RedirectStandardError "$WorkingDirectory/stderr.log" -PassThru
try{
 $p=$null
 for($i=0;$i -lt 25;$i++){
  try{$p=Invoke-RestMethod -Uri "http://127.0.0.1:$Port/json/list" -TimeoutSec 1;if($p){break}}catch{}
  if($instance.HasExited){break}
  Start-Sleep -Milliseconds 215
 }
 $listener=Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
 if(!$p -or !$listener -or $listener.LocalAddress -ne '127.0.0.1'){
    throw "Blockbench native console failed to launch on loopback"
 }
 [pscustomobject]@{Process=$instance;Address=$listener.LocalAddress}
}catch{
 if(!$instance.HasExited){Stop-Process -Id $instance.Id}
 throw
}

