import sys
import os
import cv2
import time

# 添加父目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from dxcapture import ScreenCapture, create_capture

def basic_capture_example():
    """基本捕获示例"""
    print("Starting DirectX screen capture...")
    
    # 方法1：直接使用
    with create_capture(0) as capture:
        width, height = capture.get_resolution()
        print(f"Screen resolution: {width}x{height}")
        
        frame_count = 0
        start_time = time.time()
        
        while True:
            frame = capture.capture('bgr')
            if frame is not None:
                frame_count += 1
                
                # 计算FPS
                fps = frame_count / (time.time() - start_time)
                
                # 显示信息
                cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"Frame: {frame_count}", (10, 70), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                cv2.imshow("DirectX Screen Capture", frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    
    cv2.destroyAllWindows()
    print("Capture stopped")

if __name__ == "__main__":
    basic_capture_example()