# Luggage Intel Pipeline - Windows Task Scheduler Setup

To automate your data ingestion, you can use Windows Task Scheduler.
Here is a PowerShell script to set up the 6-hour scraper and 1-hour analytics jobs.

Run this as Administrator:

```powershell
# Get path to Python
$pyPath = (Get-Command python).Source

# 1. Scraper & Full Pipeline (Every 6 hours)
$action1 = New-ScheduledTaskAction -Execute $pyPath -Argument "scripts\run_pipeline.py" -WorkingDirectory $PWD
$trigger1 = New-ScheduledTaskTrigger -Daily -At 12:00AM -RepetitionInterval (New-TimeSpan -Hours 6)
Register-ScheduledTask -TaskName "Luggage_Intel_Full_Pipeline" -Action $action1 -Trigger $trigger1 -Description "Scrapes Amazon and triggers analytics" -Force

# 2. Analytics Refresh (Every 1 hour - standalone)
$action2 = New-ScheduledTaskAction -Execute $pyPath -Argument "workers\analytics_worker.py --once" -WorkingDirectory $PWD
$trigger2 = New-ScheduledTaskTrigger -Daily -At 12:00AM -RepetitionInterval (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName "Luggage_Intel_Analytics_Refresh" -Action $action2 -Trigger $trigger2 -Description "Refreshes brand analytics" -Force

Write-Host "Tasks scheduled successfully."
```
