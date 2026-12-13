
$ErrorActionPreference = "Stop"

# --------------------------------------------------
# PIPELINEIQ - TASK LEVEL TELEMETRY INSTRUMENTATION
# --------------------------------------------------

# GitHub metadata
$script:runId = [string]$env:GITHUB_RUN_ID

if ([string]::IsNullOrWhiteSpace($script:runId)) {
    $script:runId = "local-" + [guid]::NewGuid().ToString()
}

$script:runAttempt = 1

if (![string]::IsNullOrWhiteSpace($env:GITHUB_RUN_ATTEMPT)) {
    $script:runAttempt = [int]$env:GITHUB_RUN_ATTEMPT
}

$script:runnerName = [string]$env:RUNNER_NAME

if ([string]::IsNullOrWhiteSpace($script:runnerName)) {
    $script:runnerName = $env:COMPUTERNAME
}

# Strongly structured collection
$script:records = New-Object 'System.Collections.Generic.List[object]'

# --------------------------------------------------
# TASK EXECUTION AND MEASUREMENT FUNCTION
# --------------------------------------------------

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
    Write-Host "======================================"
    Write-Host "Starting: $TaskName"
    Write-Host "======================================"

    try {
        # Suppress command output from becoming function output.
        & $Action | Out-Null
    }
    catch {
        $status = "failure"
        $errorMessage = $_.Exception.Message

        Write-Host "Task failed: $errorMessage"
    }
    finally {
        $stopwatch.Stop()

        $endTime = [DateTimeOffset]::UtcNow

        # Every field is explicitly scalar.
        $record = [PSCustomObject]@{
            run_id      = [string]$script:runId
            run_attempt = [int]$script:runAttempt
            task_id     = [string]$TaskId
            task_name   = [string]$TaskName
            status      = [string]$status
            runner      = [string]$script:runnerName
            start_time  = [string]$startTime.ToString("o")
            end_time    = [string]$endTime.ToString("o")
            duration    = [double][Math]::Round(
                $stopwatch.Elapsed.TotalSeconds, 3
            )
            error       = [string]$errorMessage
        }

        $script:records.Add($record)

        Write-Host "Task: $TaskId"
        Write-Host "Status: $status"
        Write-Host "Duration: $($record.duration) seconds"
    }
}

# --------------------------------------------------
# TASK 1: SOURCE VERIFICATION
# --------------------------------------------------

Invoke-TelemetryTask `
    -TaskId "source_verification" `
    -TaskName "Source Verification" `
    -Action {

        if (!(Test-Path "app/main.py")) {
            throw "Backend source file missing"
        }

        if (!(Test-Path "frontend/package.json")) {
            throw "Frontend package.json missing"
        }

        Write-Host "Source files verified"
    }

# --------------------------------------------------
# TASK 2: BACKEND BUILD
# --------------------------------------------------

Invoke-TelemetryTask `
    -TaskId "backend_build" `
    -TaskName "Backend Build" `
    -Action {

        python --version

        if ($LASTEXITCODE -ne 0) {
            throw "Python is unavailable"
        }

        python -m compileall app

        if ($LASTEXITCODE -ne 0) {
            throw "Backend compilation failed"
        }

        Write-Host "Backend build verification passed"
    }

# --------------------------------------------------
# TASK 3: FRONTEND BUILD
# --------------------------------------------------

Invoke-TelemetryTask `
    -TaskId "frontend_build" `
    -TaskName "Frontend Build" `
    -Action {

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

        Write-Host "Frontend build verification passed"
    }

# --------------------------------------------------
# TASK 4: BACKEND HEALTH CHECK
# --------------------------------------------------

Invoke-TelemetryTask `
    -TaskId "backend_health" `
    -TaskName "Backend Health Check" `
    -Action {

        $response = Invoke-RestMethod `
            -Uri "http://127.0.0.1:8000/health" `
            -Method Get `
            -ErrorAction Stop

        if ($response.status -ne "healthy") {
            throw "Backend health check failed"
        }

        Write-Host "Backend health check passed"
    }

# --------------------------------------------------
# SAVE TELEMETRY AS A JSON ARRAY
# --------------------------------------------------

$outputDirectory = $env:RUNNER_TEMP

if ([string]::IsNullOrWhiteSpace($outputDirectory)) {
    $outputDirectory = $env:TEMP
}

if ([string]::IsNullOrWhiteSpace($outputDirectory)) {
    throw "No temporary output directory available"
}

$fileName = "pipelineiq-step-telemetry-$($script:runId)-$($script:runAttempt).json"

$outputFile = Join-Path $outputDirectory $fileName

# Convert the complete collection to a JSON array.
$json = ConvertTo-Json `
    -InputObject ([object[]]$script:records.ToArray()) `
    -Depth 6

Set-Content -Path $outputFile -Value $json -Encoding UTF8

Write-Host ""
Write-Host "======================================"
Write-Host "PIPELINEIQ TELEMETRY SUMMARY"
Write-Host "======================================"

Write-Host "Run ID: $($script:runId)"
Write-Host "Run Attempt: $($script:runAttempt)"
Write-Host "Total Records: $($script:records.Count)"
Write-Host "Output File: $outputFile"

foreach ($record in $script:records) {
    Write-Host "$($record.task_id) | $($record.status) | $($record.duration)s"
}

# Verify exactly four records were generated.
if ($script:records.Count -ne 4) {
    throw "Expected 4 telemetry records, found $($script:records.Count)"
}

$failedTasks = @(
    $script:records | Where-Object { $_.status -ne "success" }
)

if ($failedTasks.Count -gt 0) {
    Write-Host "One or more instrumented tasks failed."
    exit 1
}

Write-Host "All four instrumented tasks completed successfully."
