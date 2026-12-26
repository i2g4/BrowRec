@echo off
title BrowRec
cd /d "%~dp0"
if not exist site\public\Build\out.json (
  echo.
  echo   The game is not converted yet. Double-click Convert.bat first.
  echo.
  pause
  exit /b
)
tools\python\python.exe -I site\serve.py %*
if "%BROWREC_NOPAUSE%"=="" pause
