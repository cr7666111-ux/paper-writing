$ErrorActionPreference = "Stop"

$pubKeyPath = "$env:USERPROFILE\.ssh\id_ed25519_seetacloud_autodl.pub"
. (Join-Path $PSScriptRoot "project_paths.ps1")
$projectOutputRoot = Get-ChatGPTProjectOutputRoot
$knownHosts = Join-Path $projectOutputRoot "_runtime\.ssh_runtime\known_hosts"

if (-not (Test-Path $pubKeyPath)) {
    Write-Host "Public key not found. Expected: $pubKeyPath"
    exit 1
}

New-Item -ItemType Directory -Force -Path (Split-Path $knownHosts -Parent) | Out-Null

Write-Host "Installing public key on AutoDL/SeetaCloud."
Write-Host "SSH may ask you to type yes once, then enter the server password once."

Get-Content $pubKeyPath | ssh -p 38221 `
    -o StrictHostKeyChecking=accept-new `
    -o UserKnownHostsFile=$knownHosts `
    root@connect.cqa1.seetacloud.com `
    "umask 077 && mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && sort -u ~/.ssh/authorized_keys -o ~/.ssh/authorized_keys && chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys"

Write-Host "Done. Now test with:"
Write-Host ".\scripts\remote_check_autodl.ps1"
