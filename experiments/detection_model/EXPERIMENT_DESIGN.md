# 객체 검출 모델 비교 실험 설계 (YOLOv8n 대체 후보)

> 작성일: 2026-11-22 · 대상 보드: Rubik Pi 3 (QCS6490, HTP v68, QAIRT 2.46)
> 상태: **Tier A, Tier B(B1–B3) 실행 완료** → [REPORT.md](REPORT.md). B4·Tier C는 미실행

## 0. 범위

현재 파이프라인의 YOLOv8n은 객체 검출(detection) 모델입니다(bbox + 클래스 + 점수). 이 실험은 보행 보조용 객체 검출 모델을 비교하며, 이미지 단위 분류 모델(ResNet, MobileNet 등)은 대상이 아닙니다.

## 1. 목적과 질문

1. YOLOv8n W8A16(현 기준)보다 **같은 지연에서 더 정확하거나, 같은 정확도에서 더 빠른** 모델이 있는가?
2. 같은 모델에서 **w8a8 vs w8a16** 정밀도 차이는 지연·정확도에 각각 얼마나 영향을 주는가? (AI Hub 기준 YOLOv8n w8a8 4.7ms, w8a16 14.0ms로 약 3배 차이)
3. **보행에 중요한 클래스**(사람·자전거·오토바이·차량·신호등 등)와 **야간 영상(test2)**에서 순위가 바뀌는가?
4. 실제 파이프라인 조건(분할·깊이와 HTP 공유)에서도 결론이 유지되는가?

## 2. 기준값 (기존 측정)

| 항목 | 값 | 출처 |
|---|---|---|
| YOLOv8n W8A16 (팀 export) 어댑터 호출 p50 / p95 | 39.2 / 49.2 ms (전처리·NMS 포함) | `vision_assist_20261029/MEASURED_RESULTS.md` 통합 부하 시험 1 |
| 캡처→탐지 결과 p95 | 125.2–131.2 ms | 같은 문서 |
| 앱 탐지 상한 | 10 Hz, score 0.25, NMS IoU 0.45 | `visual-assist-realtime/configs/recommended-qnn.json` |

보유 artifact: `visual-assist-realtime/models/detector_htp.bin`(YOLOv8n W8A16), `yolo11n_aihub_w8a8.bin`, `models/code1-source/yolo11n_{aihub_w8a8,w8a16,floatio}.dlc`

## 3. 후보 모델

AI Hub 모델 카드(v0.67.0)의 QCS6490 QNN_DLC 지연은 참고값입니다. 분할 실험에서 보드 실측(QAIRT 2.46)은 카드 값보다 **1.3–1.6배** 느렸습니다.

### 3.1 Tier A — 이미 보유 (바로 실행 가능)

| ID | 모델 | 정밀도 | 비고 |
|---|---|---|---|
| A1 | YOLOv8n (팀 export) | W8A16 | **기준선** |
| A2 | YOLO11n (AI Hub wrapper) | W8A8 | context 보유 |
| A3 | YOLO11n | W8A16 | DLC 보유 → 보드에서 context 변환 |

### 3.2 Tier B — AI Hub에서 바로 받을 수 있음 (분할 실험과 같은 방식: DLC 다운로드 → 보드 변환)

| ID | 모델 | 정밀도 | 카드 지연 (QCS6490) | 라이선스 | 비고 |
|---|---|---|---:|---|---|
| B1 | YOLOX-S | w8a8 | 9.3 ms | **Apache-2.0** | 상용 가능한 라이선스 |
| B2 | YOLOX-S | w8a16 | 19.1 ms | Apache-2.0 | |
| B3 | YOLOX-S | w8a8_mixed_int16 | — | Apache-2.0 | 민감 레이어만 16bit |
| B4 | Person-Foot-Detection | w8a8 / w8a16 | 6.6 / 17.8 ms | BSD-3 | 사람(+발) 전용, 640×480 입력 — 보행자 특화 비교용 |

### 3.3 Tier C — 직접 export 필요 (AGPL/GPL로 AI Hub가 배포하지 않음)

| ID | 모델 | 정밀도 | 카드 지연 | 특징 |
|---|---|---|---:|---|
| C1 | YOLOv8n | w8a8 | 4.7 ms | 기준선의 저정밀 버전 |
| C2 | YOLOv8s | w8a16 | — | 기준선보다 큰 모델 |
| C3 | YOLO11s | w8a16 | — | |
| C4 | YOLOv10n | w8a8 / w8a16 | — | NMS-free (후처리 단축) |
| C5 | YOLO26n | w8a8 / w8a16 | — | NMS-free, 최신 |
| C6 | YOLOv7-tiny | w8a8 | 7.0 ms | GPL-3.0 |
| C7 | YOLOv6n | w8a16 | 9.7 ms | GPL-3.0 |

추가 축(선택): Tier C 중 상위 1–2개를 **입력 해상도 640 / 480 / 320**으로 export해 해상도-정확도 곡선을 봅니다. 입력이 16:9(640×360 영상 영역)이므로 640×384 같은 직사각 입력도 검토 대상입니다.

### 3.4 제외 (이유)

| 모델 | 제외 이유 |
|---|---|
| DETR-ResNet50/101, Conditional-DETR, RF-DETR, D-FINE | float 또는 mixed_fp16만 제공 — HTP v68은 FP16 미지원(분할 실험에서 w8a16 matmul도 v73+ 요구로 실패) |
| YOLOv9-T | QCS6490 카드 지연 403 ms |
| RTMDet-M, CenterNet-2D | 배포 artifact 없음, 모델 크기 큼(20M+) |
| ResNet34-SSD | 1200² float 전용 |
| YOLO-World, OWL-ViT | open-vocabulary, 무겁고 v68 정수화 경로 불확실 — 별도 실험 대상 |

## 4. 데이터셋과 지표

### 4.1 정확도 — COCO val2017 (로컬 5000장, 정답 있음)

`visual-assist-realtime/data/quality/coco/` 재사용. `pycocotools`를 별도 venv에 설치합니다.

| 지표 | 설명 |
|---|---|
| mAP50-95, mAP50 | COCO 표준 (score ≥ 0.001, 최대 100개, NMS IoU 0.45) |
| **보행 클래스 mAP** | person, bicycle, car, motorcycle, bus, truck, traffic light, stop sign, fire hydrant, bench, dog, potted plant (12종) |
| AP_small / medium / large | 원거리(작은 물체) 성능 |
| **앱 설정 Recall/Precision** | 실제 앱 조건(score 0.25, IoU 0.45)에서 person·차량 recall과 정밀도 |

입력 조건은 앱과 같게 맞춥니다: 640×480 공유 프레임 → 모델별 letterbox. 공식 AP와 비교 가능한 원본 해상도 평가도 함께 기록합니다.

### 4.2 지연·실영상 행동 — `visual-assist-realtime/data/test*.mp4`

`segment_model/work/frames/test{1,2}.npy`(10fps, 640×360, 433프레임)를 재사용해 분할 실험과 같은 프레임으로 측정합니다.

| 지표 | 설명 |
|---|---|
| pre / infer / post(decode+NMS) / e2e 지연 | p50·p95, 3 trial (모델 순서 섞음) |
| 메모리 | 모델 로딩 PSS 증가분, context 크기 |
| 시간 안정성 | 연속 프레임 사이 같은 객체의 유지율(IoU ≥ 0.5 매칭), 깜박임(나타났다 사라짐) 횟수 |
| 기준 모델 대비 일치도 | 가장 큰 모델(예: YOLOv8s/YOLO11s w8a16)을 의사 정답으로 둔 recall — **정답이 아님**을 보고서에 명시 |
| 주간/야간 분리 | test1(주간) vs test2(야간) 별도 집계 |

### 4.3 (권장) 목표 도메인 소량 정답 라벨링

COCO는 보행자 1인칭 시점과 분포가 다르고, 영상 지표는 정답이 없습니다. test1·test2에서 **각 30프레임(3초 간격, 총 60장)**에 보행 클래스 bbox를 수작업으로 라벨링하면(약 1–2시간, CVAT/labelme) 목표 도메인 mAP를 얻을 수 있습니다.

## 5. 실행 프로토콜

1. **모델 준비**: Tier A·B는 `qnn-context-binary-generator`로 보드에서 변환(분할 실험 `prepare_models.sh`와 같은 방식), Tier C는 §8 결정 후 export → DLC → 보드 변환.
2. **전후처리 계약 고정**: 모델별 출력 형식(raw `[1,84,N]` / AI Hub boxes·scores·classes / YOLOX grid / NMS-free)을 디코더로 통일하고, CPU float 원본과 bbox가 일치하는지 이미지 몇 장으로 사전 검증.
3. **COCO 평가**: 모델별 별도 프로세스, 5000장 (빠른 반복용 500장 부분집합도 고정 seed로 준비).
4. **영상 지연**: 모델별 별도 프로세스, warmup 10회, 433프레임 × 3 trial, 모델 순서 섞음, 측정 사이 5초 휴지, 시작·종료 온도 기록.
5. **통합 부하(2단계, 상위 3개만)**: 검출 + 깊이(DAv2) + 분할(분할 실험 선정 모델)을 같은 HTP에 올리고 `visual-assist-realtime` 파이프라인으로 실행 → 검출 Hz, 캡처→결과 p95.
6. **양자화 손실 확인**: 상위 후보는 float DLC(QNN CPU)로 COCO 부분집합 500장을 돌려 w8a8/w8a16 대비 손실 측정.

## 6. 판정 기준

- **필수**: 단독 e2e p95 ≤ 50 ms (현재 기준선 수준, 10 Hz 상한에서 HTP 여유 확보), 통합 부하에서 탐지 ≥ 7 Hz 유지
- **1순위 지표**: 보행 클래스 mAP50-95 (COCO) + 앱 설정에서의 person recall
- **2순위**: 야간(test2) 일치도·안정성, 메모리
- **보조**: 라이선스(상용 계획이 있으면 Apache/BSD 계열 우선)
- 결과는 지연–정확도 Pareto 그래프로 제시하고, "기준선 유지 / 교체" 권고를 한 줄로 결론

## 7. 폴더 구조 (예정)

```
detection_model/
├── EXPERIMENT_DESIGN.md      # 이 문서
├── candidates_info/          # AI Hub 모델 카드 (수집 완료)
├── scripts/prepare_models.sh # 다운로드·context 변환
├── detlab/
│   ├── common.py             # QNN 래퍼(분할 실험 코드 재사용), letterbox, 디코더별 후처리, NMS
│   ├── eval_coco.py          # COCO mAP / 보행 클래스 / 앱 설정 recall
│   ├── bench_video.py        # test*.mp4 지연 + 검출 결과 저장
│   ├── quant_check.py        # float vs 정수 모델 손실
│   └── analyze.py            # 집계, 안정성, 일치도, Pareto 그림
├── models/<id>/ctx.bin
├── results/                  # coco/, video/, vis/, summary.json
└── REPORT.md                 # 결과 보고서
```

## 8. 진행 전 결정 필요 사항

1. **Tier C export 환경**: AGPL YOLO 계열은 AI Hub가 파일을 배포하지 않습니다. 다음 중 하나가 필요합니다.
   - (a) 개발 PC(x86)에 `ultralytics` + `qai_hub_models` + **Qualcomm AI Hub 계정**(무료) → 클라우드 컴파일·양자화
   - (b) 개발 PC에 x86 QAIRT SDK → ONNX export 후 `qairt-converter`/`qairt-quantizer`로 직접 양자화(COCO 보정 이미지 필요)
   - 둘 다 어려우면 Tier A+B만으로 1차 실험 진행 (기준선 vs YOLO11n vs YOLOX-S vs Person-Foot)
2. **라이선스**: 결과물이 상용/배포 대상이면 AGPL(YOLOv5/8/10/11/26)·GPL(v6/v7) 대신 YOLOX(Apache-2.0)가 유력합니다.
3. **§4.3 라벨링** 진행 여부.

## 9. 예상 소요 시간 (보드 기준)

| 단계 | 시간 |
|---|---|
| Tier A+B 준비·디코더 검증 | 1–2 h |
| COCO 5000장 × 모델당 | 약 8–12분 (전처리·NMS 포함) |
| 영상 지연 3 trial × 모델당 | 약 3분 |
| Tier C export (환경 준비 제외) | 모델당 20–40분 |
| 통합 부하 + 보고서 | 1–2 h |
