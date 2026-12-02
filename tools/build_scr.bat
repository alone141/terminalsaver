@echo off
rem Builds the Windows screensavers into dist: TerminalSaver.scr rotates through every scene,
rem and TerminalSaver-NAME.scr shows one. The file name is what picks the scenes, so the
rem copies are identical inside. Needs Python 3.10+ and PyInstaller.
cd /d "%~dp0.."
python -m PyInstaller --onefile --windowed --name TerminalSaverScr --collect-submodules scenes --paths . --distpath build\scr --workpath build --noconfirm screensaver.py || exit /b 1
copy /y build\scr\TerminalSaverScr.exe dist\TerminalSaver.scr || exit /b 1
for /f "tokens=1" %%s in ('python terminalsaver.py --list') do copy /y build\scr\TerminalSaverScr.exe dist\TerminalSaver-%%s.scr || exit /b 1
echo.
echo Built dist\TerminalSaver.scr and one TerminalSaver-NAME.scr per scene.
echo Right-click one and choose Install, or Test to try it.
