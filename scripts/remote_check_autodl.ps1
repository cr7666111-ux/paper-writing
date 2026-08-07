$ErrorActionPreference = "Stop"

$hostName = "connect.cqa1.seetacloud.com"
$port = "38221"
$user = "root"
$key = "$env:USERPROFILE\.ssh\id_ed25519_seetacloud_autodl"
. (Join-Path $PSScriptRoot "project_paths.ps1")
$projectOutputRoot = Get-ChatGPTProjectOutputRoot
$knownHosts = Join-Path $projectOutputRoot "_runtime\.ssh_runtime\known_hosts"

New-Item -ItemType Directory -Force -Path (Split-Path $knownHosts -Parent) | Out-Null

ssh -i $key `
    -p $port `
    -o BatchMode=yes `
    -o ConnectTimeout=15 `
    -o StrictHostKeyChecking=accept-new `
    -o UserKnownHostsFile=$knownHosts `
    "$user@$hostName" `
    "echo remote_ok && hostname && pwd && nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || true && python --version || true"
