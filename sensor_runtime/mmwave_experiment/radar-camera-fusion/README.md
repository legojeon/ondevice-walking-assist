# Camera–radar fusion

Projects radar tracks onto the camera image and associates them with YOLOX person boxes. Run from the repository root after [environment setup](../../../ENVIRONMENT.md) steps 1–3.

```bash
(cd sensor_runtime/mmwave_experiment && python3 -B radar-camera-fusion/run.py)
```

Forward port 8990 and open the [viewer](http://127.0.0.1:8990/). Camera and radar settings are in `demo.json`.

## Files

| File | Contents |
|---|---|
| `run.py` | Starts the camera–radar fusion program |
| `camera.cpp` | Camera capture and YOLOX detection |
| `radar.py` | Radar data reception and processing |
| `uart_source.py` | UART radar data source |
| `fusion.py` | Coordinate transform, time alignment and object association |
| `demo.json` | Camera, radar and calibration settings |
| `viewer.html` | Live fusion visualization |
| `test_fusion.py` | Unit tests for the fusion algorithm |
| `CMakeLists.txt` | Build settings for the camera program |
| `78-mm-iwrl6432-xds110.rules` | udev rule for USB access to the radar |
