cmake_minimum_required(VERSION 3.18)
project(RUNTIME_ASCEND_310B LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

include(CTest)
option(ASCEND_HOST_TESTS_ONLY "Build model/config contract tests without CANN" OFF)
set(CANN_ROOT "" CACHE PATH "Root of the installed CANN Toolkit and matching operators")
set(RUNTIME_VERSION_STR "unknown" CACHE STRING "Runtime version")

add_library(ascend_contract STATIC
    src/Config.cpp
    src/Detection.cpp
    src/MediaGeometry.cpp)
target_include_directories(ascend_contract PUBLIC "${CMAKE_CURRENT_SOURCE_DIR}/src")
target_compile_options(ascend_contract PRIVATE -Wall -Wextra -Wpedantic)

if(BUILD_TESTING OR ASCEND_HOST_TESTS_ONLY)
    enable_testing()
    add_executable(ascend_contract_test tests/contract_test.cpp)
    target_link_libraries(ascend_contract_test PRIVATE ascend_contract)
    target_compile_options(ascend_contract_test PRIVATE -Wall -Wextra -Wpedantic)
    add_test(NAME ascend_contract COMMAND ascend_contract_test)
endif()
if(ASCEND_HOST_TESTS_ONLY)
    return()
endif()

if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux" OR
   NOT CMAKE_SYSTEM_PROCESSOR MATCHES "^(aarch64|arm64|x86_64|AMD64)$")
    message(FATAL_ERROR "RUNTIME-ASCEND-310B requires CANN on aarch64 or x86_64 Linux")
endif()

set(cann_hints ${CANN_ROOT} "$ENV{ASCEND_HOME_PATH}" /usr/local/Ascend/cann
    /usr/local/Ascend/ascend-toolkit/latest /usr/local/Ascend/nnrt/latest)
find_path(ASCEND_ACL_INCLUDE acl/acl.h HINTS ${cann_hints}
    PATH_SUFFIXES include "${CMAKE_SYSTEM_PROCESSOR}-linux/include")
find_path(ASCEND_DVPP_INCLUDE acl/dvpp/hi_dvpp.h HINTS ${cann_hints}
    PATH_SUFFIXES include "${CMAKE_SYSTEM_PROCESSOR}-linux/include")
find_library(ASCEND_ACL_LIBRARY NAMES ascendcl HINTS ${cann_hints}
    PATH_SUFFIXES lib64 lib "${CMAKE_SYSTEM_PROCESSOR}-linux/lib64")
find_library(ASCEND_DVPP_LIBRARY NAMES acl_dvpp_mpi HINTS ${cann_hints}
    PATH_SUFFIXES lib64 lib "${CMAKE_SYSTEM_PROCESSOR}-linux/lib64")
if(NOT ASCEND_ACL_INCLUDE OR NOT ASCEND_DVPP_INCLUDE OR
   NOT ASCEND_ACL_LIBRARY OR NOT ASCEND_DVPP_LIBRARY)
    message(FATAL_ERROR "CANN AscendCL and DVPP V2 are required. Install the Toolkit and matching 310B ops, then set CANN_ROOT.")
endif()

find_package(Threads REQUIRED)
find_package(PkgConfig REQUIRED)
pkg_check_modules(ASCEND_FFMPEG REQUIRED IMPORTED_TARGET libavformat libavcodec libavutil)
pkg_check_modules(ASCEND_HTTP REQUIRED IMPORTED_TARGET libcurl jsoncpp)
set(EASYAIOT_HTTPLIB_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../RUNTIME-RK3588/3rdparty/cpp-httplib"
    CACHE PATH "Directory containing a header-only copy of cpp-httplib")
if(NOT EXISTS "${EASYAIOT_HTTPLIB_DIR}/httplib.h")
    pkg_check_modules(ASCEND_HTTPLIB REQUIRED IMPORTED_TARGET cpp-httplib)
endif()
add_executable(ascend_runtime
    src/main.cpp
    src/Demuxer.cpp
    src/Hardware.cpp)
set_target_properties(ascend_runtime PROPERTIES OUTPUT_NAME RUNTIME)
target_include_directories(ascend_runtime SYSTEM PRIVATE
    "${ASCEND_ACL_INCLUDE}" "${ASCEND_DVPP_INCLUDE}")
if(TARGET PkgConfig::ASCEND_HTTPLIB)
    target_link_libraries(ascend_runtime PRIVATE PkgConfig::ASCEND_HTTPLIB)
else()
    target_include_directories(ascend_runtime SYSTEM PRIVATE "${EASYAIOT_HTTPLIB_DIR}")
endif()
target_link_libraries(ascend_runtime PRIVATE ascend_contract Threads::Threads
    PkgConfig::ASCEND_FFMPEG PkgConfig::ASCEND_HTTP "${ASCEND_ACL_LIBRARY}" "${ASCEND_DVPP_LIBRARY}")
target_compile_options(ascend_runtime PRIVATE -Wall -Wextra -Wpedantic)
target_compile_definitions(ascend_runtime PRIVATE "RUNTIME_VERSION_STR=\"${RUNTIME_VERSION_STR}\"")
install(TARGETS ascend_runtime RUNTIME DESTINATION bin)
