@echo off
echo Building DirectX Screen Capture for Python...

mkdir build 2>nul
cd build

echo Configuring project...
cmake .. -G "Visual Studio 17 2022" -A x64

echo Building project...
cmake --build . --config Release

echo Copying files...
xcopy /Y .\python\* ..\python\* >nul

echo Build completed!
cd ..
pause