param([Parameter(Mandatory=$true)][string]$Repo,[Parameter(Mandatory=$true)][string]$Python,[Parameter(Mandatory=$true)][string]$Dest)
$ErrorActionPreference='Stop'
$here=$PSScriptRoot
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Dest)) -ne 'D:\'){throw 'Use a D-drive scratch directory'}
if(Test-Path -LiteralPath $Dest){throw 'Use a fresh path to protect previous results'}
$env:TEMP='D:\CodexData\tmp';$env:TMP=$env:TEMP;$env:PYTHONDONTWRITEBYTECODE='1';$env:PYTHONPATH='D:\CodexToolchains\python-libs\yongchang-r1-cp312'
$null=New-Item -ItemType Directory -Path $Dest
$prev=Join-Path $Repo 'asset_records/models/3D-SOL-001_v32'
$old="$prev/3D-SOL-001_v32_NEUTRAL_EDITABLE.bbmodel"
$peak="$prev/3D-SOL-001_v32_PEAK_EDITABLE.bbmodel"
function runpy([string[]]$a){& $Python @a;if($LASTEXITCODE){throw "Failed $($a[0])"}}
runpy @("$here/build-fringe.py",$old,$peak,"$Dest/fringe-NEUTRAL.bbmodel","$Dest/fringe-PEAK.bbmodel","$Dest/FRINGE_PLAN.json")
foreach($t in 'NEUTRAL','PEAK'){
 runpy @("$here/apply-crown.py","$Dest/fringe-$t.bbmodel","$Dest/scalp-$t.bbmodel")
 runpy @("$here/build-rear.py","$Dest/scalp-$t.bbmodel","$Dest/shape-$t.bbmodel","$Dest/rear-$t.json",$old)
 runpy @("$here/apply-root-color.py","$Dest/shape-$t.bbmodel","$Dest/final-$t.bbmodel",$old,"$Dest/root-color-$t.json")
 if((Get-FileHash -LiteralPath "$Dest/final-$t.bbmodel").Hash -ne (Get-FileHash -LiteralPath "$here/3D-SOL-001_v33_${t}_EDITABLE.bbmodel").Hash){throw "Editable endpoint differs: $t"}
}
runpy @("$here/assemble-fringe-motion.py",$Repo,"$here/3D-SOL-001_v33_NEUTRAL_BLOCKBENCH_NATIVE.glb","$here/3D-SOL-001_v33_PEAK_BLOCKBENCH_NATIVE.glb","$prev/3D-SOL-001_v32_EYES_DORA.glb","$Dest/assembled.glb","$Dest/export.json")
runpy @("$Repo/asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-deep-fold-v25/add-morph-reset.py",$Repo,"$Dest/assembled.glb","$Dest/final.glb","$Dest/reset.json")
if((Get-FileHash -LiteralPath "$Dest/final.glb").Hash -ne (Get-FileHash -LiteralPath "$here/3D-SOL-001_v33_FRINGE_DORA.glb").Hash){throw 'Runtime rebuild differs'}
'Both editable sources and the gameplay-preview GLB rebuilt byte-for-byte.'

