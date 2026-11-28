@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "SURF_EXE=%~dp0build\retail\Release\transworldsurf_retail.exe"
set "SURF_IMAGE=%~dp0TransWorld Surf (USA).iso"
if not exist "%SURF_EXE%" (
 echo TransWorld Surf has not been built yet.
 exit /b 1
)
for %%I in ("%~dp0ISO\*.iso") do (
 if /i "%%~xI"==".iso" if exist "%%~fI" if not exist "%%~fI\" set "SURF_IMAGE=%~dp0ISO"
)
if not exist "%SURF_IMAGE%" (
 echo Put the original USA retail .iso in:
 echo "%~dp0ISO"
 exit /b 1
)
rem Keep diagnostic input, captures and comparison flags out of normal play.
for %%P in (TEMP_RECOMP_ XBE_ URBZ_ TRACY_) do (
 for /f "tokens=1 delims==" %%V in ('set %%P 2^>nul') do set "%%V="
)
if not defined TRANSWORLD_SURF_FPS set "TRANSWORLD_SURF_FPS=60"
set "TEMP_RECOMP_ASSETS=%SURF_IMAGE%"
set "TEMP_RECOMP_SHADER_CACHE_DIR=%~dp0build\retail\shader-cache"
rem Keep the immutable shader owner;use a checked layout for indexed assembly.
set "TEMP_RECOMP_DIRECT_INDEXED_LAYOUT=1"
rem Reuse certified immutable GPU images, including paired Xbox palettes.
set "TEMP_RECOMP_NATIVE_IMAGE_REUSE=1"
set "TEMP_RECOMP_NATIVE_PALETTE_IMAGE_REUSE=1"
set "TEMP_RECOMP_COMPACT_PALETTE=1"
pushd "%~dp0build\retail\Release"
"%SURF_EXE%" %*
set "SURF_RESULT=%ERRORLEVEL%"
popd
exit /b %SURF_RESULT%
