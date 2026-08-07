function Get-ChatGPTProjectOutputRoot {
    $projectName = Split-Path -Leaf (Resolve-Path (Join-Path $PSScriptRoot ".."))

    if ($env:CHATGPT_PROJECT_OUTPUT_ROOT) {
        return $env:CHATGPT_PROJECT_OUTPUT_ROOT
    }

    if ($env:CHATGPT_OUTPUT_BASE) {
        return (Join-Path $env:CHATGPT_OUTPUT_BASE $projectName)
    }

    if ($env:CHATGPT_OUTPUT_ROOT) {
        if ((Split-Path -Leaf $env:CHATGPT_OUTPUT_ROOT) -eq $projectName) {
            return $env:CHATGPT_OUTPUT_ROOT
        }
        return (Join-Path $env:CHATGPT_OUTPUT_ROOT $projectName)
    }

    return (Join-Path "E:\chatgpt" $projectName)
}
