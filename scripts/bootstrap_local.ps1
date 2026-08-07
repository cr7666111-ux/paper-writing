$conda = Get-Command conda -ErrorAction SilentlyContinue
if (-not $conda) {
    $knownConda = "D:\anaconda3\Scripts\conda.exe"
    if (Test-Path $knownConda) {
        $conda = $knownConda
    } else {
        Write-Host "Conda was not found. Install Anaconda or Miniforge first, then restart PowerShell."
        Write-Host "See docs/software_install_commands.md"
        exit 1
    }
}

$condaPath = if ($conda.Source) { $conda.Source } else { $conda }
$condaRoot = Split-Path (Split-Path $condaPath -Parent) -Parent
$envPython = Join-Path $condaRoot "envs\paperlab\python.exe"

if (-not (Test-Path $envPython)) {
    & $condaPath create -n paperlab python=3.10 pip -y --solver libmamba
}

& $envPython -m pip install -r requirements-local.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --timeout 120 --retries 5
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
& $envPython -m ipykernel install --user --name paperlab --display-name "paperlab-local"

Write-Host "Local paperlab environment is ready."
