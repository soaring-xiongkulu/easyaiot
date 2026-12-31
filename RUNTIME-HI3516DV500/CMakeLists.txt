cmake_minimum_required(VERSION 3.20)
project(RUNTIME_HI3516DV500 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
include(CTest)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

option(HISI_HOST_TESTS_ONLY "Only build host-independent queue/config tests" OFF)
set(EASYAIOT_HISI_SOC "Hi3516DV500" CACHE STRING "Target SoC for RUNTIME-HI3516DV500")
if(NOT EASYAIOT_HISI_SOC STREQUAL "Hi3516DV500")
    message(FATAL_ERROR "RUNTIME-HI3516DV500 targets Hi3516DV500 only (got ${EASYAIOT_HISI_SOC})")
endif()
set(HISI_SDK_DIR "" CACHE PATH "HiSilicon MPP/SVP SDK directory (contains include/ and lib/)")
set(HISI_THIRDPART_DIR "" CACHE PATH "NVR thirdpart directory (ffmpeg/, curl/, json/)")
set(RUNTIME_VERSION_STR "unknown" CACHE STRING "Runtime version")

if(HISI_HOST_TESTS_ONLY)
    add_executable(RUNTIME-HI3516DV500-RING-TEST tests/ring_test.cpp)
    target_include_directories(RUNTIME-HI3516DV500-RING-TEST PRIVATE src)
    target_compile_options(RUNTIME-HI3516DV500-RING-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    target_link_libraries(RUNTIME-HI3516DV500-RING-TEST PRIVATE pthread)
    add_test(NAME runtime_hi3516dv500_bounded_ring COMMAND RUNTIME-HI3516DV500-RING-TEST)
    add_executable(RUNTIME-HI3516DV500-CONFIG-TEST tests/config_test.cpp src/Config.cpp)
    target_include_directories(RUNTIME-HI3516DV500-CONFIG-TEST PRIVATE src)
    target_compile_options(RUNTIME-HI3516DV500-CONFIG-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    add_test(NAME runtime_hi3516dv500_strict_config COMMAND RUNTIME-HI3516DV500-CONFIG-TEST)
    return()
endif()

if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux")
    message(FATAL_ERROR "RUNTIME-HI3516DV500 only supports Linux HiSilicon edge boards")
endif()

if(NOT HISI_SDK_DIR)
    set(_sdk_candidates
        "$ENV{EASYAIOT_HISI_SDK_DIR}"
        "${CMAKE_SOURCE_DIR}/deps/hisi-sdk"
        "/opt/easyaiot/hisi-sdk"
        "$ENV{HISI_NVR_DIR}/edge-nvr/platforms/hi3519/app/hi19dv500sdk")
    foreach(_candidate IN LISTS _sdk_candidates)
        if(_candidate AND EXISTS "${_candidate}/include/ot_common.h")
            set(HISI_SDK_DIR "${_candidate}")
            break()
        endif()
    endforeach()
endif()
if(NOT EXISTS "${HISI_SDK_DIR}/include/ot_common.h")
    message(FATAL_ERROR "HiSilicon SDK not found. Set -DHISI_SDK_DIR=/path/to/hi19dv500sdk (or EASYAIOT_HISI_SDK_DIR)")
endif()

if(NOT HISI_THIRDPART_DIR)
    set(_tp_candidates
        "$ENV{EASYAIOT_HISI_THIRDPART_DIR}"
        "${CMAKE_SOURCE_DIR}/deps/hisi-thirdpart"
        "$ENV{HISI_NVR_DIR}/edge-nvr/platforms/hi3519/app/thirdpart")
    foreach(_candidate IN LISTS _tp_candidates)
        if(_candidate AND EXISTS "${_candidate}/ffmpeg/include")
            set(HISI_THIRDPART_DIR "${_candidate}")
            break()
        endif()
    endforeach()
endif()

find_package(Threads REQUIRED)

set(_hints_include
    "${HISI_SDK_DIR}/include"
    "${HISI_SDK_DIR}"
    "${HISI_THIRDPART_DIR}/ffmpeg/include"
    "${HISI_THIRDPART_DIR}/curl/include"
    "${HISI_THIRDPART_DIR}"
    "${HISI_THIRDPART_DIR}/json")
set(_hints_lib
    "${HISI_SDK_DIR}/lib"
    "${HISI_THIRDPART_DIR}/ffmpeg/lib"
    "${HISI_THIRDPART_DIR}/curl/lib")

find_path(FFMPEG_INCLUDE_DIR libavformat/avformat.h HINTS ${_hints_include} REQUIRED)
find_library(AVFORMAT_LIBRARY NAMES avformat HINTS ${_hints_lib} REQUIRED)
find_library(AVCODEC_LIBRARY NAMES avcodec HINTS ${_hints_lib} REQUIRED)
find_library(AVUTIL_LIBRARY NAMES avutil HINTS ${_hints_lib} REQUIRED)
find_path(CURL_INCLUDE_DIR curl/curl.h HINTS ${_hints_include} REQUIRED)
find_library(CURL_LIBRARY NAMES curl HINTS ${_hints_lib} REQUIRED)
set(HISI_SDK_LINK_LIBS)
foreach(_sdk_lib
        ss_mpi ss_mpi_sysbind ss_mpi_sysmem ss_mpi_ive ss_mpi_km svp_acl
        protobuf-c securec ot_mpi_isp ss_mpi_isp ss_mpi_ae ss_mpi_awb
        ss_mpi_thermo ss_mpi_nuc dehaze extend_stats drc ldci bnr
        calcflicker ir_auto acs ss_mpi_aidestrip ss_mpi_aibnr ss_mpi_aidrc
        ss_mpi_ai3dnr ss_mpi_mcf ss_mpi_audio ss_mpi_audio_adp voice_engine
        upvqe dnvqe opus heif fileformat mbedtls_harden_adapt ss_mpi_uvc
        ss_ivs_md ot_osal smmz_agent)
    find_file(_sdk_static_${_sdk_lib} NAMES lib${_sdk_lib}.a HINTS ${HISI_SDK_DIR}/lib)
    if(_sdk_static_${_sdk_lib})
        list(APPEND HISI_SDK_LINK_LIBS ${_sdk_static_${_sdk_lib}})
    endif()
endforeach()
if(NOT HISI_SDK_LINK_LIBS)
    find_library(SS_MPI_LIBRARY NAMES ss_mpi HINTS ${_hints_lib} REQUIRED)
    find_library(SS_MPI_SYSBIND_LIBRARY NAMES ss_mpi_sysbind HINTS ${_hints_lib} REQUIRED)
    find_library(SVP_ACL_LIBRARY NAMES svp_acl HINTS ${_hints_lib} REQUIRED)
    find_library(SECUREC_LIBRARY NAMES securec HINTS ${_hints_lib})
    list(APPEND HISI_SDK_LINK_LIBS
        ${SS_MPI_LIBRARY} ${SS_MPI_SYSBIND_LIBRARY}
        ${SVP_ACL_LIBRARY} ${SECUREC_LIBRARY})
endif()

set(RUNTIME_SOURCES
    src/Config.cpp
    src/EventBus.cpp
    src/HisiMedia.cpp
    src/SvpEngine.cpp
    src/RtmpEncoder.cpp
    src/Pipeline.cpp
    src/glibc_compat.cpp
    src/main.cpp)

if(EXISTS "${HISI_THIRDPART_DIR}/json/jsoncpp.cpp")
    list(APPEND RUNTIME_SOURCES "${HISI_THIRDPART_DIR}/json/jsoncpp.cpp")
    set(JSONCPP_INCLUDE_DIR "${HISI_THIRDPART_DIR}")
    set(JSONCPP_LIBRARY "")
else()
    find_path(JSONCPP_INCLUDE_DIR json/json.h PATH_SUFFIXES jsoncpp HINTS ${_hints_include} REQUIRED)
    find_library(JSONCPP_LIBRARY NAMES jsoncpp HINTS ${_hints_lib} REQUIRED)
endif()

set(CMAKE_BUILD_WITH_INSTALL_RPATH ON)
add_executable(RUNTIME ${RUNTIME_SOURCES})
target_include_directories(RUNTIME PRIVATE
    ${CMAKE_SOURCE_DIR}/src
    ${FFMPEG_INCLUDE_DIR}
    ${CURL_INCLUDE_DIR}
    ${JSONCPP_INCLUDE_DIR})
target_include_directories(RUNTIME SYSTEM PRIVATE
    ${HISI_SDK_DIR}/include
    ${HISI_SDK_DIR})
target_compile_options(RUNTIME PRIVATE
    -Wall -Wextra
    $<$<CONFIG:Release>:-O2 -DNDEBUG>)
target_compile_definitions(RUNTIME PRIVATE
    EASYAIOT_HISI_STRICT=1
    "EASYAIOT_HISI_SOC=\"${EASYAIOT_HISI_SOC}\""
    "RUNTIME_VERSION_STR=\"${RUNTIME_VERSION_STR}\"")
target_link_options(RUNTIME PRIVATE
    "-static-libstdc++"
    "-static-libgcc"
    "-Wl,--allow-shlib-undefined"
    "-Wl,-rpath-link,${HISI_SDK_DIR}/lib"
    "-Wl,-rpath-link,${HISI_THIRDPART_DIR}/ffmpeg/lib"
    "-Wl,-rpath-link,${HISI_THIRDPART_DIR}/curl/lib")
target_link_libraries(RUNTIME PRIVATE
    -Wl,--start-group
    ${HISI_SDK_LINK_LIBS}
    -Wl,--end-group
    ${AVFORMAT_LIBRARY}
    ${AVCODEC_LIBRARY}
    ${AVUTIL_LIBRARY}
    ${CURL_LIBRARY}
    ${JSONCPP_LIBRARY}
    Threads::Threads dl m)
set_target_properties(RUNTIME PROPERTIES
    BUILD_RPATH "$ORIGIN/../lib:$ORIGIN/../deps:$ORIGIN/../deps/lib"
    INSTALL_RPATH "$ORIGIN/../lib:$ORIGIN/../deps:$ORIGIN/../deps/lib")

install(TARGETS RUNTIME DESTINATION bin)

if(BUILD_TESTING)
    add_executable(RUNTIME-HI3516DV500-RING-TEST tests/ring_test.cpp)
    target_include_directories(RUNTIME-HI3516DV500-RING-TEST PRIVATE src)
    target_compile_options(RUNTIME-HI3516DV500-RING-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    target_link_libraries(RUNTIME-HI3516DV500-RING-TEST PRIVATE pthread)
    add_test(NAME runtime_hi3516dv500_bounded_ring COMMAND RUNTIME-HI3516DV500-RING-TEST)
    add_executable(RUNTIME-HI3516DV500-CONFIG-TEST tests/config_test.cpp src/Config.cpp)
    target_include_directories(RUNTIME-HI3516DV500-CONFIG-TEST PRIVATE src)
    target_compile_options(RUNTIME-HI3516DV500-CONFIG-TEST PRIVATE -O2 -UNDEBUG -Wall -Wextra -Werror)
    add_test(NAME runtime_hi3516dv500_strict_config COMMAND RUNTIME-HI3516DV500-CONFIG-TEST)
endif()
