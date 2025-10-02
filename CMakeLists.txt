cmake_minimum_required(VERSION 3.15)
project(dxcapture LANGUAGES CXX)

# 设置C++标准
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 添加pybind11
if (NOT pybind11_DIR)
    # 尝试查找本地pybind11
    if (EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/thirdparty/pybind11")
        add_subdirectory(thirdparty/pybind11)
    else()
        # 下载pybind11
        include(FetchContent)
        FetchContent_Declare(
            pybind11
            GIT_REPOSITORY https://github.com/pybind/pybind11.git
            GIT_TAG v2.10.0
        )
        FetchContent_MakeAvailable(pybind11)
    endif()
endif()

# 查找Python
find_package(Python REQUIRED COMPONENTS Interpreter Development.Module)

# 打印Python信息用于调试
message(STATUS "Python version: ${Python_VERSION}")
message(STATUS "Python include dirs: ${Python_INCLUDE_DIRS}")
message(STATUS "Python library: ${Python_LIBRARIES}")

# Windows特定设置
if(WIN32)
    add_compile_options(/utf-8)
    add_compile_definitions(UNICODE _UNICODE NOMINMAX)
    
    set(DIRECTX_LIBS 
        d3d11.lib 
        dxgi.lib 
        dxguid.lib
    )
    
    set(WINDOWS_LIBS user32 gdi32)
endif()

# 包含目录
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/include)

# 打印源文件路径用于调试
message(STATUS "Source files:")
message(STATUS "  DXCapture.cpp: ${CMAKE_CURRENT_SOURCE_DIR}/src/DXCapture.cpp")
message(STATUS "  python_binding.cpp: ${CMAKE_CURRENT_SOURCE_DIR}/src/python_binding.cpp")

# 检查源文件是否存在
if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/src/DXCapture.cpp")
    message(FATAL_ERROR "DXCapture.cpp not found at: ${CMAKE_CURRENT_SOURCE_DIR}/src/DXCapture.cpp")
endif()

if(NOT EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/src/python_binding.cpp")
    message(FATAL_ERROR "python_binding.cpp not found at: ${CMAKE_CURRENT_SOURCE_DIR}/src/python_binding.cpp")
endif()

# 创建Python模块 - 使用正确的文件路径
pybind11_add_module(dxcapture
    src/DXCapture.cpp
    src/python_binding.cpp
)

# 设置目标属性
set_target_properties(dxcapture PROPERTIES
    OUTPUT_NAME "dxcapture"
    SUFFIX ".pyd"
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN ON
)

# 链接库
target_link_libraries(dxcapture PRIVATE 
    ${DIRECTX_LIBS}
    ${WINDOWS_LIBS}
)

# 打印构建信息
message(STATUS "Build configuration:")
message(STATUS "  Project: ${PROJECT_NAME}")
message(STATUS "  C++ standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "  Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "  Generator: ${CMAKE_GENERATOR}")

# 安装配置（可选）
if(WIN32)
    # Windows下设置输出目录
    set_target_properties(dxcapture PROPERTIES
        RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}
        LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}
    )
endif()