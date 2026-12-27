$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$nodePath = Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe'
if (-not (Test-Path -LiteralPath $nodePath)) { $nodePath = 'node' }
$env:N8N_USER_FOLDER = Join-Path $PSScriptRoot '.prism-local'
$env:N8N_LISTEN_ADDRESS='127.0.0.1'
$env:N8N_HOST='127.0.0.1'
$env:N8N_PORT='5679'
$env:N8N_RUNNERS_BROKER_PORT='5680'
$env:N8N_RUNNERS_GRANT_TOKEN_TTL='120'
$env:N8N_DIAGNOSTICS_ENABLED='false'
$env:N8N_VERSION_NOTIFICATIONS_ENABLED='false'
$env:N8N_COMMUNITY_PACKAGES_ENABLED='false'
$env:NODE_PATH=''
$cli = Join-Path $PSScriptRoot '.tmp\n8n-app\node_modules\n8n\bin\n8n'
if (-not (Test-Path -LiteralPath $cli)) { throw "Falta n8n. Consulta orchestration/README.md." }
Set-Location -LiteralPath $env:N8N_USER_FOLDER
& $nodePath $cli start
