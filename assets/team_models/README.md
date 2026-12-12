# Vision model files

The detection experiment uses the YOLOv8n and YOLO11n `.bin` files, and the depth experiment uses the DAv2-Small and MiDaS `.bin` files. Each experiment's `prepare_models.sh` links them into place. The two `.dlc` files are only used to check the YOLO11n conversion.

```bash
(cd assets/team_models && sha256sum -c SHA256SUMS)
```
