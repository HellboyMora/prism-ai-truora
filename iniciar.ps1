param([switch]$Build, [int]$Port = 8743)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$runtime = Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies'
$pythonPath = Join-Path $runtime 'python\python.exe'
$nodePath = Join-Path $runtime 'node\bin\node.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) { $pythonPath = (Get-Command python -ErrorAction Stop).Source }
if (-not (Test-Path -LiteralPath $nodePath)) { $nodePath = 'node' }
if ($Build -or -not (Test-Path -LiteralPath 'dist\index.html')) {
    if (-not (Test-Path -LiteralPath 'node_modules\vite\bin\vite.js')) {
        throw 'Faltan dependencias. Instala Node 22.12 o superior y ejecuta npm ci.'
    }
    & $nodePath node_modules/typescript/bin/tsc --noEmit
    if ($LASTEXITCODE -ne 0) { throw 'Revisa los errores de TypeScript.' }
    & $nodePath node_modules/vite/bin/vite.js build
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo compilar la web.' }
}
& $pythonPath -B -X utf8 server.py --port $Port
