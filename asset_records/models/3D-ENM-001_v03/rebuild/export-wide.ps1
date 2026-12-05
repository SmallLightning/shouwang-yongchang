param([string]$Repo,[string]$Work,[string]$Exe,[int]$Port=19867)
$ErrorActionPreference='Stop'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\'){throw 'D scratch required'}
$kit="$Repo/asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-native-export-v21"
$env:TMP="$Work/export-session/tmp";$env:TEMP=$env:TMP
New-Item $env:TMP,"$Work/native" -ItemType Directory -Force|Out-Null
$b=& "$kit/start-blockbench-export.ps1" -App $Exe -WorkingDirectory "$Work/export-session" -Profile "$Work/export-profile" -Port $Port
try{
 $src="$Work/assembly/model.bbmodel"
 & node "$kit/capture-blockbench.mjs" $Port "$kit/initialize-native-textures.js" "$Work/export-session/canvas.json" $src
 if($LASTEXITCODE){throw 'Canvas init failed'}
 $c=Get-Content "$Work/export-session/canvas.json" -Raw|ConvertFrom-Json -AsHashtable
 if($c.textures[0].mat[0] -ne 256 -or $c.textures[0].mat[1] -ne 512){throw 'Texture missing'}
 & node "$kit/capture-blockbench.mjs" $Port "$kit/export-with-blockbench.js" "$Work/export-session/native.json" $src
 if($LASTEXITCODE){throw 'Native export failed'}
 $g=Get-Content "$Work/export-session/native.json" -Raw|ConvertFrom-Json -AsHashtable
 $path="$Work/native/character.glb";[IO.File]::WriteAllBytes($path,[Convert]::FromBase64String($g.glb));$g.Remove('glb')
 $g.source_sha256=(Get-FileHash $src).Hash.ToLowerInvariant();$g.glb_sha256=(Get-FileHash $path).Hash.ToLowerInvariant()
 $g|ConvertTo-Json -Depth 10|Set-Content "$Work/native/EXPORT.json" -Encoding utf8
}finally{if($b.Process -and !$b.Process.HasExited){Stop-Process -Id $b.Process.Id}}
