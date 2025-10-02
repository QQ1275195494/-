import numpy as np
import cv2
from typing import Optional, Tuple
import sys
import os

# 添加模块路径
sys.path.append(os.path.dirname(__file__))

try:
    from . import dxcapture
except ImportError:
    # 如果直接导入失败，尝试从构建目录导入
    build_dir = os.path.join(os.path.dirname(__file__), '..', 'build', 'python')
    if os.path.exists(build_dir):
        sys.path.append(build_dir)
    from . import dxcapture

class ScreenCapture:
    """Python封装的屏幕捕获类"""
    
    def __init__(self, output_index: int = 0):
        """
        初始化屏幕捕获
        
        Args:
            output_index: 显示器索引 (0=主显示器)
        """
        self._capture = dxcapture.DXCapture(output_index)
        self._width, self._height = self._capture.get_resolution()
        
    def capture(self, format: str = 'bgr') -> Optional[np.ndarray]:
        """
        捕获一帧
        
        Args:
            format: 输出格式 ('bgr', 'bgra', 'rgb')
            
        Returns:
            numpy数组或None（无新帧时）
        """
        if format == 'bgr':
            frame = self._capture.capture_frame_bgr()
        elif format == 'bgra':
            frame = self._capture.capture_frame()
        else:
            raise ValueError("Format must be 'bgr' or 'bgra'")
            
        if frame is None or frame.size == 0:
            return None
            
        return np.array(frame)
    
    def get_resolution(self) -> Tuple[int, int]:
        """获取屏幕分辨率"""
        return self._width, self._height
    
    def __enter__(self):
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass  # 清理在C++端自动处理

# 便捷函数
def create_capture(output_index: int = 0) -> ScreenCapture:
    """创建屏幕捕获实例"""
    return ScreenCapture(output_index)

def list_displays() -> list:
    """列出可用显示器（简化版本）"""
    # 这里可以扩展为检测多显示器
    displays = []
    try:
        # 尝试初始化不同索引的显示器
        for i in range(4):  # 假设最多4个显示器
            try:
                cap = ScreenCapture(i)
                displays.append({
                    'index': i,
                    'resolution': cap.get_resolution(),
                    'primary': i == 0
                })
            except:
                break
    except:
        displays = [{'index': 0, 'resolution': (1920, 1080), 'primary': True}]
    
    return displays