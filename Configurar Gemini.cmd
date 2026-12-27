@echo off
setlocal
cd /d "%~dp0"
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%runtime%" (
  "%runtime%" -B -X utf8 execution\configurar_gemini.py
) else (
  python -B -X utf8 execution\configurar_gemini.py
)
pause
endlocal
