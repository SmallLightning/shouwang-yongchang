param([string]$Repo,[string]$Work,[string]$Exe,[int]$Port=19863)
$ErrorActionPreference='Stop'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Work)) -ne 'D:\'){throw 'D scratch required'}
$kit="$Repo/asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-native-export-v21"
$env:TMP="$Work/export-session/tmp";$env:TEMP=$env:TMP
New-Item $env:TMP,"$Work/native" -ItemType Directory -Force|Out-Null
$b=& "$kit/start-blockbench-export.ps1" -App $Exe -WorkingDirectory "$Work/export-session" -Profile "$Work/export-profile" -Port $Port
try{foreach($pair in @(@('BASE',"$Repo/asset_records/models/3D-SOL-003_v01/assembly/model.bbmodel"),@('NEW',"$Work/assembly/model.bbmodel"))){
 $tag,$src=$pair
 & node "$kit/capture-blockbench.mjs" $Port "$kit/initialize-native-textures.js" "$Work/export-session/$tag.canvas.json" $src
 if($LASTEXITCODE){throw 'Canvas init failed'}
 $c=Get-Content "$Work/export-session/$tag.canvas.json" -Raw|ConvertFrom-Json -AsHashtable
 if($c.textures[0].mat[0] -ne 256 -or $c.textures[0].mat[1] -ne 512){throw 'Texture is missing'}
 & node "$kit/capture-blockbench.mjs" $Port "$kit/export-with-blockbench.js" "$Work/export-session/$tag.native.json" $src
 if($LASTEXITCODE){throw 'native export failed'}
 $g=Get-Content "$Work/export-session/$tag.native.json" -Raw|ConvertFrom-Json -AsHashtable
 $path="$Work/native/${tag}_BLOCKBENCH_NATIVE.glb";[IO.File]::WriteAllBytes($path,[Convert]::FromBase64String($g.glb));$g.Remove('glb')
 $g.source_sha256=(Get-FileHash $src).Hash.ToLowerInvariant();$g.glb_sha256=(Get-FileHash $path).Hash.ToLowerInvariant()
 $g|ConvertTo-Json -Depth 10|Set-Content "$Work/native/${tag}_EXPORT.json" -Encoding utf8
}}finally{if($b.Process -and !$b.Process.HasExited){Stop-Process -Id $b.Process.Id}}
