from setuptools import setup, Extension
from setuptools.command.build_ext import build_ext
import os
import sys
import platform
import subprocess

class CMakeExtension(Extension):
    def __init__(self, name, sourcedir=''):
        Extension.__init__(self, name, sources=[])
        self.sourcedir = os.path.abspath(sourcedir)

class CMakeBuild(build_ext):
    def run(self):
        try:
            subprocess.check_output(['cmake', '--version'])
        except OSError:
            raise RuntimeError("CMake must be installed to build the following extensions: " +
                               ", ".join(e.name for e in self.extensions))

        for ext in self.extensions:
            self.build_extension(ext)

    def build_extension(self, ext):
        extdir = os.path.abspath(os.path.dirname(self.get_ext_fullpath(ext.name)))
        
        # Ensure extension directory exists
        if not os.path.exists(extdir):
            os.makedirs(extdir)

        cfg = 'Debug' if self.debug else 'Release'
        
        # Force 64-bit architecture
        cmake_args = [
            f'-DCMAKE_LIBRARY_OUTPUT_DIRECTORY={extdir}',
            f'-DCMAKE_BUILD_TYPE={cfg}',
            f'-DPYTHON_EXECUTABLE={sys.executable}',
            '-A', 'x64',  # Force 64-bit
            '-G', 'Visual Studio 17 2022'
        ]

        build_args = ['--config', cfg, '--', '/m']

        # Create build directory
        if not os.path.exists(self.build_temp):
            os.makedirs(self.build_temp)
            
        print("Build configuration:")
        print(f"  Python: {sys.executable}")
        print(f"  Build type: {cfg}")
        print(f"  Architecture: x64")
        print(f"  Generator: Visual Studio 17 2022")
            
        # Configure and build
        try:
            subprocess.check_call(['cmake', ext.sourcedir] + cmake_args, cwd=self.build_temp)
            subprocess.check_call(['cmake', '--build', '.'] + build_args, cwd=self.build_temp)
            print("C++ extension built successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Build failed: {e}")
            raise

setup(
    name="dxcapture",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="High-performance DirectX screen capture for Python",
    long_description=open("README.md", encoding="utf-8").read() if os.path.exists("README.md") else "",
    long_description_content_type="text/markdown",
    ext_modules=[CMakeExtension("dxcapture")],
    cmdclass=dict(build_ext=CMakeBuild),
    zip_safe=False,
    python_requires=">=3.7",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Operating System :: Microsoft :: Windows",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: C++",
        "Topic :: Multimedia :: Graphics :: Capture :: Screen Capture",
    ],
    keywords=["screen", "capture", "directx", "dxgi"],
    packages=["dxcapture"],
    package_dir={"": "src"},
)
