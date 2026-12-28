@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PY=
py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set PY=py -3
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set PY=python
if not defined PY (
  echo Python est introuvable. Relance l'installateur d'Unlock : il peut l'installer pour toi.
  echo Python cannot be found. Run the Unlock installer again: it can install it for you.
  pause
  exit /b 1
)
%PY% installation.py retirer & pause & exit /b
