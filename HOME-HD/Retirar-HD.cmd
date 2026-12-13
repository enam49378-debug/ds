@echo off
set "PYTHONDONTWRITEBYTECODE=1"
set "TMP=%~dp0tmp"
set "TEMP=%~dp0tmp"
set "PY=C:\Users\jesul\AppData\Local\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" "%~dp0codigo\instalar.py" --restaurar
if errorlevel 1 pause
