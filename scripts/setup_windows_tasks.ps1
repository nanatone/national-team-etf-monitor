<#
.SYNOPSIS
Registers or removes Windows Task Scheduler jobs for the National Team ETF Monitor (v3.2).
Schedule (Mon-Fri):
  - 14:30 -> sdk-intraday (baseline pre-tail snapshot)
  - 14:55 -> sdk-intraday --notify (tail-30m pulse check)
  - 20:00 -> sdk-eod --lookback 40 --with-intraday --notify (EOD shares + margin + web export)
#>
param(
    [switch]$Unregister
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PythonExe = (Get-Command python -ErrorAction Stop).Source
$RunScript = Join-Path $ProjectRoot "scripts\run_monitor.py"
$LogDir = Join-Path $ProjectRoot "data\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$Tasks = @(
    @{ Name = "NationalTeamETF_1430_Baseline"; Time = "14:30"; Args = "--mode sdk-intraday --snapshot-time 14:30" },
    @{ Name = "NationalTeamETF_1455_TailPulse"; Time = "14:55"; Args = "--mode sdk-intraday --snapshot-time 14:55 --notify" },
    @{ Name = "NationalTeamETF_2000_EOD"; Time = "20:00"; Args = "--mode sdk-eod --lookback 40 --with-intraday --notify" }
)

if ($Unregister) {
    foreach ($t in $Tasks) {
        if (Get-ScheduledTask -TaskName $t.Name -ErrorAction SilentlyContinue) {
            Unregister-ScheduledTask -TaskName $t.Name -Confirm:$false
            Write-Host "Removed task: $($t.Name)"
        }
    }
    exit 0
}

$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

foreach ($t in $Tasks) {
    $Cmd = "cd /d `"$ProjectRoot`" && `"$PythonExe`" `"$RunScript`" $($t.Args) >> `"$LogDir\$($t.Name).log`" 2>&1"
    $Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c $Cmd"
    $Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At $t.Time
    Register-ScheduledTask -TaskName $t.Name -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Force | Out-Null
    Write-Host "Registered task: $($t.Name) at $($t.Time) (Mon-Fri)"
}
