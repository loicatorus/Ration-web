@echo off
setlocal
cd /d "%~dp0"
echo Creation du raccourci Ration Web sur le Bureau...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$w=New-Object -ComObject WScript.Shell; $desktop=[Environment]::GetFolderPath('Desktop'); $s=$w.CreateShortcut((Join-Path $desktop 'Ration Web.lnk')); $s.TargetPath=(Join-Path '%~dp0' 'demarrer.bat'); $s.WorkingDirectory='%~dp0'; $s.Description='Ration Web - formulation de rations'; $s.Save()"
if errorlevel 1 (
 echo ERREUR: impossible de creer le raccourci.
 pause
 exit /b 1
)
echo.
echo Raccourci cree sur le Bureau : Ration Web
pause
