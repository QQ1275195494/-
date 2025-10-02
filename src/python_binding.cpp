#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include "DXCapture.h"

namespace py = pybind11;

class PyDXCapture {
public:
    PyDXCapture(int output_index = 0) : capture(new DXCapture()) {
        if (!capture->Initialize(output_index)) {
            throw std::runtime_error("Failed to initialize DXCapture");
        }
    }
    
    ~PyDXCapture() {
        delete capture;
    }
    
    py::array_t<uint8_t> capture_frame() {
        int width = capture->GetWidth();
        int height = capture->GetHeight();
        int stride = capture->GetStride();
        
        // 创建numpy数组 (BGRA格式)
        auto result = py::array_t<uint8_t>({height, width, 4});
        py::buffer_info buf = result.request();
        
        if (capture->CaptureFrame(static_cast<BYTE*>(buf.ptr), buf.size)) {
            return result;
        } else {
            return py::array_t<uint8_t>({0}); // 返回空数组表示没有新帧
        }
    }
    
    py::array_t<uint8_t> capture_frame_bgr() {
        auto bgra_frame = capture_frame();
        if (bgra_frame.size() == 1) { // 空数组
            return py::array_t<uint8_t>({0});
        }
        
        py::buffer_info buf_bgra = bgra_frame.request();
        int height = buf_bgra.shape[0];
        int width = buf_bgra.shape[1];
        
        // 创建BGR数组
        auto bgr_frame = py::array_t<uint8_t>({height, width, 3});
        py::buffer_info buf_bgr = bgr_frame.request();
        
        uint8_t* bgra_ptr = static_cast<uint8_t*>(buf_bgra.ptr);
        uint8_t* bgr_ptr = static_cast<uint8_t*>(buf_bgr.ptr);
        
        // BGRA转BGR
        for (int i = 0; i < height * width; ++i) {
            bgr_ptr[i * 3 + 0] = bgra_ptr[i * 4 + 0]; // B
            bgr_ptr[i * 3 + 1] = bgra_ptr[i * 4 + 1]; // G  
            bgr_ptr[i * 3 + 2] = bgra_ptr[i * 4 + 2]; // R
        }
        
        return bgr_frame;
    }
    
    std::tuple<int, int> get_resolution() {
        return std::make_tuple(capture->GetWidth(), capture->GetHeight());
    }
    
private:
    DXCapture* capture;
};

PYBIND11_MODULE(dxcapture, m) {
    m.doc() = "DirectX screen capture for Python";
    
    py::class_<PyDXCapture>(m, "DXCapture")
        .def(py::init<int>(), py::arg("output_index") = 0)
        .def("capture_frame", &PyDXCapture::capture_frame, "Capture frame in BGRA format")
        .def("capture_frame_bgr", &PyDXCapture::capture_frame_bgr, "Capture frame in BGR format")
        .def("get_resolution", &PyDXCapture::get_resolution, "Get screen resolution");
}