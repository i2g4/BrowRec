@echo off
setlocal
title BrowRec
cd /d "%~dp0"
if not exist converter\start.py goto zip
set PY=tools\python\python.exe
if exist "%PY%" goto tools
echo.
echo   Getting Python from python.org (once, 11 MB)
if not exist tools\python mkdir tools\python
"%SystemRoot%\System32\curl.exe" -L -f -s -S -o tools\python.zip https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip || goto net
"%SystemRoot%\System32\certutil.exe" -hashfile tools\python.zip SHA256 | "%SystemRoot%\System32\findstr.exe" /i 9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38 >nul || goto wrong
"%SystemRoot%\System32\tar.exe" -xf tools\python.zip -C tools\python || goto unzip
del tools\python.zip
:tools
"%PY%" -W ignore -I converter\start.py
goto end
:net
echo.
echo   STOPPED: could not get Python. Check your internet connection and try again.
goto end
:unzip
echo.
echo   STOPPED: could not unzip Python. Delete the folder tools\python and try again.
goto end
:zip
echo.
echo   STOPPED: BrowRec is still inside the ZIP. Right-click the ZIP, choose "Extract All", and start it from the new folder.
goto end
:wrong
echo.
echo   STOPPED: the Python download is not the file it should be, so it was not used.
:end
if "%BROWREC_NOPAUSE%"=="" pause
