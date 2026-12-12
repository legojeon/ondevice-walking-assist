# 공유 버퍼 측정값

`MOT17-*/comparison.csv`는 회차별 p50의 중앙값을 보여 준다. 그래프는 네 영상의 `trial*/summary.json`에서 프레임 수로 가중한 평균을 사용한다.

| 입력 → 정렬 | 사용 | 미사용 |
|---|---:|---:|
| 평균 지연 | 17.32 ms | 23.44 ms |

[04 미사용 2회차](MOT17-04/noshared/trial2/summary.json)는 17.36초(521프레임)만 기록됐다. 지연 집계에는 포함하고 `timing.json`이 없어 온도·클럭 집계에서는 제외했다. 이 회차를 제외한 미사용 평균은 23.45 ms다.

## 결과 폴더 구성

| 경로 | 설명 |
|---|---|
| `MOT17-02/`, `MOT17-04/`, `MOT17-05/`, `MOT17-09/` | 입력 영상별 측정 결과 |
| `MOT17-*/shared/` | 공유 버퍼 사용 결과 |
| `MOT17-*/noshared/` | 공유 버퍼 미사용 결과 |
| `smoke_on/`, `smoke_off/` | 공유 버퍼 동작 확인 결과 |

각 조건의 `trial1/`–`trial3/`에는 회차별 실행 설정, 처리 기록 및 지연 통계가 저장된다.

- `summary.json` : 회차별 성능 통계
- `events.jsonl` : 프레임별 처리 기록
- `comparison.csv`, `comparison.md` : 영상별 공유 버퍼 성능 비교
- `thermal*.csv` : 온도 및 클럭 측정 기록

GitHub 저장소에는 `config.json`, `events.jsonl`, `stdout.log`, `stderr.log`와 실행 로그를 넣지 않고 `experiments/raw_logs.tar.xz`에 압축해 두었다. 저장소 맨 위에서 `tar -xJf experiments/raw_logs.tar.xz`로 풀면 원래 위치에 생긴다.
