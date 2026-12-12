# 팀 모델 파일

이전 프로젝트(visual-assist-realtime)에서 팀이 만든 모델 파일이다. 모델 선정 실험(detection_model, depth_model)이 비교 대상으로 쓴다.
각 실험의 `scripts/prepare_models.sh`가 이 폴더의 파일로 `models/<id>/ctx.bin` 링크를 만든다. sha256은 `SHA256SUMS`에 있다.

공개 다운로드로 다시 받을 수 있는지 2026-12-10에 확인했다. 6개 모두 다시 받을 수 없어서 제출본에 넣어 두었다.

| 파일 | 크기 | 쓰는 곳 | 출처 | 공개 다운로드로 대체 |
|---|---:|---|---|---|
| `detector_htp.bin` | 3.8 MiB | 검출 A1 (YOLOv8n W8A16, 기준선) | 팀원이 직접 export·양자화 | 불가. 공개 배포본 없음 |
| `yolo11n_aihub_w8a8.bin` | 3.3 MiB | 검출 A2 (YOLO11n W8A8) | 팀이 AI Hub로 export한 DLC를 보드에서 변환한 것으로 보임 (원본 DLC와 만든 시각이 같음) | 불가. AI Hub 공개 S3에 YOLO11 DLC가 없음 (v0.64–v0.67 확인) |
| `yolo11n_w8a16.dlc` | 3.3 MiB | 검출 A3 (변환 실패 재현) | 팀 export DLC | 불가 |
| `yolo11n_floatio.dlc` | 3.3 MiB | 검출 참고 (변환 실패 재현) | 팀 export DLC | 불가 |
| `depth_htp_local_w8a16.bin` | 28.9 MiB | 깊이 (DAv2-Small W8A16) | 팀원이 로컬에서 export·양자화 (attention 입력을 U8로 cast) | 불가. AI Hub DAv2 W8A16은 v68에서 변환 실패 |
| `midas_aihub_w8a8.bin` | 26.4 MiB | 깊이 (MiDaS W8A8, 팀) | 팀이 AI Hub로 export한 `midas.dlc`를 보드에서 변환한 것으로 보임 (만든 시각이 같음) | 불가. 원본 DLC의 sha256(`1669c3aa…`)이 AI Hub 공개 릴리스 v0.64–v0.67의 `midas-qnn_dlc-w8a8` 어느 것과도 다름 |

- AI Hub 공개 릴리스의 MiDaS(v0.67.0)는 depth_model의 `aihub_midas_w8a8`로 따로 받아 비교한다. 팀 MiDaS와 DA-2K 정답률 차이는 0.004, NPU 추론 차이는 0.07 ms다.
- 두 `.dlc`는 HTP v68에서 변환이 실패하는 것을 다시 확인하는 데만 쓴다. 실패 로그는 `experiments/detection_model/models/*/compile.log`에 있다.
