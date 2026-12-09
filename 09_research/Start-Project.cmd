@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv
 if errorlevel 1 goto fail
)
if not exist ".venv\installed" (
 ".venv\Scripts\python.exe" -m pip install -r requirements.txt
 if errorlevel 1 goto fail
 echo ready > ".venv\installed"
)
if not exist "portal\out\index.html" (
 pushd portal
 call npm ci
 if errorlevel 1 goto fail
 call npm run build
 if errorlevel 1 goto fail
 popd
)
".venv\Scripts\python.exe" launch.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Check the error above. Python 3.12 is required.
pause
exit /b 1

