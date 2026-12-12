cmake_minimum_required(VERSION 3.20)
project(radar_camera_fusion LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(RPM_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../../pipeline" CACHE PATH "Rubik Pi vision source (submission pipeline/)")
set(QNN_INCLUDE_DIR /usr/include CACHE PATH "Parent of the QNN headers")
set(SYSLIB /usr/lib/aarch64-linux-gnu CACHE PATH "Board GStreamer libraries")
set(SYSROOT "${RPM_ROOT}/third_party/sysroot")
find_package(Threads REQUIRED)

add_executable(fusion_camera camera.cpp
  "${RPM_ROOT}/src/camera/camera_source.cpp"
  "${RPM_ROOT}/src/memory/shared_buffer.cpp"
  "${RPM_ROOT}/src/qnn/qnn_runtime.cpp"
  "${RPM_ROOT}/src/qnn/vision.cpp")
target_include_directories(fusion_camera PRIVATE
  "${RPM_ROOT}/include" "${RPM_ROOT}/third_party" "${QNN_INCLUDE_DIR}" "${QNN_INCLUDE_DIR}/QNN"
  "${SYSROOT}/usr/include/gstreamer-1.0" "${SYSROOT}/usr/include/glib-2.0"
  "${SYSROOT}/usr/lib/aarch64-linux-gnu/glib-2.0/include")
target_compile_options(fusion_camera PRIVATE -Wall -Wextra -Wno-missing-field-initializers -O3)
target_link_libraries(fusion_camera PRIVATE Threads::Threads "${CMAKE_DL_LIBS}"
  "${SYSLIB}/libgstreamer-1.0.so.0" "${SYSLIB}/libgstapp-1.0.so.0"
  "${SYSLIB}/libgstbase-1.0.so.0" "${SYSLIB}/libgstallocators-1.0.so.0"
  "${SYSLIB}/libgstvideo-1.0.so.0" "${SYSLIB}/libgobject-2.0.so.0"
  "${SYSLIB}/libglib-2.0.so.0")
