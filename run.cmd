@echo off
setlocal
set "PROJECT_ROOT=%~dp0"
set "PYTHONPATH=%PROJECT_ROOT%src"

where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  python -m agent_harness %*
) else (
  "C:\Users\Andrew\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m agent_harness %*
)
