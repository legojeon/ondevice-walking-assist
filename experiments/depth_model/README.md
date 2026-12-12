# 깊이 모델 비교

[검출 실험](../detection_model/README.md) 후 최상위 폴더에서 실행한다. DAv2-Small과 MiDaS 두 버전의 DA-2K 정확도와 MOT17 지연을 비교한다.

```bash
(
set -e
cd experiments/depth_model
bash scripts/prepare_models.sh
cd depthlab
for m in team_dav2s_w8a16 team_midas_w8a8 aihub_midas_w8a8; do
    python3 eval_da2k.py "$m"
done
bash ../scripts/run_video.sh
python3 analyze.py
)
```

결과는 `results/summary.json`에 있다. DAv2-Small은 동봉한 `depth_htp_local_w8a16.bin`을 사용하므로 AI Hub Depth Anything 변환이 실패해도 진행할 수 있다.

## 폴더 구성

| 경로 | 설명 |
|---|---|
| `candidates_info/` | 깊이 추정 모델 후보별 사양 및 참고 자료 |
| `depthlab/` | 모델 추론, 상대 깊이 정확도 평가 및 결과 분석 코드 |
| `models/` | 모델별 메타데이터 및 QNN 변환 로그 |
| `scripts/` | 모델 준비 및 영상 실험 실행 스크립트 |
| `results/da2k/` | DA-2K 데이터셋 상대 깊이 정확도 평가 결과 |
| `results/video/` | MOT17 영상의 모델별·회차별 추론 결과 |
| `results/vis/` | 깊이 추정 결과 시각화 |
| `results/summary.json` | 모델별 성능 종합 결과 |
| `REPORT.md` | test1·test2 영상 기준 참고 보고서. MOT17 결과는 `results/summary.json` 참조 |
