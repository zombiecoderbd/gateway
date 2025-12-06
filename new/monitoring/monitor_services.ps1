# Monitoring script for LLM API Gateway services
# This script monitors all services and logs their status

param(
    [switch]$Continuous,
    [int]$Interval = 30
)

$logDir = "H:\WSL\projects\Gateway\logs"
if (-not (Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir -Force | Out-Null
}

$monitorLog = Join-Path $logDir "monitoring.log"

function Write-MonitorLog {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] $Message"
    Write-Host $logMessage
    Add-Content -Path $monitorLog -Value $logMessage
}

function Check-Service {
    param(
        [string]$Name,
        [string]$Url,
        [int]$Port
    )
    
    try {
        $response = Invoke-WebRequest -Uri $Url -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
        return @{
            Status = "Running"
            Code = $response.StatusCode
            Message = "Healthy"
        }
    } catch {
        # Check if port is listening
        $listening = netstat -ano | Select-String ":$Port.*LISTENING"
        if ($listening) {
            return @{
                Status = "Running"
                Code = 0
                Message = "Port listening but health check failed"
            }
        } else {
            return @{
                Status = "Stopped"
                Code = 0
                Message = "Not running"
            }
        }
    }
}

function Get-ServiceMetrics {
    $services = @(
        @{ Name = "API Gateway"; Url = "http://localhost:3000/health"; Port = 3000 },
        @{ Name = "llama.cpp Server"; Url = "http://localhost:8155/health"; Port = 8155 },
        @{ Name = "WebSocket Server"; Url = "http://localhost:3003"; Port = 3003 },
        @{ Name = "Next.js Frontend"; Url = "http://localhost:3001"; Port = 3001 }
    )
    
    $results = @()
    foreach ($service in $services) {
        $result = Check-Service -Name $service.Name -Url $service.Url -Port $service.Port
        $results += [PSCustomObject]@{
            Service = $service.Name
            Status = $result.Status
            Port = $service.Port
            Message = $result.Message
        }
    }
    
    return $results
}

function Get-ProcessMetrics {
    $pythonProcs = Get-Process python -ErrorAction SilentlyContinue
    $nodeProcs = Get-Process node -ErrorAction SilentlyContinue
    
    return @{
        PythonProcesses = $pythonProcs.Count
        NodeProcesses = $nodeProcs.Count
        TotalMemory = (($pythonProcs | Measure-Object WorkingSet -Sum).Sum + ($nodeProcs | Measure-Object WorkingSet -Sum).Sum) / 1MB
    }
}

function Show-Status {
    Write-Host "`n=== LLM API Gateway Service Status ===" -ForegroundColor Cyan
    Write-Host "Time: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')`n" -ForegroundColor Gray
    
    # Service Status
    $serviceStatus = Get-ServiceMetrics
    Write-Host "Service Status:" -ForegroundColor Yellow
    $serviceStatus | Format-Table -AutoSize
    
    # Process Metrics
    $processMetrics = Get-ProcessMetrics
    Write-Host "Process Metrics:" -ForegroundColor Yellow
    Write-Host "  Python Processes: $($processMetrics.PythonProcesses)"
    Write-Host "  Node Processes: $($processMetrics.NodeProcesses)"
    Write-Host "  Total Memory Usage: $([math]::Round($processMetrics.TotalMemory, 2)) MB"
    
    # Port Status
    Write-Host "`nPort Status:" -ForegroundColor Yellow
    $ports = @(3000, 3001, 3003, 8155, 11434)
    foreach ($port in $ports) {
        $listening = netstat -ano | Select-String ":$port.*LISTENING"
        if ($listening) {
            Write-Host "  Port $port : LISTENING" -ForegroundColor Green
        } else {
            Write-Host "  Port $port : NOT LISTENING" -ForegroundColor Red
        }
    }
    
    # Log to file
    Write-MonitorLog "Service Status Check"
    foreach ($service in $serviceStatus) {
        Write-MonitorLog "$($service.Service): $($service.Status) - $($service.Message)"
    }
    Write-MonitorLog "Python Processes: $($processMetrics.PythonProcesses), Node Processes: $($processMetrics.NodeProcesses)"
    Write-MonitorLog "Memory Usage: $([math]::Round($processMetrics.TotalMemory, 2)) MB"
}

# Main execution
if ($Continuous) {
    Write-Host "Starting continuous monitoring (interval: $Interval seconds)" -ForegroundColor Green
    Write-Host "Press Ctrl+C to stop`n" -ForegroundColor Yellow
    
    while ($true) {
        Clear-Host
        Show-Status
        Start-Sleep -Seconds $Interval
    }
} else {
    Show-Status
}

