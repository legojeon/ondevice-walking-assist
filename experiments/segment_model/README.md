# segment_model: 도로·보행 영역 분할 모델 선정 실험

실험일 2026-11-22. 자세한 분석과 표 전체는 [REPORT.md](REPORT.md)에 있다.

REPORT.md는 실험 당시 쓴 그대로 두었다. 그 안의 경로는 당시 보드의 폴더 구성을 가리킨다. 실행할 때는 이 README의 경로를 따른다.
영상 측정은 처음에 보행 테스트 영상 2개(test1, test2)로 했고, 제출본에서는 MOT17 시퀀스 4개로 바꿔 다시 측정했다(2026-12-10). REPORT.md의 영상 수치는 test1·test2 기준이고, 이 README의 결과가 MOT17 기준 최신 값이다. CamVid 정확도는 영상과 무관해서 그대로다.

## 1. 목적

보행 보조 파이프라인에 넣을 semantic segmentation 모델을 고르는 실험이다.
알고 싶은 것은 다음 세 가지다.

- 보드 NPU에서 실제로 몇 ms가 걸리는가
- 도로·인도·사람·차량을 얼마나 정확히 나누는가
- 보행자 시점 영상에서 발밑의 인도를 인도로 보는가

## 2. 환경과 입력 데이터

| 항목 | 값 |
|---|---|
| 보드 | Rubik Pi 3 (Qualcomm QCS6490, Hexagon HTP v68), Ubuntu 24.04 |
| SDK | 보드 QAIRT/QNN 2.46 (`qnn-context-binary-generator`, `libQnnHtp.so`) |
| 모델 출처 | Qualcomm AI Hub Models v0.67.0의 QNN DLC (AI Hub 쪽 QAIRT 2.51로 생성) |
| 실행 경로 | `common/qnn_bridge/libvision_qnn.so` (제출본의 QNN bridge, ctypes로 호출. 소스 `qnn_bridge.cpp`, `build.sh`로 빌드) |
| 조건 | 모델 하나만 단독 실행, 클럭 고정 없음 |

입력 데이터는 다음과 같다. 경로는 제출본 맨 위 폴더 기준이다.

| 데이터 | 내용 | 위치·출처 |
|---|---|---|
| CamVid | SegNet test 233장, 480×360, 정답 라벨 있음 | `datasets/camvid/` (manifest.json). `scripts/setup_datasets.sh camvid`로 받는다. 원본은 github.com/alexgkendall/SegNet-Tutorial (커밋 bb68b64), 자세한 내용은 `DATASETS.md` |
| MOT17-02, 04, 05, 09 | 장치 배치·공유 버퍼 실험과 같은 MOT17 720p 영상. 02·09 고정 카메라 주간 거리, 04 높은 시점 야간 보행가, 05 걸으면서 찍은 주간 영상 | `datasets/mot17_720p/`. `scripts/setup_datasets.sh mot17`로 받아 변환한다 (`DATASETS.md`) |

영상은 10 fps, 640×360으로 디코딩해 1,323프레임(02: 200, 04: 350, 05: 598, 09: 175)으로 캐시했다.
4:3인 MOT17-05는 720p 영상의 좌우 검은 여백을 파이프라인 입력과 같게 그대로 둔다. 영상에는 분할 정답이 없다.

## 3. 후보와 비교 방법

후보는 AI Hub에 QCS6490용 정수 모델이 있고 도로 관련 클래스가 있는 모델 8개다.

| 모델 ID | 학습 데이터 | 입력 |
|---|---|---|
| ddrnet23_slim_w8a8, pidnet_w8a8 | Cityscapes 19 | 2048×1024 |
| ffnet_40s / 54s / 78s_w8a8 | Cityscapes 19 | 2048×1024 |
| ffnet_78s_lowres / 122ns_lowres_w8a8 | Cityscapes 19 | 1024×512 |
| segformer_base_w8a8 (체크포인트는 SegFormer-B0) | ADE20K 150 | 512×512 |

- 양자화: 모두 w8a8. SegFormer w8a16은 보드 변환이 실패해서 뺐다(`models/segformer_base_w8a16/compile.log`). 16비트 MatMul은 HTP v73 이상에서만 된다.
- float만 있는 모델(HRNet, EfficientViT)과 도로 클래스가 없는 모델(DeepLab, FCN, PSPNet, Unet 등)은 제외했다. 카드 원문은 `candidates_info/`.

| 지표 | 측정 방법 | 스크립트 |
|---|---|---|
| 지연 (전처리·NPU 추론·후처리) | 영상 1,323프레임 × 3 trial, warmup 10회, 모델별 별도 프로세스. 3 trial p50의 중앙값 | `bench_video.py`, `analyze.py` |
| CamVid mIoU (11 클래스) | Cityscapes/ADE 클래스를 CamVid 11 클래스로 매핑 | `eval_camvid.py` |
| 지면 IoU, 인도→차도 오분류 | 지면 = road ∪ 인도. 인도 정답 중 차도로 예측한 비율 | `eval_camvid.py` |
| 양자화 손실 | 같은 CamVid 20장에서 float DLC(QNN CPU) 대 w8a8(HTP) | `quant_check.py` |
| 영상 안정성·합의도 | 연속 프레임 지면 IoU, 나머지 7개 모델 다수결과의 일치율 | `analyze.py` |
| 보행자 시점 인도 판별 | MOT17-05 30–40초(건물 옆 넓은 인도를 걷는 구간, 발밑이 인도라고 육안 판정), 화면 하단 25%·가로 중앙 40% | `sidewalk_segment.py` |

후처리는 두 가지를 쟀다. `post_fast`는 저해상도 logits에서 argmax, `post_full`은 640×360으로 업샘플한 뒤 argmax다.

## 4. 실행 방법

보드에서 실행한다. 전제는 QAIRT 2.46 (`/usr/lib/libQnnHtp.so`, `qnn-context-binary-generator`, `qnn-net-run`, QNN 헤더 `/usr/include/QNN`)과 시스템 Python3 + numpy + opencv(GStreamer 지원)다. 코드는 모든 경로를 파일 위치 기준으로 계산하므로, 제출본을 어느 위치에 두어도 된다.

0) 사전 준비. 제출본 맨 위 폴더에서 실행한다.

```bash
common/qnn_bridge/build.sh            # QNN 브리지 → common/qnn_bridge/libvision_qnn.so
scripts/setup_datasets.sh camvid      # CamVid → datasets/camvid/
scripts/setup_datasets.sh mot17       # MOT17 받기 → datasets/mot17_720p/MOT17-XX.mp4 (5.9 GB 다운로드)
```

1)–6) 분할 실험. 아래 경로는 이 폴더(`experiments/segment_model`) 기준이다.

```bash
bash scripts/prepare_models.sh               # 1. AI Hub zip 다운로드 → downloads/, ctx.bin 생성 → models/*/
python3 seglab/cache_frames.py               # 2. datasets/mot17_720p/MOT17-{02,04,05,09}.mp4 → work/frames/MOT17-XX.npy (10fps 640x360)
bash scripts/run_all.sh                      # 3. CamVid 8모델 + 영상 trial0(예측 맵 저장) + trial1·2(지연만). 영상만: SKIP_CAMVID=1
python3 seglab/sidewalk_segment.py           # 4. 인도 판별 → results/sidewalk_segment.json
python3 seglab/analyze.py                    # 5. 집계 → results/summary.json, results/vis/
python3 seglab/quant_check.py ffnet_78s_lowres 20   # 6. float 대 w8a8 (ddrnet23_slim, pidnet도 같은 방식)
```

- 제출본에는 `downloads/`, `models/*/ctx.bin`, `work/`가 없다. 1단계를 다시 돌리면 `downloads/`와 `ctx.bin`이 생긴다.
- 2단계가 `work/frames`를 만든다. 3단계(`bench_video.py`)는 이 캐시가 있어야 돈다.
- 4·5단계는 `results/video/*_maps.npz`가 필요하다. 이 파일도 제출본에서 뺐으므로 3단계(trial0)를 먼저 돌려야 한다.
- 6단계는 float DLC zip이 없으면 직접 내려받고, `work/quant_check/`에 압축을 푼다.
- CamVid만 다시 돌리지 않으려면 `SKIP_CAMVID=1 bash scripts/run_all.sh`.
- 검출·깊이 실험이 이 실험의 출력을 읽는다. 프레임 캐시 `work/frames/`와 `results/video/ffnet_78s_lowres_w8a8_maps.npz`(3단계 trial0)이다. 처음부터 다시 돌릴 때는 segment_model → detection_model → depth_model 순서로 실행한다.

## 5. 결과

출처는 `results/summary.json`(지연·CamVid·영상), `results/sidewalk_segment.json`(인도 판별). 지연은 ms이고, 영상은 MOT17 4개 1,323프레임 × 3 trial이다.

| 모델 | NPU 추론 p50 | E2E fast p50 / p95 | CamVid mIoU | 지면 IoU | 인도→차도 | 다수결 일치 평균 / 야간(04) | 발밑 인도 판정 |
|---|---:|---:|---:|---:|---:|---:|---:|
| DDRNet23-Slim | 140.4 | 152.7 / 155.5 | 0.419 | 0.875 | 24.9% | 0.721 / 0.512 | 47% |
| PIDNet-S | 145.0 | 157.0 / 161.3 | 0.576 | 0.894 | 9.0% | 0.771 / 0.667 | 21% |
| FFNet-40S | 79.3 | 91.1 / 95.5 | 0.740 | 0.983 | 2.6% | 0.858 / 0.783 | 26% |
| FFNet-54S | 83.9 | 95.4 / 100.1 | 0.737 | 0.982 | 2.6% | 0.850 / 0.747 | 10% |
| FFNet-78S | 83.8 | 95.1 / 100.4 | 0.749 | 0.983 | 1.5% | 0.850 / 0.714 | 4% |
| **FFNet-78S-LowRes** | **33.5** | **39.7 / 41.0** | **0.755** | 0.983 | 1.3% | 0.854 / 0.716 | 1% |
| FFNet-122NS-LowRes | 31.4 | 37.4 / 38.7 | 0.743 | 0.983 | 1.1% | 0.828 / 0.742 | 4% |
| SegFormer-B0 | 33.0 | 34.6 / 35.5 | 0.495 | 0.953 | 16.9% | 0.689 / 0.721 | 100% |

- CamVid 열(mIoU, 지면 IoU, 인도→차도)은 영상과 무관해서 이전 값 그대로다.
- 다수결 일치는 나머지 7개 모델의 다수결과 픽셀 클래스가 같은 비율이다.
- 발밑 인도 판정은 MOT17-05 30–40초의 화면 하단 중앙에서 지면(차도 ∪ 인도)으로 본 픽셀 중 인도로 본 비율이다. 이 구간은 앞사람 다리가 ROI를 많이 가려서 지면 픽셀 기준으로 계산했다(`sidewalk_of_ground`).

양자화 손실(`results/quant_check_*.json`, CamVid 20장, mIoU float → w8a8):
DDRNet 0.475 → 0.457, PIDNet 0.589 → 0.589, FFNet-78S-LowRes 0.769 → 0.767.
DDRNet·PIDNet이 낮은 것은 양자화 탓이 아니라 체크포인트 자체의 성능이다.

결론은 다음과 같다.

- **FFNet-78S-LowRes를 골랐다.** 8개 중 CamVid mIoU가 가장 높고(0.755), 추론은 33.5 ms다. 고해상도 FFNet보다 약 2.5배 빠르고 정확도는 같거나 높다.
- FFNet-122NS-LowRes는 조금 더 빠르고 정확도는 비슷하다. 차선으로 남겼다.
- DDRNet23-Slim, PIDNet-S는 가장 느리고 정확도도 가장 낮다. PIDNet은 야간(MOT17-04)에 프레임 간 지면 일치(IoU)가 0.412로 FFNet 계열(0.61–0.77)보다 크게 흔들린다.
- 후처리는 `post_fast`가 맞다. `post_full`은 24–29 ms(SegFormer 86 ms)가 더 들고, mIoU 이득은 0.01–0.02 수준이다.
- 한계: Cityscapes 모델은 보행자 시점의 인도를 대부분 차도로 본다(FFNet-78S-LowRes는 1%만 인도). Cityscapes가 차량 시점 데이터이기 때문이다. SegFormer는 100%가 인도지만, 실제 차도가 있는 MOT17-04를 포함해 어느 영상에서도 차도를 거의 예측하지 않아서(화면의 0–2%) 인도를 구분한 결과로 볼 수 없다. 그래서 인도/차도 구분에는 쓸 수 없고, road ∪ sidewalk를 "지면"으로 묶는 데까지만 믿을 수 있다.
- 최종 파이프라인(`../../pipeline`)은 FFNet-78S-LowRes를 넣었지만 기본은 꺼 둔다(`configs/pipeline.json`의 `"use_ffnet": false`, 켜려면 `run.py --ffnet`). 위 한계 때문에 장면 판단에는 쓰지 않고 NPU 시간만 차지하기 때문이다.
- AI Hub 카드 수치보다 보드 실측이 1.2–1.7배 느리다. 카드는 QAIRT 2.51, 보드는 2.46 기준이다.
- 이전 테스트 영상(test1·test2, 433프레임)으로 쟀을 때와 NPU 추론 p50 차이는 −1.5 ~ +1.1 ms로, 모델 순위와 결론은 같다.

## 6. 폴더 구성 (제출본)

```
README.md, REPORT.md        이 문서, 상세 보고서
candidates_info/            AI Hub 모델 카드 원문 15개 + SegFormer ADE 설정(json)
scripts/prepare_models.sh   다운로드 + context binary 변환
scripts/run_all.sh          CamVid + 영상 3 trial 일괄 실행
seglab/common.py            QNN 래퍼, letterbox 전처리, 후처리, 클래스 매핑
seglab/cache_frames.py      영상 프레임 캐시
seglab/eval_camvid.py       CamVid 정확도
seglab/bench_video.py       영상 지연 측정, 예측 맵 저장
seglab/quant_check.py       float 대 w8a8 비교
seglab/sidewalk_segment.py  보행자 시점 인도 판별
seglab/analyze.py           집계, 그림
models/<모델>/              metadata.json, labels.txt, compile.log (ctx.bin 제외)
results/summary.json        모델별 전체 지표
results/camvid/*.json       CamVid 클래스별 IoU, 혼동행렬, 이미지별 결과
results/video/trial{0,1,2}/ 프레임별 단계 지연 원본
results/quant_check_*.json  양자화 손실 3개 모델
results/sidewalk_segment.*  인도 판별 결과 (json, txt)
results/vis/                grid_walk.jpg (6프레임 × 8모델), latency_vs_miou.png
results/run_video.log       영상 측정 실행 로그
```

제출본에서 뺀 것 (원본 약 1.1 GB → 제출본 약 3.5 MB):
`downloads/` 396 MB (AI Hub zip과 압축 해제본), `work/` (프레임 캐시 약 0.9 GB, quant_check 154 MB),
`models/*/ctx.bin` 8개 139 MB, `results/vis/MOT17-XX_mosaic.mp4`, `results/video/*_maps.npz` 8개 약 6 MB, `seglab/__pycache__/`.
모두 4절의 스크립트로 다시 만들 수 있다.
