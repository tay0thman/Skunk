@echo off
rem Build the Skunk plug-in (version: src\Version.props).
rem   dist\skunk-<version>-rh9_0-win.yak    the package: drag it onto Rhino 9, or publish it with yak push
rem   dist\Skunk.rhp                        the plug-in alone, for development
dotnet build "%~dp0Skunk\Skunk.csproj" -c Release
if errorlevel 1 (
  echo.
  echo Build failed - dist was not updated.
  exit /b 1
)
echo.
echo Updated %~dp0..\dist
