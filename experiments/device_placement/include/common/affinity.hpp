#pragma once
// 스레드 CPU 고정. QCS6490: cpu0-3 = Cortex-A55 (little), cpu4-6 = A78, cpu7 = A78 prime
#include <pthread.h>
#include <sched.h>

#include <initializer_list>

namespace rpm {
inline bool pin_current_thread(std::initializer_list<int> cpus) {
    cpu_set_t set;
    CPU_ZERO(&set);
    for (int c : cpus) CPU_SET(c, &set);
    return pthread_setaffinity_np(pthread_self(), sizeof set, &set) == 0;
}
}  // namespace rpm
