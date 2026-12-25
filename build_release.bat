@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ==================================================
set "APP_VER=3.1.6"
echo   VODKA GTA RPC v%APP_VER% - Release Builder
echo ==================================================
echo.

if not exist "vodka_rpc.py" (
    echo [ERROR] vodka_rpc.py not found in %cd%
    pause
    exit /b 1
)

set "PY_EXE="
REM Pass 1: prefer Python that has BOTH core libs AND winrt (SMTC music)
if exist ".venv\Scripts\python.exe" call :try_py ".venv\Scripts\python.exe" "" "1"
if not defined PY_EXE if exist "venv\Scripts\python.exe" call :try_py "venv\Scripts\python.exe" "" "1"
if not defined PY_EXE (
    for /f "delims=" %%I in ('where python 2^>nul') do call :try_py "%%~I" "" "1"
)
if not defined PY_EXE call :try_py "py" "-3" "1"

REM Pass 2: fallback to Python with core libs (will prompt to install winrt)
if not defined PY_EXE if exist ".venv\Scripts\python.exe" call :try_py ".venv\Scripts\python.exe" "" "0"
if not defined PY_EXE if exist "venv\Scripts\python.exe" call :try_py "venv\Scripts\python.exe" "" "0"
if not defined PY_EXE (
    for /f "delims=" %%I in ('where python 2^>nul') do call :try_py "%%~I" "" "0"
)
if not defined PY_EXE call :try_py "py" "-3" "0"

if not defined PY_EXE (
    echo [ERROR] Could not find a Python with customtkinter, Pillow, and pypresence!
    echo         Run: pip install customtkinter pillow pypresence pyinstaller
    pause
    exit /b 1
)

echo Using Python: %PY_EXE%

"%PY_EXE%" -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERROR] PyInstaller is not installed in this Python environment!
    echo         Run this command and then re-run build_release.bat:
    echo         "%PY_EXE%" -m pip install pyinstaller
    pause
    exit /b 1
)

"%PY_EXE%" -c "from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager; from winrt.windows.storage.streams import DataReader" >nul 2>&1
if errorlevel 1 (
    echo.
    echo [ERROR] Windows SMTC ^(winrt^) is not installed in %PY_EXE%!
    echo         Without it, the built .exe cannot detect music.
    echo         Install it with this command, then re-run build_release.bat:
    echo         "%PY_EXE%" -m pip install winrt-runtime winrt-Windows.Media.Control winrt-Windows.Storage.Streams winrt-Windows.Foundation winrt-Windows.Foundation.Collections
    pause
    exit /b 1
)

echo SMTC ^(winrt^): OK

set "EXTRA_FLAGS=--collect-submodules winrt --collect-binaries winrt --collect-data winrt --collect-all winrt --collect-all winrt.runtime --collect-all winrt.system --collect-all winrt.windows.foundation --collect-all winrt.windows.foundation.collections --collect-all winrt.windows.media.control --collect-all winrt.windows.storage.streams --hidden-import winrt._winrt --hidden-import winrt.windows.media.control --hidden-import winrt.windows.storage.streams"
"%PY_EXE%" -c "import pycaw, comtypes" >nul 2>&1
if errorlevel 1 (
    echo [WARN] Audio ^(pycaw^) is NOT installed in %PY_EXE% - per-app overlay volume will be disabled.
    echo        To enable: "%PY_EXE%" -m pip install pycaw comtypes
) else (
    echo Audio ^(pycaw^): OK
    set "EXTRA_FLAGS=%EXTRA_FLAGS% --collect-all pycaw --collect-all comtypes --hidden-import pycaw --hidden-import pycaw.pycaw --hidden-import comtypes"
)

if exist "icon.png" (
    echo Updating icon.ico from icon.png ^(auto-trimming transparent margins^)...
    "%PY_EXE%" -c "from PIL import Image; im=Image.open('icon.png').convert('RGBA'); b=im.getbbox(); im=im.crop(b) if b else im; s=max(im.size); p=max(1,int(round(s*0.02))); c=Image.new('RGBA',(s+p*2,s+p*2),(0,0,0,0)); c.paste(im,(p+(s-im.width)//2,p+(s-im.height)//2),im); c=c.resize((256,256),Image.Resampling.LANCZOS); c.save('icon.ico',format='ICO',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])"
    if errorlevel 1 (
        echo [WARN] Could not convert icon.png to icon.ico, using existing icon.ico
    )
)

echo [1/3] Building VODKA_GTA_RPC via PyInstaller (--onedir)...
"%PY_EXE%" -m PyInstaller --noconfirm --clean --onedir --windowed ^
    --name "VODKA_GTA_RPC" ^
    --icon "icon.ico" ^
    --add-data "icon.ico;." ^
    --add-data "icon.png;." ^
    --collect-all customtkinter ^
    --hidden-import PIL.ImageTk ^
    --hidden-import PIL.ImageGrab ^
    --hidden-import pypresence ^
    --hidden-import pypresence.types ^
    %EXTRA_FLAGS% ^
    vodka_rpc.py

if errorlevel 1 (
    echo.
    echo [ERROR] PyInstaller build failed!
    pause
    exit /b 1
)

REM Safety net: copy full winrt namespace package from site-packages directly into _internal\winrt
echo Verifying winrt package inside bundle...
"%PY_EXE%" -c "import os, shutil, winrt.windows.media.control as m; src=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(m.__file__)))); dst=os.path.join('dist','VODKA_GTA_RPC','_internal','winrt'); shutil.copytree(src, dst, dirs_exist_ok=True); print('Copied winrt from:', src)"

echo.
echo [2/3] Building Windows Installer via Inno Setup...
set "ISCC="
for %%P in (
    "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
    "%ProgramFiles%\Inno Setup 7\ISCC.exe"
    "%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe"
    "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
    "%ProgramFiles%\Inno Setup 6\ISCC.exe"
    "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
) do (
    if not defined ISCC if exist "%%~P" set "ISCC=%%~P"
)

if not defined ISCC (
    for %%K in (
        "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 7_is1"
        "HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 7_is1"
        "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 7_is1"
        "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1"
        "HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1"
        "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1"
    ) do (
        if not defined ISCC (
            for /f "tokens=2,*" %%A in ('reg query %%~K /v InstallLocation 2^>nul ^| find /i "InstallLocation"') do (
                if exist "%%B\ISCC.exe" set "ISCC=%%B\ISCC.exe"
                if exist "%%BISCC.exe" set "ISCC=%%BISCC.exe"
            )
        )
    )
)

if not defined ISCC (
    where iscc >nul 2>&1 && set "ISCC=iscc"
)

if not defined ISCC (
    echo [WARN] Inno Setup 6/7 not found! Install it from https://jrsoftware.org/isdl.php
    echo        PyInstaller folder is ready at: dist\VODKA_GTA_RPC\
    pause
    exit /b 0
)

echo Using Inno Setup: %ISCC%
"%ISCC%" "installer.iss"
if errorlevel 1 (
    echo [ERROR] Inno Setup compilation failed!
    pause
    exit /b 1
)

echo Computing SHA-256 checksum...
"%PY_EXE%" -c "import hashlib, pathlib; p=pathlib.Path(r'release\VODKA_GTA_RPC_Setup_v%APP_VER%.exe'); h=hashlib.sha256(p.read_bytes()).hexdigest(); pathlib.Path(r'release\SHA256.txt').write_text(f'SHA-256: {h}\n', encoding='utf-8'); print('SHA-256:', h)"

echo.
if exist "%LOCALAPPDATA%\Programs\VODKA GTA RPC\VODKA_GTA_RPC.exe" (
    echo [3/3] Updating installed VODKA GTA RPC silently ^(no clicks needed^)...
    taskkill /f /im VODKA_GTA_RPC.exe >nul 2>&1
    start /wait "" "release\VODKA_GTA_RPC_Setup_v%APP_VER%.exe" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS
    echo.
    echo ==================================================
    echo   DONE! App updated and relaunched automatically!
    echo   Installer saved in: release\
    echo ==================================================
) else (
    echo ==================================================
    echo   DONE! Installer ready in: release\
    echo ==================================================
    if exist "release" explorer "release"
)
pause
exit /b 0

:try_py
if defined PY_EXE exit /b 0
set "_cand=%~1"
set "_arg=%~2"
set "_need_winrt=%~3"
if "%_need_winrt%"=="1" (
    set "_chk=import customtkinter, PIL, pypresence, sys; from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager; print(sys.executable)"
) else (
    set "_chk=import customtkinter, PIL, pypresence, sys; print(sys.executable)"
)
if not "%_arg%"=="" (
    "%_cand%" %_arg% -c "%_chk%" > "%TEMP%\_vodka_py.txt" 2>nul
) else (
    "%_cand%" -c "%_chk%" > "%TEMP%\_vodka_py.txt" 2>nul
)
if not errorlevel 1 (
    set /p PY_EXE=<"%TEMP%\_vodka_py.txt"
)
del "%TEMP%\_vodka_py.txt" 2>nul
exit /b 0
