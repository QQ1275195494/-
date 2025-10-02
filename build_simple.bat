@echo off
chcp 65001 >nul
echo Building 64-bit dxcapture package...

:: Clean
rmdir /s build 2>nul
rmdir /s dist 2>nul
rmdir /s dxcapture.egg-info 2>nul

:: Build using setup.py directly
python setup.py bdist_wheel

echo Checking generated files...
dir dist
pause