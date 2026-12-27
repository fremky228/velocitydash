@echo off
cd /d "%~dp0"
set "PY="
for /d %%D in ("%LOCALAPPDATA%\Python\pythoncore-*" "%LOCALAPPDATA%\Programs\Python\Python*" "%ProgramFiles%\Python*") do call :check "%%~D\python.exe"
if not defined PY goto notfound
"%PY%" game.py
if errorlevel 1 pause
exit /b

:check
if not exist %1 exit /b
%1 -c "import pygame" >nul 2>&1
if not errorlevel 1 set "PY=%~1"
exit /b

:notfound
echo Python with pygame not found.
echo Open cmd in this folder, run "where python" and send a screenshot.
pause
