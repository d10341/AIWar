@echo off
rem Ghep 13 map hoan chinh tu map_parts; chay sau moi lan git pull. Chi can Windows, khong can Python (xem BUILD.md).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0_aiw_src\tools\ghep_map.ps1" %* & pause & exit /b
