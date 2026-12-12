#include "memory/shared_buffer.hpp"

#include <dlfcn.h>
#include <fcntl.h>
#include <linux/dma-buf.h>
#include <linux/dma-heap.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <unistd.h>

#include <cstdlib>
#include <cstring>
#include <mutex>
#include <stdexcept>

#include "common/clock.hpp"

namespace rpm {

const char* to_string(BufferKind k) {
    switch (k) {
        case BufferKind::Heap: return "heap";
        case BufferKind::RpcMem: return "rpcmem";
        case BufferKind::DmaHeap: return "dmaheap";
    }
    return "?";
}

namespace {
// libcdsprpc rpcmem API (Hexagon SDK rpcmem.h 와 동일한 시그니처)
constexpr int kRpcmemHeapIdSystem = 25;
constexpr uint32_t kRpcmemDefaultFlags = 1;
struct RpcMemApi {
    void* lib = nullptr;
    void* (*alloc)(int, uint32_t, int) = nullptr;
    void (*free)(void*) = nullptr;
    int (*to_fd)(void*) = nullptr;
    static RpcMemApi& get() {
        static RpcMemApi api;
        static std::once_flag once;
        std::call_once(once, [] {
            api.lib = dlopen("libcdsprpc.so", RTLD_NOW | RTLD_LOCAL);
            if (!api.lib) throw std::runtime_error(std::string("dlopen libcdsprpc.so: ") + dlerror());
            api.alloc = reinterpret_cast<void* (*)(int, uint32_t, int)>(dlsym(api.lib, "rpcmem_alloc"));
            api.free = reinterpret_cast<void (*)(void*)>(dlsym(api.lib, "rpcmem_free"));
            api.to_fd = reinterpret_cast<int (*)(void*)>(dlsym(api.lib, "rpcmem_to_fd"));
            if (!api.alloc || !api.free || !api.to_fd) throw std::runtime_error("rpcmem symbols missing");
        });
        return api;
    }
};

int dma_sync(int fd, uint64_t flags) {
    dma_buf_sync s{};
    s.flags = flags;
    int r;
    do { r = ioctl(fd, DMA_BUF_IOCTL_SYNC, &s); } while (r < 0 && errno == EINTR);
    return r;
}
}  // namespace

std::unique_ptr<SharedBuffer> SharedBuffer::allocate(BufferKind kind, size_t bytes, std::string tag, bool cached) {
    std::unique_ptr<SharedBuffer> b(new SharedBuffer());
    b->kind_ = kind;
    b->size_ = bytes;
    b->tag_ = std::move(tag);
    b->cached_ = cached;
    switch (kind) {
        case BufferKind::Heap: {
            b->ptr_ = std::aligned_alloc(4096, (bytes + 4095) / 4096 * 4096);
            if (!b->ptr_) throw std::bad_alloc();
            break;
        }
        case BufferKind::RpcMem: {
            auto& api = RpcMemApi::get();
            b->ptr_ = api.alloc(kRpcmemHeapIdSystem, cached ? kRpcmemDefaultFlags : 0u /*RPCMEM_FLAG_UNCACHED*/, int(bytes));
            if (!b->ptr_) throw std::runtime_error("rpcmem_alloc failed for " + b->tag_);
            b->fd_ = api.to_fd(b->ptr_);
            break;
        }
        case BufferKind::DmaHeap: {
            int heap = open("/dev/dma_heap/qcom,system", O_RDWR | O_CLOEXEC);
            if (heap < 0) throw std::runtime_error("open dma_heap: " + std::string(strerror(errno)));
            dma_heap_allocation_data d{};
            d.len = (bytes + 4095) / 4096 * 4096;
            d.fd_flags = O_RDWR | O_CLOEXEC;
            int r = ioctl(heap, DMA_HEAP_IOCTL_ALLOC, &d);
            close(heap);
            if (r < 0) throw std::runtime_error("DMA_HEAP_IOCTL_ALLOC: " + std::string(strerror(errno)));
            b->fd_ = int(d.fd);
            b->ptr_ = mmap(nullptr, d.len, PROT_READ | PROT_WRITE, MAP_SHARED, b->fd_, 0);
            if (b->ptr_ == MAP_FAILED) {
                b->ptr_ = nullptr;
                throw std::runtime_error("mmap dma-buf: " + std::string(strerror(errno)));
            }
            break;
        }
    }
    std::memset(b->ptr_, 0, bytes);
    return b;
}

std::unique_ptr<SharedBuffer> SharedBuffer::wrap(void* ptr, size_t bytes, std::string tag) {
    std::unique_ptr<SharedBuffer> b(new SharedBuffer());
    b->ptr_ = ptr;
    b->size_ = bytes;
    b->tag_ = std::move(tag);
    b->owned_ = false;
    return b;
}

SharedBuffer::~SharedBuffer() {
    if (!ptr_ || !owned_) return;
    switch (kind_) {
        case BufferKind::Heap: std::free(ptr_); break;
        case BufferKind::RpcMem: RpcMemApi::get().free(ptr_); break;  // fd는 rpcmem이 소유
        case BufferKind::DmaHeap:
            munmap(ptr_, (size_ + 4095) / 4096 * 4096);
            if (fd_ >= 0) close(fd_);
            break;
    }
}

int64_t SharedBuffer::begin_cpu_access(bool write) {
    if (fd_ < 0) return 0;
    int64_t t = now_ns();
    dma_sync(fd_, DMA_BUF_SYNC_START | (write ? DMA_BUF_SYNC_WRITE : DMA_BUF_SYNC_READ));
    return now_ns() - t;
}

int64_t SharedBuffer::end_cpu_access(bool write) {
    if (fd_ < 0) return 0;
    int64_t t = now_ns();
    dma_sync(fd_, DMA_BUF_SYNC_END | (write ? DMA_BUF_SYNC_WRITE : DMA_BUF_SYNC_READ));
    return now_ns() - t;
}

}  // namespace rpm
