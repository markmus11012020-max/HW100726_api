@echo off
rem Запускает тестовый модуль из текущей папки.
rem Использует .\.venv\Scripts\python.exe, если он есть, иначе python из PATH.
setlocal
cd /d "%~dp0"
if exist ".\venv\Scripts\python.exe" (
    ".\venv\Scripts\python.exe" -u ".\main.py"
) else (
    python -u ".\main.py"
)
endlocal
