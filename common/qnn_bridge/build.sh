#!/usr/bin/env bash
# 모델 선정 실험(detection/depth/segment_model)이 ctypes로 부르는 QNN HTP 실행 라이브러리를 빌드한다.
#   common/qnn_bridge/build.sh   → common/qnn_bridge/libvision_qnn.so
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
qnn_include=${QNN_INCLUDE_DIR:-/usr/include/QNN}
[[ -f "$qnn_include/QnnInterface.h" ]] || { echo "QNN 헤더 없음: $qnn_include (apt qairt-headers 2.46)" >&2; exit 1; }
"${CXX:-g++}" -std=c++17 -O3 -fPIC -shared -pthread -I"$qnn_include" "$here/qnn_bridge.cpp" -ldl -o "$here/libvision_qnn.so"
echo "$here/libvision_qnn.so"
