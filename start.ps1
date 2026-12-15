# Install Agent Office as an always-on background task on Windows (starts at sign-in) and open it.
# Run:  powershell -ExecutionPolicy Bypass -File start.ps1
$ErrorActionPreference = "Stop"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $py) { throw "Python not found. Install Python 3.9 or newer from python.org (tick 'Add python.exe to PATH')." }
if (-not (Test-Path "$dir\config.json")) { Copy-Item "$dir\config.example.json" "$dir\config.json" }
$app = Join-Path $HOME ".agent-office\app"
New-Item -ItemType Directory -Force -Path $app | Out-Null
Copy-Item "$dir\server.py","$dir\index.html","$dir\config.json" $app -Force
if (Test-Path "$app\sprites") { Remove-Item "$app\sprites" -Recurse -Force }
Copy-Item "$dir\sprites" "$app\sprites" -Recurse
$port = (Get-Content "$app\config.json" -Raw | ConvertFrom-Json).port
if (-not $port) { $port = 7317 }

$name = "Agent Office"
Stop-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName $name -Confirm:$false -ErrorAction SilentlyContinue
$action = New-ScheduledTaskAction -Execute $py -Argument "`"$app\server.py`"" -WorkingDirectory $app
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Description "Pixel-art monitor for Claude Code" | Out-Null
Start-ScheduledTask -TaskName $name
Start-Sleep -Seconds 2
Start-Process "http://localhost:$port"
Write-Host "Agent Office running at http://localhost:$port (run start.ps1 again after editing files)"
