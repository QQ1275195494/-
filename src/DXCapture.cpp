#include "DXCapture.h"
#include <iostream>

DXCapture::DXCapture() {}

DXCapture::~DXCapture() {
    Cleanup();
}

bool DXCapture::Initialize(int output_index) {
    if (!CreateD3DDevice()) {
        std::cerr << "Failed to create D3D device" << std::endl;
        return false;
    }
    
    if (!SetupDuplication(output_index)) {
        std::cerr << "Failed to setup duplication" << std::endl;
        return false;
    }
    
    if (!CreateStagingTexture()) {
        std::cerr << "Failed to create staging texture" << std::endl;
        return false;
    }
    
    std::cout << "DirectX Capture initialized: " << m_width << "x" << m_height << std::endl;
    return true;
}

bool DXCapture::CreateD3DDevice() {
    D3D_FEATURE_LEVEL featureLevels[] = { D3D_FEATURE_LEVEL_11_0 };
    
    HRESULT hr = D3D11CreateDevice(
        nullptr,
        D3D_DRIVER_TYPE_HARDWARE,
        nullptr,
        0,
        featureLevels,
        1,
        D3D11_SDK_VERSION,
        &m_device,
        nullptr,
        &m_context
    );
    
    if (FAILED(hr)) {
        std::cerr << "D3D11CreateDevice failed: 0x" << std::hex << hr << std::endl;
        return false;
    }
    
    hr = m_device->QueryInterface(__uuidof(IDXGIDevice), (void**)&m_dxgiDevice);
    if (FAILED(hr)) {
        std::cerr << "QueryInterface IDXGIDevice failed" << std::endl;
        return false;
    }
    
    hr = m_dxgiDevice->GetAdapter(&m_adapter);
    if (FAILED(hr)) {
        std::cerr << "GetAdapter failed" << std::endl;
        return false;
    }
    
    return true;
}

bool DXCapture::SetupDuplication(int output_index) {
    HRESULT hr = m_adapter->EnumOutputs(output_index, &m_output);
    if (FAILED(hr)) {
        std::cerr << "EnumOutputs failed for output " << output_index << std::endl;
        return false;
    }
    
    DXGI_OUTPUT_DESC outputDesc;
    hr = m_output->GetDesc(&outputDesc);
    if (FAILED(hr)) {
        std::cerr << "GetDesc failed" << std::endl;
        return false;
    }
    
    m_width = outputDesc.DesktopCoordinates.right - outputDesc.DesktopCoordinates.left;
    m_height = outputDesc.DesktopCoordinates.bottom - outputDesc.DesktopCoordinates.top;
    m_stride = m_width * 4; // BGRA格式
    
    hr = m_output->QueryInterface(__uuidof(IDXGIOutput1), (void**)&m_output1);
    if (FAILED(hr)) {
        std::cerr << "QueryInterface IDXGIOutput1 failed" << std::endl;
        return false;
    }
    
    hr = m_output1->DuplicateOutput(m_device, &m_duplication);
    if (FAILED(hr)) {
        std::cerr << "DuplicateOutput failed: 0x" << std::hex << hr << std::endl;
        return false;
    }
    
    return true;
}

bool DXCapture::CreateStagingTexture() {
    D3D11_TEXTURE2D_DESC desc = {};
    desc.Width = m_width;
    desc.Height = m_height;
    desc.MipLevels = 1;
    desc.ArraySize = 1;
    desc.Format = m_format;
    desc.SampleDesc.Count = 1;
    desc.SampleDesc.Quality = 0;
    desc.Usage = D3D11_USAGE_STAGING;
    desc.BindFlags = 0;
    desc.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
    desc.MiscFlags = 0;
    
    HRESULT hr = m_device->CreateTexture2D(&desc, nullptr, &m_stagingTexture);
    if (FAILED(hr)) {
        std::cerr << "CreateTexture2D failed" << std::endl;
        return false;
    }
    
    return true;
}

bool DXCapture::CaptureFrame(BYTE* output_buffer, int buffer_size) {
    if (buffer_size < m_height * m_stride) {
        std::cerr << "Buffer too small" << std::endl;
        return false;
    }
    
    IDXGIResource* desktopResource = nullptr;
    DXGI_OUTDUPL_FRAME_INFO frameInfo;
    
    HRESULT hr = m_duplication->AcquireNextFrame(33, &frameInfo, &desktopResource);
    if (hr == DXGI_ERROR_WAIT_TIMEOUT) {
        return false;
    }
    if (FAILED(hr)) {
        std::cerr << "AcquireNextFrame failed: 0x" << std::hex << hr << std::endl;
        return false;
    }
    
    ID3D11Texture2D* desktopTexture = nullptr;
    hr = desktopResource->QueryInterface(__uuidof(ID3D11Texture2D), (void**)&desktopTexture);
    if (FAILED(hr)) {
        std::cerr << "QueryInterface ID3D11Texture2D failed" << std::endl;
        desktopResource->Release();
        return false;
    }
    
    m_context->CopyResource(m_stagingTexture, desktopTexture);
    
    D3D11_MAPPED_SUBRESOURCE mappedResource;
    hr = m_context->Map(m_stagingTexture, 0, D3D11_MAP_READ, 0, &mappedResource);
    if (FAILED(hr)) {
        std::cerr << "Map failed" << std::endl;
        desktopTexture->Release();
        desktopResource->Release();
        return false;
    }
    
    // 复制数据到输出缓冲区
    BYTE* source = static_cast<BYTE*>(mappedResource.pData);
    for (int y = 0; y < m_height; ++y) {
        memcpy(output_buffer + y * m_stride, source + y * mappedResource.RowPitch, m_stride);
    }
    
    m_context->Unmap(m_stagingTexture, 0);
    desktopTexture->Release();
    desktopResource->Release();
    m_duplication->ReleaseFrame();
    
    return true;
}

void DXCapture::Cleanup() {
    if (m_duplication) m_duplication->Release();
    if (m_output1) m_output1->Release();
    if (m_output) m_output->Release();
    if (m_stagingTexture) m_stagingTexture->Release();
    if (m_adapter) m_adapter->Release();
    if (m_dxgiDevice) m_dxgiDevice->Release();
    if (m_context) m_context->Release();
    if (m_device) m_device->Release();
    
    m_duplication = nullptr;
    m_output1 = nullptr;
    m_output = nullptr;
    m_stagingTexture = nullptr;
    m_adapter = nullptr;
    m_dxgiDevice = nullptr;
    m_context = nullptr;
    m_device = nullptr;
}