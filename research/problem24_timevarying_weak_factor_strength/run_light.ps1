# Light runner for problem 24 scripts on a shared/busy machine.
# - refuses to start if free RAM < MinFreeMB (default 600)
# - single-threaded BLAS/OpenMP, BelowNormal priority, output tee'd to logs/<script>.log
# usage: powershell -File run_light.ps1 p24_exp5_adversarial_logd_bias_check.py
param([Parameter(Mandatory=$true)][string]$Script, [int]$MinFreeMB = 600)
$os = Get-CimInstance Win32_OperatingSystem
$free = [math]::Round($os.FreePhysicalMemory / 1024)
if ($free -lt $MinFreeMB) { Write-Output "REFUSING to start: free RAM $free MB < $MinFreeMB MB"; exit 2 }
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
