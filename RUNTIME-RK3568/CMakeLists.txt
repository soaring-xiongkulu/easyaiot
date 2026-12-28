cmake_minimum_required(VERSION 3.16)

project(RUNTIME_RK3568 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

include(CheckCXXCompilerFlag)
include(CheckIPOSupported)
include(CTest)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

# This module is intentionally not portable. A successful configure means the
# resulting binary can only target an RK3568-class aarch64 Linux device.
string(TOLOWER "${CMAKE_SYSTEM_PROCESSOR}" EASYAIOT_PROCESSOR)
if(NOT EASYAIOT_PROCESSOR MATCHES "^(aarch64|arm64)$")
    message(FATAL_ERROR
        "RUNTIME-RK3568 only supports RK3568/aarch64. "
        "Use an aarch64 RK3568 toolchain or configure directly on the box.")
endif()

set(ROCKCHIP_SDK_ROOT "" CACHE PATH "Rockchip RKNN/RGA/MPP SDK root")
set(RUNTIME_VERSION_STR "unknown" CACHE STRING "Runtime version")

find_package(OpenCV QUIET
    COMPONENTS core imgproc imgcodecs
    OPTIONAL_COMPONENTS geometry)
if(NOT OpenCV_FOUND)
    # Debian-based images can install these components without the OpenCV metapackage.
    find_path(OPENCV_COMPONENT_INCLUDE_DIR opencv2/core.hpp PATH_SUFFIXES opencv4 REQUIRED)
    find_library(OPENCV_CORE_LIBRARY NAMES opencv_core REQUIRED)
    find_library(OPENCV_IMGPROC_LIBRARY NAMES opencv_imgproc REQUIRED)
    find_library(OPENCV_IMGCODECS_LIBRARY NAMES opencv_imgcodecs REQUIRED)
    set(OpenCV_INCLUDE_DIRS ${OPENCV_COMPONENT_INCLUDE_DIR})
    set(OpenCV_LIBS ${OPENCV_CORE_LIBRARY} ${OPENCV_IMGPROC_LIBRARY} ${OPENCV_IMGCODECS_LIBRARY})
    if(EXISTS "${OPENCV_COMPONENT_INCLUDE_DIR}/opencv2/geometry.hpp")
        find_library(OPENCV_GEOMETRY_LIBRARY NAMES opencv_geometry REQUIRED)
        list(APPEND OpenCV_LIBS ${OPENCV_GEOMETRY_LIBRARY})
    endif()
endif()

find_package(glog CONFIG QUIET)
if(TARGET glog::glog)
    set(GLOG_LINK_LIBS glog::glog)
else()
    find_library(GLOG_LIBRARY NAMES glog REQUIRED)
    set(GLOG_LINK_LIBS ${GLOG_LIBRARY})
endif()

find_library(JSONCPP_LIBRARY NAMES jsoncpp REQUIRED)
find_path(JSONCPP_INCLUDE_DIR json/json.h PATH_SUFFIXES jsoncpp REQUIRED)
if(NOT CMAKE_CROSSCOMPILING)
    find_package(PkgConfig QUIET)
    if(PkgConfig_FOUND)
        pkg_check_modules(FFMPEG QUIET IMPORTED_TARGET libavformat libavcodec libavutil)
    endif()
endif()
if(TARGET PkgConfig::FFMPEG)
    set(FFMPEG_LINK_LIBS PkgConfig::FFMPEG)
else()
    find_library(AVCODEC_LIBRARY NAMES avcodec REQUIRED)
    find_library(AVFORMAT_LIBRARY NAMES avformat REQUIRED)
    find_library(AVUTIL_LIBRARY NAMES avutil REQUIRED)
    set(FFMPEG_LINK_LIBS ${AVFORMAT_LIBRARY} ${AVCODEC_LIBRARY} ${AVUTIL_LIBRARY})
endif()
find_library(INIH_LIBRARY NAMES inih)
find_library(PUGIXML_LIBRARY NAMES pugixml)

set(ROCKCHIP_HINTS
    ${ROCKCHIP_SDK_ROOT}
    ${ROCKCHIP_SDK_ROOT}/rknpu2/runtime/Linux/librknn_api
    ${ROCKCHIP_SDK_ROOT}/rknpu2/runtime/Linux/librknn_api/aarch64
    ${ROCKCHIP_SDK_ROOT}/librga
    ${ROCKCHIP_SDK_ROOT}/mpp
    /usr /usr/local /opt/rockchip /opt/rknn
)

find_path(RKNN_INCLUDE_DIR rknn_api.h
    HINTS ${ROCKCHIP_HINTS}
    PATH_SUFFIXES include rknpu2/runtime/Linux/librknn_api/include)
find_library(RKNN_LIBRARY NAMES rknnrt
    HINTS ${ROCKCHIP_HINTS}
    PATH_SUFFIXES lib lib64 aarch64)
find_path(RGA_INCLUDE_DIR im2d.hpp
    HINTS ${ROCKCHIP_HINTS}
    PATH_SUFFIXES include include/rga)
find_library(RGA_LIBRARY NAMES rga
    HINTS ${ROCKCHIP_HINTS}
    PATH_SUFFIXES lib lib64)
find_path(MPP_INCLUDE_DIR rk_mpi.h
    HINTS ${ROCKCHIP_HINTS}
    PATH_SUFFIXES include include/rockchip include/rockchip-mpp mpp/inc)
find_library(MPP_LIBRARY NAMES rockchip_mpp mpp
    HINTS ${ROCKCHIP_HINTS}
    PATH_SUFFIXES lib lib64)

foreach(required_var RKNN_INCLUDE_DIR RKNN_LIBRARY RGA_INCLUDE_DIR RGA_LIBRARY MPP_INCLUDE_DIR MPP_LIBRARY)
    if(NOT ${required_var})
        message(FATAL_ERROR
            "Missing required Rockchip dependency ${required_var}. "
            "Install RKNN Runtime, librga and MPP, or set ROCKCHIP_SDK_ROOT.")
    endif()
endforeach()

message(STATUS "RKNN: ${RKNN_INCLUDE_DIR} ${RKNN_LIBRARY}")
message(STATUS "RGA:  ${RGA_INCLUDE_DIR} ${RGA_LIBRARY}")
message(STATUS "MPP:  ${MPP_INCLUDE_DIR} ${MPP_LIBRARY}")

set(RK3568_CPU_FLAGS)
check_cxx_compiler_flag("-mcpu=cortex-a55" RK3568_HAS_A55_MCPU)
if(RK3568_HAS_A55_MCPU)
    list(APPEND RK3568_CPU_FLAGS -mcpu=cortex-a55)
endif()

option(RK3568_ENABLE_LTO "Use LTO on boards with sufficient memory" OFF)
if(RK3568_ENABLE_LTO)
    check_ipo_supported(RESULT RK3568_IPO_SUPPORTED OUTPUT RK3568_IPO_ERROR)
endif()

file(GLOB_RECURSE RUNTIME_SOURCES CONFIGURE_DEPENDS ${CMAKE_SOURCE_DIR}/src/*.cpp)
# RUNTIME is an install(TARGETS) keyword. Preserve it as the executable name.
add_executable(RUNTIME-RK3568 ${RUNTIME_SOURCES})
set_target_properties(RUNTIME-RK3568 PROPERTIES OUTPUT_NAME RUNTIME)
target_include_directories(RUNTIME-RK3568 PRIVATE
    ${CMAKE_SOURCE_DIR}/src
    ${CMAKE_SOURCE_DIR}/3rdparty/cpp-httplib
)
target_include_directories(RUNTIME-RK3568 SYSTEM PRIVATE
    ${OpenCV_INCLUDE_DIRS}
    ${JSONCPP_INCLUDE_DIR}
    ${RKNN_INCLUDE_DIR}
    ${RGA_INCLUDE_DIR}
    ${MPP_INCLUDE_DIR}
)

if(DEFINED ENV{CONDA_PREFIX})
    target_include_directories(RUNTIME-RK3568 PRIVATE $ENV{CONDA_PREFIX}/include/opencv5)
endif()

set(OPTIONAL_LIBS)
if(INIH_LIBRARY)
    list(APPEND OPTIONAL_LIBS ${INIH_LIBRARY})
endif()
if(PUGIXML_LIBRARY)
    list(APPEND OPTIONAL_LIBS ${PUGIXML_LIBRARY})
endif()

target_compile_options(RUNTIME-RK3568 PRIVATE
    $<$<CONFIG:Release>:-O2;-DNDEBUG;-ffast-math;-fno-math-errno>
    $<$<CONFIG:Debug>:-O0;-g3>
    ${RK3568_CPU_FLAGS}
    -Wall -Wextra
)
target_compile_definitions(RUNTIME-RK3568 PRIVATE
    GLOG_USE_GLOG_EXPORT
    EASYAIOT_RK3568_STRICT=1
    "RUNTIME_VERSION_STR=\"${RUNTIME_VERSION_STR}\""
)
target_link_libraries(RUNTIME-RK3568 PRIVATE
    ${OpenCV_LIBS}
    ${FFMPEG_LINK_LIBS}
    ${RKNN_LIBRARY} ${RGA_LIBRARY} ${MPP_LIBRARY}
    ${OPTIONAL_LIBS} ${JSONCPP_LIBRARY} ${GLOG_LINK_LIBS}
    pthread dl
)

add_executable(RUNTIME-RK3568-BENCH
    ${CMAKE_SOURCE_DIR}/tools/rknn_benchmark.cpp
    ${CMAKE_SOURCE_DIR}/src/YoloEngine.cpp
    ${CMAKE_SOURCE_DIR}/src/YoloThreadPool.cpp
    ${CMAKE_SOURCE_DIR}/src/rk3568/platform.cpp
)
target_include_directories(RUNTIME-RK3568-BENCH PRIVATE
    ${CMAKE_SOURCE_DIR}/src
)
target_include_directories(RUNTIME-RK3568-BENCH SYSTEM PRIVATE
    ${OpenCV_INCLUDE_DIRS}
    ${RKNN_INCLUDE_DIR}
    ${RGA_INCLUDE_DIR}
    ${MPP_INCLUDE_DIR}
)
target_compile_options(RUNTIME-RK3568-BENCH PRIVATE
    $<$<CONFIG:Release>:-O2;-DNDEBUG;-ffast-math;-fno-math-errno>
    ${RK3568_CPU_FLAGS}
    -Wall -Wextra
)
target_compile_definitions(RUNTIME-RK3568-BENCH PRIVATE GLOG_USE_GLOG_EXPORT)
target_link_libraries(RUNTIME-RK3568-BENCH PRIVATE
    ${OpenCV_LIBS} ${RKNN_LIBRARY} ${RGA_LIBRARY} ${MPP_LIBRARY} ${GLOG_LINK_LIBS} pthread dl
)

if(RK3568_IPO_SUPPORTED)
    set_property(TARGET RUNTIME-RK3568 RUNTIME-RK3568-BENCH
                 PROPERTY INTERPROCEDURAL_OPTIMIZATION_RELEASE TRUE)
else()
    message(STATUS "IPO/LTO disabled: ${RK3568_IPO_ERROR}")
endif()

# Keep a matched SDK private to this module, even when the BSP ships an older RKNN.
set_target_properties(RUNTIME-RK3568 RUNTIME-RK3568-BENCH PROPERTIES
    INSTALL_RPATH "$ORIGIN/../lib"
    INSTALL_RPATH_USE_LINK_PATH TRUE)
install(TARGETS RUNTIME-RK3568 RUNTIME-RK3568-BENCH RUNTIME DESTINATION bin)
install(FILES "${RKNN_LIBRARY}" DESTINATION lib RENAME librknnrt.so)

if(BUILD_TESTING)
    add_executable(RUNTIME-RK3568-RING-TEST tests/lockfree_ring_test.cpp)
    target_include_directories(RUNTIME-RK3568-RING-TEST PRIVATE ${CMAKE_SOURCE_DIR}/src)
    target_compile_options(RUNTIME-RK3568-RING-TEST PRIVATE ${RK3568_CPU_FLAGS} -O2 -Wall -Wextra)
    target_link_libraries(RUNTIME-RK3568-RING-TEST PRIVATE pthread)
    add_test(NAME runtime_rk3568_lockfree_ring COMMAND RUNTIME-RK3568-RING-TEST)
endif()
