@echo off
rem Installe Unlock. Ce fichier suffit : il telecharge le reste.
chcp 65001 >nul
setlocal
title Unlock
cd /d "%~dp0"
set "PY="
call :chercher
if defined PY goto source
echo Unlock a besoin de Python, un logiciel gratuit. Il manque sur ce PC, ou il est trop ancien.
echo Unlock needs Python, a free program. It is missing on this PC, or it is too old.
where winget >nul 2>nul
if errorlevel 1 goto a_la_main
choice /c ON /n /m "Je l'installe ? Install it now?  O = oui / yes, N = non / no : "
if errorlevel 2 goto a_la_main
winget install --id Python.Python.3.13 -e --source winget --accept-package-agreements --accept-source-agreements
call :chercher
if defined PY goto source
:a_la_main
echo.
echo Installe Python depuis https://www.python.org/downloads/ puis relance ce fichier.
echo Install Python from https://www.python.org/downloads/ then run this file again.
pause
exit /b 1

:source
if exist installation.py goto lancer
echo Telechargement d'Unlock...
echo Downloading Unlock...
set "DOSSIER=%TEMP%\unlock-installation"
if exist "%DOSSIER%" rmdir /s /q "%DOSSIER%"
%PY% -c "import io,sys,urllib.request as u,zipfile as z;z.ZipFile(io.BytesIO(u.urlopen('https://github.com/pe4kk/unlock/archive/refs/heads/main.zip',timeout=120).read())).extractall(sys.argv[1])" "%DOSSIER%"
if errorlevel 1 (
  echo.
  echo Le telechargement a rate. Verifie ta connexion, puis relance ce fichier.
  echo The download failed. Check your connection, then run this file again.
  pause
  exit /b 1
)
cd /d "%DOSSIER%\unlock-main"

:lancer
%PY% installation.py & pause & exit /b

rem Le premier Python assez recent (3.11), avec de quoi afficher une fenetre.
:chercher
call :essai py -3
call :essai python
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do call :essai "%%~D\python.exe"
exit /b

:essai
if defined PY exit /b
%* -c "import tomllib, tkinter" >nul 2>nul && set PY=%*
exit /b
