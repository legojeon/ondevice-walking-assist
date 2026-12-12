# ToF 측정 실험: rubikpi-multimodel 의 ToF 드라이버 소스를 링크해 tof_stream 을 만든다.
#   cmake -S sensor_runtime/tof_experiment -B sensor_runtime/tof_experiment/build && cmake --build sensor_runtime/tof_experiment/build -j4
cmake_minimum_required(VERSION 3.16)
project(tof_experiment LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

set(RPM_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../../pipeline" CACHE PATH "파이프라인 소스 (ToF 드라이버)")
find_package(Threads REQUIRED)

add_subdirectory(${RPM_DIR}/third_party/vl53l5cx_uld ${CMAKE_BINARY_DIR}/vl53l5cx_uld)
add_library(tof_sensor STATIC ${RPM_DIR}/src/sensor/vl53l5cx.cpp ${RPM_DIR}/src/sensor/tof_worker.cpp)
target_include_directories(tof_sensor PUBLIC ${RPM_DIR}/include)
target_link_libraries(tof_sensor PUBLIC vl53l5cx_uld Threads::Threads)

add_executable(tof_stream tof_stream.cpp)
target_link_libraries(tof_stream PRIVATE tof_sensor)
