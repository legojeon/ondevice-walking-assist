/*
 * Linux I2C platform for the ST VL53L5CX ULD.
 * Register addresses are 16-bit big-endian; the device auto-increments, so
 * long transfers are split into chunks with an advancing register address.
 */
#define _GNU_SOURCE
#include "platform.h"

#include <errno.h>
#include <fcntl.h>
#include <linux/i2c-dev.h>
#include <linux/i2c.h>
#include <stdlib.h>
#include <sys/ioctl.h>
#include <time.h>
#include <unistd.h>

int vl53l5cx_platform_open(VL53L5CX_Platform *p, const char *dev, uint16_t addr, uint32_t max_chunk)
{
    p->fd = open(dev, O_RDWR | O_CLOEXEC);
    if (p->fd < 0) return -errno;
    p->address = addr;
    p->max_chunk = max_chunk ? max_chunk : 4096;
    p->error_count = 0;
    return 0;
}

void vl53l5cx_platform_close(VL53L5CX_Platform *p)
{
    if (p->fd >= 0) close(p->fd);
    p->fd = -1;
}

static int xfer_write(VL53L5CX_Platform *p, uint16_t reg, const uint8_t *data, uint32_t n)
{
    uint8_t stackbuf[2 + 256];
    uint8_t *buf = (n + 2 <= sizeof(stackbuf)) ? stackbuf : (uint8_t *)malloc(n + 2);
    if (!buf) return -1;
    buf[0] = (uint8_t)(reg >> 8);
    buf[1] = (uint8_t)(reg & 0xFF);
    memcpy(buf + 2, data, n);
    struct i2c_msg msg = {.addr = p->address, .flags = 0, .len = (uint16_t)(n + 2), .buf = buf};
    struct i2c_rdwr_ioctl_data d = {.msgs = &msg, .nmsgs = 1};
    int r = ioctl(p->fd, I2C_RDWR, &d);
    if (buf != stackbuf) free(buf);
    return r == 1 ? 0 : -1;
}

static int xfer_read(VL53L5CX_Platform *p, uint16_t reg, uint8_t *data, uint32_t n)
{
    uint8_t a[2] = {(uint8_t)(reg >> 8), (uint8_t)(reg & 0xFF)};
    struct i2c_msg msgs[2] = {
        {.addr = p->address, .flags = 0, .len = 2, .buf = a},
        {.addr = p->address, .flags = I2C_M_RD, .len = (uint16_t)n, .buf = data},
    };
    struct i2c_rdwr_ioctl_data d = {.msgs = msgs, .nmsgs = 2};
    return ioctl(p->fd, I2C_RDWR, &d) == 2 ? 0 : -1;
}

uint8_t RdMulti(VL53L5CX_Platform *p, uint16_t reg, uint8_t *v, uint32_t size)
{
    uint32_t off = 0;
    while (off < size) {
        uint32_t n = size - off;
        if (n > p->max_chunk) n = p->max_chunk;
        if (xfer_read(p, (uint16_t)(reg + off), v + off, n)) { p->error_count++; return 1; }
        off += n;
    }
    return 0;
}

uint8_t WrMulti(VL53L5CX_Platform *p, uint16_t reg, uint8_t *v, uint32_t size)
{
    uint32_t off = 0;
    while (off < size) {
        uint32_t n = size - off;
        if (n > p->max_chunk) n = p->max_chunk;
        if (xfer_write(p, (uint16_t)(reg + off), v + off, n)) { p->error_count++; return 1; }
        off += n;
    }
    return 0;
}

uint8_t RdByte(VL53L5CX_Platform *p, uint16_t reg, uint8_t *v) { return RdMulti(p, reg, v, 1); }

uint8_t WrByte(VL53L5CX_Platform *p, uint16_t reg, uint8_t v) { return WrMulti(p, reg, &v, 1); }

void SwapBuffer(uint8_t *buffer, uint16_t size)
{
    /* ULD contract: swap each 32-bit word (sensor data is big-endian). */
    for (uint32_t i = 0; i + 3 < size; i += 4) {
        uint32_t t = ((uint32_t)buffer[i] << 24) | ((uint32_t)buffer[i + 1] << 16) |
                     ((uint32_t)buffer[i + 2] << 8) | (uint32_t)buffer[i + 3];
        memcpy(&buffer[i], &t, 4);
    }
}

uint8_t WaitMs(VL53L5CX_Platform *p, uint32_t ms)
{
    (void)p;
    struct timespec ts = {.tv_sec = ms / 1000, .tv_nsec = (long)(ms % 1000) * 1000000L};
    while (nanosleep(&ts, &ts) == -1 && errno == EINTR) {}
    return 0;
}
