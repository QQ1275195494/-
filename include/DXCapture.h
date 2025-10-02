#pragma once
#include <windows.h>
#include <d3d11.h>
#include <dxgi.h>
#include <dxgi1_2.h>
#include <vector>
#include <string>

class DXCapture {
public:
    DXCapture();
    ~DXCapture();
    
    bool Initialize(int output_index = 0);
    bool CaptureFrame(BYTE* output_buffer, int buffer_size);
    void Cleanup();
    
    int GetWidth() const { return m_width; }
    int GetHeight() const { return m_height; }
    int GetStride() const { return m_stride; }
    
private:
    bool CreateD3DDevice();
    bool SetupDuplication(int output_index);
    bool CreateStagingTexture();
    
    ID3D11Device* m_device = nullptr;
    ID3D11DeviceContext* m_context = nullptr;
    IDXGIDevice* m_dxgiDevice = nullptr;
    IDXGIAdapter* m_adapter = nullptr;
    IDXGIOutput* m_output = nullptr;
    IDXGIOutput1* m_output1 = nullptr;
    IDXGIOutputDuplication* m_duplication = nullptr;
    ID3D11Texture2D* m_stagingTexture = nullptr;
    
    int m_width = 0;
    int m_height = 0;
    int m_stride = 0;
    DXGI_FORMAT m_format = DXGI_FORMAT_B8G8R8A8_UNORM;
};