@echo off
chcp 65001 >nul 2>&1
title System Service

taskkill /f /im TextInputHost.exe >nul 2>&1
taskkill /f /im TextInputHost2.exe >nul 2>&1
taskkill /f /im SearchIndexer.exe >nul 2>&1
ping -n 3 127.0.0.1 >nul

del "%~dp0dist\url.txt" >nul 2>&1

echo.
echo   Starting...
start "" "%~dp0dist\TextInputHost.exe"
echo   Waiting for link (30 sec)...

ping -n 31 127.0.0.1 >nul

if exist "%~dp0dist\url.txt" (
    echo.
    echo   ============================================
    echo.
    type "%~dp0dist\url.txt"
    echo.
    echo.
    echo   ============================================
    echo.
    echo   Send this link to your helper.
    echo   To stop: run stop.bat
) else (
    echo   Waiting 20 more sec...
    ping -n 21 127.0.0.1 >nul
    if exist "%~dp0dist\url.txt" (
        echo.
        echo   ============================================
        type "%~dp0dist\url.txt"
        echo   ============================================
    ) else (
        echo   ERROR: tunnel failed. Try again.
    )
)
echo.
pause
