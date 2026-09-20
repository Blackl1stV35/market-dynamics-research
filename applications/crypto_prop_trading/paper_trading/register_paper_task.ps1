# Registers the one-week paper-test schedule (idempotent: replaces a task of the same name).
# Runs paper_trade_naive_hedge.py at 00:05 UTC daily from 2026-09-21, with same-day retries (see below). The harness is
# resumable and backfills any missed 00:00-UTC snapshot, so a late or skipped trigger is harmless.
# Extra triggers after the test finishes are no-ops ("test already finished").
# Remove with:  Unregister-ScheduledTask -TaskName PaperTest_NaiveHedge_GMLP -Confirm:$false
$ErrorActionPreference = "Stop"

$taskName = "PaperTest_NaiveHedge_GMLP"
$dir      = "D:\market-dynamics-research\applications\crypto_prop_trading\paper_trading"
$py       = "D:\Python\Python312\pythonw.exe"   # no console window; output goes to live\run_log.txt
$script   = Join-Path $dir "paper_trade_naive_hedge.py"
$state    = Join-Path $dir "live"

# Daily triggers at 00:05 UTC (the real run) plus three same-day retries at 02:05, 06:05 and 12:05 UTC.
# The harness is idempotent and takes a lock, so a retry after a successful run exits immediately.
$utcLast  = [DateTime]::SpecifyKind([DateTime]"2026-10-06 00:05:00", [DateTimeKind]::Utc)
$localLast = [TimeZoneInfo]::ConvertTimeFromUtc($utcLast, [TimeZoneInfo]::Local)
$arg = "`"$script`" run --state-dir `"$state`" --start 2026-09-21 --days 7 --wait-min 45"
$action  = New-ScheduledTaskAction -Execute $py -Argument $arg -WorkingDirectory $dir
$triggers = @()
foreach ($hhmm in @("00:05", "02:05", "06:05", "12:05")) {
    $utcFirst = [DateTime]::SpecifyKind([DateTime]("2026-09-21 " + $hhmm + ":00"), [DateTimeKind]::Utc)
    $localFirst = [TimeZoneInfo]::ConvertTimeFromUtc($utcFirst, [TimeZoneInfo]::Local)
    $t = New-ScheduledTaskTrigger -Daily -At $localFirst
    $t.StartBoundary = $localFirst.ToString("yyyy-MM-ddTHH:mm:ss")
    $t.EndBoundary   = $localLast.ToString("yyyy-MM-ddTHH:mm:ss")
    $triggers += $t
}
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 2)

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $triggers -Settings $settings `
    -Description "Paper (no-order) forward test of the naive delta-neutral GM-pool LP strategy. 00:05 UTC daily, 2026-09-21 to 2026-09-28." `
    -Force | Out-Null

$info = Get-ScheduledTaskInfo -TaskName $taskName
Write-Output ("Registered '{0}' with {1} daily triggers. Local timezone {2}. NextRunTime {3}" -f `
    $taskName, $triggers.Count, [TimeZoneInfo]::Local.Id, $info.NextRunTime)
