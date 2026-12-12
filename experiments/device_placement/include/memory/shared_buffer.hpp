#pragma once
// 공유 메모리 버퍼 (RAII)
//  - Heap    : 일반 CPU 메모리 (Conventional 경로, QNN RAW clientBuf)
//  - RpcMem  : libcdsprpc rpcmem_alloc (FastRPC 공유, DSP가 직접 매핑 가능, dma-buf fd 보유)
//  - DmaHeap : /dev/dma_heap/qcom,system 에서 직접 할당한 dma-buf (+ mmap)
#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>

namespace rpm {

enum class BufferKind { Heap, RpcMem, DmaHeap };
const char* to_string(BufferKind k);

struct CopyStats;  // profiling/copy_accounting.hpp

class SharedBuffer {
public:
    // cached=false: rpcmem 비캐시 매핑(RPCMEM_FLAG_UNCACHED). CPU 캐시 일관성 문제 회피용.
    static std::unique_ptr<SharedBuffer> allocate(BufferKind kind, size_t bytes, std::string tag, bool cached = true);
    bool cached() const { return cached_; }
    // 다른 런타임(TFLite)이 소유한 메모리를 감싼다. 해제하지 않음
    static std::unique_ptr<SharedBuffer> wrap(void* ptr, size_t bytes, std::string tag);
    ~SharedBuffer();
    SharedBuffer(const SharedBuffer&) = delete;
    SharedBuffer& operator=(const SharedBuffer&) = delete;

    void* data() const { return ptr_; }
    template <typename T> T* as() const { return static_cast<T*>(ptr_); }
    size_t size() const { return size_; }
    int fd() const { return fd_; }  // Heap이면 -1
    BufferKind kind() const { return kind_; }
    const std::string& tag() const { return tag_; }

    // dma-buf CPU 캐시 동기화 (DMA_BUF_IOCTL_SYNC). Heap이면 no-op. 반환: 소요 ns
    int64_t begin_cpu_access(bool write);
    int64_t end_cpu_access(bool write);

private:
    SharedBuffer() = default;
    BufferKind kind_ = BufferKind::Heap;
    void* ptr_ = nullptr;
    size_t size_ = 0;
    int fd_ = -1;
    std::string tag_;
    bool cached_ = true;
    bool owned_ = true;
};

}  // namespace rpm
