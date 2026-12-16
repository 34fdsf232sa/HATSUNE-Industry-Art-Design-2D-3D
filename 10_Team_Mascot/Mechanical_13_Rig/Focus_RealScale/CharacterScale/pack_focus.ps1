param([string[]]$Variants=@('1','4','6','6B'))
$ErrorActionPreference='Stop'
$kit='E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\Kits_Test\Beta_Check\repo\blender2dkits'
$env:PYTHONIOENCODING='utf-8'
Push-Location $kit
try{
 foreach($variant in $Variants){
  $env:FOCUS_TYPE="$variant"
  Get-Content ~/.blender2dkits/benchmarks/RENDER_SELFTEST.md -Tail 5
  python tools/farm.py run "$PSScriptRoot\pack_focus.py" --max-workers 1
  if($LASTEXITCODE -ne 0){throw "Failed $variant"}
 }
}finally{Pop-Location}

