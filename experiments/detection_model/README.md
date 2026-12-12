# 객체 검출 모델 비교

[분할 실험](../segment_model/README.md) 후 최상위 폴더에서 실행한다. 4개 모델의 CamVid mAP50과 MOT17 지연을 비교한다.

```bash
(
set -e
cd experiments/detection_model
bash scripts/prepare_models.sh
cd detlab
for m in yolov8n_w8a16 yolo11n_w8a8 yolox_s_w8a8 yolox_s_w8a16; do
    python3 eval_camvid.py "$m"
done
bash ../scripts/run_video.sh
python3 diag_heads.py
python3 size_breakdown.py
python3 analyze.py
)
```

결과는 `results/summary.json`에 있다. `results/video/yolov8n_w8a16_dets.npz`는 깊이 실험에 필요하다. YOLO11n DLC 변환 실패는 비교 대상 4개에 영향을 주지 않는다.

## 폴더 구성

| 경로 | 설명 |
|---|---|
| `candidates_info/` | 객체 검출 모델 후보별 사양 및 참고 자료 |
| `detlab/` | 모델 추론, 검출 정확도 평가 및 결과 분석 코드 |
| `models/` | 모델별 메타데이터 및 QNN 변환 로그 |
| `scripts/` | 모델 준비 및 영상 실험 실행 스크립트 |
| `results/camvid/` | CamVid 데이터셋 검출 정확도 평가 결과 |
| `results/video/` | MOT17 영상의 모델별·회차별 추론 결과 |
| `results/vis/` | 객체 검출 결과 시각화 |
| `results/summary.json` | 모델별 성능 종합 결과 |
| `EXPERIMENT_DESIGN.md` | test1·test2 영상 기준 평가 설계 |
| `REPORT.md` | test1·test2 영상 기준 참고 보고서. MOT17 결과는 `results/summary.json` 참조 |
