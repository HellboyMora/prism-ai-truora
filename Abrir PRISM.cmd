@echo off
setlocal
cd /d "%~dp0"
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%runtime%" (
  "%runtime%" -B -X utf8 server.py --open
) else (
  python -B -X utf8 server.py --open
)
if errorlevel 1 (
  echo Si PRISM ya se esta ejecutando, abre http://127.0.0.1:8743
  pause
)
endlocal
