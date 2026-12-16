param([string[]]$Variants)
$ErrorActionPreference='Stop'
$exe='E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\Blender_5.3_Portable\blender-5.3.1-windows-x64\blender.exe'
foreach ($variant in $Variants) {
    $ram=Get-CimInstance Win32_OperatingSystem
    $gpu=[int](nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | Select-Object -First 1)
    if ($ram.FreeVirtualMemory -lt 5242880 -or $ram.FreePhysicalMemory -lt 4718592 -or $gpu -lt 4000){throw 'Insufficient memory'}
    Get-Content ~/.blender2dkits/benchmarks/RENDER_SELFTEST.md -Tail 3
    $file=if($variant -eq 'Source'){'..\Mechanical_12_Posters\Poses\03_Focus_Tilt.blend'}else{'HH_13_PreRig.blend'}
    & $exe -b --factory-startup --disable-autoexec --gpu-backend vulkan -t 3 $file --python-exit-code 1 -P "$PSScriptRoot\verify.py" -- $variant
    if($LASTEXITCODE -ne 0){throw "Check $variant failed"}
}
