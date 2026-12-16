@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
python -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
for %%n in (web climate library) do (
    echo.
    echo === %%n ===
    python -m src.main --input examples/%%n.cfg
    if errorlevel 1 exit /b 1
)
