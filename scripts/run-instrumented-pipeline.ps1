
$ErrorActionPreference = "Stop"

$script:records = @()

$script:runId = if ($env:GITHUB_RUN_ID) {
    $env:GITHUB_RUN_ID
} else {
    "local-" + [guid]::NewGuid().ToString()
}

$script:runAttempt = if ($env:GITHUB_RUN_ATTEMPT) {
    [int]$env:GITHUB_RUN_ATTEMPT
} else {
    1
}

$script:runnerName = if ($env:RUNNER_NAME) {
    $env:RUNNER_NAME
} else {
    $env:COMPUTERNAME
}

function Invoke-TelemetryTask {
    param(
        [string]$TaskId,
        [string]$TaskName,
        [scriptblock]$Action
    )

    $startTime = [DateTimeOffset]::UtcNow
    $stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    $status = "success"
    $errorMessage = $null

    Write-Host ""
    Write-Host "========== $TaskName =========="

    try {
        & $Action
    }
    catch {
        $status = "failure"
        $errorMessage = $_.Exception.Message
        Write-Host "Task failed: $errorMessage" -ForegroundColor Red
    }
    finally {
        $stopwatch.Stop()
        $endTime = [DateTimeOffset]::UtcNow

        $script:records += [PSCustomObject]@{
            run_id     = $script:runId
            run_attempt = $script:runAttempt
            task_id    = $TaskId
            task_name  = $TaskName
            status     = $status
            runner     = $script:runnerName
            start_time = $startTime.ToString("o")
            end_time   = $endTime.ToString("o")
            duration   = [Math]::Round($stopwatch.Elapsed.TotalSeconds, 3)
            error      = $errorMessage
        }

        Write-Host "$TaskName`: $status | Duration: $($stopwatch.Elapsed.TotalSeconds) seconds"
    }
}

# TASK 1: Source verification
Invoke-TelemetryTask -TaskId "source_verification" -TaskName "Source Verification" -Action {
    if (!(Test-Path "app/main.py")) {
        throw "Backend source file missing"
    }

    if (!(Test-Path "frontend/package.json")) {
        throw "Frontend package.json missing"
    }

    Write-Host "Source files verified"
}

# TASK 2: Backend build verification
Invoke-TelemetryTask -TaskId "backend_build" -TaskName "Backend Build" -Action {
    python --version

    if ($LASTEXITCODE -ne 0) {
        throw "Python is unavailable"
    }

    python -m compileall app

    if ($LASTEXITCODE -ne 0) {
        throw "Backend compilation failed"
    }

    Write-Host "Backend verification passed"
}

# TASK 3: Frontend build verification
Invoke-TelemetryTask -TaskId "frontend_build" -TaskName "Frontend Build" -Action {
    node --version

    if ($LASTEXITCODE -ne 0) {
        throw "Node.js is unavailable"
    }

    npm --version

    if ($LASTEXITCODE -ne 0) {
        throw "npm is unavailable"
    }

    if (!(Test-Path "frontend/node_modules")) {
        Write-Host "Installing frontend dependencies"

        npm --prefix frontend ci

        if ($LASTEXITCODE -ne 0) {
            throw "Frontend dependency installation failed"
        }
    }

    npm --prefix frontend run build

    if ($LASTEXITCODE -ne 0) {
        throw "Frontend build failed"
    }

    Write-Host "Frontend build passed"
}

# TASK 4: Backend health check
Invoke-TelemetryTask -TaskId "backend_health" -TaskName "Backend Health Check" -Action {
    $response = Invoke-RestMethod `
        -Uri "http://127.0.0.1:8000/health" `
        -Method Get

    if ($response.status -ne "healthy") {
        throw "Backend health check failed"
    }

    Write-Host "Backend health check passed"
}

# Save telemetry even if one or more tasks failed
$outputDirectory = if ($env:RUNNER_TEMP) {
    $env:RUNNER_TEMP
} else {
    $env:TEMP
}

$outputFile = Join-Path $outputDirectory "pipelineiq-step-telemetry-$($script:runId)-$($script:runAttempt).json"

$script:records |
    ConvertTo-Json -Depth 6 |
    Set-Content -Path $outputFile -Encoding UTF8

Write-Host ""
Write-Host "Telemetry saved to: $outputFile"
Write-Host "Tasks recorded: $($script:records.Count)"

$failedTasks = @($script:records | Where-Object { $_.status -ne "success" })

if ($failedTasks.Count -gt 0) {
    Write-Host "One or more tasks failed."
    exit 1
}

Write-Host "All instrumented tasks completed successfully."