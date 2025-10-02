import sys
import os

# 首先尝试直接导入C++扩展
try:
    # 直接导入编译的C++模块
    from dxcapture import dxcapture as _dx_cpp
    __build_info__ = "C++ Extension"
    DX_CAPTURE_AVAILABLE = True
    print("✅ C++扩展模块加载成功")
except ImportError as e:
    _dx_cpp = None
    __build_info__ = f"C++ Extension Not Available: {e}"
    DX_CAPTURE_AVAILABLE = False
    print(f"❌ C++扩展模块加载失败: {e}")

class DXCapture:
    """High-performance DirectX screen capture."""
    
    def __init__(self, output_index=0):
        if not DX_CAPTURE_AVAILABLE or _dx_cpp is None:
            raise RuntimeError(
                "dxcapture C++ extension not available. "
                "Please ensure the package was built correctly."
            )
        
        self._capture = _dx_cpp.DXCapture(output_index)
        self._width, self._height = self._capture.get_resolution()
        print(f"✅ DirectX捕获初始化成功: {self._width}x{self._height}")
    
    def capture_frame_bgr(self):
        """Capture frame in BGR format"""
        return self._capture.capture_frame_bgr()
    
    def capture_frame(self):
        """Capture frame in BGRA format"""
        return self._capture.capture_frame()
    
    def get_resolution(self):
        """Get screen resolution"""
        return self._capture.get_resolution()
    
    @property
    def width(self):
        """Screen width."""
        return self._width
    
    @property
    def height(self):
        """Screen height."""
        return self._height
    
    @property
    def resolution(self):
        """Screen resolution as (width, height)."""
        return (self._width, self._height)

def list_displays():
    """
    List available displays.
    
    Returns:
        list: List of display information dictionaries
    """
    displays = []
    for i in range(4):
        try:
            cap = DXCapture(i)
            displays.append({
                'index': i,
                'resolution': cap.resolution,
                'primary': i == 0
            })
        except:
            break
    
    return displays
