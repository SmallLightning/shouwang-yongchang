param([switch]$Restart)
$ErrorActionPreference='Stop'
$root=(Get-Item -LiteralPath (Join-Path $PSScriptRoot '..')).FullName
$project=(Get-Item -LiteralPath (Join-Path $root '../..')).FullName
$engine='C:\Daily_Software\Dora SSR'
$cache=Join-Path $root '_runtime/workspace-test'
$proof=Join-Path $PSScriptRoot ('test-data/'+[guid]::NewGuid().ToString('N'))
foreach($d in $cache,"$cache/Font","$cache/Script","$cache/Script/Dev","$cache/Script/Tools","$cache/userdata",$proof){[IO.Directory]::CreateDirectory($d)|Out-Null}
foreach($f in 'Script/Dev/icon_s.png','Dora.exe','gamecontrollerdb.txt','Font/sarasa-mono-sc-regular.ttf'){
 if(!(Test-Path -LiteralPath "$cache/$f")){New-Item -ItemType HardLink -Path "$cache/$f" -Value "$engine/$f"|Out-Null}
}
# Use forward-slash paths in Lua strings; the task path includes Chinese characters.
$r=$root.Replace('\','/');$p=$project.Replace('\','/');$dest=$proof.Replace('\','/');$lib=$engine.Replace('\','/')
$again=if($Restart){'true'}else{'false'}
$boot=@"
local D=require("Dora")
D.Content.writablePath="$($cache.Replace('\','/'))/userdata"
D.Content.searchPaths={"$lib/Script","$lib/Script/Lib","$lib","$r/workspace_delivery"}
D.thread(function()
 local ok,msg=xpcall(function() require("test_workspace")("$p","$r","$dest",$again) end,debug.traceback)
 D.Content:save("$dest/result.txt",tostring(ok).." "..tostring(msg))
 D.App.devMode=false;D.App:shutdown()
end)
"@
[IO.File]::WriteAllText("$cache/Script/init.lua",$boot,[Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText("$cache/dora-game-id","020b020b020b020b020b020b012ac092")
if(Test-Path 'S:\'){throw 'Test capture drive S: is occupied'}
subst S: $proof
if($LASTEXITCODE){throw 'Cannot map isolated capture folder'}
try {
$proc=Start-Process "$cache/Dora.exe" -WorkingDirectory $cache -WindowStyle Hidden -PassThru -RedirectStandardOutput "$proof/engine.txt" -RedirectStandardError "$proof/stderr.txt"
if(!$proc.WaitForExit(65000)){$proc.Kill();throw "isolated test timed out: $proof"}
$result=[IO.File]::ReadAllText("$proof/result.txt");"$proof $result"
if(!$result.StartsWith('true')){throw 'workspace test failed'}

} finally {subst S: /D}
