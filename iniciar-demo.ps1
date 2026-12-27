# Arranque de la demo personal, sin instalar nada ni imprimir credenciales.
param([switch]$SinNavegador)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$pythonPath=Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) { $pythonPath=(Get-Command python -ErrorAction Stop).Source }
function Test-PrismReady {
    try {
        $result=Invoke-RestMethod -Uri 'http://127.0.0.1:8743/api/sample' -TimeoutSec 4
        return ($result.checks.Count -eq 200)
    } catch {return $false}
}
function Test-PrismFlow {
    try {
        $result=Invoke-RestMethod -Uri 'http://127.0.0.1:5679/healthz/readiness' -TimeoutSec 3
        return ($result.status -eq 'ok')
    } catch {return $false}
}
$guard = [System.Threading.Mutex]::new($false, 'Local\PrismDemo8743')
try { $acquired = $guard.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $acquired = $true }
if (-not $acquired) {
    $guard.Dispose()
    Write-Output 'Ya se esta abriendo PRISM. Espera a que termine la primera ventana.'
    return
}
try {
if ((Test-Path '.prism-local/workflow-ready') -and (Test-Path '.tmp/n8n-app/node_modules/n8n/bin/n8n') -and -not (Test-PrismFlow)){
    Write-Output 'Iniciando la instancia local de n8n. Puede tardar algunos minutos.'
    $shell=(Get-Process -Id $PID).Path
    $n=Start-Process -FilePath $shell -ArgumentList '-NoProfile','-File','iniciar-n8n.ps1' -WindowStyle Hidden -WorkingDirectory $PSScriptRoot -RedirectStandardOutput '.prism-local/boot.log' -RedirectStandardError '.prism-local/boot-error.log' -PassThru
    $deadline = (Get-Date).AddMinutes(12)
    $ready = $false
    for($i=1;(Get-Date) -lt $deadline;$i++) {
        if (Test-PrismFlow) { $ready=$true; break }
        if ($n.HasExited) { break }
        if ($i % 10 -eq 0) { Write-Output 'Preparando n8n. Deja abierta esta ventana...' }
        Start-Sleep -Seconds 3
    }
    if (-not $ready) {throw 'n8n no pudo iniciar. Para ensayar sin internet usa python server.py --offline --port 8750 --open.'}
}
if (-not (Test-PrismReady)) {
    $web=Start-Process -FilePath $pythonPath -ArgumentList '-B','-X','utf8','server.py' -WindowStyle Hidden -WorkingDirectory $PSScriptRoot -PassThru
    for ($i=0; $i -lt 20 -and -not $web.HasExited; $i++) {
        if (Test-PrismReady) { break }
        Start-Sleep -Seconds 1
    }
    if (-not (Test-PrismReady)) {throw 'PRISM no pudo arrancar en el puerto 8743.'}
}
Write-Output 'PRISM disponible en http://127.0.0.1:8743/'
if (-not $SinNavegador) {Start-Process 'http://127.0.0.1:8743/' -WindowStyle Normal}
} finally {
    $guard.ReleaseMutex()
    $guard.Dispose()
}
