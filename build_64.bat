@echo off
echo 构建64位dxcapture包...

:: 清理
rmdir /s build 2>nul
rmdir /s dist 2>nul
rmdir /s dxcapture.egg-info 2>nul

:: 设置64位环境变量
set DISTUTILS_USE_SDK=1
set MSSdk=1
set platform=x64
set VSCMD_ARG_TGT_ARCH=x64

:: 使用pip构建（更可靠）
pip wheel . --no-deps -w dist

echo 检查生成的文件...
dir dist

pause