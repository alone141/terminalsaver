@echo off
rem Builds the Windows animated wallpaper into dist: TerminalWallpaper.exe rotates through every
rem scene, and TerminalWallpaper-NAME.exe shows one. The file name is what picks the scenes, so
rem the copies are identical inside. Needs Python 3.10+ and PyInstaller.
cd /d "%~dp0.."
python -m PyInstaller --onefile --windowed --name TerminalWallpaperExe --collect-submodules scenes --paths . --distpath build\wallpaper --workpath build --noconfirm wallpaper.py || exit /b 1
copy /y build\wallpaper\TerminalWallpaperExe.exe dist\TerminalWallpaper.exe || exit /b 1
for /f "tokens=1" %%s in ('python terminalsaver.py --list') do copy /y build\wallpaper\TerminalWallpaperExe.exe dist\TerminalWallpaper-%%s.exe || exit /b 1
echo.
echo Built dist\TerminalWallpaper.exe and one TerminalWallpaper-NAME.exe per scene.
echo Double-click one to start it. Right-click its icon near the clock to pause or quit.
