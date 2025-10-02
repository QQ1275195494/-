import os
import sys
import shutil
from wheel.bdist_wheel import bdist_wheel
from setuptools import setup, find_packages

class PurePythonBinary(bdist_wheel):
    def get_tag(self):
        # 强制使用64位标签
        return ('cp39', 'cp39', 'win_amd64')

# 确保pyd文件存在
pyd_src = r'build_x64\Release\dxcapture.pyd'
pyd_dest = r'src\dxcapture\dxcapture.pyd'

if not os.path.exists(pyd_src):
    print(f"错误: 找不到 {pyd_src}")
    print("请先运行: cmake --build . --config Release")
    sys.exit(1)

# 复制pyd文件到包目录
os.makedirs(os.path.dirname(pyd_dest), exist_ok=True)
shutil.copy2(pyd_src, pyd_dest)
print(f"✅ 已复制: {pyd_src} -> {pyd_dest}")

setup(
    name="dxcapture",
    version="0.1.0",
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    package_data={
        'dxcapture': ['dxcapture.pyd'],
    },
    cmdclass={'bdist_wheel': PurePythonBinary},
    zip_safe=False,
)
