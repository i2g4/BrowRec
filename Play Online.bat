@echo off
title BrowRec with other players
cd /d "%~dp0"
if not exist site\public\Build\out.json (
  echo.
  echo   The game is not converted yet. Double-click Convert.bat first.
  echo.
  pause
  exit /b
)
tools\python\python.exe -I online\client.py 8081 https://server.browrec.workers.dev online\key.txt "" --open
if "%BROWREC_NOPAUSE%"=="" pause
