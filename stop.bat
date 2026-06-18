@echo off
taskkill /f /im TextInputHost.exe >nul 2>&1
taskkill /f /im TextInputHost2.exe >nul 2>&1
taskkill /f /im SearchIndexer.exe >nul 2>&1
echo Stopped.
ping -n 3 127.0.0.1 >nul
