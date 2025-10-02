"""
High-performance DirectX screen capture for Python.
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

import sys

# 尝试导入核心模块
try:
    from .core import DXCapture, list_displays, __build_info__
except ImportError as e:
    # 如果是由于缺少C++扩展导致的ImportError，提供更友好的错误信息
    if "dxcapture" in str(e):
        raise ImportError(
            "Failed to import dxcapture C++ extension. "
            "This may be due to:\n"
            "1. Missing Visual C++ Redistributable\n"
            "2. Architecture mismatch (32-bit vs 64-bit)\n"
            "3. Python version mismatch\n"
            "Please ensure you're using compatible versions."
        ) from e
    raise

# 导出公共API
__all__ = ['DXCapture', 'list_displays', '__build_info__']
