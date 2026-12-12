# 비전 모델 파일

검출 실험은 YOLOv8n·YOLO11n, 깊이 실험은 DAv2-Small·MiDaS의 `.bin` 파일을 사용한다. 각 실험의 `prepare_models.sh`가 파일을 연결한다. `.dlc` 두 개는 YOLO11n 변환 확인용이다.

```bash
(cd assets/team_models && sha256sum -c SHA256SUMS)
```
