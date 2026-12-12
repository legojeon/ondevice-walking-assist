# Rubik Pi 3 환경 설정

QCS6490(HTP v68), Ubuntu 24.04.5 LTS, QAIRT 2.46.0.260424121129 기준이다. 각 블록은 보드의 `rubikpi_walking_assist/`에서 실행한다.

## 1. 패키지

[보드 초기 설정](https://github.com/rubikpi-ai/rubikpi-script/tree/ubuntu_setup)의 `install_ppa_pkgs.sh`를 실행한 뒤 `apt-cache policy qairt-libs`로 QAIRT 2.46.0을 확인한다.

```bash
chmod +x scripts/*.sh common/qnn_bridge/build.sh experiments/*/scripts/*.sh pipeline/scripts/*.sh
sudo apt install qairt-libs qairt-headers qairt-tools qairt-dsp-binaries libqnn-dev qnn-tools \
    cmake ninja-build g++ git curl wget unzip binutils psmisc opencl-headers python3-venv python3-serial python3-numpy python3-opencv ffmpeg
python3 -m venv .venv-tools
.venv-tools/bin/pip install -r requirements-tools.txt
```

장치 배치 비교에는 `sudo apt install libtensorflow-lite-c-qcom2`로 TFLite C 2.16.1도 설치한다. 빌드에 QAIRT의 Genie 헤더와 라이브러리가 필요하다.

## 2. 데모와 성능 비교용 라이브러리·모델

```bash
(
set -e
cd pipeline/third_party
mkdir -p debs && cd debs
apt-get download libglib2.0-dev libgstreamer1.0-dev libgstreamer-qcom1.0-dev \
    libgstreamer-plugins-base1.0-dev libgstreamer-plugins-qcom-base1.0-dev
for d in *.deb; do dpkg-deb -x "$d" ../sysroot; done
cd ..
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
git checkout e300919cc704ddde3a8a8346a8714f57eeeee71b
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DGGML_OPENCL=ON -DGGML_OPENCL_USE_ADRENO_KERNELS=ON -DGGML_OPENCL_EMBED_KERNELS=ON \
  -DBUILD_SHARED_LIBS=ON -DLLAMA_OPENSSL=OFF -DLLAMA_BUILD_TESTS=OFF \
  -DOpenCL_LIBRARY=/usr/lib/aarch64-linux-gnu/libOpenCL.so.1 -DOpenCL_INCLUDE_DIR=/usr/include
cmake --build build -j6
cd ../..
bash scripts/prepare_models.sh
mkdir -p models/slm && wget -O models/slm/Qwen3-0.6B-Q8_0.gguf \
  https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf
(cd models/slm && sha256sum -c ../slm_SHA256SUMS)
diff -u models/manifest.json models/manifest.generated.json
)
```

## 3. 센서

ToF(VL53L7CX)는 `/dev/i2c-1`, 레이더(IWRL6432BOOST)는 USB `/dev/ttyACM0`에 연결한다. 사용자의 `i2c` 그룹 권한을 확인하고 아래 명령 후 레이더를 다시 연결한다. 실시간 데모는 CSI 카메라(IMX708)도 사용한다.

```bash
sudo cp sensor_runtime/mmwave_experiment/radar-camera-fusion/78-mm-iwrl6432-xds110.rules /etc/udev/rules.d/
sudo udevadm control --reload
```
