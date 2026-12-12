# 데이터셋 세팅

실험에 쓴 데이터는 모두 제출본의 `datasets/` 폴더 하나에 모은다. 코드는 이 폴더를 제출본 기준 상대 경로로 찾는다.
보드의 다른 폴더나 홈 경로는 쓰지 않는다.

```bash
scripts/setup_datasets.sh            # camvid, da2k, mot17 받기 (MOT17은 720p 영상으로 변환까지)
scripts/setup_datasets.sh camvid     # 하나만
```

이미 받은 것은 건너뛴다. 받는 데 필요한 것은 `curl`, `unzip`, `ffmpeg`, Pillow(DA-2K만, `requirements-tools.txt`)이다.
전부 받으면 내려받는 양이 약 6.8 GB이고, 풀고 나면 디스크를 약 10 GB 쓴다.

## 한눈에 보기

| 데이터 | 쓰는 실험 | 받는 곳 | 크기 | 제출본 위치 |
|---|---|---|---|---|
| CamVid (SegNet 정리본) test 233장 | segment (mIoU), detection (mAP) | GitHub `alexgkendall/SegNet-Tutorial` | 받기 187 MB | `datasets/camvid/` |
| DA-2K 1,033장 | depth (상대 깊이 정확도) | Hugging Face `depth-anything/DA-2K` | 받기 681 MB | `datasets/da2k/` |
| MOT17 train | 모든 영상 측정: device_placement, shared_buffer (파이프라인 입력), segment, detection, depth (지연, 영상 안정성) | motchallenge.net | 받기 5.9 GB | `datasets/mot17/`, 변환본 `datasets/mot17_720p/` |
| 사람 거리 녹화 | person_distance | 직접 녹화, 제출본에 포함 | 5 MB | `experiments/person_distance/data/` |

최종 파이프라인(`pipeline/`)은 실시간 카메라 입력을 쓰므로 데이터셋이 없어도 된다.

## 1. CamVid (`datasets/camvid/`)

- 출처: https://github.com/alexgkendall/SegNet-Tutorial (커밋 `bb68b64e72cb004b3ed927fee0f5624dd8097498`). 그 안의 `CamVid/test`, `CamVid/testannot`을 쓴다.
- 233장, 480×360, 11개 클래스(sky, building, pole, road, pavement, tree, signsymbol, fence, car, pedestrian, bicyclist)에 void가 더 있다.
- `scripts/prepare_quality_data.py camvid`가 아카이브를 받아 test 부분만 풀고, 이미지와 정답 마스크의 sha256을 `manifest.json`에 적는다.
  아카이브 sha256은 `03ff8786…0240`이다.
- 쓰는 곳:
  - `segment_model/seglab/eval_camvid.py`: 분할 mIoU, 인도(pavement)를 차도로 본 비율
  - `detection_model/detlab/eval_camvid.py`: 정답 마스크의 Car, Pedestrian, Bicyclist 영역을 연결 성분으로 묶어 박스를 만들고 AP50 계산
  - `segment_model/seglab/quant_check.py`

## 2. DA-2K (`datasets/da2k/`)

- 출처: https://huggingface.co/datasets/depth-anything/DA-2K (리비전 `528f83c26f02a6a7a11c5a036dfc9ee19907ebd9`), 설명은 Depth Anything V2 저장소의 `DA-2K.md`에 있다.
- 1,033장이다. 장면 하나마다 "두 점 중 어느 쪽이 더 가까운가" 정답 쌍이 있고, 장면은 8종류다 (indoor, outdoor, adverse_style, aerial, non_real, object, transparent_reflective, underwater).
- `prepare_quality_data.py da2k`가 zip을 받아 풀고 `manifest.json`을 만든다. zip sha256은 `ff0e48e7…2b81`이다.
- 쓰는 곳: `depth_model/depthlab/eval_da2k.py` (쌍 정답률).

## 3. MOT17 (`datasets/mot17/`, `datasets/mot17_720p/`)

- 출처: https://motchallenge.net/data/MOT17/ (`MOT17.zip`, 5.86 GB, 라이선스 CC BY-NC-SA 3.0). train 폴더만 푼다.
- 실험에 쓴 시퀀스는 FRCNN 폴더의 `img1/*.jpg`다. 검출 정답은 쓰지 않고 입력 영상으로만 쓴다.
- 모든 영상 실험이 같은 시퀀스 4개(02, 04, 05, 09)를 쓴다. 02·09는 고정 카메라 주간 거리, 04는 높은 곳에서 찍은 야간 보행가, 05는 걸으면서 찍은 주간 영상이다.

| 시퀀스 | 원본 해상도 | fps | 프레임 | 사용 |
|---|---|---|---|---|
| MOT17-02 | 1920×1080 | 30 | 600 | 측정함 |
| MOT17-04 | 1920×1080 | 30 | 1050 | 측정함 |
| MOT17-05 | 640×480 | 14 | 837 | 측정함 (14 fps 입력) |
| MOT17-09 | 1920×1080 | 30 | 525 | 측정함 |
| MOT17-10, 11, 13 | 1920×1080 | 30, 30, 25 | 654, 900, 750 | 변환만 하고 측정하지 않음 |

- `make_mot17_videos.sh`가 시퀀스마다 원래 fps 그대로 1280×720 H.264 영상을 만든다(BT.709 태그).
  - 4:3인 MOT17-05는 좌우에 검은 여백을 넣는다.
  - 결과는 `datasets/mot17_720p/MOT17-XX.mp4`이다.
  - 1280×720을 쓰는 이유: 이 보드의 하드웨어 디코더(`v4l2h264dec`)는 640×480에서는 재생이 멈추고, 1920×1080에서는 반복 재생으로 되감을 때 멈춘다.
- device_placement, shared_buffer는 `data/mot17/` 폴더로 영상을 읽는다. 이 폴더는 `scripts/link_experiments.sh`가 `datasets/mot17_720p`로 링크한다.
- 모델 선정 실험 세 개(segment, detection, depth)는 같은 720p 영상을 10 fps, 640×360으로 디코딩한 프레임 캐시를 같이 쓴다.
  - 1,323프레임이다 (02: 200, 04: 350, 05: 598, 09: 175). MOT17-05의 좌우 검은 여백은 파이프라인 입력과 같게 그대로 둔다.
  - 위치는 `experiments/segment_model/work/frames/`이다.
  ```bash
  cd experiments/segment_model && python3 seglab/cache_frames.py
  ```

## 4. 사람 거리 녹화 (`experiments/person_distance/data/`)

- 직접 녹화한 데이터이고, 제출본에 들어 있다.
- 사람이 0.6–3.0 m에 서 있을 때 ToF와 레이더를 동시에 20 s씩 녹화했다. 세션은 `20261129`, `20261206` 두 번이다.
- 녹화와 분석 방법은 `experiments/person_distance/README.md`를 참고한다.

## 파생 데이터와 실행 순서

모델 선정 실험 세 개는 서로의 중간 결과를 참조한다(예: 검출과 깊이 평가에서 분할 결과로 지면 영역을 정함).
그래서 처음부터 다시 돌릴 때는 아래 순서를 지킨다.

1. `segment_model`
   - `seglab/cache_frames.py`로 프레임 캐시를 만든다.
   - 영상 측정 trial 0을 돌린다. 이때 `results/video/*_maps.npz`가 생긴다.
2. `detection_model`: 영상 측정 trial 0을 돌린다. 이때 `results/video/*_dets.npz`가 생긴다.
3. `depth_model`: 위 두 결과를 참조한다.

각 명령은 실험 폴더의 README "실행 방법"에 있다.
