@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "TRANSWORLD_SURF_FPS=30"
call "%~dp0Play TransWorld Surf.bat" %*
exit /b %ERRORLEVEL%
