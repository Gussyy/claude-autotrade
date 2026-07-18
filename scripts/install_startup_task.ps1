# Register the AutoTrade alert daemon as a Windows Scheduled Task that
# starts at logon + keeps running. Run this ONCE in an elevated PowerShell.
#
# Usage:
#   Set-ExecutionPolicy -Scope Process Bypass
#   ./scripts/install_startup_task.ps1

$ProjectDir = (Resolve-Path "$PSScriptRoot\..").Path
$UvPath = "$env:USERPROFILE\.local\bin\uv.exe"
$TaskName = "AutoTrade-AlertDaemon"

if (-not (Test-Path $UvPath)) {
    Write-Error "uv not found at $UvPath. Install uv first."
    exit 1
}

$Action = New-ScheduledTaskAction `
    -Execute $UvPath `
    -Argument "run --project `"$ProjectDir`" python -m autotrade.scheduler.jobs" `
    -WorkingDirectory $ProjectDir

$Trigger = New-ScheduledTaskTrigger -AtLogOn

$Principal = New-ScheduledTaskPrincipal `
    -UserId "$env:USERDOMAIN\$env:USERNAME" `
    -LogonType Interactive

$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 5)

# Unregister if already present, then register fresh.
Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue

Register-ScheduledTask `
    -TaskName $TaskName `
    -Description "AutoTrade alert daemon (price, news, forensic, heat watchers)" `
    -Action $Action `
    -Trigger $Trigger `
    -Principal $Principal `
    -Settings $Settings

Write-Host "Registered Scheduled Task: $TaskName"
Write-Host "Next logon will auto-start the daemon. Verify with:"
Write-Host "  Get-ScheduledTask -TaskName $TaskName"
