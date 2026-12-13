@echo off
chcp 65001 >nul
set "PY=C:\Users\jesul\AppData\Local\Programs\Python\Python312\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -B "%~dp03ds.py" %*
if "%~1"=="" pause
