param([string]$Repo,[string]$Python,[string]$V2Native,[string]$V2Packed,[string]$V2PoseNative,[string]$V2PosePacked,[string]$FinalNative,[string]$FinalPacked,[string]$Output)
$ErrorActionPreference='Stop'
if([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Output)) -ne 'D:\'){throw 'Use a D-drive verification output'}
$env:PYTHONDONTWRITEBYTECODE='1';$env:TEMP='D:/CodexData/tmp';$env:TMP=$env:TEMP
New-Item -ItemType Directory -Path $Output -Force|Out-Null
function py([string[]]$x){& $Python @x;if($LASTEXITCODE){throw "Verification failed $($x[0])"}}
py @("$PSScriptRoot/audit-lower.py",$Repo,$V2Native,$V2Packed,"$Output/BASELINE.json")
py @("$PSScriptRoot/audit-lower.py",$Repo,$V2PoseNative,$V2PosePacked,"$Output/MODERATE_baseline.json",'--clip','ModerateIdleDraft')
py @("$PSScriptRoot/audit-lower.py",$Repo,$FinalNative,$FinalPacked,"$Output/FINAL.json")
py @("$PSScriptRoot/compare-lower.py","$Output/BASELINE.json","$Output/FINAL.json","$Output/DIFF_FINAL.json")
py @("$PSScriptRoot/compare-lower.py","$Output/MODERATE_baseline.json","$Output/FINAL.json","$Output/DIFF_FINAL_MODERATE.json")
py @("$PSScriptRoot/verify-shoe-joins.py",$Repo,$FinalNative,$FinalPacked,"$Output/FINAL_SHOES.json")

py @("$PSScriptRoot/verify-pelvis-joins.py",$Repo,$FinalNative,$FinalPacked,"$Output/FINAL_PELVIS.json")
py @("$PSScriptRoot/spot-triangles.py",$Repo,$FinalNative,$FinalPacked,"$Output/TRIANGLE_CHECK.json")
py @("$PSScriptRoot/summarize-lower.py",$Output)
