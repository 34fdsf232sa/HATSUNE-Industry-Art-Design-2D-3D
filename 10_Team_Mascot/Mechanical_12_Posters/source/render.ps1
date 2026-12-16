param([int[]]$Shots)
$ErrorActionPreference='Stop'
$exe='E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\Blender_5.3_Portable\blender-5.3.1-windows-x64\blender.exe'
foreach($shot in $Shots){
    $ram=Get-CimInstance Win32_OperatingSystem
    $gpu=[int](nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | Select-Object -First 1)
    if ($ram.FreeVirtualMemory -lt 5242880 -or $ram.FreePhysicalMemory -lt 4718592 -or $gpu -lt 4000){throw "Insufficient resources for shot $shot"}
    Get-Content ~/.blender2dkits/benchmarks/RENDER_SELFTEST.md -Tail 3
    & $exe -b --factory-startup --disable-autoexec --gpu-backend vulkan -t 3 --python-exit-code 1 -P source/pose.py -- --final $shot
    if($LASTEXITCODE -ne 0){throw "Shot $shot failed"}
}
