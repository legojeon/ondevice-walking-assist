# ST VL53L5CX ULD 1.3.9 (BSD-3-Clause) + Linux I2C platform -> static library `vl53l5cx_uld`.
#
# Main CMakeLists usage:
#   add_subdirectory(third_party/vl53l5cx_uld)
#   add_library(rpm_sensor STATIC src/sensor/vl53l5cx.cpp src/sensor/tof_worker.cpp)
#   target_include_directories(rpm_sensor PUBLIC ${CMAKE_SOURCE_DIR}/include)
#   target_link_libraries(rpm_sensor PUBLIC vl53l5cx_uld Threads::Threads)
#   add_executable(tof_dump tools/tof_dump.cpp)          target_link_libraries(tof_dump rpm_sensor)
#   add_executable(tof_ring_test tests/tof_ring_test.cpp) target_link_libraries(tof_ring_test rpm_sensor)
cmake_minimum_required(VERSION 3.16)
project(vl53l5cx_uld C)

add_library(vl53l5cx_uld STATIC
    src/vl53l5cx_api.c
    src/platform_linux.c)
target_include_directories(vl53l5cx_uld PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
set_target_properties(vl53l5cx_uld PROPERTIES C_STANDARD 11 POSITION_INDEPENDENT_CODE ON)
# Vendor code: keep its warnings out of our build.
target_compile_options(vl53l5cx_uld PRIVATE -O2 -w)
