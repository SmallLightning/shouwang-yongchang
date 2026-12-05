param([string]$Repo,[string]$Base,[string]$Candidate,[string]$Python,[string]$Out)
$ErrorActionPreference='Stop'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Out)) -ne 'D:\'){throw 'D work directory required'}
$env:TEMP=$env:TMP='D:/CodexData/tmp';$env:PYTHONDONTWRITEBYTECODE='1';$null=New-Item -Force -ItemType Directory $Out
function rr([string[]]$av){& $Python @av;if($LASTEXITCODE){throw "Exit $LASTEXITCODE $($av[0])"}}
$src=$PSScriptRoot;$orig="$Base/checks/action-clearance/FINAL.json"
foreach($row in (@('base',$Base),@('final',$Candidate))){
 $id=$row[0];$f=$row[1];$native="$f/native/character.glb";$packed="$f/assembly/character.glb"
 rr @("$src/audit-upper-and-sash.py",$Repo,$native,$packed,"$Out/${id}_EXTRA.json")
 rr @("$src/spot-v04.py",$Repo,$native,$packed,"$Out/${id}_TRI.json","$Out/${id}_EXTRA.json")
 rr @("$src/sash-exposure.py",$Repo,$native,$packed,"$Out/${id}_VIS.json")
}
rr @("$src/audit-lower.py",$Repo,"$Candidate/native/character.glb","$Candidate/assembly/character.glb","$Out/final_LOWER.json")
rr @("$src/compare-lower.py",$orig,"$Out/final_LOWER.json","$Out/final_LOWER_DELTA.json")
rr @("$src/subset-diff.py",$orig,"$Out/final_LOWER.json","$Out/final_lower_summary.json")
rr @("$src/subset-diff.py","$Out/base_EXTRA.json","$Out/final_EXTRA.json","$Out/final_extra_delta.json")
rr @("$src/overview.py",$Out,'final')
rr @("$src/verify-shoe-joins.py",$Repo,"$Candidate/native/character.glb","$Candidate/assembly/character.glb","$Out/final_SHOES.json")

rr @("$src/contract-runtime.py",$Base,$Candidate,"$Out/final_contract.json")