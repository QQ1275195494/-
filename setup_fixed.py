from setuptools import setup, Extension
from setuptools.command.build_ext import build_ext
import os
import sys
import platform
import subprocess
import shutil

class CMakeExtension(Extension):
    def __init__(self, name, sourcedir=''):
        Extension.__init__(self, name, sources=[])
        self.sourcedir = os.path.abspath(sourcedir)

class CMakeBuild(build_ext):
    def build_extension(self, ext):
        extdir = os.path.abspath(os.path.dirname(self.get_ext_fullpath(ext.name)))
        
        if not os.path.exists(extdir):
            os.makedirs(extdir)

        cfg = 'Release'
        
        # 强制64位架构
        cmake_args = [
            f'-DCMAKE_LIBRARY_OUTPUT_DIRECTORY={extdir}',
            f'-DCMAKE_BUILD_TYPE={cfg}',
            f'-DPYTHON_EXECUTABLE={sys.executable}',
            '-A', 'x64',  # 强制64位
            '-G', 'Visual Studio 17 2022'
        ]

        # 添加架构检测
        print(f"Python架构: {platform.architecture()[0]}")
        print(f"强制构建: x64")
        
        build_args = ['--config', cfg, '--', '/m']

        if not os.path.exists(self.build_temp):
            os.makedirs(self.build_temp)
            
        print("Building C++ extension with CMake (x64)...")
            
        # 运行CMake配置和构建
        subprocess.check_call(['cmake', ext.sourcedir] + cmake_args, cwd=self.build_temp)
        subprocess.check_call(['cmake', '--build', '.'] + build_args, cwd=self.build_temp)
        
        # 手动复制pyd文件到包目录
        pyd_src = os.path.join(self.build_temp, 'Release', 'dxcapture.pyd')
        pyd_dest = os.path.join(extdir, 'dxcapture', 'dxcapture.pyd')
        
        if os.path.exists(pyd_src):
            # 确保目标目录存在
            os.makedirs(os.path.dirname(pyd_dest), exist_ok=True)
            shutil.copy2(pyd_src, pyd_dest)
            print(f"✅ 已复制: {pyd_src} -> {pyd_dest}")
            print(f"✅ 文件大小: {os.path.getsize(pyd_src)} bytes")
        else:
            print(f"❌ 找不到pyd文件: {pyd_src}")
            # 列出构建目录内容用于调试
            if os.path.exists(self.build_temp):
                print("构建目录内容:")
                for root, dirs, files in os.walk(self.build_temp):
                    for file in files:
                        if file.endswith('.pyd'):
                            print(f"  找到: {os.path.join(root, file)}")

setup(
    name="dxcapture",
    version="0.1.0",
    ext_modules=[CMakeExtension("dxcapture")],
    cmdclass=dict(build_ext=CMakeBuild),
    zip_safe=False,
    packages=["dxcapture"],
    package_dir={"dxcapture": "src/dxcapture"},
    include_package_data=True,
)