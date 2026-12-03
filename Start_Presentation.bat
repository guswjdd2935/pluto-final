@echo off
setlocal
set "pluto_env=%USERPROFILE%\anaconda3\envs\pluto"
set "PATH=%pluto_env%;%pluto_env%\Library\bin;%pluto_env%\Scripts;%PATH%"
set "PYTHONUTF8=1"
if exist "%pluto_env%\python.exe" (
    "%pluto_env%\python.exe" -B "%~dp0presentation_server.py"
) else (
    python -B "%~dp0presentation_server.py"
)
if errorlevel 1 pause
