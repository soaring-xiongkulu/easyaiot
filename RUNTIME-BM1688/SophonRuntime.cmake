string(TOUPPER "${SOPHON_CHIP}" SOPHON_CHIP_NAME)
set(RUNTIME_MODULE "RUNTIME-${SOPHON_CHIP_NAME}")
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
include(CheckIPOSupported)
include(CTest)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()
option(BM1688_HOST_TESTS_ONLY "Only build host-independent ring/config tests" OFF)
option(BM1684_HOST_TESTS_ONLY "Only build host-independent ring/config tests" OFF)
set(SOPHON_SOURCE_DIR "${CMAKE_CURRENT_LIST_DIR}")
set(SOPHON_SDK_ROOT "" CACHE PATH "${SOPHON_CHIP_NAME} SOPHONSDK root")
set(SOPHON_MEDIA_ROOT "/opt/sophon" CACHE PATH "Sophon OpenCV and FFmpeg installation prefix")
set(RUNTIME_VERSION_STR "unknown" CACHE STRING "Runtime version")

if(BUILD_TESTING OR BM1688_HOST_TESTS_ONLY OR BM1684_HOST_TESTS_ONLY)
    add_executable(${RUNTIME_MODULE}-RING-TEST ${SOPHON_SOURCE_DIR}/tests/ring_test.cpp)
    target_include_directories(${RUNTIME_MODULE}-RING-TEST PRIVATE ${SOPHON_SOURCE_DIR}/src)
    target_compile_options(${RUNTIME_MODULE}-RING-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    target_link_libraries(${RUNTIME_MODULE}-RING-TEST PRIVATE pthread)
    add_test(NAME runtime_${SOPHON_CHIP}_bounded_ring COMMAND ${RUNTIME_MODULE}-RING-TEST)
endif()
if(BM1688_HOST_TESTS_ONLY OR BM1684_HOST_TESTS_ONLY)
    return()
endif()

string(TOLOWER "${CMAKE_SYSTEM_PROCESSOR}" EASYAIOT_PROCESSOR)
if(EASYAIOT_PROCESSOR MATCHES "^(aarch64|arm64)$")
    set(SOPHON_CPU_OPTIONS -mcpu=cortex-a53)
elseif(NOT SOPHON_CHIP STREQUAL "bm1684" OR NOT EASYAIOT_PROCESSOR MATCHES "^(x86_64|amd64)$")
    message(FATAL_ERROR "${RUNTIME_MODULE} does not support ${CMAKE_SYSTEM_PROCESSOR}")
endif()

list(PREPEND CMAKE_PREFIX_PATH
    "${SOPHON_MEDIA_ROOT}/sophon-opencv-latest"
    "${SOPHON_MEDIA_ROOT}/sophon-ffmpeg-latest"
    "${SOPHON_MEDIA_ROOT}"
    "${SOPHON_SDK_ROOT}")
find_package(OpenCV REQUIRED COMPONENTS core imgproc imgcodecs videoio)
find_package(CURL REQUIRED)
find_package(Threads REQUIRED)
find_library(JSONCPP_LIBRARY NAMES jsoncpp REQUIRED)
find_path(JSONCPP_INCLUDE_DIR json/json.h PATH_SUFFIXES jsoncpp REQUIRED)
find_library(AVCODEC_LIBRARY NAMES avcodec
    HINTS "${SOPHON_MEDIA_ROOT}/sophon-ffmpeg-latest/lib" REQUIRED)
find_path(AVCODEC_INCLUDE_DIR libavcodec/avcodec.h
    HINTS "${SOPHON_MEDIA_ROOT}/sophon-ffmpeg-latest/include" REQUIRED)

set(SOPHON_HINTS
    ${SOPHON_SDK_ROOT}
    ${SOPHON_SDK_ROOT}/include
    ${SOPHON_SDK_ROOT}/lib
    /opt/sophon/libsophon-current
    /opt/sophon/sophon-opencv-latest
    /opt/sophon
    /usr /usr/local)

find_path(BMLIB_INCLUDE_DIR bmlib_runtime.h
    HINTS ${SOPHON_HINTS} PATH_SUFFIXES include include/bmlib)
find_path(BMRT_INCLUDE_DIR bmruntime_interface.h
    HINTS ${SOPHON_HINTS} PATH_SUFFIXES include include/bmruntime)
find_path(BMCV_INCLUDE_DIR bmcv_api_ext.h
    HINTS ${SOPHON_HINTS} PATH_SUFFIXES include include/bmcv)
find_library(BMLIB_LIBRARY NAMES bmlib HINTS ${SOPHON_HINTS} PATH_SUFFIXES lib lib64)
find_library(BMRT_LIBRARY NAMES bmrt HINTS ${SOPHON_HINTS} PATH_SUFFIXES lib lib64)
find_library(BMCV_LIBRARY NAMES bmcv HINTS ${SOPHON_HINTS} PATH_SUFFIXES lib lib64)

foreach(required_var
        BMLIB_INCLUDE_DIR BMRT_INCLUDE_DIR BMCV_INCLUDE_DIR
        BMLIB_LIBRARY BMRT_LIBRARY BMCV_LIBRARY)
    if(NOT ${required_var})
        message(FATAL_ERROR
            "Missing ${SOPHON_CHIP_NAME} SOPHONSDK dependency ${required_var}. "
            "Install the ${SOPHON_CHIP_NAME} SDK or set SOPHON_SDK_ROOT.")
    endif()
endforeach()

file(GLOB RUNTIME_SOURCES CONFIGURE_DEPENDS ${SOPHON_SOURCE_DIR}/src/*.cpp)
add_executable(RUNTIME ${RUNTIME_SOURCES})
target_include_directories(RUNTIME PRIVATE
    ${SOPHON_SOURCE_DIR}/src
    ${JSONCPP_INCLUDE_DIR})
target_include_directories(RUNTIME SYSTEM PRIVATE
    ${OpenCV_INCLUDE_DIRS}
    ${AVCODEC_INCLUDE_DIR}
    ${BMLIB_INCLUDE_DIR}
    ${BMRT_INCLUDE_DIR}
    ${BMCV_INCLUDE_DIR})
target_compile_options(RUNTIME PRIVATE
    $<$<CONFIG:Release>:-O3;-DNDEBUG;-ffast-math;-fno-math-errno>
    $<$<CONFIG:Debug>:-O0;-g3>
    ${SOPHON_CPU_OPTIONS}
    -Wall -Wextra -Wpedantic)
target_compile_definitions(RUNTIME PRIVATE
    EASYAIOT_${SOPHON_CHIP_NAME}=1
    "RUNTIME_VERSION_STR=\"${RUNTIME_VERSION_STR}\"")
# Sophon OpenCV publishes its multimedia dependencies as bare library names.
get_filename_component(SOPHON_FFMPEG_LIBRARY_DIR "${AVCODEC_LIBRARY}" DIRECTORY)
get_filename_component(SOPHON_BMLIB_LIBRARY_DIR "${BMLIB_LIBRARY}" DIRECTORY)
target_link_directories(RUNTIME PRIVATE "${SOPHON_FFMPEG_LIBRARY_DIR}" "${SOPHON_BMLIB_LIBRARY_DIR}")
target_link_libraries(RUNTIME PRIVATE
    ${OpenCV_LIBS}
    ${BMLIB_LIBRARY} ${BMRT_LIBRARY} ${BMCV_LIBRARY}
    ${AVCODEC_LIBRARY} ${JSONCPP_LIBRARY}
    CURL::libcurl Threads::Threads dl)

check_ipo_supported(RESULT SOPHON_IPO_SUPPORTED OUTPUT SOPHON_IPO_ERROR)
if(SOPHON_IPO_SUPPORTED)
    set_property(TARGET RUNTIME PROPERTY INTERPROCEDURAL_OPTIMIZATION_RELEASE TRUE)
else()
    message(STATUS "IPO/LTO disabled: ${SOPHON_IPO_ERROR}")
endif()

# The executable target name is also an install(TARGETS) artifact keyword.
install(PROGRAMS "$<TARGET_FILE:RUNTIME>" DESTINATION bin)
