$ErrorActionPreference = "Stop"

$hostName = "connect.cqa1.seetacloud.com"
$port = "38221"
$user = "root"
$remoteRoot = "/root/autodl-tmp/paperlab"
$key = "$env:USERPROFILE\.ssh\id_ed25519_seetacloud_autodl"
. (Join-Path $PSScriptRoot "project_paths.ps1")
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$projectOutputRoot = Get-ChatGPTProjectOutputRoot
$knownHosts = Join-Path $projectOutputRoot "_runtime\.ssh_runtime\known_hosts"

New-Item -ItemType Directory -Force -Path (Split-Path $knownHosts -Parent) | Out-Null

$sshBase = @(
    "-i", $key,
    "-p", $port,
    "-o", "BatchMode=yes",
    "-o", "ConnectTimeout=15",
    "-o", "StrictHostKeyChecking=accept-new",
    "-o", "UserKnownHostsFile=$knownHosts"
)

$remote = "${user}@${hostName}"
$remoteTarget = "${remote}:$remoteRoot/"

ssh @sshBase $remote "mkdir -p $remoteRoot"

$sourceItems = @(
    "README.md",
    "requirements-server.txt",
    "configs",
    "experiments",
    "scripts",
    "project_paths.py"
)

foreach ($item in $sourceItems) {
    $sourcePath = Join-Path $projectRoot $item
    if (Test-Path $sourcePath) {
        scp -i $key `
            -P $port `
            -o BatchMode=yes `
            -o StrictHostKeyChecking=accept-new `
            -o UserKnownHostsFile=$knownHosts `
            -r $sourcePath $remoteTarget
    }
}

$artifactItems = @(
    "docs",
    "notes",
    "results",
    "data",
    "papers"
)

foreach ($item in $artifactItems) {
    $artifactPath = Join-Path $projectOutputRoot $item
    if (Test-Path $artifactPath) {
        scp -i $key `
            -P $port `
            -o BatchMode=yes `
            -o StrictHostKeyChecking=accept-new `
            -o UserKnownHostsFile=$knownHosts `
            -r $artifactPath $remoteTarget
    }
}

ssh @sshBase $remote "cd $remoteRoot && find . -maxdepth 2 -type f | sort | head -50"
