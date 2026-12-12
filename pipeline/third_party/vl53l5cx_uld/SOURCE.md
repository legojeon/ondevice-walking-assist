# Provenance

- Upstream: https://github.com/STMicroelectronics/stm32-vl53l5cx (official STMicroelectronics)
- Commit: 1e6b8b35b25d59f2f256d9b6b1280b026132ab85 (2024-07-02)
- ULD version: VL53L5CX_1.3.9 (VL53L5CX_API_REVISION in vl53l5cx_api.h)
- License: BSD-3-Clause (LICENSE.md, copied unmodified)
- Copied unmodified: modules/vl53l5cx_api.c, modules/vl53l5cx_api.h, modules/vl53l5cx_buffers.h (firmware), modules/changelog.txt
- Not copied: STM32 BSP wrapper (vl53l5cx.c/.h), porting/ (replaced by our Linux platform), plugins (motion, thresholds, xtalk)
- Our own files: include/platform.h, src/platform_linux.c (Linux /dev/i2c-N + I2C_RDWR)
