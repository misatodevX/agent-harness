@echo off
setlocal
set "PROJECT_ROOT=%~dp0"
set "PYTHONPATH=%PROJECT_ROOT%src"
cd /d "%PROJECT_ROOT%"

if "%~1"=="" (
  set "HARNESS_ARGS=run --task examples\checkout"
) else (
  set "HARNESS_ARGS=%*"
)

where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  python -m agent_harness %HARNESS_ARGS%
) else (
  "C:\Users\Andrew\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m agent_harness %HARNESS_ARGS%
)

echo.
pause
