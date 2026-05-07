@echo off
title EMMA Build All FOUs
cd /d "%~dp0"
echo Building all EMMA field-of-use executables...
echo.

echo [1/6] Building Arthroscopic / Orthopedic...
call yarn build:arthro
if errorlevel 1 (echo FAILED: arthro & goto :end)

echo [2/6] Building Mako Robotics...
call yarn build:mako
if errorlevel 1 (echo FAILED: mako & goto :end)

echo [3/6] Building General Surgery...
call yarn build:gensurg
if errorlevel 1 (echo FAILED: gensurg & goto :end)

echo [4/6] Building Flexible Endoscopy...
call yarn build:endo
if errorlevel 1 (echo FAILED: endo & goto :end)

echo [5/6] Building Image-Guided Therapy...
call yarn build:igt
if errorlevel 1 (echo FAILED: igt & goto :end)

echo [6/6] Building Ophthalmic...
call yarn build:ophthalmic
if errorlevel 1 (echo FAILED: ophthalmic & goto :end)

echo.
echo All builds complete! Executables are in src-tauri\target\release\bundle\
echo.

:end
pause
