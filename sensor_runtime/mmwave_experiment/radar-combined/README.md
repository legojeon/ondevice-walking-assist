# Radar viewer

Shows IWRL6432 person tracks and static reflections. Run from the repository root.

```bash
(cd sensor_runtime/mmwave_experiment && python3 -B radar-combined/run.py)
```

Forward port 8988 and open the [viewer](http://127.0.0.1:8988/). To replay a recording, add `--replay tracking` or `--replay obstacle` after `run.py`.

## Folder and file structure

| Path | Contents |
|---|---|
| `data/` | Radar configuration files and UART recordings |
| `run.py` | Starts the radar server and web viewer |
| `radar_feed.py` | Radar data capture and processing |
| `index.html` | Person track and static reflection visualization |
