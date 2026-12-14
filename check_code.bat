@echo off

setlocal EnableExtensions EnableDelayedExpansion

cd /d "%~dp0"

echo -----------------------------------
echo Beware of false positives!
echo -----------------------------------

set "runPyupgrade=0"
if /I "%~1"=="--fix" set "runPyupgrade=1"
if /I "%~1"=="--pyupgrade" set "runPyupgrade=1"

echo.
echo -----------------------------------
echo [compile] Compiling Python files...
echo -----------------------------------
python -Wall "%~dp0compile_all.py"
if errorlevel 1 exit /b %errorlevel%

echo.
echo -----------------------------------
echo [import] Importing Python modules...
echo -----------------------------------
python -Wall "%~dp0import_all.py"
if errorlevel 1 exit /b %errorlevel%

echo.
echo -----------------------------------
echo [ruff] Running ruff...
echo -----------------------------------
where.exe ruff >nul 2>nul
if errorlevel 1 (
    echo Skipping ruff: command not found.
) else (
    ruff check .
    if errorlevel 1 exit /b !errorlevel!
)

echo.
echo -----------------------------------
echo [mypy] Running mypy...
echo -----------------------------------
where.exe mypy >nul 2>nul
if errorlevel 1 (
    echo Skipping mypy: command not found.
) else (
    mypy .
    if errorlevel 1 exit /b !errorlevel!
)

echo.
echo -----------------------------------
echo [pyflakes] Running pyflakes...
echo -----------------------------------
where.exe pyflakes >nul 2>nul
if errorlevel 1 (
    echo Skipping pyflakes: command not found.
) else (
    pyflakes game main.py
    if errorlevel 1 exit /b !errorlevel!
)

echo.
echo -----------------------------------
echo [pyright] Running pyright...
echo -----------------------------------
where.exe pyright >nul 2>nul
if errorlevel 1 (
    echo Skipping pyright: command not found.
) else (
    pyright .
    if errorlevel 1 exit /b !errorlevel!
)

echo.
echo -----------------------------------
echo [pylint] Running pylint...
echo -----------------------------------
where.exe pylint >nul 2>nul
if errorlevel 1 (
    echo Skipping pylint: command not found.
) else (
    pylint --recursive=y game main.py
    if errorlevel 1 exit /b !errorlevel!
)

echo Check finished without errors.
