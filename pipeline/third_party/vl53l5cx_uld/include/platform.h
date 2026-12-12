/*
 * Linux platform layer for the ST VL53L5CX ULD (replaces ST porting/platform.h).
 * Uses /dev/i2c-N with the I2C_RDWR ioctl and 16-bit register addresses.
 * Written for rubikpi-multimodel; the ULD itself is BSD-3-Clause (see LICENSE.md).
 */
#ifndef _PLATFORM_H_
#define _PLATFORM_H_
#pragma once

#include <stdint.h>
#include <string.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    uint16_t address;      /* 7-bit I2C address (default 0x29) */
    int fd;                /* open /dev/i2c-N file descriptor */
    uint32_t max_chunk;    /* max payload bytes per I2C message (adapter limit) */
    uint32_t error_count;  /* failed transfers (diagnostics) */
} VL53L5CX_Platform;

/* One target per zone (closest). */
#define VL53L5CX_NB_TARGET_PER_ZONE (1U)

/* Output selection: keep only what the pipeline uses to shorten each I2C read.
 * Kept: distance_mm, target_status, range_sigma_mm, nb_target_detected. */
#define VL53L5CX_DISABLE_AMBIENT_PER_SPAD
#define VL53L5CX_DISABLE_NB_SPADS_ENABLED
#define VL53L5CX_DISABLE_SIGNAL_PER_SPAD
#define VL53L5CX_DISABLE_REFLECTANCE_PERCENT
#define VL53L5CX_DISABLE_MOTION_INDICATOR

#define PROCESSOR_LITTLE_ENDIAN
#ifdef PROCESSOR_LITTLE_ENDIAN
#define SWAP_UINT16(x) (x)
#define SWAP_UINT32(x) (x)
#else
#define SWAP_UINT16(x) (((x) >> 8) | ((x) << 8))
#define SWAP_UINT32(x) (((x) >> 24) | (((x)&0x00FF0000) >> 8) | (((x)&0x0000FF00) << 8) | ((x) << 24))
#endif

uint8_t RdByte(VL53L5CX_Platform *p_platform, uint16_t RegisterAdress, uint8_t *p_value);
uint8_t WrByte(VL53L5CX_Platform *p_platform, uint16_t RegisterAdress, uint8_t value);
uint8_t RdMulti(VL53L5CX_Platform *p_platform, uint16_t RegisterAdress, uint8_t *p_values, uint32_t size);
uint8_t WrMulti(VL53L5CX_Platform *p_platform, uint16_t RegisterAdress, uint8_t *p_values, uint32_t size);
void SwapBuffer(uint8_t *buffer, uint16_t size);
uint8_t WaitMs(VL53L5CX_Platform *p_platform, uint32_t TimeMs);

/* Helpers (ours). Return 0 on success. */
int vl53l5cx_platform_open(VL53L5CX_Platform *p, const char *dev, uint16_t addr, uint32_t max_chunk);
void vl53l5cx_platform_close(VL53L5CX_Platform *p);

#ifdef __cplusplus
}
#endif
#endif /* _PLATFORM_H_ */
