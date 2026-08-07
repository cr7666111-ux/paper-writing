$projectName = Split-Path -Leaf (Resolve-Path (Join-Path $PSScriptRoot ".."))
if ($env:CHATGPT_PROJECT_OUTPUT_ROOT) {
    $projectOutputRoot = $env:CHATGPT_PROJECT_OUTPUT_ROOT
} elseif ($env:CHATGPT_OUTPUT_BASE) {
    $projectOutputRoot = Join-Path $env:CHATGPT_OUTPUT_BASE $projectName
} elseif ($env:CHATGPT_OUTPUT_ROOT) {
    if ((Split-Path -Leaf $env:CHATGPT_OUTPUT_ROOT) -eq $projectName) {
        $projectOutputRoot = $env:CHATGPT_OUTPUT_ROOT
    } else {
        $projectOutputRoot = Join-Path $env:CHATGPT_OUTPUT_ROOT $projectName
    }
} else {
    $projectOutputRoot = Join-Path "E:\chatgpt" $projectName
}

$runtimeRoot = Join-Path $projectOutputRoot "_runtime"
$env:JUPYTER_CONFIG_DIR = Join-Path $runtimeRoot ".jupyter"
$env:JUPYTER_DATA_DIR = Join-Path $runtimeRoot ".jupyter_data"
$env:JUPYTER_RUNTIME_DIR = Join-Path $runtimeRoot ".jupyter_runtime"
$env:MPLCONFIGDIR = Join-Path $runtimeRoot ".matplotlib"
$env:IPYTHONDIR = Join-Path $runtimeRoot ".ipython"
New-Item -ItemType Directory -Force -Path $env:JUPYTER_CONFIG_DIR, $env:JUPYTER_DATA_DIR, $env:JUPYTER_RUNTIME_DIR, $env:MPLCONFIGDIR, $env:IPYTHONDIR | Out-Null

& "D:\anaconda3\envs\paperlab\python.exe" -m jupyter lab
