#pragma once

#include <deque>
#include <sys/types.h>
#include "scene/scene.hpp"

namespace rpm {

struct PreviewFrame;

// Only the alignment consumer calls enrich(). Sensor I/O runs in a separate process.
class RadarReceiver {
public:
    RadarReceiver(const std::string& demo_dir, const std::string& config);
    ~RadarReceiver();
    RadarReceiver(const RadarReceiver&) = delete;
    RadarReceiver& operator=(const RadarReceiver&) = delete;
    void enrich(const FrameMetadata& meta, const std::vector<Detection>& detections,
                std::vector<AlignedObject>& objects, PreviewFrame* preview = nullptr);
private:
    struct Point { double u, v; RadarMotion motion; };
    struct Observation {
        int64_t time_ns, max_skew_ns;
        uint32_t width, height;
        bool nominal_mount;
        std::vector<Point> points;
    };
    void drain();
    std::deque<Observation> history_;
    int fd_ = -1;
    pid_t child_ = -1;
};

}  // namespace rpm
