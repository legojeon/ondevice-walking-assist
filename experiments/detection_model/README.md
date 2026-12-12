# detection_model — 객체 검출 모델 비교 실험

실험일 2026-11-22. 자세한 결과와 해석은 [REPORT.md](REPORT.md), 실험 설계(후보 선정, 계획 단계)는 [EXPERIMENT_DESIGN.md](EXPERIMENT_DESIGN.md)에 있다.

REPORT.md와 EXPERIMENT_DESIGN.md는 실험 당시 쓴 그대로 두었다. 그 안의 경로는 당시 보드의 폴더 구성을 가리킨다. 실행할 때는 이 README의 경로를 따른다.
영상 측정은 처음에 보행 테스트 영상 2개(test1, test2)로 했고, 제출본에서는 MOT17 시퀀스 4개로 바꿔 다시 측정했다(2026-12-10). REPORT.md의 영상 수치는 test1·test2 기준이고, 이 README의 결과가 MOT17 기준 최신 값이다. CamVid 정확도는 영상과 무관해서 그대로다.

## 1. 목적

파이프라인의 객체 검출 모델(사람·차량 bbox)을 정하기 위한 실험이다. 질문은 다음과 같다.

- 기존 기준선 YOLOv8n W8A16보다 같은 지연에서 더 정확하거나, 같은 정확도에서 더 빠른 모델이 있는가.
- 같은 모델에서 W8A8과 W8A16의 지연·정확도 차이는 얼마인가.
- HTP v68에서 실제로 변환·실행되는 양자화 방식은 무엇인가.

## 2. 환경

| 항목 | 값 |
|---|---|
| 보드 | Rubik Pi 3 (Qualcomm QCS6490, Hexagon HTP v68) |
| SDK | QAIRT/QNN 2.46.0 (`models/*/compile.log`), `qnn-context-binary-generator` + `libQnnHtp.so` |
| AI Hub 모델 | YOLOX-S, qai-hub-models v0.67.0 릴리스 DLC (AI Hub 쪽 export는 QAIRT 2.51, `models/yolox_s_*/metadata.json`) |
| 실행 | 모델별 단독 프로세스, Python + ctypes QNN 브리지 (제출본 `common/qnn_bridge/libvision_qnn.so`, 소스 `common/qnn_bridge/qnn_bridge.cpp`) |
| 라벨 | COCO 80 클래스 이름: 제출본 `common/coco80.json` |

입력 데이터 (경로는 제출본 맨 위 폴더 기준)

| 데이터 | 내용 | 위치·출처 |
|---|---|---|
| CamVid test | 233장, 의미 분할 라벨 | `datasets/camvid/`. `scripts/setup_datasets.sh camvid`로 받는다 (SegNet-Tutorial GitHub, rev `bb68b64`, `manifest.json`에 sha256 기록, 자세한 내용은 `DATASETS.md`) |
| MOT17 영상 | 02(200프레임), 04(야간, 350), 05(걸으면서 찍은 주간 영상, 598), 09(175). 장치 배치·공유 버퍼 실험과 같은 720p 영상 | `datasets/mot17_720p/` (`scripts/setup_datasets.sh mot17`). 분할 실험이 10 fps, 640×360으로 캐시한 `experiments/segment_model/work/frames/MOT17-XX.npy`를 재사용 |
| 영상 참조 | FFNet-78S-LowRes 분할 출력 (정답 아님) | `experiments/segment_model/results/video/ffnet_78s_lowres_w8a8_maps.npz` |

## 3. 후보와 비교 방법

| ID | 모델 | 정밀도 | 출처 | 결과 |
|---|---|---|---|---|
| A1 | YOLOv8n | W8A16 | 팀 export (`assets/team_models/detector_htp.bin`) | 기준선, 측정 |
| A2 | YOLO11n | W8A8 | 팀 export (`assets/team_models/yolo11n_aihub_w8a8.bin`) | 측정 (양자화 고장) |
| A3 | YOLO11n | W8A16 | 팀 export DLC (`assets/team_models/yolo11n_w8a16.dlc`) | 변환 실패: "Value 68, expected >= 73" |
| B1 | YOLOX-S | W8A8 | AI Hub v0.67.0 DLC → 보드 변환 | 측정 |
| B2 | YOLOX-S | W8A16 | AI Hub v0.67.0 DLC → 보드 변환 | 측정 |
| B3 | YOLOX-S | W8A8 mixed-int16 | AI Hub v0.67.0 DLC | 변환 실패: "Value 68, expected >= 73" |

참고로 `yolo11n_floatio` DLC도 변환을 시도했고 실패했다 (로그: "SocModel doesn't support FP16"). 그 밖의 후보(DETR 계열, YOLOv9, Tier C 직접 export 등)는 EXPERIMENT_DESIGN.md §3에서 제외 이유와 함께 정리했고 실행하지 않았다. `candidates_info/`는 AI Hub 모델 카드 모음이다.

측정 지표

| 지표 | 방법 | 코드 |
|---|---|---|
| 지연 | 전처리 / NPU 추론 / 후처리(디코딩+NMS) / E2E의 p50·p95. warmup 10회, 1,323프레임 × 3 trial, trial 값의 중앙값 | `detlab/bench_video.py` |
| 메모리 | context 크기, 로딩 전후 PSS 증가분 | `detlab/bench_video.py` |
| CamVid 정확도 | bbox 정답이 없어 Pedestrian/Car/Bicyclist 마스크의 연결 영역을 근사 GT 박스로 쓴 AP50, 앱 설정(score 0.25)의 recall·precision, 픽셀 recall | `detlab/eval_camvid.py` |
| 영상 행동 | 프레임당 검출 수, 시간 지속성(t→t+1, IoU ≥ 0.3), 분할 참조 대비 커버리지, 기준선 검출 재현율, 박스 크기별 비교 | `detlab/analyze.py`, `detlab/size_breakdown.py` |
| 고장 진단 | 헤드별(P3/P4/P5) 최대 점수와 후보 수 | `detlab/diag_heads.py` |

공통 조건: 640×640 letterbox, 앱과 같은 후처리(score ≥ 0.25, NMS IoU 0.45, 최대 50개). NPU는 검출 모델 하나만 사용했다(분할·깊이와 동시 실행 안 함).

## 4. 실행 방법

전제: 보드에 QAIRT 2.46 (`/usr/lib/libQnnHtp.so`, `/usr/lib/libQnnModelDlc.so`, `qnn-context-binary-generator`, QNN 헤더 `/usr/include/QNN`), 시스템 Python3 + numpy + opencv. 코드는 모든 경로를 파일 위치 기준으로 계산하므로, 제출본을 어느 위치에 두어도 된다.

0) 사전 준비. 제출본 맨 위 폴더에서 실행한다.

```bash
common/qnn_bridge/build.sh            # QNN 브리지 → common/qnn_bridge/libvision_qnn.so
scripts/setup_datasets.sh camvid      # CamVid → datasets/camvid/ (2단계, diag_heads.py에 필요)

# 영상 단계(3, 4)에만 필요: MOT17 영상, 분할 실험의 프레임 캐시와 분할 참조 맵
scripts/setup_datasets.sh mot17       # → datasets/mot17_720p/
cd experiments/segment_model
bash scripts/prepare_models.sh                                     # 분할 모델 변환 (FFNet-78S-LowRes 포함)
python3 seglab/cache_frames.py                                     # → work/frames/MOT17-XX.npy
(cd seglab && python3 bench_video.py ffnet_78s_lowres_w8a8 --trial 0)   # → results/video/ffnet_78s_lowres_w8a8_maps.npz
cd ../..
```

1)–4) 검출 실험. 아래 경로는 이 폴더(`experiments/detection_model`) 기준이다.

```bash
# 1. 모델 준비: AI Hub YOLOX-S DLC 3종 다운로드(downloads/) → 보드에서 context 변환(models/<id>/ctx.bin)
#    A1·A2는 제출본 assets/team_models/의 팀 파일로 심볼릭 링크를 만들고, A3는 변환을 시도해 실패 로그만 남긴다
bash scripts/prepare_models.sh

cd detlab
M="yolov8n_w8a16 yolo11n_w8a8 yolox_s_w8a8 yolox_s_w8a16"
# 2. CamVid 정확도 → results/camvid/<id>.json
for m in $M; do python3 eval_camvid.py $m; done
# 3. 영상 지연: trial 0은 검출 결과(results/video/<id>_dets.npz)도 저장, trial 1·2는 지연만(모델 순서 섞음)
bash ../scripts/run_video.sh > ../results/run_video.log 2>&1
# 4. 분석
python3 diag_heads.py        # → results/head_diagnostic.json
python3 size_breakdown.py    # → results/size_breakdown.txt
python3 analyze.py           # → results/summary.json, results/vis/
```

깊이 실험(`../depth_model`)은 3단계 trial 0이 만든 `results/video/yolov8n_w8a16_dets.npz`를 읽는다. 처음부터 다시 돌릴 때는 segment_model → detection_model → depth_model 순서로 실행한다.

재현 확인: 제출본을 새 위치에 복사하고 다음을 차례로 돌렸다. 이 폴더의 `scripts/prepare_models.sh`, 제출본 맨 위의 `scripts/setup_datasets.sh camvid`, 이 폴더의 `python3 detlab/eval_camvid.py yolox_s_w8a8`. mean AP50이 0.459로 제출한 결과와 같았다.

제출본에 없는 파일과 다시 만드는 법

| 빠진 파일 | 필요한 단계 | 다시 만드는 법 |
|---|---|---|
| `downloads/*.zip` 및 압축 해제본 | 1 | `scripts/prepare_models.sh`가 AI Hub 공개 S3(`qaihub-public-assets`, v0.67.0)에서 받음. 계정 불필요 |
| `models/yolox_s_w8a8/ctx.bin`, `models/yolox_s_w8a16/ctx.bin` | 2–4 | 같은 스크립트가 보드에서 변환 |
| `models/yolov8n_w8a16/ctx.bin`, `models/yolo11n_w8a8/ctx.bin` (심볼릭 링크) | 2–4 | 같은 스크립트가 `assets/team_models/`의 팀 파일(제출본에 포함)로 링크를 만듦 |
| `results/video/*_dets.npz` | 4 | 3단계 trial 0 |
| `results/vis/MOT17-XX_side_by_side.mp4` | 결과 확인용 | `analyze.py` |
| MOT17 영상, 프레임 캐시 `MOT17-XX.npy`, 분할 참조 `ffnet_78s_lowres_w8a8_maps.npz` | 3, 4 | 0단계 (`../segment_model/seglab/cache_frames.py`, 분할 `bench_video.py` trial 0) |
| CamVid | 2, 4 | 0단계 `scripts/setup_datasets.sh camvid` |
| QNN 브리지 `libvision_qnn.so` | 2–4 | 0단계 `common/qnn_bridge/build.sh` |

## 5. 결과

출처는 `results/summary.json`(지연, CamVid, 영상 지속성)과 `models/*/compile.log`(변환 실패)다. 지연 단위는 ms, MOT17 4개 1,323프레임 × 3 trial의 중앙값이다. CamVid 열은 영상과 무관해서 이전 값 그대로다.

| 모델 | NPU 추론 p50 | 전처리 p50 | 후처리 p50 | E2E p50 / p95 | context (MiB) | CamVid mAP50 | 보행자 AP50 | 지속성 평균 / 야간(04) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| YOLOv8n W8A16 (기준선) | 18.27 | 5.02 | 4.07 | 27.15 / 28.72 | 3.8 | 0.449 | 0.622 | 0.888 / 0.914 |
| YOLO11n W8A8 | 7.88 | 0.92 | 0.92 | 9.83 / 11.12 | 3.3 | 0.002 | 0.003 | 0.180 / 0.125 |
| **YOLOX-S W8A8** | 10.85 | 0.88 | 2.37 | **14.14 / 15.32** | 9.2 | 0.459 | 0.650 | 0.891 / 0.920 |
| YOLOX-S W8A16 | 23.64 | 5.61 | 2.56 | 32.03 / 33.50 | 9.4 | 0.483 | 0.664 | 0.899 / 0.933 |
| YOLO11n W8A16 / YOLOX-S mixed-int16 | — | — | — | v68에서 변환 불가 | — | — | — | — |

- YOLOX-S W8A8은 기준선보다 E2E가 약 절반이고, CamVid 정확도는 비슷하다(mAP50 +0.010).
- YOLOX-S에서 W8A16의 NPU 추론은 W8A8의 약 2.2배다. uint16 입력 모델은 전처리도 4–5 ms 더 든다.
- 지속성은 t 프레임의 검출이 t+1 프레임에 같은 클래스·IoU ≥ 0.3으로 남아 있는 비율이다. YOLOX-S W8A8은 기준선이 찾은 사람·차량의 89%(4개 평균)를 IoU ≥ 0.5로 함께 찾는다.
- YOLO11n W8A8 파일은 P3·P4 헤드 점수가 거의 0이다(`results/head_diagnostic.json`). 영상에서도 프레임당 사람 검출이 0.1–2.3개(기준선 5.6–8.9개)이고 기준선 검출의 5%만 찾는다. 팀 export의 양자화 보정 문제로 보고 사용하지 않는다.
- YOLOX는 작은(먼) 물체에 약하다. 기준선이 찾은 사람 중 높이 20–40px는 53–86%만 함께 찾고, 80px 이상은 94–98%를 찾는다. 차량은 MOT17-05에만 있는데(186개), 20–40px는 39%, 80px 이상은 65%를 함께 찾는다(`results/size_breakdown.txt`).
- 이전 테스트 영상(test1·test2)보다 후처리가 0.7–0.9 ms 늘었다(YOLOv8n, YOLOX). MOT17은 사람이 많아 프레임당 검출 수가 많고 NMS가 길어지기 때문이다. 모델 간 순서와 결론은 같다.
- HTP v68에서는 "전체 W8A8" 또는 "CNN 구조의 W8A16"만 변환된다. 16비트 활성값 attention MatMul과 일부 혼합 정밀도 Conv는 v73 이상을 요구한다.

결론: **YOLOX-S W8A8을 선택했다.** 이유는 (1) 지연이 기준선의 절반이라 분할·깊이 모델과 NPU를 나눠 쓸 여유가 생기고, (2) CamVid 정확도와 영상 지속성(야간 포함)이 기준선과 같거나 조금 낫고, (3) 라이선스가 Apache-2.0이다(YOLOv8·YOLO11은 AGPL-3.0). 원거리 소형 물체가 약한 점은 알려진 한계로 둔다. 통합 파이프라인(`../../pipeline/models/manifest.json`)은 이 실험에서 받은 것과 sha256이 같은 `yolox-qnn_dlc-w8a8.zip`을 쓴다. 정확도를 더 원하고 지연 여유가 있으면 W8A16(기준선 대비 E2E +4.9 ms, mAP50 +0.034)이 대안이다(REPORT.md §6, 당시 test 영상 기준으로는 +2.8 ms).

한계: CamVid는 bbox 정답이 없어 근사 지표이고 모델 간 상대 비교용이다. 영상 지표의 참조도 모델 출력이다. 모두 단독 실행 기준이다.

## 6. 폴더 구성 (제출본)

```
detection_model/
├── README.md              이 문서
├── REPORT.md              결과 보고서 (상세 표, 해석, 권장안)
├── EXPERIMENT_DESIGN.md   실험 설계 (Tier A/B/C 후보, 지표, 판정 기준)
├── candidates_info/       AI Hub 모델 카드 17개 (.md)
├── scripts/prepare_models.sh   DLC 다운로드 + context 변환
├── scripts/run_video.sh        영상 지연 3 trial 일괄 실행
├── detlab/                실험 코드 (common, eval_camvid, bench_video, diag_heads, size_breakdown, analyze)
├── models/<id>/           compile.log, metadata.json, labels.txt (ctx.bin 없음)
└── results/
    ├── summary.json       모델별 전체 지표
    ├── camvid/<id>.json   CamVid 클래스별·이미지별 결과
    ├── video/trial{0,1,2}/<id>.json   프레임별 단계 지연
    ├── head_diagnostic.json, size_breakdown.txt/json
    ├── run_video.log      영상 측정 실행 출력
    └── vis/grid_dets.jpg  6프레임 × 4모델 비교 그림
```

제출본에서 뺀 것 (`du` 기준 원본 163 MB → 제출본 2.4 MB): `downloads/` (AI Hub zip 3개 23 MB + 압축 해제본, 합계 52 MB), `models/yolox_s_*/ctx.bin` 2개 (약 19 MB), A1·A2 `ctx.bin` 심볼릭 링크, `results/vis/MOT17-XX_side_by_side.mp4` 4개, `results/video/*_dets.npz` 4개 (약 0.5 MB), `detlab/__pycache__/`.
모두 4절의 스크립트로 다시 만든다. 팀 모델 파일(A1·A2 원본, A3 DLC)은 제출본 `assets/team_models/`에 들어 있다.
