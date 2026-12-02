@echo off
rem Builds dist\TerminalSaver.scr, the Windows screensaver. Needs Python 3.10+ and PyInstaller.
cd /d "%~dp0.."
python -m PyInstaller --onefile --windowed --name TerminalSaverScr --collect-submodules scenes --paths . --distpath build\scr --workpath build --noconfirm screensaver.py || exit /b 1
copy /y build\scr\TerminalSaverScr.exe dist\TerminalSaver.scr || exit /b 1
echo.
echo Built dist\TerminalSaver.scr. Right-click it and choose Install, or Test to try it.
