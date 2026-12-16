param([int[]]$Shots, [switch]$Tilt)
$ErrorActionPreference='Stop'
$keys='01_Route','02_Overdrive','03_Focus','04_LastShift','05_FieldKit'
$env:PYTHONIOENCODING='utf-8'
$tool='E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\Kits_Test\Beta_Check\repo\blender2dkits'
$script=Join-Path $PSScriptRoot 'finish.py'
Push-Location $tool
try {
    foreach($shot in $Shots){
        $ram=Get-CimInstance Win32_OperatingSystem
        $gpu=[int](nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | Select-Object -First 1)
        if ($ram.FreeVirtualMemory -lt 3670016 -or $ram.FreePhysicalMemory -lt 3670016 -or $gpu -lt 2900){throw "Insufficient resources for shot $shot"}
        $env:HH_POSTER_KEY=$keys[$shot-1]
        if ($Tilt) {
            if ($shot -notin 3,4) {throw 'Tilt is available for posters 3 and 4'}
            $env:HH_POSTER_KEY += '_Tilt'
        }
        Get-Content ~/.blender2dkits/benchmarks/RENDER_SELFTEST.md -Tail 3
        python -B tools/farm.py run $script --max-workers 1
        if($LASTEXITCODE -ne 0){throw "2D Kits export $shot failed"}
    }
} finally {
    Pop-Location
}
