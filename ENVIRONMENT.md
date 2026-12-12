# Rubik Pi 3 environment setup

Baseline: QCS6490 (HTP v68), Ubuntu 24.04.5 LTS, QAIRT 2.46.0.260424121129. Run each block on the board from the repository root (`rubikpi_walking_assist/` in the submission package).

## 1. Packages

Run `install_ppa_pkgs.sh` from the [Rubik Pi setup scripts](https://github.com/rubikpi-ai/rubikpi-script/tree/ubuntu_setup) first. It adds the Qualcomm PPA.

The PPA now ships QAIRT 2.49, but the model binaries and `pipeline/scripts/prepare_models.sh` require exactly 2.46.0.260424121129. Do not install the QAIRT packages with a plain `apt install`. Instead, install the 2.46 packages from the PPA's Launchpad archive and hold them so that later upgrades leave them alone. The last line should print `Version: 2.46.0-0ubuntu1~bpo24.04.1`.

```bash
(
set -e
V=2.46.0-0ubuntu1~bpo24.04.1
PKGS="qairt-dsp-binaries qairt-libs qairt-headers qairt-tools libqnn-dev qnn-tools libsnpe1 libsnpe-dev snpe-tools"
d=$(mktemp -d)
for p in $PKGS; do
  wget -q -P "$d" "https://launchpad.net/~ubuntu-qcom-iot/+archive/ubuntu/qcom-ppa/+files/${p}_${V}_arm64.deb"
done
sudo apt install -y --allow-downgrades "$d"/*.deb
sudo apt-mark hold $PKGS
dpkg -s qairt-libs | grep '^Version'
)
```

Then install the remaining packages and the Python tools.

```bash
chmod +x scripts/*.sh common/qnn_bridge/build.sh experiments/*/scripts/*.sh pipeline/scripts/*.sh
sudo apt install cmake ninja-build g++ git curl wget unzip binutils psmisc opencl-headers \
    python3-venv python3-serial python3-numpy python3-opencv ffmpeg
python3 -m venv .venv-tools
.venv-tools/bin/pip install -r requirements-tools.txt
```

For the device placement experiment, also install TFLite C 2.16.1 with `sudo apt install libtensorflow-lite-c-qcom2`. Its build also needs the Genie headers and libraries from QAIRT.

## 2. Libraries and models for the demo and performance experiments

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

## 3. Sensors

Connect the ToF sensor (VL53L7CX) to `/dev/i2c-1` and the radar (IWRL6432BOOST) to USB `/dev/ttyACM0`. Check that your user is in the `i2c` group, run the commands below, and reconnect the radar. The live demo also uses the CSI camera (IMX708).

```bash
sudo cp sensor_runtime/mmwave_experiment/radar-camera-fusion/78-mm-iwrl6432-xds110.rules /etc/udev/rules.d/
sudo udevadm control --reload
```
