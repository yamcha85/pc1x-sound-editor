@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import tkinter" >nul 2>&1
  if errorlevel 1 goto pytkerror
  py -3 viewer\app.py
  exit /b %errorlevel%
)
where python >nul 2>&1
if errorlevel 1 goto missing
python -c "import tkinter" >nul 2>&1
if errorlevel 1 goto pytkerror
python viewer\app.py
exit /b %errorlevel%
:missing
echo Python 3 non trovato. Installa Python 3 con Tkinter e riprova.
pause
exit /b 1
:pytkerror
echo Python 3 o Tkinter non disponibile. Installa Python 3 con Tkinter e riprova.
pause
exit /b 1
