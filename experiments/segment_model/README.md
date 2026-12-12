# 분할 모델 비교

8개 모델의 CamVid mIoU, MOT17 지연과 인도 판별 결과를 비교한다. [데이터 준비](../../DATASETS.md) 후 최상위 폴더에서 실행한다.

```bash
(
set -e
cd experiments/segment_model
bash scripts/prepare_models.sh
python3 seglab/cache_frames.py
bash scripts/run_all.sh
python3 seglab/sidewalk_segment.py
python3 seglab/analyze.py
)
```

`results/summary.json`에서 모델별 정확도와 지연을, `results/sidewalk_segment.json`에서 인도 판별 비율을 확인한다. `work/frames/`와 `results/video/`는 검출·깊이 실험에 필요하다.

## 폴더 구성

| 경로 | 설명 |
|---|---|
| `candidates_info/` | 분할 모델 후보별 사양 및 참고 자료 |
| `models/` | 모델별 메타데이터 및 QNN 변환 로그 |
| `scripts/` | 모델 준비 및 전체 실험 실행 스크립트 |
| `seglab/` | 영상 전처리, 모델 추론, 정확도 평가 및 결과 분석 코드 |
| `results/camvid/` | CamVid 데이터셋 정확도 평가 결과 |
| `results/video/` | MOT17 영상의 모델별·회차별 추론 결과 |
| `results/vis/` | 분할 결과 및 성능 비교 시각화 |
| `results/summary.json` | 모델별 성능 종합 결과 |
| `REPORT.md` | test1·test2 영상 기준 참고 보고서. MOT17 결과는 `results/summary.json` 참조 |
