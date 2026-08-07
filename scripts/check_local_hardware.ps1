function Invoke-SafeCheck {
    param(
        [string]$Title,
        [scriptblock]$Command
    )

    Write-Host "`n== $Title =="
    try {
        & $Command
    } catch {
        Write-Host "Skipped: $($_.Exception.Message)"
    }
}

Invoke-SafeCheck "CPU" {
    Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed
}

Invoke-SafeCheck "Memory" {
    Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory
}

Invoke-SafeCheck "GPU" {
    Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion
}

Invoke-SafeCheck "WSL Status" {
try {
    wsl --status
} catch {
    Write-Host "WSL command is not available. WSL2 is optional for this project because main experiments will run on AutoDL."
}
}

Invoke-SafeCheck "Python" {
try {
    python --version
} catch {
    Write-Host "Python was not found in PATH."
}
}
