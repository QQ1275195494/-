#!/usr/bin/env python3
"""
Build script for dxcapture package.
"""

import os
import sys
import subprocess
import shutil

def build_package():
    """Build the dxcapture package."""
    print("Building dxcapture package...")
    
    # 清理旧的构建文件
    for dir_name in ['build', 'dist', 'dxcapture.egg-info']:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"Cleaned {dir_name}")
    
    # 构建wheel包
    try:
        subprocess.check_call([sys.executable, 'setup.py', 'bdist_wheel'])
        print("✅ Package built successfully!")
        
        # 列出生成的wheel文件
        dist_dir = 'dist'
        if os.path.exists(dist_dir):
            wheels = [f for f in os.listdir(dist_dir) if f.endswith('.whl')]
            print(f"Generated wheels: {wheels}")
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        return False
    
    return True

def install_package():
    """Install the built package."""
    dist_dir = 'dist'
    if not os.path.exists(dist_dir):
        print("❌ No dist directory found. Please build first.")
        return False
    
    wheels = [f for f in os.listdir(dist_dir) if f.endswith('.whl')]
    if not wheels:
        print("❌ No wheel files found.")
        return False
    
    # 安装最新的wheel
    latest_wheel = sorted(wheels)[-1]
    wheel_path = os.path.join(dist_dir, latest_wheel)
    
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', wheel_path, '--force-reinstall'])
        print(f"✅ Package installed successfully: {latest_wheel}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    if build_package():
        if len(sys.argv) > 1 and sys.argv[1] == '--install':
            install_package()
