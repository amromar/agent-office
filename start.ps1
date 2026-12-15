# Install Agent Office as an always-on background task on Windows (starts at sign-in) and open it.
# Run:  powershell -ExecutionPolicy Bypass -File start.ps1
$ErrorActionPreference = "Stop"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $py) { throw "Python not found. Install Python 3.9 or newer from python.org (tick 'Add python.exe to PATH')." }
if (-not (Test-Path "$dir\sprites\office.jpeg")) { throw "The sprites folder is missing next to start.ps1. Download the whole project (Code > Download ZIP, then Extract All) and run it from there." }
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
# an older copy that was started by hand would keep answering on the same port
Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -match 'agent-office.*server\.py' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
$action = New-ScheduledTaskAction -Execute $py -Argument "`"$app\server.py`"" -WorkingDirectory $app
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Description "Pixel-art monitor for Claude Code" | Out-Null
Start-ScheduledTask -TaskName $name
$ok = $false
for ($i = 0; $i -lt 15 -and -not $ok; $i++) {
  Start-Sleep -Seconds 1
  try { $ok = (Invoke-WebRequest "http://127.0.0.1:$port/sprites/office.jpeg" -UseBasicParsing -TimeoutSec 5).StatusCode -eq 200 } catch { }
}
if (-not $ok) { throw "Agent Office did not answer on port $port. To see why, run:  python `"$app\server.py`"" }
Start-Process "http://localhost:$port"
Write-Host "Agent Office running at http://localhost:$port (run start.ps1 again after editing files)"
