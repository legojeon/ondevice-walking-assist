cmake_minimum_required(VERSION 3.20)
project(rubikpi_multimodel LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()
add_compile_options(-Wall -Wextra -Wno-unused-parameter -Wno-missing-field-initializers -O3 -march=armv8.2-a+dotprod)

# QAIRT 2.46 헤더 (apt qairt-headers)
set(QNN_INCLUDE_DIR /usr/include CACHE PATH "QNN header root (contains QNN/)")
if(NOT EXISTS ${QNN_INCLUDE_DIR}/QNN/QnnInterface.h)
  message(FATAL_ERROR "QNN headers not found in ${QNN_INCLUDE_DIR}/QNN")
endif()
find_package(Threads REQUIRED)

# GStreamer: 헤더는 third_party/sysroot, 라이브러리는 시스템 런타임 .so.0
set(SYSROOT ${CMAKE_SOURCE_DIR}/third_party/sysroot)
set(GST_INCLUDES ${SYSROOT}/usr/include/gstreamer-1.0 ${SYSROOT}/usr/include/glib-2.0
    ${SYSROOT}/usr/lib/aarch64-linux-gnu/glib-2.0/include)
set(SYSLIB /usr/lib/aarch64-linux-gnu)
set(GST_LIBS ${SYSLIB}/libgstreamer-1.0.so.0 ${SYSLIB}/libgstapp-1.0.so.0 ${SYSLIB}/libgstbase-1.0.so.0
    ${SYSLIB}/libgstallocators-1.0.so.0 ${SYSLIB}/libgstvideo-1.0.so.0 ${SYSLIB}/libgobject-2.0.so.0 ${SYSLIB}/libglib-2.0.so.0)

# VL53L5CX ULD (ST, BSD-3)
add_subdirectory(third_party/vl53l5cx_uld ${CMAKE_BINARY_DIR}/vl53l5cx_uld)

# llama.cpp (third_party/llama.cpp, OpenCL/Adreno 빌드 결과를 링크)
set(LLAMA_DIR ${CMAKE_SOURCE_DIR}/third_party/llama.cpp)
add_library(llama_ext INTERFACE)
target_include_directories(llama_ext INTERFACE ${LLAMA_DIR}/include ${LLAMA_DIR}/ggml/include)
target_link_libraries(llama_ext INTERFACE ${LLAMA_DIR}/build/bin/libllama.so ${LLAMA_DIR}/build/bin/libggml.so
                      ${LLAMA_DIR}/build/bin/libggml-base.so)

# CPU 장면 로직 (하드웨어 불필요): 추적·움직임·긴급 경고
add_library(rpm_scene STATIC src/temporal/temporal.cpp src/alert/emergency.cpp)
target_include_directories(rpm_scene PUBLIC include)
target_link_libraries(rpm_scene PUBLIC Threads::Threads)

add_library(rpm_pipeline STATIC
  src/memory/shared_buffer.cpp
  src/qnn/qnn_runtime.cpp
  src/qnn/vision.cpp
  src/qnn/npu_pipeline.cpp
  src/tflite/tflite_model.cpp
  src/camera/camera_source.cpp
  src/sensor/vl53l5cx.cpp
  src/sensor/tof_worker.cpp
  src/radar/radar.cpp
  src/viewer/preview.cpp
  src/alignment/aligner.cpp
  src/slm/slm.cpp
  src/profiling/profiler.cpp)
target_include_directories(rpm_pipeline PUBLIC include ${QNN_INCLUDE_DIR} ${QNN_INCLUDE_DIR}/QNN ${GST_INCLUDES} third_party)
# TFLite 2.16 C API (qcom 패키지, GPU delegate·XNNPACK 포함). 헤더 패키지가 없어 필요한 함수만 직접 선언
find_library(TFLITE_C_LIB NAMES tensorflowlite_c libtensorflowlite_c.so.2 PATHS /usr/lib/aarch64-linux-gnu REQUIRED)
find_library(GENIE_LIB NAMES Genie PATHS /usr/lib REQUIRED)  # Qualcomm Genie (QAIRT): SLM on NPU
target_link_libraries(rpm_pipeline PUBLIC rpm_scene vl53l5cx_uld llama_ext ${TFLITE_C_LIB} ${GENIE_LIB} ${GST_LIBS} ${CMAKE_DL_LIBS})

add_executable(rpm_pipeline_main src/main.cpp)
set_target_properties(rpm_pipeline_main PROPERTIES OUTPUT_NAME rpm_pipeline BUILD_RPATH ${LLAMA_DIR}/build/bin)
target_link_libraries(rpm_pipeline_main PRIVATE rpm_pipeline)

enable_testing()
add_executable(unit_tests tests/unit_tests.cpp)
set_target_properties(unit_tests PROPERTIES BUILD_RPATH ${LLAMA_DIR}/build/bin)
target_link_libraries(unit_tests PRIVATE rpm_pipeline)
add_test(NAME unit_tests COMMAND unit_tests)
