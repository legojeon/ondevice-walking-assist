# 실험 데이터

보드에서 [환경 설정 1단계](ENVIRONMENT.md)를 마친 뒤 최상위 폴더에서 실행한다. 전체 다운로드는 약 6.8 GB이며 압축 해제 후 약 10 GB를 사용한다.

```bash
PYTHON=.venv-tools/bin/python scripts/setup_datasets.sh
common/qnn_bridge/build.sh
```

| 데이터 | 용도 | 위치 |
|---|---|---|
| [CamVid](https://github.com/alexgkendall/SegNet-Tutorial) 233장 | 분할·검출 정확도 | `datasets/camvid/` |
| [DA-2K](https://huggingface.co/datasets/depth-anything/DA-2K) 1,033장 | 상대 깊이 정확도 | `datasets/da2k/` |
| [MOT17](https://motchallenge.net/data/MOT17/) 02·04·05·09 | 영상 지연·안정성 | `datasets/mot17_720p/` |
| ToF·레이더 녹화 12개 | 사람 거리 분석 | `experiments/person_distance/data/20261206/` |

장치 배치와 공유 버퍼 비교에는 `scripts/setup_datasets.sh mot17`만 실행한다. 모델 비교는 MOT17을 640×360, 10 fps로 변환한 1,323프레임을 모델마다 3회 처리한다. 분할 → 검출 → 깊이 순서로 실행하며, 각 실험의 `results/`에 결과를 쓴다. 동봉한 결과를 보존하려면 별도 폴더에 압축을 풀어 실행한다.
