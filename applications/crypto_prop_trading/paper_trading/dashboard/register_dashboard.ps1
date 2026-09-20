# Registers the dashboard server as a per-user logon task that restarts itself on failure.
# The server binds 127.0.0.1 only. Tailnet access is a separate, reversible step:
#   expose : & "C:\Program Files\Tailscale\tailscale.exe" serve --bg --https=8444 http://127.0.0.1:8766
#   remove : & "C:\Program Files\Tailscale\tailscale.exe" serve --https=8444 off
# Never use `tailscale funnel` for this dashboard (that would publish it to the public internet) and never
# run `tailscale serve reset` (it would delete the other serve entries on this machine).
# Stop the task with: Unregister-ScheduledTask -TaskName PaperDash_Server -Confirm:$false
$ErrorActionPreference = "Stop"

$taskName = "PaperDash_Server"
$dir      = "D:\market-dynamics-research\applications\crypto_prop_trading\paper_trading\dashboard"
$pyw      = "D:\Python\Python312\pythonw.exe"
$port     = 8766
$login    = "Blackl1stV35@github"
$hostname = "kamolpeen.tail47daa1.ts.net"

$arg = "`"$dir\server.py`" --port $port --log `"$dir\dashboard_access.log`" --allow-logins `"$login`" --hosts `"$hostname`""
$action   = New-ScheduledTaskAction -Execute $pyw -Argument $arg -WorkingDirectory $dir
$trigger  = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1) `
    -ExecutionTimeLimit ([TimeSpan]::Zero)

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Read-only monitoring dashboard for the paper test. Binds 127.0.0.1:$port; exposed to the tailnet only through tailscale serve." `
    -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
Write-Output ("Registered and started '{0}' (127.0.0.1:{1}, viewers limited to {2}, host {3})" -f $taskName, $port, $login, $hostname)
