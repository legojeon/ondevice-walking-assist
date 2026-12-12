# 레이더 뷰어

IWRL6432의 사람 추적과 정지 반사를 표시한다. 최상위 폴더에서 실행한다.

```bash
(cd sensor_runtime/mmwave_experiment && python3 -B radar-combined/run.py)
```

8988번 포트를 전달하고 [뷰어](http://127.0.0.1:8988/)를 연다. 녹화 재생은 명령의 `run.py` 뒤에 `--replay tracking` 또는 `--replay obstacle`을 붙인다.

## 폴더 및 파일 구성

| 경로 | 설명 |
|---|---|
| `data/` | 레이더 설정 파일 및 UART 녹화 데이터 |
| `run.py` | 레이더 서버 및 웹 뷰어 실행 |
| `radar_feed.py` | 레이더 데이터 수집 및 처리 |
| `index.html` | 사람 추적 및 정지 반사 시각화 |