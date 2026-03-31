@echo off
cd /d "%~dp0"
python -m pip install pyinstaller pillow --quiet
pyinstaller --noconfirm --onefile --windowed --name "CombateRPG" --collect-all PIL "hud_combate.py"
echo.
echo Executavel em: dist\CombateRPG.exe
pause
