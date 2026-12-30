cmake_minimum_required(VERSION 3.20)
project(RUNTIME_AMD_NPU LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_HIP_STANDARD 17)
set(CMAKE_HIP_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
include(CTest)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

option(AMD_HOST_TESTS_ONLY "Only build host-independent queue/config tests" OFF)
set(AMD_COMMON_SRC_DIR "${CMAKE_SOURCE_DIR}/../RUNTIME-AMD-COMMON/src"
    CACHE PATH "Shared AMD runtime source directory")
if(NOT EXISTS "${AMD_COMMON_SRC_DIR}/Pipeline.h")
    message(FATAL_ERROR "RUNTIME-AMD-COMMON not found at ${AMD_COMMON_SRC_DIR}")
endif()
set(ORT_VITISAI_ROOT "${CMAKE_SOURCE_DIR}/deps/ryzenai/deployment" CACHE PATH
    "Ryzen AI VitisAI ONNX Runtime library directory (lib/libonnxruntime.so)")
set(RUNTIME_VERSION_STR "unknown" CACHE STRING "Runtime version")
set(CMAKE_HIP_ARCHITECTURES "gfx1151" CACHE STRING "AMD GPU architecture for HIP kernels")

if(AMD_HOST_TESTS_ONLY)
    add_executable(RUNTIME-AMD-NPU-RING-TEST tests/ring_test.cpp)
    target_include_directories(RUNTIME-AMD-NPU-RING-TEST PRIVATE ${CMAKE_SOURCE_DIR}/src ${AMD_COMMON_SRC_DIR})
    target_compile_options(RUNTIME-AMD-NPU-RING-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    target_link_libraries(RUNTIME-AMD-NPU-RING-TEST PRIVATE pthread)
    add_test(NAME runtime_amd_npu_bounded_ring COMMAND RUNTIME-AMD-NPU-RING-TEST)
    add_executable(RUNTIME-AMD-NPU-CONFIG-TEST tests/config_test.cpp src/Config.cpp)
    target_include_directories(RUNTIME-AMD-NPU-CONFIG-TEST PRIVATE ${CMAKE_SOURCE_DIR}/src ${AMD_COMMON_SRC_DIR})
    target_compile_options(RUNTIME-AMD-NPU-CONFIG-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    add_test(NAME runtime_amd_npu_strict_config COMMAND RUNTIME-AMD-NPU-CONFIG-TEST)
    return()
endif()

if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux")
    message(FATAL_ERROR "RUNTIME-AMD-NPU only supports Linux AMD Ryzen AI boxes")
endif()

enable_language(HIP)

find_package(hip CONFIG QUIET)
if(NOT TARGET hip::host)
    find_library(AMD_HIP_LIBRARY amdhip64 REQUIRED)
endif()
find_package(CURL REQUIRED)
find_package(PkgConfig REQUIRED)
find_package(Threads REQUIRED)
pkg_check_modules(FFMPEG REQUIRED IMPORTED_TARGET libavformat libavcodec libavutil)
find_library(JSONCPP_LIBRARY NAMES jsoncpp REQUIRED)
find_path(JSONCPP_INCLUDE_DIR json/json.h PATH_SUFFIXES jsoncpp REQUIRED)

find_path(ORT_INCLUDE_DIR onnxruntime_cxx_api.h
    HINTS ${CMAKE_SOURCE_DIR}/3rdparty/onnxruntime/include REQUIRED)
find_library(ORT_LIBRARY NAMES onnxruntime
    HINTS ${ORT_VITISAI_ROOT} ${ORT_VITISAI_ROOT}/lib REQUIRED)

set(RUNTIME_SOURCES
    src/Config.cpp
    ${AMD_COMMON_SRC_DIR}/EventBus.cpp
    ${AMD_COMMON_SRC_DIR}/VaapiDecoder.cpp
    src/OnnxEngine.cpp
    ${AMD_COMMON_SRC_DIR}/RtmpEncoder.cpp
    ${AMD_COMMON_SRC_DIR}/HipPreprocess.hip
    src/Pipeline.cpp
    src/main.cpp)
add_executable(RUNTIME ${RUNTIME_SOURCES})
target_include_directories(RUNTIME PRIVATE
    ${CMAKE_SOURCE_DIR}/src
    ${AMD_COMMON_SRC_DIR}
    ${JSONCPP_INCLUDE_DIR}
    ${ORT_INCLUDE_DIR})
target_compile_options(RUNTIME PRIVATE
    $<$<COMPILE_LANGUAGE:CXX>:-Wall;-Wextra;-Wpedantic>
    $<$<AND:$<COMPILE_LANGUAGE:CXX>,$<CONFIG:Release>>:-O3;-DNDEBUG;-ffast-math;-fno-math-errno>
    $<$<AND:$<COMPILE_LANGUAGE:HIP>,$<CONFIG:Release>>:-O3;-ffast-math>)
target_compile_definitions(RUNTIME PRIVATE
    EASYAIOT_AMD_NPU_STRICT=1
    "RUNTIME_VERSION_STR=\"${RUNTIME_VERSION_STR}\"")
set_target_properties(RUNTIME PROPERTIES
    BUILD_RPATH "${ORT_VITISAI_ROOT}/lib;${ORT_VITISAI_ROOT}"
    INSTALL_RPATH "$ORIGIN/../lib")
if(TARGET hip::host)
    set(RUNTIME_HIP_LIBS hip::host)
else()
    set(RUNTIME_HIP_LIBS ${AMD_HIP_LIBRARY})
endif()
target_link_libraries(RUNTIME PRIVATE
    ${RUNTIME_HIP_LIBS}
    ${ORT_LIBRARY}
    PkgConfig::FFMPEG
    ${JSONCPP_LIBRARY}
    CURL::libcurl Threads::Threads dl)

install(TARGETS RUNTIME DESTINATION bin)

if(BUILD_TESTING)
    add_executable(RUNTIME-AMD-NPU-RING-TEST tests/ring_test.cpp)
    target_include_directories(RUNTIME-AMD-NPU-RING-TEST PRIVATE ${CMAKE_SOURCE_DIR}/src ${AMD_COMMON_SRC_DIR})
    target_compile_options(RUNTIME-AMD-NPU-RING-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    target_link_libraries(RUNTIME-AMD-NPU-RING-TEST PRIVATE pthread)
    add_test(NAME runtime_amd_npu_bounded_ring COMMAND RUNTIME-AMD-NPU-RING-TEST)
    add_executable(RUNTIME-AMD-NPU-CONFIG-TEST tests/config_test.cpp src/Config.cpp)
    target_include_directories(RUNTIME-AMD-NPU-CONFIG-TEST PRIVATE ${CMAKE_SOURCE_DIR}/src ${AMD_COMMON_SRC_DIR})
    target_compile_options(RUNTIME-AMD-NPU-CONFIG-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    add_test(NAME runtime_amd_npu_strict_config COMMAND RUNTIME-AMD-NPU-CONFIG-TEST)
endif()
