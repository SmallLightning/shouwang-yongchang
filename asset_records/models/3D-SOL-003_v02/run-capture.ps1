param([string]$Repo,[string]$Work,[string]$Exe,[int]$Port=19863)
$ErrorActionPreference='Stop'
$repo=$Repo;$o=$Work
$env:TMP="$o/session/tmp";$env:TEMP=$env:TMP
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($o)) -ne 'D:\'){throw 'D required'}
New-Item -Path "$o/frames",$env:TEMP -ItemType Directory -Force|Out-Null
$kit="$repo/asset_records/models/3D-WPN-006_v01/v04-full-quiver-v01/archer-native-export-v21"
$bb=& "$kit/start-blockbench-export.ps1" -App $Exe -WorkingDirectory "$o/session" -Profile "$o/profile" -Port $Port
try{
 foreach($pair in @(@('BASE',"$repo/asset_records/models/3D-SOL-003_v01/assembly/model.bbmodel"),@('NEW',"$o/assembly/model.bbmodel"))){
   $tag,$src=$pair
   & node "$kit/capture-blockbench.mjs" $Port "$o/capture-sleeve.js" "$o/session/$tag.json" $src
   if($LASTEXITCODE){throw 'native capture failed'}
   $s=Get-Content -LiteralPath "$o/session/$tag.json" -Encoding utf8 -Raw|ConvertFrom-Json -AsHashtable
   foreach($entry in $s.shots.GetEnumerator()){$raw=$entry.Value.png.Split(',')[1];[IO.File]::WriteAllBytes("$o/frames/${tag}_$($entry.Key).png",[Convert]::FromBase64String($raw));$entry.Value.Remove('png')}
   $s.source_sha256=(Get-FileHash $src).Hash.ToLower();$s|ConvertTo-Json -Depth 9|Set-Content "$o/${tag}_NATIVE_SHOTS.json" -Encoding utf8
 }
}finally{if($bb.Process -and !$bb.Process.HasExited){Stop-Process -Id $bb.Process.Id}}
