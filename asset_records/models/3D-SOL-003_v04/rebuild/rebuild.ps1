param([string]$Repo,[string]$Work,[string]$Python,[string]$Blockbench,[int]$Port=19890)
$ErrorActionPreference='Stop'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\' -or (Test-Path -LiteralPath $Work)){throw 'Use a fresh D-drive working directory'}
$env:TEMP='D:/CodexData/tmp';$env:TMP=$env:TEMP;$env:PYTHONDONTWRITEBYTECODE='1'
$kit=$PSScriptRoot;$v3="$Repo/asset_records/models/3D-SOL-003_v03";$old=Split-Path -Parent $kit
$null=New-Item -ItemType Directory -Path "$Work/sash","$Work/plan","$Work/optional/assembly" -Force
function py([string[]]$args2){& $Python @args2;if($LASTEXITCODE){throw "Failed $($args2[0])"}}
py @("$kit/build-sash.py",$Repo,"$Work/sash")
py @("$kit/plan-edge-fit.py",$Repo,$v3,"$Work/plan")
& "$kit/build-and-export.ps1" $Repo "$Work/standard" "$Work/sash/modules/sol003_outfit/4" "$Work/plan/CUT_PLAN.json" $kit none $Python $Blockbench $Port
Copy-Item -LiteralPath "$Work/standard/assembly/atlas.png","$Work/standard/assembly/packing.json" -Destination "$Work/optional/assembly"
py @("$kit/apply-fold.py","$Work/standard/assembly/model.bbmodel","$Work/optional/assembly/model.bbmodel")
& "$v3/rebuild/export-wide.ps1" $Repo "$Work/optional" $Blockbench ($Port+1)
py @("$v3/rebuild/pack-wide.py",$Repo,"$Work/optional")
$results=@()
foreach($q in @(@('assembly/model.bbmodel','standard/assembly/model.bbmodel'),@('assembly/character.glb','standard/assembly/character.glb'),@('assembly/atlas.png','standard/assembly/atlas.png'),@('assembly/packing.json','standard/assembly/packing.json'),@('modules/sol003_outfit/5/model.bbmodel','standard/modules/sol003_outfit/5/model.bbmodel'),@('motion-draft/assembly/model.bbmodel','optional/assembly/model.bbmodel'),@('motion-draft/assembly/character.glb','optional/assembly/character.glb'),@('construction/CUT_PLAN.json','plan/CUT_PLAN.json'))){
$a=(Get-FileHash -LiteralPath "$old/$($q[0])").Hash.ToLower();$b=(Get-FileHash -LiteralPath "$Work/$($q[1])").Hash.ToLower()
if($a -ne $b){throw "Bytewise rebuild differs: $($q[0])"}
$results+=[ordered]@{file=$q[0];archive_sha256=$a;rebuild_sha256=$b}
}
$results|ConvertTo-Json|Set-Content -Encoding utf8 "$Work/CLEAN_REBUILD.json"
