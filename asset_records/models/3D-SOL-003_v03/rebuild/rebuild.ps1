param([string]$Repo,[string]$Work,[string]$Python,[string]$Blockbench,[int]$Port=19881)
$ErrorActionPreference='Stop'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\' -or (Test-Path -LiteralPath $Work)){throw 'A fresh D-drive directory is required'}
$env:TEMP='D:/CodexData/tmp';$env:TMP=$env:TEMP;$env:PYTHONDONTWRITEBYTECODE='1'
$kit=$PSScriptRoot;$cloth="$Work/outfit";$shoe="$Work/shoes";$posed="$Work/posed"
$null=New-Item -ItemType Directory -Path $cloth,"$posed/assembly" -Force
function runpy([string[]]$args2){& $Python @args2;if($LASTEXITCODE){throw "Failed: $($args2[0])"}}
runpy @("$kit/build-cloth.py",$Repo,$cloth)
runpy @("$kit/build-shoes-final.py",$Repo,$cloth,$shoe)
Copy-Item -LiteralPath "$shoe/assembly/atlas.png","$shoe/assembly/packing.json" -Destination "$posed/assembly"
runpy @("$kit/build-moderate-idle.py","$shoe/assembly/model.bbmodel","$posed/assembly/model.bbmodel","$posed/STANCE_PLAN.json")
& "$kit/export-wide.ps1" $Repo $posed $Blockbench $Port
runpy @("$kit/pack-wide.py",$Repo,$posed)
runpy @("$kit/source-check.py","$Repo/asset_records/models/3D-SOL-003_v02",$posed,"$Work/SOURCE_CHECK.json")
$archive=Split-Path -Parent $kit
foreach($n in 'model.bbmodel','atlas.png','packing.json','character.glb'){
 if((Get-FileHash -LiteralPath "$archive/assembly/$n").Hash -ne (Get-FileHash -LiteralPath "$posed/assembly/$n").Hash){throw "Rebuild differs $n"}
}
Write-Output 'Rebuilt model, atlas, packing and R1 GLB match archived bytes.'
