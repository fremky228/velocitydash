@echo off
cd /d "%~dp0"
set "PY="
set "ICON="
if exist "icon.ico" set "ICON=--icon icon.ico"
for /d %%D in ("%LOCALAPPDATA%\Python\pythoncore-*" "%LOCALAPPDATA%\Programs\Python\Python*" "%ProgramFiles%\Python*") do call :check "%%~D\python.exe"
if not defined PY goto notfound
echo Using: %PY%
"%PY%" -m pip install -U pyinstaller
if errorlevel 1 goto fail
"%PY%" -m PyInstaller --onefile --noconsole --noupx --clean --noconfirm %ICON% --name "Velocity Dash" game.py
if errorlevel 1 goto fail
copy /y "dist\Velocity Dash.exe" "Velocity Dash.exe" >nul
rmdir /s /q build 2>nul
del /q "Velocity Dash.spec" 2>nul
echo.
echo DONE: "%~dp0Velocity Dash.exe"
echo Upload it to virustotal.com and check the Microsoft line before posting.
explorer /select,"%~dp0Velocity Dash.exe"
pause
exit /b

:check
if not exist %1 exit /b
%1 -c "import pygame" >nul 2>&1
if not errorlevel 1 set "PY=%~1"
exit /b

:notfound
echo Python with pygame not found.
echo Open PowerShell in this folder, run "Get-Command python" and send a screenshot.
pause
exit /b

:fail
echo Build failed. Send a screenshot of this window.
pause
