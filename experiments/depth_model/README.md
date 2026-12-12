# depth_model: 단안 깊이 추정 모델 선정 실험

자세한 분석과 표 전체는 [REPORT.md](REPORT.md)에 있습니다. 이 문서는 제출용 요약입니다.

REPORT.md는 실험 당시 쓴 그대로 두었습니다. 그 안의 경로는 당시 보드의 폴더 구성을 가리킵니다. 실행할 때는 이 README의 경로를 따릅니다.
영상 측정은 처음에 보행 테스트 영상 2개(test1, test2)로 했고, 제출본에서는 MOT17 시퀀스 4개로 바꿔 다시 측정했습니다(2026-12-10). REPORT.md의 영상 수치는 test1·test2 기준이고, 이 README의 결과가 MOT17 기준 최신 값입니다. DA-2K 정확도는 영상과 무관해서 그대로입니다.

## 1. 목적

보행 보조 파이프라인에 넣을 단안(카메라 1대) 깊이 모델을 고르는 실험입니다.
질문은 하나입니다. "Rubik Pi 3의 NPU(HTP v68)에서 실제로 돌아가는 깊이 모델 중, 정확도와 지연을 함께 보면 무엇을 써야 하는가?"
NPU에서 실행되지 않는 모델은 비교 대상에서 뺐습니다.

## 2. 환경

| 항목 | 값 (근거 파일) |
|---|---|
| 보드 | Rubik Pi 3, Qualcomm QCS6490, Hexagon HTP v68 (REPORT.md) |
| OS | Ubuntu 24.04 (보드) |
| SDK | QAIRT/QNN 2.46 (`qnn-context-binary-generator`, `models/*/compile.log`의 빌드 경로 `qairt-2.46.0`) |
| AI Hub 모델 | qai-hub-models v0.67.0 QNN DLC (`scripts/prepare_models.sh`). DLC 자체는 QAIRT 2.51로 export됨 (`models/aihub_midas_w8a8/metadata.json`) |
| 실행 방식 | Python(ctypes) → QNN 브리지 `common/qnn_bridge/libvision_qnn.so` (제출본, 소스 `qnn_bridge.cpp`, `build.sh`로 빌드) → `libQnnHtp.so` (`depthlab/common.py`) |
| 실측 일자 | 2026-11-22 |

입력 데이터 (경로는 제출본 맨 위 폴더 기준)

| 데이터 | 내용 | 출처 |
|---|---|---|
| DA-2K | 1033장, 사람이 고른 점 쌍 2068개, 8개 도메인. 상대 깊이("어느 점이 더 가까운가") 정답 | Depth Anything V2 저자 배포본 (HuggingFace `depth-anything/DA-2K`). `scripts/setup_datasets.sh da2k`로 받아 `datasets/da2k/`에 둠 (자세한 내용은 `DATASETS.md`) |
| MOT17 영상 | 02(200프레임), 04(야간, 350), 05(걸으면서 찍은 주간 영상, 598), 09(175). 10 fps, 640×360으로 캐시 | `datasets/mot17_720p/` (`scripts/setup_datasets.sh mot17`, 장치 배치·공유 버퍼 실험과 같은 720p 영상). 분할 실험의 캐시 `experiments/segment_model/work/frames/MOT17-XX.npy`를 그대로 재사용 |
| 영상 지표용 참조 | 지면 마스크(FFNet-78S-LowRes W8A8), 객체 박스(YOLOv8n W8A16) | `experiments/segment_model/results/video/ffnet_78s_lowres_w8a8_maps.npz`, `experiments/detection_model/results/video/yolov8n_w8a16_dets.npz` (`depthlab/common.py`의 `SEG_MAPS`, `DET`) |

## 3. 후보와 비교 방법

| 후보 | 출처 | 입력 / 정밀도 | NPU 실행 |
|---|---|---|---|
| DAv2-Small W8A16 | 팀 export (attention 입력을 U8로 cast), `assets/team_models/depth_htp_local_w8a16.bin` | 518×518 stretch, uint16 | 됨 |
| MiDaS-v2.1 Small W8A8 | 팀 파일 `assets/team_models/midas_aihub_w8a8.bin` | 256×256 letterbox, uint8 | 됨 |
| MiDaS-v2.1 Small W8A8 | AI Hub v0.67.0 DLC를 보드에서 변환 | 256×256 letterbox, uint8 | 됨 |
| Depth-Anything V1 / V2 Small W8A16 | AI Hub v0.67.0 DLC | 518×518 | 안 됨: 변환 실패 "Value 68, expected >= 73" (MatMul, v73 이상 필요) |
| Depth-Anything V3 Small | AI Hub | float만 배포 | 안 됨: v68은 float 미지원 |

- 팀 버전과 AI Hub 버전을 함께 둔 이유: 같은 모델이라도 양자화·export 방식에 따라 품질과 실행 가능 여부가 달라지는지 확인하기 위해서입니다.
- DA V1~V3를 직접 W8A8로 양자화하는 것도 시도했지만, 보드(ARM64)용 QAIRT에는 quantizer 모듈이 없어 하지 못했습니다 (REPORT.md §6).

| 지표 | 측정 방법 |
|---|---|
| DA-2K 정확도 | 예측 맵을 원본 크기로 bilinear 업샘플 → 두 점 값 비교(클수록 가까움, 동률은 오답). 전체·도메인별 정답률 |
| 지연 (전처리 / NPU 추론 / 후처리 / E2E) | 영상 1,323프레임, warmup 10회, 모델별 별도 프로세스, 3 trial. 표의 값은 trial별 p50·p95의 중앙값. 단독 실행, CPU 코어 고정 없음 |
| 전처리 코어 의존성 | 같은 50프레임(MOT17-02)을 `taskset`으로 리틀(0–3)·빅(4–6)·프라임(7) 코어에 고정해 측정 |
| 시간 안정성 | 연속 프레임을 scale·shift로 맞춘 뒤의 상대 오차 (낮을수록 좋음) |
| 지면 단조성 | 지면 픽셀에서 "아래 행일수록 가깝다"의 Spearman 상관 (1이 이상적) |
| 객체 거리 순서 | 검출 박스 바닥이 더 아래인 쪽을 더 가깝다고 보는지 (평지 가정, 4개 영상 23,685쌍) |
| 메모리 | context 파일 크기, 모델 로딩 전후 PSS 증가 |

## 4. 실행 방법

보드에서 실행합니다. 전제는 QAIRT 2.46 (`/usr/lib/libQnnHtp.so`, `qnn-context-binary-generator`, QNN 헤더 `/usr/include/QNN`)과 시스템 Python3 + numpy + opencv입니다. 코드는 모든 경로를 파일 위치 기준으로 계산하므로, 제출본을 어느 위치에 두어도 됩니다.

0) 사전 준비. 제출본 맨 위 폴더에서 실행합니다.

```bash
common/qnn_bridge/build.sh            # QNN 브리지 → common/qnn_bridge/libvision_qnn.so

# DA-2K → datasets/da2k/. 받는 스크립트가 Pillow를 쓰므로 도구용 venv의 Python으로 실행
python3 -m venv .venv-tools && .venv-tools/bin/pip install -r requirements-tools.txt
PYTHON=.venv-tools/bin/python3 scripts/setup_datasets.sh da2k
scripts/setup_datasets.sh mot17       # 영상 단계용 → datasets/mot17_720p/
```

영상 단계(3, 4, 5)는 다른 두 실험의 출력을 읽습니다. 처음부터 돌릴 때는 아래 순서를 지킵니다.

1. `experiments/segment_model`: `seglab/cache_frames.py`(프레임 캐시)와 영상 trial 0 (`ffnet_78s_lowres_w8a8_maps.npz`)
2. `experiments/detection_model`: 영상 trial 0 (`yolov8n_w8a16_dets.npz`)
3. 이 실험

```bash
cd experiments/segment_model
bash scripts/prepare_models.sh
python3 seglab/cache_frames.py
(cd seglab && python3 bench_video.py ffnet_78s_lowres_w8a8 --trial 0)
cd ../detection_model
bash scripts/prepare_models.sh
(cd detlab && python3 bench_video.py yolov8n_w8a16 --trial 0)
cd ../..
```

1)–5) 깊이 실험. 아래 경로는 이 폴더(`experiments/depth_model`) 기준입니다.

```bash
# 1) 모델 준비: 팀 context 링크(assets/team_models/) + AI Hub DLC 다운로드·변환 (DA V1/V2는 실패가 정상)
bash scripts/prepare_models.sh

cd depthlab
# 2) DA-2K 정확도 → results/da2k/<model>.json
for m in team_dav2s_w8a16 team_midas_w8a8 aihub_midas_w8a8; do python3 eval_da2k.py $m; done

# 3) 영상 지연. trial 0은 깊이 맵도 저장, trial 1·2는 지연만 → results/video/trial*/<model>.json
#    3모델 × 3 trial, trial 1·2는 모델 순서를 섞고 모델 사이 5초 휴식
bash ../scripts/run_video.sh > ../results/run_video.log 2>&1

# 4) 집계·시각화 → results/summary.json, results/vis/
python3 analyze.py

# 5) 코어별 전처리 시간 → results/prebench_cores.txt
for c in 0-3 4-6 7; do echo "cores $c"; taskset -c $c python3 prebench_cores.py team_dav2s_w8a16 team_midas_w8a8 aihub_midas_w8a8; done
```

- 실제 실행 순서와 trial별 출력은 `results/run_video.log`에 있습니다.
- 제출본에 없는 파일이 필요한 단계와 다시 만드는 방법:

| 필요한 것 | 쓰는 단계 | 다시 만드는 법 |
|---|---|---|
| `models/<id>/ctx.bin` | 2, 3, 5 | 1단계 `prepare_models.sh`. 팀 모델 두 개는 제출본 `assets/team_models/{depth_htp_local_w8a16,midas_aihub_w8a8}.bin`으로의 심볼릭 링크, AI Hub MiDaS는 보드에서 변환 |
| `downloads/` (AI Hub zip, 압축 해제본) | 1 | `prepare_models.sh`가 AI Hub 공개 URL에서 자동으로 받음 |
| `results/video/*_maps.npz` | 4 | 3단계 trial 0 (`--timing-only` 없이) |
| `results/vis/*_side_by_side.mp4` | 결과 확인용 | 4단계 `analyze.py` |
| MOT17 영상, 영상 프레임 캐시, 지면 마스크, 검출 박스 | 3, 4, 5 | 0단계 (`setup_datasets.sh mot17`, `segment_model`의 `cache_frames.py`와 `bench_video.py ffnet_78s_lowres_w8a8 --trial 0`, `detection_model`의 `bench_video.py yolov8n_w8a16 --trial 0`) |
| DA-2K | 2 | 0단계 `scripts/setup_datasets.sh da2k` |
| QNN 브리지 `libvision_qnn.so` | 2–5 | 0단계 `common/qnn_bridge/build.sh` |

## 5. 결과

지연은 `results/summary.json`(MOT17 4개 1,323프레임 × 3 trial의 중앙값, 단위 ms), 정확도는 `results/da2k/*.json`과 `results/summary.json`에서 가져왔습니다. DA-2K 열은 영상과 무관해서 이전 값 그대로입니다.

| 모델 | NPU 추론 p50 | 전처리 p50 | E2E p50 / p95 | DA-2K 전체 / 실외 | 시간 안정성 평균 / 야간(04) | 지면 단조성 평균 / 보행(05) | 객체 순서 |
|---|---:|---:|---:|---:|---:|---:|---:|
| DAv2-Small W8A16 (팀) | 98.80 | 30.51 | 134.48 / 138.12 | **0.940** / 0.910 | **0.040 / 0.010** | **0.909 / 0.682** | **0.981** |
| MiDaS W8A8 (팀) | 7.69 | 9.73 | **18.30 / 19.60** | 0.729 / 0.712 | 0.074 / 0.044 | 0.838 / 0.554 | 0.945 |
| MiDaS W8A8 (AI Hub) | 7.76 | 9.70 | 18.36 / 19.67 | 0.725 / 0.706 | 0.074 / 0.044 | 0.835 / 0.555 | 0.945 |

- 시간 안정성은 낮을수록 좋고, 지면 단조성과 객체 순서는 높을수록 좋습니다. 지면 단조성은 걸으면서 찍은 MOT17-05에서 가장 낮습니다. 앞사람이 화면 아래를 많이 가리기 때문으로 보입니다(추정).

| 모델 | context 크기 | 로딩 PSS 증가 |
|---|---:|---:|
| DAv2-Small W8A16 (팀) | 28.9 MiB | 38.4 MiB |
| MiDaS W8A8 (팀) | 26.4 MiB | 34.4 MiB |
| MiDaS W8A8 (AI Hub) | 27.1 MiB | 35.1 MiB |

전처리 코어 고정 측정(`results/prebench_cores.txt`, MOT17-02 50프레임, 전처리만 연속 실행): DAv2 리틀(0–3) 11.07 ms → 빅(4–6) 3.45 ms, MiDaS 3.77 → 1.18 ms (프라임 코어 7은 3.72 / 1.02 ms).

전처리 시간 주의: 위 표의 전처리 p50(DAv2 30.5 ms, MiDaS 9.7 ms)은 코어 고정 측정의 리틀 코어 값보다도 깁니다. 한 실행 안에서는 값이 안정적이어서(MiDaS 8.2–9.8 ms), 측정 루프가 NPU를 기다리는 동안 CPU 사용률이 낮아 스케줄러(schedutil)가 전처리를 낮은 클럭의 리틀 코어에서 돌린 것으로 봅니다(추정). 이전 측정에서 팀 MiDaS 0.88 ms, AI Hub MiDaS 5.59 ms로 크게 달랐던 것도 같은 이유입니다. 그래서 모델 간 비교는 NPU 추론 열을 기준으로 봐야 합니다.

결론

- **DAv2-Small W8A16(팀)을 기본 깊이 모델로 유지합니다.** DA-2K 정답률이 MiDaS보다 21%p 높고(0.940 대 0.729), 시간 안정성은 약 2배(0.040 대 0.074), 지면 단조성(0.909 대 0.838)과 객체 순서(0.981 대 0.945)도 높습니다. 지면 분석·경사 추정·장애물 거리 순서에 더 적합합니다.
- 대가는 속도입니다. NPU 추론이 MiDaS의 약 13배(98.8 대 7.7 ms)입니다. 깊이를 3 Hz로 돌리면 NPU를 약 300 ms/초 씁니다.
- MiDaS(팀)는 NPU 여유가 급할 때의 대체안입니다. AI Hub MiDaS는 팀 파일과 정확도·지연 차이가 거의 없어(DA-2K 0.004, NPU 추론 0.07 ms) 추가 이득이 없습니다.
- 참고: 최종 파이프라인(`pipeline/`)은 AI Hub MiDaS W8A8을 씁니다(`pipeline/models/manifest.json`). 이 실험 뒤 파이프라인이 YOLOX와 깊이를 카메라 프레임마다(14–30 fps) 돌리는 구조가 됐는데, DAv2의 NPU 추론 약 99 ms로는 그 속도를 맞출 수 없어 이 실험의 대체안을 택했습니다.
- 앱에서는 전처리 스레드를 빅 코어(4–7)에 고정하는 것을 권장합니다. 위 측정 기준으로 DAv2 E2E가 약 134 ms에서 약 107 ms로 줄 것으로 추정합니다(미검증).
- 이전 테스트 영상(test1·test2) 측정과 비교하면 DAv2 NPU 추론은 96.4 → 98.8 ms, MiDaS는 6.0–7.1 → 7.7 ms로 조금 늘었습니다. 모델 간 순서와 결론은 같습니다.
- 한계: DA-2K는 상대 깊이만 보며 미터 단위 거리 정확도는 재지 않았습니다. 영상 지표의 참조(지면 마스크, 검출 박스)도 모델 출력입니다.

## 6. 폴더 구성

| 경로 | 내용 |
|---|---|
| `REPORT.md` | 실험 보고서 원문 |
| `candidates_info/` | AI Hub 모델 카드 원문 (Depth-Anything V1·V2·V3, MiDaS-V2) |
| `scripts/prepare_models.sh` | 모델 준비(링크, AI Hub 다운로드, context 변환) |
| `scripts/run_video.sh` | 영상 지연 3 trial 일괄 실행 |
| `depthlab/` | `common.py`(QNN 래퍼·전처리), `eval_da2k.py`, `bench_video.py`, `analyze.py`, `prebench_cores.py` |
| `models/aihub_*/` | AI Hub `metadata.json`, 변환 로그 `compile.log` (DA V1·V2 실패 로그 포함) |
| `models/team_*/` | 빈 폴더 (`prepare_models.sh`가 `assets/team_models/`로 `ctx.bin` 심볼릭 링크를 만듦) |
| `results/summary.json` | 모델별 전체 지표 |
| `results/da2k/` | 모델별 DA-2K 도메인별·이미지별 결과 |
| `results/video/trial{0,1,2}/` | 프레임별 단계 지연 원본 |
| `results/vis/grid_depth.jpg` | 6프레임 깊이 맵 비교 그림 |
| `results/run_video.log` | 영상 지연 측정 콘솔 출력 (trial별) |
| `results/prebench_cores.txt` | 코어별 전처리 시간 |

제출본에서 뺀 것 (원본 기준 합계 약 2.2 GB): `downloads/` 약 2.1 GB (QAIRT 2.46 SDK zip 1.8 GB, AI Hub DLC zip과 압축 해제본 약 0.3 GB), `models/aihub_midas_w8a8/ctx.bin` 27 MiB와 팀 `ctx.bin` 심볼릭 링크 2개, `results/video/*_maps.npz` 3개 약 65 MiB, `results/vis/MOT17-XX_side_by_side.mp4`, `depthlab/__pycache__/`, 빈 `work/`.
모두 4절의 스크립트로 다시 만듭니다. 팀 모델 두 개는 제출본 `assets/team_models/`에 들어 있습니다.
