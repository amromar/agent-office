# Stop the always-on Agent Office task and remove it from sign-in.
Stop-ScheduledTask -TaskName "Agent Office" -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "Agent Office" -Confirm:$false -ErrorAction SilentlyContinue
Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like "*agent-office*server.py*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Write-Host "Agent Office stopped."
