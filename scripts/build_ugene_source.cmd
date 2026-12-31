@echo off
rem Clean full rebuild of UGENE 53.1 from source, including the in-tree OpenCloning plugin.
rem
rem Usage: scripts\build_ugene_source.cmd [build-dir] [ugene-source-dir]
rem
rem Requires the Qt 5.15.2 + MSVC x64 toolchain (D:\bin\Qt\qtdev_env.bat, see AGENTS.md).
rem An existing build directory is removed first, so every target is compiled from scratch.
rem Runtime outputs go to <build-dir>\dist (ugeneui.exe, ugenecl.exe, U2*.dll, plugins\...);
rem scripts\build_portable.py --ugene-build <build-dir>\dist copies them into the portable package.
setlocal

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "PROJECT_DIR=%%~fI"
set "BUILD_DIR=%~1"
if "%BUILD_DIR%"=="" set "BUILD_DIR=D:\bin\ugene\build-full-53.1"
set "UGENE_SRC=%~2"
if "%UGENE_SRC%"=="" set "UGENE_SRC=%PROJECT_DIR%\sources\ugene"
set "QTDEV_ENV=%QTDEV_ENV_BAT%"
if "%QTDEV_ENV%"=="" set "QTDEV_ENV=D:\bin\Qt\qtdev_env.bat"

if not exist "%UGENE_SRC%\CMakeLists.txt" (
    echo [ugene-build] UGENE source not found: "%UGENE_SRC%" 1>&2
    exit /b 2
)
if not exist "%UGENE_SRC%\src\plugins\opencloning\CMakeLists.txt" (
    echo [ugene-build] OpenCloning plugin missing under "%UGENE_SRC%\src\plugins\opencloning" 1>&2
    exit /b 2
)
if not exist "%QTDEV_ENV%" (
    echo [ugene-build] Qt/MSVC environment script not found: "%QTDEV_ENV%" 1>&2
    exit /b 2
)
if exist "%BUILD_DIR%" (
    echo [ugene-build] removing previous build directory "%BUILD_DIR%"
    rmdir /s /q "%BUILD_DIR%"
    if exist "%BUILD_DIR%" (
        echo [ugene-build] could not remove "%BUILD_DIR%" ^(locked by another process^?^) 1>&2
        exit /b 2
    )
)

call "%QTDEV_ENV%"
if errorlevel 1 exit /b 1

echo [ugene-build] source : "%UGENE_SRC%"
echo [ugene-build] build  : "%BUILD_DIR%"
echo [ugene-build] Qt     : "%QTDIR%"
echo [ugene-build] jobs   : %NUMBER_OF_PROCESSORS%

cmake -G Ninja -S "%UGENE_SRC%" -B "%BUILD_DIR%" -DCMAKE_BUILD_TYPE=Release "-DQt5_DIR=%QTDIR%\lib\cmake\Qt5"
if errorlevel 1 (
    echo [ugene-build] CMake configure failed 1>&2
    exit /b 1
)

cmake --build "%BUILD_DIR%" --parallel %NUMBER_OF_PROCESSORS% > "%BUILD_DIR%\build.log" 2>&1
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" (
    echo [ugene-build] build failed with exit code %RC%, see "%BUILD_DIR%\build.log" 1>&2
    exit /b %RC%
)
echo [ugene-build] done: "%BUILD_DIR%\dist"
exit /b 0
