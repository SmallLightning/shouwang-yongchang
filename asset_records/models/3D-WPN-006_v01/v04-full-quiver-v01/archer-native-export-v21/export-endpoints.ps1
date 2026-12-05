
param(
 [Parameter(Mandatory)][string]$Blockbench,
 [Parameter(Mandatory)][string]$Profile,
 [Parameter(Mandatory)][int]$Port,
 [Parameter(Mandatory)][string]$WorkDir,
 [Parameter(Mandatory)][string]$OutputDir,
 [Parameter(Mandatory)][string]$Neutral,
 [Parameter(Mandatory)][string]$Peak
)
$ErrorActionPreference='Stop'
foreach ($dir in ($Profile,$WorkDir,$OutputDir)) {
 if ([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($dir)) -ne 'D:\'){throw 'Use a D drive directory for the export'}
}
$env:TEMP="$WorkDir/tmp"
$env:TMP=$env:TEMP
$null=New-Item -ItemType Directory -Path $env:TEMP,$OutputDir -Force
$out17=$OutputDir
$bb=& "$PSScriptRoot/start-blockbench-export.ps1" -App $Blockbench -WorkingDirectory $WorkDir -Profile $Profile -Port $Port

function Save-EndpointEvidence {
 param(
   [Parameter(Mandatory)][string]$Label,
   [Parameter(Mandatory)][string]$Version,
   [Parameter(Mandatory)][string]$Capture,
   [Parameter(Mandatory)][string]$Model
 )
 $meta=Get-Content -LiteralPath $Capture -Raw -Encoding utf8 | ConvertFrom-Json
 $name='3D-SOL-001_{0}_{1}_BLOCKBENCH_NATIVE.glb' -f $Version,$Label
 [IO.File]::WriteAllBytes("$out17/$name",[Convert]::FromBase64String($meta.glb))
 $meta.PSObject.Properties.Remove('glb')
 $meta.PSObject.Properties.Add([PSNoteProperty]::new('runtime_sha256',(Get-FileHash -LiteralPath "$out17/$name").Hash.ToLower()))
 $meta.PSObject.Properties.Add([PSNoteProperty]::new('source_sha256',(Get-FileHash -LiteralPath $Model).Hash.ToLower()))
 $metadata='{0}_{1}_NATIVE_EXPORT.json' -f $Version,$Label
 $meta | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath "$out17/$metadata" -Encoding utf8
 '{0} {1} native, {2} bytes, {3} actions' -f $Version,$Label,$meta.bytes,$meta.animation.Count
}

try{
 foreach($entry in (@("NEUTRAL",$Neutral),@("PEAK",$Peak))){
  $tag=$entry[0]
  $source=$entry[1]
  & node "$PSScriptRoot/capture-blockbench.mjs" $Port "$PSScriptRoot/initialize-native-textures.js" "$WorkDir/$tag.canvas-state.json" $source
  if($LASTEXITCODE){throw 'Canvas state did not initialize'}
  $actual=Get-Content -Raw -LiteralPath "$WorkDir/$tag.canvas-state.json" | ConvertFrom-Json
  if($actual.textures.Count -ne $actual.expected -or @($actual.textures | Where-Object {-not $_.mat -or $_.mat[0] -ne $_.width -or $_.actual -ne $_.width}).Count){
   throw 'At least one image canvas is unresolved'
  }
  $png='V21_{0}_BLOCKBENCH_PREVIEW.png' -f $tag
  & node "$PSScriptRoot/capture-blockbench.mjs" $Port "$PSScriptRoot/preview-native.js" "$OutputDir/$png" $source
  if($LASTEXITCODE){throw 'Blockbench preview did not initialize'}
  & node "$PSScriptRoot/capture-blockbench.mjs" $Port "$PSScriptRoot/export-with-blockbench.js" "$WorkDir/$tag.native.json" $source
  if($LASTEXITCODE){throw 'Blockbench native export failed'}
  Save-EndpointEvidence -Label $tag -Version 'v21' -Capture "$WorkDir/$tag.native.json" -Model $source
 }
}finally{
 if($bb.Process -and !$bb.Process.HasExited){Stop-Process -Id $bb.Process.Id}
}

