# Light runner for problem 24 scripts on a shared/busy machine.
# - WAITS (polling every 10 s, up to WaitMinutes) until free RAM >= MinFreeMB, then starts at once
#   (avoids the race between a separate "wait" step and the launch); exits 2 if it never gets there
# - single-threaded BLAS/OpenMP, BelowNormal priority, output to logs/<script>.log
# usage: powershell -File run_light.ps1 -Script p24_exp5_adversarial_logd_bias_check.py
param([Parameter(Mandatory=$true)][string]$Script, [int]$MinFreeMB = 600, [int]$WaitMinutes = 25)
$deadline = (Get-Date).AddMinutes($WaitMinutes)
while ($true) {
    $free = [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1024)
    if ($free -ge $MinFreeMB) { break }
    if ((Get-Date) -gt $deadline) { Write-Output "GAVE UP: free RAM $free MB < $MinFreeMB MB for $WaitMinutes min"; exit 2 }
    Start-Sleep -Seconds 10
}
$env:OMP_NUM_THREADS = "1"; $env:MKL_NUM_THREADS = "1"; $env:OPENBLAS_NUM_THREADS = "1"
$env:PYTHONUNBUFFERED = "1"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
New-Item -ItemType Directory -Force -Path (Join-Path $dir "logs") | Out-Null
$log = Join-Path $dir ("logs\" + [IO.Path]::GetFileNameWithoutExtension($Script) + ".log")
$p = Start-Process -FilePath "python" -ArgumentList $Script -WorkingDirectory $dir -PassThru -NoNewWindow `
     -RedirectStandardOutput $log -RedirectStandardError ($log + ".err")
$p.PriorityClass = "BelowNormal"
$p.WaitForExit()
Write-Output ("exit code: " + $p.ExitCode + "  (free RAM at start: $free MB)")
Get-Content $log
if (Test-Path ($log + ".err")) { $e = Get-Content ($log + ".err"); if ($e) { Write-Output "--- stderr ---"; $e } }
