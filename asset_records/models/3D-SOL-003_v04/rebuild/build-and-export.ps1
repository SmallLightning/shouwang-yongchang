param([string]$Repo,[string]$Work,[string]$Outfit,[string]$Plan,[string]$Tools,[string]$Motion,[string]$Python,[string]$Blockbench,[int]$Port)
$ErrorActionPreference='Stop'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\' -or (Test-Path -LiteralPath $Work)){throw 'Fresh D-drive directory required'}
$v3="$Repo/asset_records/models/3D-SOL-003_v03";$env:TEMP='D:/CodexData/tmp';$env:TMP=$env:TEMP;$env:PYTHONDONTWRITEBYTECODE='1'
& $Python "$Tools/build-tailoring.py" $Repo $Outfit $Plan $Work
if($LASTEXITCODE){throw 'Fit build'}
if($Motion -and $Motion -ne 'none'){
 Copy-Item -LiteralPath "$Work/assembly/model.bbmodel" -Destination "$Work/standard-nine.bbmodel"
 & $Python "$Motion/apply-fold.py" "$Work/standard-nine.bbmodel" "$Work/assembly/model.bbmodel"
 if($LASTEXITCODE){throw 'Add garment specific pose'}
}
& "$v3/rebuild/export-wide.ps1" $Repo $Work $Blockbench $Port
& $Python "$v3/rebuild/pack-wide.py" $Repo $Work
if($LASTEXITCODE){throw 'R1 pack'}
(Get-FileHash -LiteralPath "$Work/assembly/character.glb").Hash
